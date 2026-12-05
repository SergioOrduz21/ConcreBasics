"""Agua de mezcla según asentamiento y TMN."""

import numpy as np

from .tables import WATER_NO_AIR_TABLE, WATER_WITH_AIR_TABLE


def water_table(has_added_air):
    """Tabla de agua aplicable según si el concreto tiene aire incluido."""
    return WATER_WITH_AIR_TABLE if has_added_air else WATER_NO_AIR_TABLE


def get_water_content(slump_cm, tmn_mm, table):
    """Mix water (kg/m3) for a slump and TMN, interpolating between sieves. None if out of range."""

    # Row by slump interval
    row_mask = table["Asentamiento (cm)"].apply(lambda interval: slump_cm in interval)
    if not row_mask.any():
        return None
    row = table.loc[row_mask].iloc[0]

    # Keep only sieves with data (drop None)
    water_values = row[table.columns[1:]].astype(float).dropna()
    sieve_sizes = water_values.index.astype(float)

    # TMN outside the available range cannot be interpolated
    if tmn_mm < sieve_sizes.min() or tmn_mm > sieve_sizes.max():
        return None

    # Linear interpolation (exact value if TMN matches a sieve)
    return float(np.interp(tmn_mm, sieve_sizes, water_values.values))


def water_volume(water_kg):
    """m3 de agua / m3 de concreto (densidad 1000 kg/m3)."""
    return water_kg / 1000


def slump_cm_to_in(slump_cm):
    # NOTE: preserved exactly from the original app (multiplies by 2.54).
    return slump_cm * 2.54
