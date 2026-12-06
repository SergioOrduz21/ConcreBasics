import pytest

from core.admixtures import AdmixtureInputs
from core.examples import EXAMPLE_DESIGN, EXAMPLE_MATERIALS
from core.mix_design import MixDesignError, MixDesignInputs, design_mix


def run(**adm):
    return design_mix(MixDesignInputs(tmn_mm=19.1, **EXAMPLE_DESIGN, **EXAMPLE_MATERIALS,
                                      admixtures=AdmixtureInputs(**adm)))


def test_no_admixtures_keeps_original_design():
    base = design_mix(MixDesignInputs(tmn_mm=19.1, **EXAMPLE_DESIGN, **EXAMPLE_MATERIALS))
    r = run()
    assert r.cement_weight == pytest.approx(base.cement_weight)
    assert r.sand_vol == pytest.approx(base.sand_vol)
    assert len(r.summary) == 5


def test_water_reducer_lowers_water_and_cement_keeping_wc():
    base, r = run(), run(water_reduction_pct=10, dose_pct=1.0)
    assert r.water_content == pytest.approx(base.water_content * 0.9)
    assert r.table_water_content == pytest.approx(base.water_content)
    assert r.cement_weight == pytest.approx(base.cement_weight * 0.9)
    assert r.water_content / r.cementitious_weight == pytest.approx(base.water_cement_ratio)
    assert r.admixture_weight == pytest.approx(r.cementitious_weight * 0.01)
    assert r.sand_vol > base.sand_vol   # menos pasta -> más arena


def test_fly_ash_replaces_cement_and_volumes_sum_one():
    r = run(addition_name="Ceniza volante (clase F)", replacement_pct=20, addition_density=2300)
    assert r.cement_weight == pytest.approx(r.cementitious_weight * 0.8)
    assert r.addition_weight == pytest.approx(r.cementitious_weight * 0.2)
    assert r.summary["Volumen (m³/m³)"].sum() == pytest.approx(1.0)
    assert "Adición: Ceniza volante (clase F)" in list(r.summary["Material"])
    assert list(r.summary["Material"])[-2:] == ["Agua", "Aire"]


@pytest.mark.parametrize("adm", [dict(water_reduction_pct=60), dict(replacement_pct=20, addition_density=0),
                                 dict(dose_pct=9)])
def test_invalid_admixtures_raise(adm):
    with pytest.raises(MixDesignError):
        run(**adm)
