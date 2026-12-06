import pytest

from core.compare import COLUMNS, compare_results, comparison_rows, describe_inputs, variant_inputs
from core.mix_design import MixDesignError, MixDesignInputs, design_mix
from tests.test_core import BASE


def base_inputs():
    return MixDesignInputs(**BASE)


def test_same_design_has_zero_differences():
    result = design_mix(base_inputs())
    table = compare_results(result, result)
    assert list(table.columns) == COLUMNS
    assert table["Diferencia"].abs().max() == pytest.approx(0.0)
    assert (table["Diferencia (%)"].fillna(0).abs() < 1e-9).all()


def test_higher_strength_needs_more_cement_and_less_sand():
    a = base_inputs()
    b = variant_inputs(a, strength=a.strength + 7)
    rows = {r.label: r for r in comparison_rows(design_mix(a), design_mix(b))}
    assert rows["Relación a/c"].delta < 0
    assert rows["Cemento"].delta > 0
    assert rows["Cemento"].delta_pct == pytest.approx(rows["Cemento"].delta / rows["Cemento"].a * 100)
    assert rows["Bultos de 50 kg"].delta == pytest.approx(rows["Cemento"].delta / 50)
    assert rows["Arena (SSS)"].delta < 0           # más cemento ocupa volumen de arena
    assert rows["Grava (SSS)"].delta == pytest.approx(0.0)   # la grava depende de b/b0, no de f'c


def test_manual_water_variant_and_materials_unchanged():
    a = base_inputs()
    b = variant_inputs(a, water_content=200.0)
    assert b.water_content == 200.0 and b.gravel_sample == a.gravel_sample
    rows = {r.label: r for r in comparison_rows(design_mix(a), design_mix(b))}
    assert rows["Agua de mezcla"].b == pytest.approx(200.0)


def test_variant_rejects_material_fields():
    with pytest.raises(MixDesignError):
        variant_inputs(base_inputs(), cement_density=3000.0)


def test_delta_pct_none_when_a_is_zero():
    from core.compare import ComparisonRow
    assert ComparisonRow("x", "", 0.0, 5.0).delta_pct is None


def test_describe_inputs():
    labels = dict(describe_inputs(variant_inputs(base_inputs(), has_added_air=True, exposure_level="Severo")))
    assert labels["Aire incluido"] == "Sí · Severo"
    assert labels["Agua de mezcla"] == "Tabla ACI"
