"""Datos de ejemplo típicos de laboratorio para probar la app sin capturar todo a mano.

Son valores razonables para un concreto convencional (no corresponden a un
ensayo real). Cualquier interfaz puede usarlos para precargar el formulario.
"""

from .gradation import RETAINED_COLUMN, empty_gravel_table, empty_sand_table
from .moisture import LabSample

# Propiedades de los agregados y del cemento
EXAMPLE_MATERIALS = {
    "gravel_sample": LabSample(dry_weight=1000.0, wet_weight=1020.0, sss_weight=1030.0),
    "sand_sample": LabSample(dry_weight=500.0, wet_weight=512.0, sss_weight=510.0),
    "sand_mf": 2.8,           # módulo de finura (adimensional)
    "gravel_muc": 1600.0,     # kg/m³
    "gravel_dg": 2650.0,      # kg/m³
    "sand_df": 2600.0,        # kg/m³
    "cement_density": 3150.0, # kg/m³
}

# Parámetros de diseño
EXAMPLE_DESIGN = {
    "slump_cm": 7.5,
    "has_added_air": False,
    "strength": 28.0,
    "strength_unit": "MPa",
}

# Pesos retenidos (g) por tamiz
_EXAMPLE_GRAVEL_RETAINED = {'3/4"': 80.0, '1/2"': 300.0, '3/8"': 320.0, "No. 4": 250.0, "Fondo": 50.0}
_EXAMPLE_SAND_RETAINED = {
    "No. 4": 20.0, "No. 8": 70.0, "No. 16": 90.0, "No. 30": 110.0,
    "No. 50": 120.0, "No. 100": 60.0, "No. 200": 20.0, "Fondo": 10.0,
}


def _fill(table, retained):
    table = table.copy()
    for sieve, grams in retained.items():
        table.loc[table["Tamiz"] == sieve, RETAINED_COLUMN] = grams
    return table


def example_gravel_table():
    return _fill(empty_gravel_table(), _EXAMPLE_GRAVEL_RETAINED)


def example_sand_table():
    return _fill(empty_sand_table(), _EXAMPLE_SAND_RETAINED)
