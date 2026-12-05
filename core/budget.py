"""Presupuesto de materiales: costo por m³ de concreto y total de la obra.

Precios como se cotizan en obra: cemento por bulto, arena y grava por m³ suelto
(volqueta) y agua por m³. Los agregados se dosifican en peso, así que su masa se
pasa a volumen suelto con la masa unitaria suelta. Sin dependencias de interfaz.
"""

from dataclasses import dataclass

DEFAULT_SAND_LOOSE_DENSITY = 1500.0    # kg/m³, masa unitaria suelta típica de arena húmeda
DEFAULT_GRAVEL_LOOSE_DENSITY = 1450.0  # kg/m³, masa unitaria suelta típica de grava


@dataclass(frozen=True)
class Prices:
    cement_per_bag: float = 0.0
    sand_per_m3: float = 0.0
    gravel_per_m3: float = 0.0
    water_per_m3: float = 0.0
    bag_kg: float = 50.0
    sand_loose_density: float = DEFAULT_SAND_LOOSE_DENSITY
    gravel_loose_density: float = DEFAULT_GRAVEL_LOOSE_DENSITY


@dataclass(frozen=True)
class BudgetLine:
    material: str
    quantity_per_m3: float   # en la unidad de compra
    unit: str
    unit_price: float
    cost_per_m3: float
    total_quantity: float
    total_cost: float


@dataclass(frozen=True)
class Budget:
    lines: tuple
    volume_m3: float
    waste_pct: float

    @property
    def cost_per_m3(self):
        return sum(line.cost_per_m3 for line in self.lines)

    @property
    def total_cost(self):
        return sum(line.total_cost for line in self.lines)

    def share(self, material):
        """Fracción del costo total que aporta un material (0 a 1)."""
        total = self.cost_per_m3
        line = next(line for line in self.lines if line.material == material)
        return line.cost_per_m3 / total if total else 0.0


def material_budget(cement_kg_m3, sand_kg_m3, gravel_kg_m3, water_kg_m3, prices: Prices,
                    volume_m3=1.0, waste_pct=0.0) -> Budget:
    """Costo de los materiales por m³ y para el volumen pedido (con desperdicio)."""
    if prices.bag_kg <= 0:
        raise ValueError("La masa del bulto debe ser mayor que cero.")
    if prices.sand_loose_density <= 0 or prices.gravel_loose_density <= 0:
        raise ValueError("Las masas unitarias sueltas deben ser mayores que cero.")
    if min(prices.cement_per_bag, prices.sand_per_m3, prices.gravel_per_m3, prices.water_per_m3) < 0:
        raise ValueError("Los precios no pueden ser negativos.")
    if volume_m3 < 0 or waste_pct < 0:
        raise ValueError("El volumen y el desperdicio no pueden ser negativos.")

    factor = volume_m3 * (1 + waste_pct / 100)
    items = (
        ("Cemento", cement_kg_m3 / prices.bag_kg, "bultos", prices.cement_per_bag),
        ("Arena", sand_kg_m3 / prices.sand_loose_density, "m³ suelto", prices.sand_per_m3),
        ("Grava", gravel_kg_m3 / prices.gravel_loose_density, "m³ suelto", prices.gravel_per_m3),
        ("Agua", water_kg_m3 / 1000.0, "m³", prices.water_per_m3),
    )
    lines = tuple(
        BudgetLine(name, qty, unit, price, qty * price, qty * factor, qty * price * factor)
        for name, qty, unit, price in items
    )
    return Budget(lines=lines, volume_m3=volume_m3, waste_pct=waste_pct)


def budget_from_result(result, prices: Prices, volume_m3=1.0, waste_pct=0.0) -> Budget:
    """Atajo desde un ``MixDesignResult``: pesos húmedos y agua corregida (lo que se compra)."""
    c = result.correction
    return material_budget(result.cement_weight, c.sand.wet_weight_mix, c.gravel.wet_weight_mix,
                           c.corrected_water, prices, volume_m3, waste_pct)
