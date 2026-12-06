"""Tablas de referencia del método ACI 211.1 (datos puros, sin interfaz).

Reference tables used by the mix design. Treat them as read-only:
call ``.copy()`` before modifying any of them.
"""

import numpy as np
import pandas as pd

# ---------- ASENTAMIENTO - SETTLEMENT ----------

SETTLEMENT_TABLE = pd.DataFrame({
    "Asentamiento (cm)": [
        pd.Interval(0.0, 2.0,   closed="left"),
        pd.Interval(2.0, 3.5,   closed="left"),
        pd.Interval(3.5, 5.0,   closed="left"),
        pd.Interval(5.0, 10.0,  closed="left"),
        pd.Interval(10.0, 15.0, closed="both"),
    ],
    "Consistencia (tipo de concreto)": [
        "Muy seca",
        "Seca",
        "Semi-seca",
        "Media",
        "Húmeda",
    ],
    "Grado de trabajabilidad": [
        "Muy pequeño",
        "Pequeño",
        "Pequeño",
        "Medio",
        "Alto",
    ],
    "Tipo de estructura y condiciones de colocación": [
        [
            "Vigas alta resistencia c/ vibrador formaleta",
            "Pilotes alta resistencia c/ vibrador formaleta",
        ],
        [
            "Pavimentos vibrados con máquina",
        ],
        [
            "Construcciones masas voluminosas",
            "Losas medianamente reforzadas vibradas",
            "Fundaciones en concreto simple",
            "Pavimentos vibrados normales",
        ],
        [
            "Losas medianamente reforzadas compactadas a mano",
            "Pavimentos compactados a mano",
            "Columnas vibradas",
            "Vigas vibradas",
            "Fundaciones vibradas",
            "Muros vibrados",
        ],
        [
            "Secciones con mucho refuerzo",
            "Intervenciones de dificil colocación",
            "Revestimiento de túneles",
            "No se recomienda con mucha vibración",
        ],
    ],
})

# ---------- GRANULOMETRIA - GRADATION SIEVES ----------

# (denominación, abertura en mm). "Fondo" no tiene abertura.
GRAVEL_SIEVES = [
    ('5"', 127.0),
    ('4"', 101.6),
    ('3 1/2"', 88.9),
    ('3"', 76.2),
    ('2 1/2"', 63.5),
    ('2"', 50.8),
    ('1 1/2"', 38.1),
    ('1"', 25.4),
    ('3/4"', 19.1),
    ('1/2"', 12.7),
    ('3/8"', 9.53),
    ("No. 4", 4.76),
    ("Fondo", None),
]

SAND_SIEVES = [
    ('3/8"', 9.53),
    ("No. 4", 4.76),
    ("No. 8", 2.36),
    ("No. 16", 1.18),
    ("No. 30", 0.60),
    ("No. 50", 0.30),
    ("No. 100", 0.15),
    ("No. 200", 0.075),
    ("Fondo", None),
]

# ---------- TMN SEGUN TIPO DE CONSTRUCCION - NMAS BY CONSTRUCTION TYPE ----------

TMN_CONSTRUCTION_TYPE_TABLE = pd.DataFrame({
    "Dimensión Mínima del Elemento (cm)": [
        pd.Interval(6, 15,   closed="left"),
        pd.Interval(16, 29,   closed="left"),
        pd.Interval(30, 75,   closed="left"),
        pd.Interval(75, np.inf, closed="left"),
    ],
    "Muros reforzados, vigas y columnas": [
        "12(1/2\") - 19(3/4\")",
        "19(3/4\") - 38(1 1/2\")",
        "38(1 1/2\") - 76(3\")",
        "38(1 1/2\") - 76(3\")",
    ],
    "Muros sin refuerzo": [
        "19(3/4\")",
        "38(1 1/2\")",
        "76(3\")",
        "152(6\")",
    ],
    "Losas muy reforzadas": [
        "19(3/4\") - 25(1\")",
        "38(1 1/2\")",
        "38(1/2\") - 76(3\")",
        "38(1 1/2\") - 76(3\")",
    ],
    "Losas sin refuerzo o poco reforzadas": [
        "19(3/4\") - 38(1 1/2\")",
        "38(1 1/2\") - 76(3\")",
        "76(3\")",
        "76(3\") - 152(6\")",
    ],
})

STANDARD_SIEVES = {     # mm: inches
    12.5: '1/2"', 19.0: '3/4"', 25.0: '1"', 37.5: '1 1/2"',
    75.0: '3"', 150.0: '6"',
}

# ---------- CONTENIDO DE AIRE - AIR CONTENT ----------

AIR_CONTENT_TABLE = pd.DataFrame({
    "Agregado grueso (pulg.)": [
        '3/8"', '1/2"', '3/4"', '1"', '1 1/2"', '2"', '3"', '6"'
    ],
    "Tamaño (mm)": [
        9.51, 12.50, 19.10, 25.40, 38.10, 50.8, 76.1, 152.4
    ],
    "Porcentaje Promedio aproximado de aire atrapado (%)": [
        2.7, 2.5, 2.0, 1.7, 1.5, 1.0, 0.3, 0.2
    ],
    "Aire total - Suave (%)": [
        4.5, 4.0, 3.5, 3.0, 2.5, 2.0, 1.5, 1.0
    ],
    "Aire total - Moderado (%)": [
        6.0, 5.5, 5.0, 4.5, 4.5, 4.0, 3.5, 3.0
    ],
    "Aire total - Severo (%)": [
        7.5, 7.0, 6.0, 6.0, 5.5, 4.0, 4.5, 4.0
    ],
})

TRAPPED_AIR_COLUMN = "Porcentaje Promedio aproximado de aire atrapado (%)"
EXPOSURE_LEVELS = ["Suave", "Moderado", "Severo"]

# ---------- CANTIDAD DE AGUA - WATER CONTENT ----------

_WATER_SLUMP_INTERVALS = [
    pd.Interval(0, 3, closed="left"),   # Upper limit excluded
    pd.Interval(3, 5, closed="left"),
    pd.Interval(5, 8, closed="left"),
    pd.Interval(8, 10, closed="left"),
    pd.Interval(10, 15, closed="left"),
    pd.Interval(15, 18, closed="both"),
]

WATER_NO_AIR_TABLE = pd.DataFrame({
    "Asentamiento (cm)": list(_WATER_SLUMP_INTERVALS),
    10:   [195, 205, 215, 225, 232, 240],
    12.5: [192.5, 200, 207.5, 215, 222, 230],
    20:   [177.5, 185, 192.5, 200, 214.7, 210],
    25:   [172.5, 180, 187.5, 195, 209.7, 205],
    40:   [152.5, 160, 167.5, 175, 189.7, 185],
    50:   [147.5, 155, 162.5, 170, 184.7, 180],
    70:   [137.5, 145, 152.5, 160, 174.7, 170],
    150:  [117.5, 125, 132.5, 140, None, None],
})

WATER_WITH_AIR_TABLE = pd.DataFrame({
    "Asentamiento (cm)": list(_WATER_SLUMP_INTERVALS),
    10:   [172.5, 180, 190, 200, 207.5, 215],
    12.5: [167.5, 175, 182.5, 190, 197.5, 205],
    20:   [157.5, 165, 172.5, 180, 185, 190],
    25:   [152.5, 160, 167.5, 175, 180, 185],
    40:   [137.5, 145, 152.5, 160, 165, 170],
    50:   [132.5, 140, 147.5, 155, 160, 165],
    70:   [127.5, 135, 142.5, 150, 155, 160],
    150:  [112.5, 120, 127.5, 135, None, None],
})

# ---------- RELACION AGUA/CEMENTO - WATER/CEMENT RATIO ----------

STRENGTH_UNITS = ["MPa", "kg/cm²", "PSI"]

KGF_CM2_TO_MPA = 0.0980665

_STRENGTH_KGF_CM2 = [175, 210, 245, 280, 315, 350]

_STRENGTH_VALUES = {
    # The ACI table values 175-350 are kg/cm²; MPa is converted from them.
    "MPa": [round(v * KGF_CM2_TO_MPA, 1) for v in _STRENGTH_KGF_CM2],
    "kg/cm²": list(_STRENGTH_KGF_CM2),
    "PSI": [2500, 3000, 3500, 4000, 4500, 5000],
}

STRENGTH_STEPS = {"MPa": 1.0, "kg/cm²": 10.0, "PSI": 100.0}


def water_cement_ratio_table(unit):
    """Tabla a/c vs. resistencia a 28 días para la unidad dada ("MPa", "kg/cm²" o "PSI")."""
    return pd.DataFrame({
        "Resistencia a la compresión a los 28 dias": list(_STRENGTH_VALUES[unit]),
        "Concreto sin aire": [0.65, 0.58, 0.52, 0.47, 0.43, 0.40],
        "Concreto con aire": [0.56, 0.50, 0.46, 0.42, 0.38, 0.35],
    })


# ---------- RELACION b/b0 - COARSE AGGREGATE FACTOR ----------

# ACI 211.1, tabla 6.3.6: volumen de agregado grueso compactado en seco por unidad de volumen de
# concreto, para MF 2.4 / 2.6 / 2.8 / 3.0. La tabla es lineal en el MF (−0.01 por cada 0.1), así que las
# columnas de 2.0 a 3.1 son la misma recta extendida, sin cambiar los valores oficiales.
COARSE_AGGREGATE_FACTOR_TABLE = pd.DataFrame({
    "Tamaño Maximo Nominal (mm)": [9.5, 12.5, 19.0, 25.0, 37.5, 50.0, 75.0, 150.0],
    2.0: [0.54, 0.63, 0.70, 0.75, 0.79, 0.82, 0.86, 0.91],
    2.1: [0.53, 0.62, 0.69, 0.74, 0.78, 0.81, 0.85, 0.90],
    2.2: [0.52, 0.61, 0.68, 0.73, 0.77, 0.80, 0.84, 0.89],
    2.3: [0.51, 0.60, 0.67, 0.72, 0.76, 0.79, 0.83, 0.88],
    2.4: [0.50, 0.59, 0.66, 0.71, 0.75, 0.78, 0.82, 0.87],
    2.5: [0.49, 0.58, 0.65, 0.70, 0.74, 0.77, 0.81, 0.86],
    2.6: [0.48, 0.57, 0.64, 0.69, 0.73, 0.76, 0.80, 0.85],
    2.7: [0.47, 0.56, 0.63, 0.68, 0.72, 0.75, 0.79, 0.84],
    2.8: [0.46, 0.55, 0.62, 0.67, 0.71, 0.74, 0.78, 0.83],
    2.9: [0.45, 0.54, 0.61, 0.66, 0.70, 0.73, 0.77, 0.82],
    3.0: [0.44, 0.53, 0.60, 0.65, 0.69, 0.72, 0.76, 0.81],
    3.1: [0.43, 0.52, 0.59, 0.64, 0.68, 0.71, 0.75, 0.80],
})
