"""Resultados para obra: proporción 1 : x : y, bultos de cemento y cantidades para un volumen.

Parte de la dosificación final corregida por humedad (kg por m³ de concreto),
que es lo que realmente se pesa en obra. Sin dependencias de interfaz.
"""

from dataclasses import dataclass

# Presentaciones comunes de cemento en bulto (kg)
BAG_SIZES_KG = (50.0, 42.5, 25.0)
WATER_DENSITY = 1000.0   # kg/m³ -> 1 kg de agua = 1 litro


@dataclass(frozen=True)
class FieldBatch:
    volume_m3: float          # volumen de concreto pedido
    waste_pct: float          # desperdicio aplicado (%)
    bag_kg: float             # masa de un bulto de cemento
    # Proporción en peso respecto al cemento (cemento = 1)
    sand_ratio: float
    gravel_ratio: float
    water_cement: float       # agua corregida / cemento
    # Por m³ de concreto
    bags_per_m3: float
    # Totales para el volumen pedido (incluye desperdicio)
    cement_kg: float
    cement_bags: float
    sand_kg: float
    gravel_kg: float
    water_l: float
    # Por cada bulto de cemento (lo que se echa a la mezcladora)
    sand_per_bag_kg: float
    gravel_per_bag_kg: float
    water_per_bag_l: float

    @property
    def proportion(self):
        """Proporción en peso cemento : arena : grava, como tupla (1, x, y)."""
        return 1.0, self.sand_ratio, self.gravel_ratio

    def proportion_text(self, decimals=2):
        return f"1 : {self.sand_ratio:.{decimals}f} : {self.gravel_ratio:.{decimals}f}"


def field_batch(cement_kg_m3, sand_kg_m3, gravel_kg_m3, water_kg_m3,
                volume_m3=1.0, waste_pct=0.0, bag_kg=50.0) -> FieldBatch:
    """Cantidades para obra a partir de la dosificación por m³ (pesos húmedos y agua corregida)."""
    if cement_kg_m3 <= 0:
        raise ValueError("El contenido de cemento debe ser mayor que cero.")
    if bag_kg <= 0:
        raise ValueError("La masa del bulto debe ser mayor que cero.")
    if volume_m3 < 0 or waste_pct < 0:
        raise ValueError("El volumen y el desperdicio no pueden ser negativos.")

    factor = volume_m3 * (1 + waste_pct / 100)
    cement_kg = cement_kg_m3 * factor
    water_l = water_kg_m3 * factor * 1000 / WATER_DENSITY
    per_bag = bag_kg / cement_kg_m3

    return FieldBatch(
        volume_m3=volume_m3,
        waste_pct=waste_pct,
        bag_kg=bag_kg,
        sand_ratio=sand_kg_m3 / cement_kg_m3,
        gravel_ratio=gravel_kg_m3 / cement_kg_m3,
        water_cement=water_kg_m3 / cement_kg_m3,
        bags_per_m3=cement_kg_m3 / bag_kg,
        cement_kg=cement_kg,
        cement_bags=cement_kg / bag_kg,
        sand_kg=sand_kg_m3 * factor,
        gravel_kg=gravel_kg_m3 * factor,
        water_l=water_l,
        sand_per_bag_kg=sand_kg_m3 * per_bag,
        gravel_per_bag_kg=gravel_kg_m3 * per_bag,
        water_per_bag_l=water_kg_m3 * per_bag * 1000 / WATER_DENSITY,
    )


def field_batch_from_result(result, volume_m3=1.0, waste_pct=0.0, bag_kg=50.0) -> FieldBatch:
    """Atajo desde un ``MixDesignResult``: usa los pesos húmedos y el agua corregida."""
    c = result.correction
    return field_batch(result.cement_weight, c.sand.wet_weight_mix, c.gravel.wet_weight_mix,
                       c.corrected_water, volume_m3, waste_pct, bag_kg)
