"""Contenido de aire del concreto."""

from dataclasses import dataclass

import numpy as np

from .tables import AIR_CONTENT_TABLE, TRAPPED_AIR_COLUMN


@dataclass(frozen=True)
class AirContent:
    percentage: float   # %
    exact: bool         # True si el tamaño estaba en la tabla (sin interpolar)

    @property
    def volume(self):
        """m3 de aire / m3 de concreto."""
        return self.percentage / 100


def air_column(has_added_air, exposure_level=None):
    """Columna de la tabla y etiqueta: aire total por exposición o aire atrapado."""
    if has_added_air:
        return f"Aire total - {exposure_level} (%)", "aire total"
    return TRAPPED_AIR_COLUMN, "aire atrapado"


def interpolation_table(table=AIR_CONTENT_TABLE):
    """Tabla ordenada por tamaño, base para interpolar."""
    return table.sort_values("Tamaño (mm)").reset_index(drop=True)


def size_options(table=AIR_CONTENT_TABLE):
    """{etiqueta "pulg. (mm)": tamaño mm} para un selector de tamaños."""
    return {
        f"{row['Agregado grueso (pulg.)']} "
        f"({row['Tamaño (mm)']:.2f} mm)": row["Tamaño (mm)"]
        for _, row in interpolation_table(table).iterrows()
    }


def size_range(table=AIR_CONTENT_TABLE):
    """(mínimo, máximo) de tamaños en mm."""
    sizes = table["Tamaño (mm)"]
    return float(sizes.min()), float(sizes.max())


def get_air_content(size_mm, column, table=AIR_CONTENT_TABLE):
    """Porcentaje de aire para un tamaño de agregado (exacto o interpolado)."""
    table = interpolation_table(table)
    sizes = table["Tamaño (mm)"].to_numpy()
    percentages = table[column].to_numpy()

    # Size already in the table?
    exact_match = table[np.isclose(table["Tamaño (mm)"], size_mm, atol=1e-8, rtol=0)]

    if not exact_match.empty:
        value = float(exact_match.iloc[0][column])
    else:
        # Linear interpolation
        value = float(np.interp(size_mm, sizes, percentages))

    return AirContent(percentage=value, exact=not exact_match.empty)
