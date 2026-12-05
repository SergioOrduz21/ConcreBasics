"""Granulometría de agregados y Tamaño Máximo Nominal (TMN)."""

import pandas as pd

from .tables import GRAVEL_SIEVES, SAND_SIEVES

RETAINED_COLUMN = "Retenido (g)"


def empty_gradation_table(sieves):
    """Tabla base (Tamiz, Abertura, Retenido=0) para capturar pesos retenidos."""
    return pd.DataFrame({
        "Tamiz": [t for t, _ in sieves],
        "Abertura (mm)": [a for _, a in sieves],
        RETAINED_COLUMN: [0.0] * len(sieves),
    })


def empty_gravel_table():
    return empty_gradation_table(GRAVEL_SIEVES)


def empty_sand_table():
    return empty_gradation_table(SAND_SIEVES)


def fill_retained(table, retained):
    """Copia de la tabla con los pesos retenidos de ``retained`` ({tamiz: gramos}); ignora tamices desconocidos."""
    table = table.copy()
    for sieve, grams in (retained or {}).items():
        table.loc[table["Tamiz"] == sieve, RETAINED_COLUMN] = float(grams)
    return table


def retained_weights(table):
    """{tamiz: gramos} con los tamices que tienen peso retenido (para guardar el diseño)."""
    rows = table[table[RETAINED_COLUMN].fillna(0) > 0]
    return {str(sieve): float(grams) for sieve, grams in zip(rows["Tamiz"], rows[RETAINED_COLUMN])}


def total_retained(retained_table):
    """Suma de pesos retenidos (g)."""
    return retained_table[RETAINED_COLUMN].sum()


def compute_gradation(retained_table):
    """Agrega % Retenido, % Ret. acum. y % Pasa. None si no hay peso retenido."""
    total = total_retained(retained_table)
    if not total > 0:
        return None

    table = retained_table.copy()
    table["% Retenido"] = table[RETAINED_COLUMN] / total * 100
    table["% Ret. acum."] = table["% Retenido"].cumsum()
    table["% Pasa"] = (100 - table["% Ret. acum."]).clip(lower=0)
    return table


def mass_difference_percent(initial_mass, total):
    """Diferencia (%) entre la masa inicial y el total retenido."""
    return (initial_mass - total) / initial_mass * 100


def curve_data(percentages_table):
    """Filas con abertura (sin "Fondo") para la curva granulométrica."""
    return percentages_table[percentages_table["Abertura (mm)"].notna()]


def find_tmn(percentages_table):
    """First sieve with 5-10 % retained after the last sieve passing 100 %."""
    # Drop "Fondo" (no opening)
    sieves = percentages_table[percentages_table["Abertura (mm)"].notna()].reset_index(drop=True)

    # Last sieve with 100 % passing (cumulative retained = 0)
    passes_all = sieves["% Ret. acum."] == 0
    last_100 = sieves.index[passes_all].max() if passes_all.any() else -1

    # First following sieve with 5-10 % retained
    next_sieves = sieves.iloc[last_100 + 1:]
    candidates = next_sieves[(next_sieves["% Retenido"] >= 5) & (next_sieves["% Retenido"] <= 10)]

    return candidates.head(1)   # 1-row DataFrame, empty if none
