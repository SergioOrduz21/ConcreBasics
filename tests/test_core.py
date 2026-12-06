"""Pruebas de la lógica de negocio (sin Streamlit)."""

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
    assert aggregates.get_coarse_aggregate_factor(19.0, 2.8) == pytest.approx(0.62)   # ACI 211.1 tabla 6.3.6
    assert aggregates.get_coarse_aggregate_factor(25.0, 2.7) == pytest.approx(0.68)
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
    assert result.correction.gravel.wet_weight_mix == pytest.approx(1011.84, abs=0.005)
    assert result.correction.sand.wet_weight_mix == pytest.approx(733.31, abs=0.005)
    assert result.correction.corrected_water == pytest.approx(180.89, abs=0.005)
    assert result.summary["Volumen (m³/m³)"].sum() == pytest.approx(1.0)
    assert list(result.summary["Material"]) == ["Cemento", "Agregado grueso", "Agregado fino", "Agua", "Aire"]


def test_design_mix_out_of_range():
    with pytest.raises(MixDesignError):
        design_mix(MixDesignInputs(**{**BASE, "strength": 0.0}))
    with pytest.raises(MixDesignError):
        design_mix(MixDesignInputs(**{**BASE, "cement_density": 0.0}))


def test_design_mix_rejects_zero_sand_density_and_non_finite_values():
    # Auditoría 2026-12 (F-11): densidad de arena 0 daba un diseño con 0 kg de arena sin aviso,
    # y un dato infinito llenaba la tabla de NaN.
    with pytest.raises(MixDesignError, match="arena"):
        design_mix(MixDesignInputs(**{**BASE, "sand_df": 0.0}))
    with pytest.raises(MixDesignError):
        design_mix(MixDesignInputs(**{**BASE, "gravel_dg": float("inf")}))
    with pytest.raises(MixDesignError):
        design_mix(MixDesignInputs(**{**BASE, "slump_cm": float("nan")}))
    with pytest.raises(MixDesignError):
        design_mix(MixDesignInputs(**{**BASE, "sand_sample": LabSample(float("inf"), 1.0, 1.0)}))


def test_gradation_curve_alt_describes_points():
    from core import examples, presentation

    table = gradation.compute_gradation(examples.example_gravel_table())
    alt = presentation.gradation_curve_alt("Granulometría Agregado Grueso", table)
    assert alt.startswith("Granulometría Agregado Grueso")
    assert '3/4": 92 %' in alt and "Fondo" not in alt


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


def test_field_batch_proportion_bags_and_volume():
    from core.field import field_batch

    batch = field_batch(cement_kg_m3=350, sand_kg_m3=700, gravel_kg_m3=1050, water_kg_m3=175,
                        volume_m3=2.0, waste_pct=5, bag_kg=50)
    assert batch.proportion == (1.0, 2.0, 3.0)
    assert batch.proportion_text() == "1 : 2.00 : 3.00"
    assert batch.water_cement == pytest.approx(0.5)
    assert batch.bags_per_m3 == pytest.approx(7.0)
    # 2 m³ + 5 % de desperdicio = 2.1 m³
    assert batch.cement_kg == pytest.approx(735)
    assert batch.cement_bags == pytest.approx(14.7)
    assert batch.sand_kg == pytest.approx(1470)
    assert batch.gravel_kg == pytest.approx(2205)
    assert batch.water_l == pytest.approx(367.5)
    # Por bulto de 50 kg
    assert batch.sand_per_bag_kg == pytest.approx(100)
    assert batch.gravel_per_bag_kg == pytest.approx(150)
    assert batch.water_per_bag_l == pytest.approx(25)


def test_field_batch_rejects_invalid_inputs():
    from core.field import field_batch

    with pytest.raises(ValueError):
        field_batch(0, 700, 1050, 175)
    with pytest.raises(ValueError):
        field_batch(350, 700, 1050, 175, bag_kg=0)
    with pytest.raises(ValueError):
        field_batch(350, 700, 1050, 175, volume_m3=-1)


def test_field_batch_from_design_result_uses_corrected_quantities():
    from core.examples import EXAMPLE_DESIGN, EXAMPLE_MATERIALS
    from core.field import field_batch_from_result

    result = design_mix(MixDesignInputs(tmn_mm=19.1, **EXAMPLE_DESIGN, **EXAMPLE_MATERIALS))
    batch = field_batch_from_result(result)
    c = result.correction
    assert batch.cement_kg == pytest.approx(result.cement_weight)
    assert batch.sand_ratio == pytest.approx(c.sand.wet_weight_mix / result.cement_weight)
    assert batch.water_l == pytest.approx(c.corrected_water)


def test_pdf_report_is_generated_with_and_without_optional_parts():
    from core.examples import EXAMPLE_DESIGN, EXAMPLE_MATERIALS, example_gravel_table
    from core.field import field_batch_from_result
    from core.report import build_report

    inputs = MixDesignInputs(tmn_mm=19.1, **EXAMPLE_DESIGN, **EXAMPLE_MATERIALS)
    result = design_mix(inputs)

    full = build_report(inputs, result, gravel_gradation=gradation.compute_gradation(example_gravel_table()),
                        field=field_batch_from_result(result, 3, 5), project_name="Obra de prueba · piso 3")
    assert full.startswith(b"%PDF")
    minimal = build_report(inputs, result)
    assert minimal.startswith(b"%PDF")
    assert len(full) > len(minimal)


def test_design_json_round_trip_and_validation():
    import json

    from core import persistence

    defaults = {"slump_cm": 0.0, "unit": "MPa", "project": ""}
    choices = {"unit": ["MPa", "PSI"]}
    text = persistence.design_to_json({"slump_cm": 7.5, "unit": "PSI", "project": "Obra"},
                                      {'3/4"': 80.0}, {"No. 4": 20.0})
    fields, gravel, sand, skipped = persistence.design_from_json(text, defaults, choices)
    assert fields == {"slump_cm": 7.5, "unit": "PSI", "project": "Obra"}
    assert gravel == {'3/4"': 80.0} and sand == {"No. 4": 20.0} and skipped == []

    # Valores inválidos se ignoran, campos desconocidos también
    document = json.loads(text)
    document["fields"].update({"slump_cm": "mucho", "unit": "kN", "otro": 1})
    fields, _, _, skipped = persistence.design_from_json(json.dumps(document), defaults, choices)
    assert fields == {"project": "Obra"} and sorted(skipped) == ["slump_cm", "unit"]

    for bad in ("no es json", json.dumps({"format": "otra-app"}),
                json.dumps({"format": persistence.FORMAT, "version": 99})):
        with pytest.raises(persistence.DesignFileError):
            persistence.design_from_json(bad, defaults)


def test_fill_and_read_retained_weights():
    table = gradation.fill_retained(gradation.empty_gravel_table(), {'3/4"': 80.0, "No existe": 5.0})
    assert gradation.retained_weights(table) == {'3/4"': 80.0}


def test_typical_range_warnings():
    from core.examples import EXAMPLE_MATERIALS
    from core.validation import check_typical_ranges, gradation_difference_ok

    m = EXAMPLE_MATERIALS
    fields = {k: m[k] for k in ("sand_mf", "gravel_muc", "gravel_dg", "sand_df", "cement_density")}
    # Los datos de ejemplo están dentro de lo típico
    assert check_typical_ranges({**fields, "slump_cm": 7.5}, m["gravel_sample"], m["sand_sample"]) == []

    # MF de 5, asentamiento de 14 cm y una arena con 30 % de humedad
    warnings = check_typical_ranges({**fields, "sand_mf": 5.0, "slump_cm": 14.0},
                                    sand_sample=LabSample(dry_weight=500, wet_weight=650, sss_weight=510))
    assert {w.field for w in warnings} == {"sand_mf", "slump_cm", "sand_moisture"}
    assert "alto" in next(w for w in warnings if w.field == "sand_mf").message

    # Campos en cero (sin capturar) no generan avisos
    assert check_typical_ranges({"sand_mf": 0.0, "gravel_dg": 0.0}) == []

    assert gradation_difference_ok(0.25) and not gradation_difference_ok(-0.4)
