"""Relación agua/cemento y contenido de cemento."""

import numpy as np


def get_water_cement_ratio(strength, has_added_air, table):
    """a/c ratio for a strength, interpolating in the with/without air column. None if out of range."""

    # Column by concrete type
    column_name = "Concreto con aire" if has_added_air else "Concreto sin aire"

    strength_column = table.columns[0]
    strength_values = table[strength_column].astype(float).values
    ratio_values = table[column_name].astype(float).values

    # Outside the table range cannot be interpolated
    if strength < strength_values.min() or strength > strength_values.max():
        return None

    # Linear interpolation (exact value if strength matches the table)
    return float(np.interp(strength, strength_values, ratio_values))


def cement_weight(water_kg, water_cement_ratio):
    """kg de cemento / m3 de concreto."""
    return water_kg / water_cement_ratio


def cement_volume(cement_kg, density):
    """m3 de cemento / m3 de concreto."""
    return cement_kg / density
