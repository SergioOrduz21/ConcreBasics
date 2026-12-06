"""Pruebas contra un caso resuelto de libro.

Caso: ejemplo de dosificación ACI 211.1 en unidades métricas ("Ejemplo 2" de
*Ejemplos de dosificación ACI*, Facultad de Ingeniería, UNAM:
https://www.ingenieria.unam.mx/luiscr/licenciatura_ic/1444_pcee/1444_material/ejemplos_dosificacion_aci.pdf).

Datos: f'c = 200 kg/cm², asentamiento 3–5 cm, TMN 25 mm, concreto con aire
incluido (5 %), MUC grava 1520 kg/m³, densidad grava 2.68, arena 2.64, cemento
3.15, MF 2.8, absorción grava 0.5 % y arena 0.7 %, humedad grava 3 % y arena 4 %.
El libro toma de sus tablas: agua 160 kg/m³, a/c 0.50 y volumen de grava
compactada 0.67 m³/m³ (b/b0).

Las tablas de la app no son idénticas a las del libro (ver la prueba marcada
xfail), así que aquí se fijan los valores de tabla del libro y se verifica todo
el procedimiento de volumen absoluto y la corrección por humedad con las
funciones de ``core``.
"""

import pytest

from core import aggregates, cement, moisture, water
from core.aggregates import get_coarse_aggregate_factor
from core.moisture import LabSample

# Valores de tabla que usa el libro
WATER = 160.0           # kg/m³
WC = 0.50
AIR_PCT = 5.0
COARSE_FACTOR = 0.67    # b/b0 para TMN 25 mm y MF 2.8
# Propiedades de los materiales
MUC, DG, DF, DC = 1520.0, 2680.0, 2640.0, 3150.0
# Muestras de 1000 g que reproducen humedad y absorción del libro
GRAVEL = LabSample(dry_weight=1000.0, wet_weight=1030.0, sss_weight=1005.0)   # h 3 %, a 0.5 %
SAND = LabSample(dry_weight=1000.0, wet_weight=1040.0, sss_weight=1007.0)     # h 4 %, a 0.7 %


def test_textbook_absolute_volume_method():
    cement_kg = cement.cement_weight(WATER, WC)
    assert cement_kg == pytest.approx(320, abs=0.5)                     # libro: 320 kg

    v_cement = cement.cement_volume(cement_kg, DC)
    v_water = water.water_volume(WATER)
    v_air = AIR_PCT / 100
    assert v_cement == pytest.approx(0.101, abs=0.001)                  # libro: 0.101 m³
    assert v_water == pytest.approx(0.160, abs=0.0005)                  # libro: 0.160 m³

    b0 = aggregates.b0_value(MUC, DG)
    v_gravel = aggregates.coarse_aggregate_volume(COARSE_FACTOR, b0)
    w_gravel = aggregates.coarse_aggregate_weight(v_gravel, DG)
    assert v_gravel == pytest.approx(0.380, abs=0.001)                  # libro: 0.380 m³
    assert w_gravel == pytest.approx(1018, abs=1)                       # libro: 1018 kg (1520 × 0.67)

    v_sand = aggregates.fine_aggregate_volume(v_cement, v_water, v_gravel, v_air)
    w_sand = aggregates.fine_aggregate_weight(v_sand, DF)
    assert v_sand == pytest.approx(0.309, abs=0.001)                    # libro: 0.309 m³
    assert 812 <= w_sand <= 817                                         # libro: 813 / 816 kg


def test_textbook_moisture_correction():
    b0 = aggregates.b0_value(MUC, DG)
    w_gravel = aggregates.coarse_aggregate_weight(aggregates.coarse_aggregate_volume(COARSE_FACTOR, b0), DG)
    # El libro corrige con la arena por peso (792 kg); se usa ese valor para comparar igual con igual
    w_sand = 792.0

    correction = moisture.correct_for_moisture(w_gravel, w_sand, WATER, GRAVEL, SAND)
    assert correction.gravel.wet_weight_mix == pytest.approx(1048, abs=1.5)   # libro: 1048 kg
    assert correction.sand.wet_weight_mix == pytest.approx(824, abs=1)        # libro: 824 kg
    assert correction.corrected_water == pytest.approx(108, abs=1)            # libro: 108 kg de agua a añadir


@pytest.mark.xfail(strict=True, reason=(
    "La tabla b/b0 de la app (core.tables.COARSE_AGGREGATE_FACTOR_TABLE) no coincide con la tabla 6.3.6 del "
    "ACI 211.1 que usa el libro: para TMN 25 mm y MF 2.8 da 0.66 en vez de 0.67. Si se ajusta la tabla, esta "
    "prueba pasará y hay que quitar el xfail."))
def test_app_coarse_aggregate_table_matches_textbook():
    assert get_coarse_aggregate_factor(25.0, 2.8) == pytest.approx(COARSE_FACTOR)
