"""Pruebas de la lógica de negocio (sin Streamlit)."""

import pandas as pd
import pytest

from core import aggregates, cement, gradation, moisture, water
from core.air import air_column, get_air_content
from core.mix_design import MixDesignError, MixDesignInputs, design_mix
from core.moisture import LabSample
from core.tables import WATER_NO_AIR_TABLE, water_cement_ratio_table


def test_gradation_and_tmn():
    table = gradation.empty_gravel_table()
    # 1" 0 g, 3/4" 80 g (8 %), rest below
    retained = {'3/4"': 80.0, '1/2"': 300.0, '3/8"': 320.0, "No. 4": 250.0, "Fondo": 50.0}
    for sieve, grams in retained.items():
        table.loc[table["Tamiz"] == sieve, gradation.RETAINED_COLUMN] = grams

    result = gradation.compute_gradation(table)
    assert result["% Pasa"].iloc[-1] == pytest.approx(0)
    tmn = gradation.find_tmn(result)
    assert tmn["Tamiz"].iloc[0] == '3/4"'
    assert gradation.mass_difference_percent(1010, 1000) == pytest.approx(0.990099, rel=1e-5)


def test_gradation_empty_returns_none():
    assert gradation.compute_gradation(gradation.empty_sand_table()) is None


def test_air_exact_and_interpolated():
    column, label = air_column(False)
    assert label == "aire atrapado"
    exact = get_air_content(19.10, column)
    assert exact.exact and exact.percentage == 2.0
    column, _ = air_column(True, "Severo")
    interp = get_air_content(30.0, column)
    assert not interp.exact
    assert interp.percentage == pytest.approx(5.819, abs=0.001)


def test_water_content():
    assert water.get_water_content(7.5, 19.0, WATER_NO_AIR_TABLE) == pytest.approx(194.5)
    assert water.get_water_content(7.5, 0, WATER_NO_AIR_TABLE) is None
    assert water.get_water_content(16, 150, WATER_NO_AIR_TABLE) is None  # no data for that slump


def test_water_cement_ratio():
    table = water_cement_ratio_table("kg/cm²")
    assert cement.get_water_cement_ratio(280, False, table) == pytest.approx(0.47)
    assert cement.get_water_cement_ratio(0, False, table) is None
    mpa = water_cement_ratio_table("MPa")
    assert list(mpa.iloc[:, 0]) == [17.2, 20.6, 24.0, 27.5, 30.9, 34.3]
    assert cement.get_water_cement_ratio(27.5, False, mpa) == pytest.approx(0.47)
    assert cement.get_water_cement_ratio(3500, True, water_cement_ratio_table("PSI")) == pytest.approx(0.46)


def test_coarse_factor_bilinear():
    assert aggregates.get_coarse_aggregate_factor(19.0, 2.8) == pytest.approx(0.61)
    assert aggregates.get_coarse_aggregate_factor(19.0, 1.0) is None


def test_slump_conversion():
    assert water.slump_cm_to_in(7.62) == pytest.approx(3.0)


def test_moisture_correction():
    c = moisture.correct_for_moisture(
        1000, 700, 190, LabSample(1000, 1020, 1030), LabSample(500, 512, 510)
    )
    assert c.gravel.moisture == pytest.approx(0.02)
    assert c.gravel.water_correction == pytest.approx(10.0)
    assert c.sand.water_correction == pytest.approx(-2.8)
    assert c.corrected_water == pytest.approx(197.2)


BASE = dict(
    slump_cm=7.5, tmn_mm=19.0, strength=280.0, strength_unit="kg/cm²", cement_density=3150.0,
    sand_mf=2.8, gravel_muc=1600, gravel_dg=2650, sand_df=2600,
    gravel_sample=LabSample(1000, 1020, 1030), sand_sample=LabSample(500, 512, 510),
)


def test_design_mix_matches_streamlit_app():
    # Same inputs as the Streamlit app scenario with its defaults: added air, "Suave"
    # exposure, air computed for 3/8" = 9.51 mm.
    result = design_mix(MixDesignInputs(**BASE, has_added_air=True, exposure_level="Suave", air_size_mm=9.51))
    assert result.correction.gravel.wet_weight_mix == pytest.approx(995.52, abs=0.005)
    assert result.correction.sand.wet_weight_mix == pytest.approx(749.39, abs=0.005)
    assert result.correction.corrected_water == pytest.approx(180.67, abs=0.005)
    assert result.summary["Volumen (m³/m³)"].sum() == pytest.approx(1.0)
    assert list(result.summary["Material"]) == ["Cemento", "Agregado grueso", "Agregado fino", "Agua", "Aire"]


def test_design_mix_out_of_range():
    with pytest.raises(MixDesignError):
        design_mix(MixDesignInputs(**{**BASE, "strength": 0.0}))
    with pytest.raises(MixDesignError):
        design_mix(MixDesignInputs(**{**BASE, "cement_density": 0.0}))


def test_core_has_no_streamlit_dependency():
    import pathlib
    for path in pathlib.Path(__file__).resolve().parents[1].joinpath("core").glob("*.py"):
        assert "streamlit" not in path.read_text(encoding="utf-8"), path.name


def test_example_data_gives_complete_design():
    from core import examples

    gravel = gradation.compute_gradation(examples.example_gravel_table())
    assert gradation.compute_gradation(examples.example_sand_table()) is not None
    tmn_mm = float(gradation.find_tmn(gravel)["Abertura (mm)"].iloc[0])

    m, d = examples.EXAMPLE_MATERIALS, examples.EXAMPLE_DESIGN
    result = design_mix(MixDesignInputs(tmn_mm=tmn_mm, **m, **d))
    assert result.summary["Volumen (m³/m³)"].sum() == pytest.approx(1.0)
    assert result.correction.corrected_water > 0
    assert not result.warnings


def test_air_uses_tmn_by_default():
    a = design_mix(MixDesignInputs(**BASE))
    b = design_mix(MixDesignInputs(**BASE, air_size_mm=19.0))
    assert a.air_percentage == b.air_percentage
