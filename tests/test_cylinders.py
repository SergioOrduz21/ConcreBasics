import math

import pytest

from core.cylinders import cylinder_strength_mpa, evaluate_cylinders, expected_ratio, from_mpa, to_mpa
from core.plots import strength_gain_chart


def load_for(mpa, d=150):
    return mpa * math.pi * d ** 2 / 4 / 1000


def test_strength_from_load_and_diameter():
    assert cylinder_strength_mpa(load_for(28), 150) == pytest.approx(28)


def test_expected_ratio_curve():
    assert expected_ratio(28) == pytest.approx(1.0)
    assert expected_ratio(7) == pytest.approx(0.70, abs=0.01)
    assert expected_ratio(14) == pytest.approx(0.88, abs=0.01)
    assert expected_ratio(0) == 0


def test_units_round_trip():
    assert to_mpa(280, "kg/cm²") == pytest.approx(27.46, abs=0.01)
    assert from_mpa(to_mpa(4000, "PSI"), "PSI") == pytest.approx(4000)


def test_acceptance_passes_and_ignores_empty_rows():
    rows = [(7, load_for(20), 150), (7, 0, 150), (28, load_for(29), 150), (28, load_for(30), 150),
            (28, load_for(28.5), 150)]
    results, summary, acc = evaluate_cylinders(rows, 28)
    assert len(results) == 4
    assert [s.age_days for s in summary] == [7, 28]
    assert summary[1].mean_mpa == pytest.approx(29.1667, abs=1e-3)
    assert acc.ok


def test_acceptance_fails_on_low_individual():
    rows = [(28, load_for(35), 150), (28, load_for(35), 150), (28, load_for(24), 150)]
    acc = evaluate_cylinders(rows, 28)[2]
    assert acc.mean_ok and not acc.individual_ok and not acc.ok


def test_no_28_day_tests_is_not_evaluated():
    acc = evaluate_cylinders([(7, load_for(20), 150)], 28)[2]
    assert not acc.evaluated and not acc.ok


def test_chart_builds():
    results = evaluate_cylinders([(7, load_for(20), 150)], 28)[0]
    assert strength_gain_chart(results, 28).axes
