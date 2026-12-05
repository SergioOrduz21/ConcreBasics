import pytest

from core.budget import Prices, material_budget


def test_cost_per_m3_and_total_with_waste():
    prices = Prices(cement_per_bag=30000, sand_per_m3=90000, gravel_per_m3=100000, water_per_m3=5000,
                    bag_kg=50, sand_loose_density=1500, gravel_loose_density=1500)
    b = material_budget(350, 750, 1050, 200, prices, volume_m3=2, waste_pct=5)
    # 7 bultos·30000 + 0.5 m³·90000 + 0.7 m³·100000 + 0.2 m³·5000
    assert b.cost_per_m3 == pytest.approx(210000 + 45000 + 70000 + 1000)
    assert b.total_cost == pytest.approx(b.cost_per_m3 * 2 * 1.05)
    cement = b.lines[0]
    assert cement.quantity_per_m3 == pytest.approx(7)
    assert cement.total_quantity == pytest.approx(7 * 2.1)
    assert b.share("Cemento") == pytest.approx(210000 / 326000)


def test_zero_prices_give_zero_cost_and_share():
    b = material_budget(350, 750, 1050, 200, Prices())
    assert b.cost_per_m3 == 0
    assert b.share("Arena") == 0


@pytest.mark.parametrize("prices", [Prices(bag_kg=0), Prices(sand_loose_density=0), Prices(cement_per_bag=-1)])
def test_invalid_inputs_raise(prices):
    with pytest.raises(ValueError):
        material_budget(350, 750, 1050, 200, prices)
