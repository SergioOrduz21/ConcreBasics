"""Agregado grueso (método b/b0) y agregado fino (volumen absoluto)."""

import numpy as np

from .tables import COARSE_AGGREGATE_FACTOR_TABLE


def get_coarse_aggregate_factor(tmn_mm, fineness_modulus, table=COARSE_AGGREGATE_FACTOR_TABLE):
    """b/b0 for a TMN and fineness modulus (bilinear interpolation). None if out of range."""

    tmn_column = table.columns[0]
    tmn_values = table[tmn_column].astype(float).values
    mf_values = np.array(table.columns[1:], dtype=float)

    # Outside the table range cannot be interpolated
    if tmn_mm < tmn_values.min() or tmn_mm > tmn_values.max():
        return None
    if fineness_modulus < mf_values.min() or fineness_modulus > mf_values.max():
        return None

    # Interpolate on TMN for each fineness modulus column
    values_at_tmn = [
        np.interp(tmn_mm, tmn_values, table[mf].astype(float).values)
        for mf in table.columns[1:]
    ]

    # Interpolate on fineness modulus
    return float(np.interp(fineness_modulus, mf_values, values_at_tmn))


def b0_value(gravel_muc, gravel_dg):
    """b0 = MUC / dg."""
    return gravel_muc / gravel_dg


def coarse_aggregate_volume(coarse_factor, b0):
    """b = (b/b0) * b0, en m3/m3."""
    return coarse_factor * b0


def coarse_aggregate_weight(b, gravel_dg):
    """W = b * dg, en kg/m3."""
    return b * gravel_dg


def fine_aggregate_volume(cement_vol, water_vol, gravel_vol, air_vol):
    """Volumen de arena = 1 m3 - suma de los demás volúmenes."""
    return 1 - (cement_vol + water_vol + gravel_vol + air_vol)


def fine_aggregate_weight(sand_vol, sand_df):
    """Peso de arena = volumen * densidad aparente."""
    return sand_vol * sand_df
