"""Aditivos químicos y adiciones minerales para el diseño ACI 211.1.

- Aditivo reductor de agua (plastificante / superplastificante): reduce el agua
  de mezcla un porcentaje manteniendo la relación a/c, así que también baja el
  material cementante. Su dosis se da en % de la masa de cementante.
- Adición mineral (ceniza volante, escoria, humo de sílice): reemplaza un
  porcentaje de la masa de cemento; la relación a/c se toma sobre el cementante
  total (a/(c+p)). Su volumen absoluto se descuenta del de la arena.

Sin dependencias de interfaz.
"""

from dataclasses import dataclass

NONE = "Ninguna"

# Adición -> (densidad típica kg/m³, reemplazo típico en % de la masa de cementante)
MINERAL_ADDITIONS = {
    NONE: (0.0, (0, 0)),
    "Ceniza volante (clase F)": (2300.0, (15, 25)),
    "Ceniza volante (clase C)": (2600.0, (15, 40)),
    "Escoria de alto horno": (2900.0, (25, 50)),
    "Humo de sílice": (2200.0, (5, 10)),
    "Puzolana natural": (2400.0, (10, 25)),
}

# Aditivo -> reducción de agua típica (%)
CHEMICAL_ADMIXTURES = {
    NONE: (0, 0),
    "Plastificante (reductor de agua)": (5, 10),
    "Superplastificante (alto rango)": (12, 30),
}
DEFAULT_ADMIXTURE_DENSITY = 1200.0   # kg/m³ (aditivos líquidos típicos)


@dataclass(frozen=True)
class AdmixtureInputs:
    water_reduction_pct: float = 0.0     # % de reducción del agua de mezcla
    dose_pct: float = 0.0                # % de la masa de cementante
    admixture_density: float = DEFAULT_ADMIXTURE_DENSITY
    addition_name: str = NONE
    replacement_pct: float = 0.0         # % de la masa de cementante
    addition_density: float = 0.0        # kg/m³

    @property
    def active(self):
        return bool(self.water_reduction_pct or self.dose_pct or self.replacement_pct)


def validate(a: AdmixtureInputs):
    """Lanza ValueError si los datos no son físicamente posibles."""
    if not 0 <= a.water_reduction_pct < 50:
        raise ValueError("La reducción de agua debe estar entre 0 y 50 %.")
    if not 0 <= a.dose_pct <= 5:
        raise ValueError("La dosis de aditivo debe estar entre 0 y 5 % del cementante.")
    if not 0 <= a.replacement_pct < 80:
        raise ValueError("El reemplazo de cemento por adición debe estar entre 0 y 80 %.")
    if a.replacement_pct > 0 and a.addition_density <= 0:
        raise ValueError("La densidad de la adición mineral debe ser mayor que cero.")
    if a.dose_pct > 0 and a.admixture_density <= 0:
        raise ValueError("La densidad del aditivo debe ser mayor que cero.")


def reduced_water(water_content, a: AdmixtureInputs):
    return water_content * (1 - a.water_reduction_pct / 100)


def split_cementitious(cementitious_kg, a: AdmixtureInputs):
    """(cemento kg, adición kg, aditivo kg) a partir del cementante total."""
    addition = cementitious_kg * a.replacement_pct / 100
    admixture = cementitious_kg * a.dose_pct / 100
    return cementitious_kg - addition, addition, admixture
