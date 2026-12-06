"""Comparar dos diseños de mezcla lado a lado, independiente de la interfaz.

Uso típico: el diseño A es el de la calculadora y el B es una variante (otro f'c,
asentamiento, aire o agua) o un diseño fijado antes para comparar.

    b_inputs = variant_inputs(a_inputs, strength=28.0, slump_cm=10.0)
    table = compare_results(design_mix(a_inputs), design_mix(b_inputs))
"""

from dataclasses import dataclass, replace

import pandas as pd

from .field import field_batch_from_result
from .mix_design import MixDesignError, MixDesignInputs

# Campos de MixDesignInputs que se pueden cambiar en una variante
VARIANT_FIELDS = ("strength", "strength_unit", "slump_cm", "has_added_air", "exposure_level", "water_content")

COLUMNS = ["Parámetro", "Unidad", "Diseño A", "Diseño B", "Diferencia", "Diferencia (%)"]


@dataclass(frozen=True)
class ComparisonRow:
    label: str
    unit: str
    a: float
    b: float
    decimals: int = 2

    @property
    def delta(self):
        return self.b - self.a

    @property
    def delta_pct(self):
        """Diferencia relativa respecto a A (%); None si A es cero."""
        return None if self.a == 0 else self.delta / self.a * 100


def variant_inputs(base: MixDesignInputs, **overrides) -> MixDesignInputs:
    """Copia de ``base`` con los campos de diseño cambiados (los materiales no cambian)."""
    unknown = set(overrides) - set(VARIANT_FIELDS)
    if unknown:
        raise MixDesignError(f"No se puede cambiar en una variante: {', '.join(sorted(unknown))}.")
    return replace(base, **overrides)


def comparison_rows(result_a, result_b, bag_kg=50.0):
    """Filas comparables (mismo orden que la tabla de la app) de dos ``MixDesignResult``."""
    field_a = field_batch_from_result(result_a, bag_kg=bag_kg)
    field_b = field_batch_from_result(result_b, bag_kg=bag_kg)
    ca, cb = result_a.correction, result_b.correction
    return [
        ComparisonRow("Contenido de aire", "%", result_a.air_percentage, result_b.air_percentage, 2),
        ComparisonRow("Agua de mezcla", "kg/m³", result_a.water_content, result_b.water_content, 1),
        ComparisonRow("Relación a/c", "", result_a.water_cement_ratio, result_b.water_cement_ratio, 3),
        ComparisonRow("Cemento", "kg/m³", result_a.cement_weight, result_b.cement_weight, 1),
        ComparisonRow(f"Bultos de {bag_kg:g} kg", "bultos/m³", field_a.bags_per_m3, field_b.bags_per_m3, 2),
        ComparisonRow("Grava (SSS)", "kg/m³", result_a.gravel_weight, result_b.gravel_weight, 1),
        ComparisonRow("Arena (SSS)", "kg/m³", result_a.sand_weight, result_b.sand_weight, 1),
        ComparisonRow("Grava húmeda", "kg/m³", ca.gravel.wet_weight_mix, cb.gravel.wet_weight_mix, 1),
        ComparisonRow("Arena húmeda", "kg/m³", ca.sand.wet_weight_mix, cb.sand.wet_weight_mix, 1),
        ComparisonRow("Agua corregida", "kg/m³", ca.corrected_water, cb.corrected_water, 1),
    ]


def compare_results(result_a, result_b, bag_kg=50.0) -> pd.DataFrame:
    """Tabla A vs. B con la diferencia absoluta y relativa (B − A)."""
    rows = comparison_rows(result_a, result_b, bag_kg)
    return pd.DataFrame(
        [[r.label, r.unit, r.a, r.b, r.delta, r.delta_pct] for r in rows],
        columns=COLUMNS,
    )


def describe_inputs(inputs: MixDesignInputs, lang="es") -> list:
    """Datos de diseño de un ``MixDesignInputs`` como filas (etiqueta, valor) para mostrar."""
    from .i18n import translate as tr

    air = f"{tr('Sí', lang)} · {tr(inputs.exposure_level, lang)}" if inputs.has_added_air else tr("No", lang)
    water = (tr("Tabla ACI", lang) if inputs.water_content is None
             else f"{inputs.water_content:g} kg/m³ ({tr('manual', lang)})")
    return [
        ("f'c", f"{inputs.strength:g} {inputs.strength_unit}"),
        (tr("Asentamiento", lang), f"{inputs.slump_cm:g} cm"),
        (tr("TMN", lang), f"{inputs.tmn_mm:g} mm"),
        (tr("Aire incluido", lang), air),
        (tr("Agua de mezcla", lang), water),
    ]
