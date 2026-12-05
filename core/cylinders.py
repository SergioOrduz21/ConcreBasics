"""Seguimiento de cilindros: resistencia de las roturas a 7, 14 y 28 días vs. f'c.

- Resistencia de cada cilindro = carga / área (P / (π·d²/4)).
- Curva esperada de ganancia de resistencia (ACI 209R, cemento tipo I curado
  húmedo): f(t) = f28 · [t / (4 + 0.85·t)] / [28 / (4 + 0.85·28)].
- Aceptación a 28 días (ACI 318 / NSR-10 C.5.6.3.3): el promedio de 3 ensayos
  consecutivos ≥ f'c y ningún ensayo por debajo de f'c − 3.5 MPa (f'c ≤ 35 MPa)
  o de 0.9·f'c (f'c > 35 MPa).

Sin dependencias de interfaz. Internamente todo va en MPa.
"""

import math
from dataclasses import dataclass

# Factor para pasar cada unidad a MPa
TO_MPA = {"MPa": 1.0, "kg/cm²": 0.0980665, "PSI": 0.00689476}
DESIGN_AGE_DAYS = 28
STANDARD_AGES = (7, 14, 28)

AGE_COLUMN = "Edad (días)"
LOAD_COLUMN = "Carga de rotura (kN)"
DIAMETER_COLUMN = "Diámetro (mm)"


def to_mpa(value, unit):
    return value * TO_MPA[unit]


def from_mpa(value, unit):
    return value / TO_MPA[unit]


def cylinder_strength_mpa(load_kn, diameter_mm):
    """Resistencia a la compresión (MPa = N/mm²) de un cilindro."""
    if diameter_mm <= 0:
        raise ValueError("El diámetro debe ser mayor que cero.")
    if load_kn < 0:
        raise ValueError("La carga no puede ser negativa.")
    return load_kn * 1000.0 / (math.pi * diameter_mm ** 2 / 4)


def expected_ratio(age_days):
    """Fracción de f'c esperada a una edad (1.0 a los 28 días)."""
    if age_days <= 0:
        return 0.0
    gain = lambda t: t / (4 + 0.85 * t)
    return gain(age_days) / gain(DESIGN_AGE_DAYS)


def empty_cylinder_table():
    import pandas as pd
    return pd.DataFrame({
        AGE_COLUMN: [7, 7, 14, 14, 28, 28],
        LOAD_COLUMN: [0.0] * 6,
        DIAMETER_COLUMN: [150.0] * 6,
    })


@dataclass(frozen=True)
class CylinderResult:
    age_days: float
    strength_mpa: float
    expected_mpa: float      # resistencia esperada a esa edad según la curva

    @property
    def ratio_to_expected(self):
        return self.strength_mpa / self.expected_mpa if self.expected_mpa else 0.0


@dataclass(frozen=True)
class AgeSummary:
    age_days: float
    count: int
    mean_mpa: float
    expected_mpa: float
    percent_of_fc: float     # promedio / f'c · 100


@dataclass(frozen=True)
class Acceptance:
    evaluated: bool          # hay ensayos a 28 días
    tests: int
    min_individual_mpa: float
    limit_individual_mpa: float
    best_low_mean_mpa: float  # menor promedio de 3 consecutivos (o promedio si hay menos de 3)
    individual_ok: bool
    mean_ok: bool

    @property
    def ok(self):
        return self.evaluated and self.individual_ok and self.mean_ok


def evaluate_cylinders(rows, fc_mpa):
    """rows: iterable de (edad días, carga kN, diámetro mm). Filas con carga 0 se ignoran.

    Devuelve (resultados por cilindro, resumen por edad, aceptación a 28 días).
    """
    if fc_mpa <= 0:
        raise ValueError("f'c debe ser mayor que cero.")
    results = []
    for age, load, diameter in rows:
        if not age or not load or age <= 0 or load <= 0:
            continue
        results.append(CylinderResult(float(age), cylinder_strength_mpa(load, diameter),
                                      fc_mpa * expected_ratio(age)))

    summaries = []
    for age in sorted({r.age_days for r in results}):
        group = [r.strength_mpa for r in results if r.age_days == age]
        mean = sum(group) / len(group)
        summaries.append(AgeSummary(age, len(group), mean, fc_mpa * expected_ratio(age), mean / fc_mpa * 100))

    final = [r.strength_mpa for r in results if r.age_days >= DESIGN_AGE_DAYS]
    limit = fc_mpa - 3.5 if fc_mpa <= 35 else 0.9 * fc_mpa
    if final:
        window = 3 if len(final) >= 3 else len(final)
        means = [sum(final[i:i + window]) / window for i in range(len(final) - window + 1)]
        low_mean = min(means)
        acceptance = Acceptance(True, len(final), min(final), limit, low_mean,
                                min(final) >= limit, low_mean >= fc_mpa)
    else:
        acceptance = Acceptance(False, 0, 0.0, limit, 0.0, False, False)
    return tuple(results), tuple(summaries), acceptance
