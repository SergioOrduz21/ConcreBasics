"""Orquestador del diseño de mezcla ACI 211.1, independiente de la interfaz.

Pensado para que cualquier frontend (o un script/test) obtenga el diseño
completo con una sola llamada:

    from core.mix_design import MixDesignInputs, design_mix
    result = design_mix(MixDesignInputs(slump_cm=7.5, tmn_mm=19.0, ...))
    print(result.summary)

La UI de Streamlit usa las mismas funciones paso a paso (para mostrar
resultados intermedios), así que ambos caminos dan exactamente los mismos números.
"""

import math
from dataclasses import dataclass, field, fields
from typing import Optional

import pandas as pd

from . import admixtures as adm
from . import aggregates, cement, moisture, summary, water
from .air import air_column, get_air_content
from .moisture import LabSample, MoistureCorrection
from .tables import water_cement_ratio_table


class MixDesignError(ValueError):
    """Un dato está fuera del rango de las tablas o el diseño no es válido."""


@dataclass(frozen=True)
class MixDesignInputs:
    # Asentamiento y TMN
    slump_cm: float
    tmn_mm: float
    # Aire
    has_added_air: bool = False
    exposure_level: str = "Suave"        # "Suave" | "Moderado" | "Severo" (solo con aire)
    air_size_mm: Optional[float] = None  # tamaño para la tabla de aire; por defecto el TMN
    # Agua: None = interpolada de la tabla
    water_content: Optional[float] = None
    # Resistencia
    strength: float = 0.0
    strength_unit: str = "MPa"           # "MPa" | "kg/cm²" | "PSI"
    cement_density: float = 0.0          # kg/m3
    # Agregados
    sand_mf: float = 0.0
    gravel_muc: float = 0.0
    gravel_dg: float = 0.0
    sand_df: float = 0.0
    gravel_sample: LabSample = field(default_factory=lambda: LabSample(0.0, 0.0, 0.0))
    sand_sample: LabSample = field(default_factory=lambda: LabSample(0.0, 0.0, 0.0))
    # Aditivos y adiciones (opcional; por defecto ninguno)
    admixtures: adm.AdmixtureInputs = field(default_factory=adm.AdmixtureInputs)


@dataclass(frozen=True)
class MixDesignResult:
    air_percentage: float
    air_vol: float
    water_content: float
    water_vol: float
    water_cement_ratio: float
    cement_weight: float
    cement_vol: float
    coarse_factor: float
    b0: float
    gravel_vol: float
    gravel_weight: float
    sand_vol: float
    sand_weight: float
    correction: MoistureCorrection
    summary: pd.DataFrame
    warnings: tuple = ()
    # Aditivos y adiciones (cero si no se usan). cement_weight es solo el cemento Portland.
    table_water_content: float = 0.0     # agua antes de la reducción por aditivo
    cementitious_weight: float = 0.0     # cemento + adición
    addition_weight: float = 0.0
    addition_vol: float = 0.0
    admixture_weight: float = 0.0
    admixture_vol: float = 0.0
    admixtures: adm.AdmixtureInputs = field(default_factory=adm.AdmixtureInputs)


def _check_finite(inputs):
    """Rechaza valores infinitos o NaN, que producirían una tabla con NaN en vez de un error claro."""
    values = []
    for f in fields(inputs):
        value = getattr(inputs, f.name)
        if isinstance(value, LabSample):
            values += [(f.name, v) for v in (value.dry_weight, value.wet_weight, value.sss_weight)]
        elif isinstance(value, (int, float)) and not isinstance(value, bool):
            values.append((f.name, value))
    for name, value in values:
        if not math.isfinite(value):
            raise MixDesignError(f"El dato «{name}» no es un número válido.")


def design_mix(inputs: MixDesignInputs) -> MixDesignResult:
    i = inputs
    _check_finite(i)
    warnings = []

    # Aire
    column, _ = air_column(i.has_added_air, i.exposure_level)
    air_size = i.tmn_mm if i.air_size_mm is None else i.air_size_mm
    air = get_air_content(air_size, column)

    # Agua
    if i.water_content is None:
        water_content = water.get_water_content(i.slump_cm, i.tmn_mm, water.water_table(i.has_added_air))
        if water_content is None:
            raise MixDesignError("No hay dato de agua para ese asentamiento y TMN (fuera del rango de la tabla).")
    else:
        water_content = i.water_content
    try:
        adm.validate(i.admixtures)
    except ValueError as error:
        raise MixDesignError(str(error)) from error
    table_water = water_content
    water_content = adm.reduced_water(water_content, i.admixtures)
    water_vol = water.water_volume(water_content)

    # Relación a/c y cemento
    wc = cement.get_water_cement_ratio(i.strength, i.has_added_air, water_cement_ratio_table(i.strength_unit))
    if wc is None:
        raise MixDesignError("La resistencia está fuera del rango de la tabla, no se puede obtener la relación a/c.")
    if i.cement_density <= 0:
        raise MixDesignError("La densidad del cemento debe ser mayor que cero.")
    cementitious = cement.cement_weight(water_content, wc)
    cement_weight, addition_weight, admixture_weight = adm.split_cementitious(cementitious, i.admixtures)
    cement_vol = cement.cement_volume(cement_weight, i.cement_density)
    addition_vol = addition_weight / i.admixtures.addition_density if addition_weight else 0.0
    admixture_vol = admixture_weight / i.admixtures.admixture_density if admixture_weight else 0.0

    # Agregado grueso
    coarse_factor = aggregates.get_coarse_aggregate_factor(i.tmn_mm, i.sand_mf)
    if coarse_factor is None:
        raise MixDesignError("El TMN o el módulo de finura están fuera del rango de la tabla.")
    if i.gravel_dg <= 0:
        raise MixDesignError("La densidad aparente de la grava debe ser mayor que cero.")
    b0 = aggregates.b0_value(i.gravel_muc, i.gravel_dg)
    gravel_vol = aggregates.coarse_aggregate_volume(coarse_factor, b0)
    gravel_weight = aggregates.coarse_aggregate_weight(gravel_vol, i.gravel_dg)

    # Agregado fino
    if i.sand_df <= 0:
        raise MixDesignError("La densidad aparente de la arena debe ser mayor que cero.")
    sand_vol = aggregates.fine_aggregate_volume(cement_vol + addition_vol + admixture_vol, water_vol, gravel_vol,
                                                air.volume)
    sand_weight = aggregates.fine_aggregate_weight(sand_vol, i.sand_df)

    # Corrección por humedad
    if not moisture.has_valid_dry_weights(i.gravel_sample, i.sand_sample):
        raise MixDesignError("Ingresa pesos secos mayores que cero para ambos agregados.")
    if moisture.has_negative_design_quantities(gravel_weight, sand_weight, water_content):
        raise MixDesignError("Las cantidades de diseño no pueden ser negativas.")
    if moisture.has_suspicious_lab_weights(i.gravel_sample, i.sand_sample):
        warnings.append("Hay pesos húmedos o SSS menores que el peso seco. Revisa los datos de laboratorio.")

    correction = moisture.correct_for_moisture(
        gravel_weight, sand_weight, water_content, i.gravel_sample, i.sand_sample
    )
    if correction.corrected_water < 0:
        raise MixDesignError("El agua corregida es negativa. Revisa los datos de diseño, humedad y absorción.")

    mix_summary = summary.build_mix_summary(
        cement_weight, cement_vol,
        gravel_weight, gravel_vol,
        sand_weight, sand_vol,
        water_content, water_vol,
        air.volume,
        correction,
    )
    extra_rows = []
    if addition_weight:
        extra_rows.append(("Adición: " + i.admixtures.addition_name, addition_weight, addition_vol))
    if admixture_weight:
        extra_rows.append(("Aditivo químico", admixture_weight, admixture_vol))
    if extra_rows:
        mix_summary = summary.add_extra_materials(mix_summary, extra_rows)

    return MixDesignResult(
        air_percentage=air.percentage,
        air_vol=air.volume,
        water_content=water_content,
        water_vol=water_vol,
        water_cement_ratio=wc,
        cement_weight=cement_weight,
        cement_vol=cement_vol,
        coarse_factor=coarse_factor,
        b0=b0,
        gravel_vol=gravel_vol,
        gravel_weight=gravel_weight,
        sand_vol=sand_vol,
        sand_weight=sand_weight,
        correction=correction,
        summary=mix_summary,
        warnings=tuple(warnings),
        table_water_content=table_water,
        cementitious_weight=cementitious,
        addition_weight=addition_weight,
        addition_vol=addition_vol,
        admixture_weight=admixture_weight,
        admixture_vol=admixture_vol,
        admixtures=i.admixtures,
    )
