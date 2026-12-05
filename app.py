"""Interfaz Streamlit de ConcreBasics.

Este archivo SOLO contiene la interfaz: captura de datos, mensajes y
visualización. Todos los cálculos y tablas viven en el paquete ``core``
(sin dependencias de Streamlit), de modo que se puede cambiar de framework
reescribiendo únicamente este archivo.
"""

import streamlit as st

from core import aggregates, cement, gradation, moisture, presentation, summary, water
from core.air import air_column, get_air_content, size_options, size_range
from core.plots import gradation_curve
from core.tables import (
    AIR_CONTENT_TABLE,
    COARSE_AGGREGATE_FACTOR_TABLE,
    EXPOSURE_LEVELS,
    SETTLEMENT_TABLE,
    STANDARD_SIEVES,
    STRENGTH_STEPS,
    STRENGTH_UNITS,
    TMN_CONSTRUCTION_TYPE_TABLE,
    water_cement_ratio_table,
)
from core.moisture import LabSample

st.set_page_config(page_title="Diseño de Mezclas de Concreto")

# ---------- ESTILO - STYLE ----------

# Centers headings, captions, radios, metrics and static tables
st.markdown("""
<style>
h1, h2, h3, h4 { text-align: center; }
[data-testid="stHeadingWithActionElements"] { display: flex; justify-content: center; }
[data-testid="stCaptionContainer"] { text-align: center; }
[data-testid="stRadio"] { display: flex; flex-direction: column; align-items: center; }
[data-testid="stMetric"] { text-align: center; align-items: center; }
[data-testid="stMetricLabel"], [data-testid="stMetricValue"] { justify-content: center; }
[data-testid="stTable"] th, [data-testid="stTable"] td { text-align: center !important; }
</style>
""", unsafe_allow_html=True)

st.title("Diseño de Mezclas de Concreto de Peso Normal")
st.caption("Cálculo de la mezcla de concreto según el Método ACI")

# ---------- DATOS INICIALES - INITIAL DATA ----------

st.header("Datos Iniciales")

gravel_Dry_Weight = st.number_input("Peso seco del agregado grueso (Ensayo INV-E-223) en g.", min_value=0.0, step=1.0)

sand_Dry_Weight = st.number_input("Peso seco del agregado fino (Ensayo INV-E-222) en g.", min_value=0.0, step=1.0)

gravel_Wet_Weight = st.number_input("Peso húmedo del agregado grueso (Ensayo INV-E-223) en g.", min_value=0.0, step=1.0)

sand_Wet_Weight = st.number_input("Peso húmedo del agregado fino (Ensayo INV-E-222) en g.", min_value=0.0, step=1.0)

gravel_Sss_Weight = st.number_input("Peso Saturado y Superficialmente Seco SSS del agregado grueso (Ensayo INV-E-223) en g.", min_value=0.0, step=1.0)

sand_Sss_Weight = st.number_input("Peso Saturado y Superficialmente Seco del agregado fino (Ensayo INV-E-222) en g.", min_value=0.0, step=1.0)

sand_Mf = st.number_input("MF (Modulo de Finura de la arena)", min_value=0.0, step=1.0)

gravel_Muc = st.number_input("MUC (Masa Unitaria Compacta) de la grava", min_value=0.0, step=1.0)

gravel_Dg = st.number_input("Densidad aparente (dg) de la grava", min_value=0.0, step=1.0)

sand_Df = st.number_input("Densidad aparente (dg) del agregado fino", min_value=0.0, step=1.0)

gravel_Sample = LabSample(gravel_Dry_Weight, gravel_Wet_Weight, gravel_Sss_Weight)
sand_Sample = LabSample(sand_Dry_Weight, sand_Wet_Weight, sand_Sss_Weight)

# ---------- ASENTAMIENTO - SETTLEMENT ----------

st.header("Cálculo del Asentamiento")
st.table(presentation.settlement_table_view(SETTLEMENT_TABLE))

selected_Settlement = st.number_input("Asentamiento elegido (cm)", min_value=0.0, max_value=15.0, step=0.1)

selected_Settlement_In = water.slump_cm_to_in(selected_Settlement)

st.info(f"Asentamiento seleccionado en {selected_Settlement} cm / {selected_Settlement_In:.2f} in.")

# ---------- TMN - NMAS (NOMINAL MAXIMUM AGGREGATE SIZE) ----------


def show_gradation(title, initial_Mass_Label, base_Table):
    """Captures retained weights for one aggregate and shows its gradation. Returns the percentages table (or None)."""
    st.subheader(title)

    initial_Mass = st.number_input(initial_Mass_Label, min_value=0.0, step=1.0)

    # Only the weight column is editable
    table_Edited = st.data_editor(
        base_Table,
        disabled=["Tamiz", "Abertura (mm)"],
        column_config={gradation.RETAINED_COLUMN: st.column_config.NumberColumn(min_value=0.0, format="%.2f")},
        hide_index=True,
    )

    percentages_Table = gradation.compute_gradation(table_Edited)

    if percentages_Table is not None:
        total = gradation.total_retained(table_Edited)
        st.dataframe(percentages_Table.round(1), hide_index=True)

        if initial_Mass > 0:
            difference = gradation.mass_difference_percent(initial_Mass, total)
            st.caption(f"Total retenido: {total:.1f} g | Diferencia vs. masa inicial: {difference:.2f} %")

        # Grading curve
        st.pyplot(gradation_curve(percentages_Table))
    else:
        st.info("Ingresa los pesos retenidos para ver los resultados.")

    return percentages_Table


tmn_Selected = 0
st.header("Cálculo del TMN (Tamaño Máximo Nominal del Agregado)")

tmn_Mode = st.radio(
    "¿Cómo desea calcular el TMN?",
    [
        "Ingresar pesos retenidos y calcular granulometría",
        "Seleccionar un tamaño según el tipo de construcción"
    ],
    horizontal=True
)

if tmn_Mode == "Ingresar pesos retenidos y calcular granulometría":

    gravel_Percentages_Table = show_gradation(
        "Granulometría Agregado Grueso", "Masa inicial seca gravas (g)", gradation.empty_gravel_table()
    )

    show_gradation(
        "Granulometría Agregado Fino", "Masa inicial seca finos (g)", gradation.empty_sand_table()
    )

    # ---------- RESULTADO TMN - TMN RESULT ----------

    st.subheader("TMN - Tamaño Máximo Nominal")

    if gravel_Percentages_Table is not None:
        tmn_Result = gradation.find_tmn(gravel_Percentages_Table)

        if tmn_Result.empty:
            st.warning("Ningún tamiz cumple: % retenido entre 5 y 10 % después del último con 100 % pasante.")
        else:
            tmn_Sieve = tmn_Result["Tamiz"].iloc[0]
            tmn_Mm = float(tmn_Result["Abertura (mm)"].iloc[0])
            tmn_Selected = tmn_Mm   # numeric TMN (mm) used by the rest of the app

            st.success(f"Tamaño máximo nominal: {tmn_Sieve} ({tmn_Mm} mm)")
            st.dataframe(tmn_Result.round(1), hide_index=True)
    else:
        st.info("Ingresa la granulometría del agregado grueso para calcular el TMN.")
else:

    st.subheader("Valores Recomendados de TMN según el tipo de construcción")
    st.table(presentation.tmn_construction_table_view(TMN_CONSTRUCTION_TYPE_TABLE))

    tmn_Selected = st.selectbox(
        "TMN Elegido",
        list(STANDARD_SIEVES),
        format_func=lambda mm: presentation.format_standard_sieve(mm, STANDARD_SIEVES),
    )


# ---------- CONTENIDO DE AIRE - AIR CONTENT ----------

st.header("Contenido de Aire en el Concreto")

air_Percentage = 0

concrete_Air_Mode = st.radio(
    "El concreto tiene aire adicionado?",
    ["Si", "No"],
    horizontal=True
)
has_Added_Air = concrete_Air_Mode == "Si"

# With added air: total air by exposure. Without: trapped air.
exposure_Level = None
if has_Added_Air:
    exposure_Level = st.radio(
        "Grado de exposición",
        EXPOSURE_LEVELS,
        horizontal=True
    )
percentage_Column, air_Result_Label = air_column(has_Added_Air, exposure_Level)

st.subheader("Contenido aproximado de aire en el concreto para varios grados de exposición")

st.dataframe(
    presentation.air_content_table_view(AIR_CONTENT_TABLE),
    width="stretch",
    hide_index=True
)

st.subheader("Cálculo del porcentaje de aire")

tmn_Air_Mode = st.radio(
    "¿Cómo deseas ingresar el TMN?",
    [
        "Seleccionar un tamaño de la tabla",
        "Ingresar un tamaño personalizado"
    ],
    horizontal=True
)

if tmn_Air_Mode == "Seleccionar un tamaño de la tabla":

    # Options labeled in inches and mm
    tmn_Options = size_options()

    tmn_Selection = st.selectbox(
        "Selecciona el tamaño del agregado:",
        options=list(tmn_Options.keys())
    )

    gravel_Selected_Size = tmn_Options[tmn_Selection]

else:

    min_Size, max_Size = size_range()
    gravel_Selected_Size = st.number_input(
        "Ingresa el tamaño del agregado (mm):",
        min_value=min_Size,
        max_value=max_Size,
        value=20.00,
        step=0.01,
        format="%.2f"
    )

if st.button(f"Calcular porcentaje de {air_Result_Label}"):

    air = get_air_content(gravel_Selected_Size, percentage_Column)

    # Persist across reruns, tied to the inputs used
    st.session_state["air_Result"] = {
        "key": (percentage_Column, gravel_Selected_Size),
        "value": air.percentage,
        "exact": air.exact,
    }

# Use the stored result only if inputs have not changed
air_Result = st.session_state.get("air_Result")

if air_Result is not None and air_Result["key"] == (percentage_Column, gravel_Selected_Size):
    air_Percentage = air_Result["value"]

    if air_Result["exact"]:
        st.success(f"Porcentaje de {air_Result_Label}: {air_Percentage:.2f} %")
        st.info(f"Valor decimal: {air_Percentage / 100:.4f} m3 aire/m3 ccto")
        st.caption("Resultado exacto de la tabla original.")
    else:
        st.success(f"Porcentaje estimado de {air_Result_Label}: {air_Percentage:.3f} %")
        st.info(f"Valor decimal: {air_Percentage / 100:.5f} m3 aire/m3 ccto")
        st.caption("Resultado calculado mediante interpolación lineal.")
else:
    st.warning(f"Presiona el botón para calcular el porcentaje de {air_Result_Label}. Mientras tanto se usa 0 %.")

air_Percentage_Vol = air_Percentage / 100

# ---------- CANTIDAD DE AGUA - WATER CONTENT ----------

st.header("Cálculo Cantidad de Agua")

water_Table_Selected = water.water_table(has_Added_Air)

st.subheader("Agua de mezcla (kg/m³) según asentamiento y TMN")

st.dataframe(
    presentation.water_table_view(water_Table_Selected, has_Added_Air),
    width="stretch",
    hide_index=True
)

# Water from the previously selected settlement and TMN
water_Interpolated = water.get_water_content(selected_Settlement, tmn_Selected, water_Table_Selected)

water_Mode = st.radio(
    "Cantidad de agua de mezcla",
    ["Automática (interpolada de la tabla)", "Manual"],
    horizontal=True
)

water_Content = 0

if water_Mode == "Automática (interpolada de la tabla)":
    water_Content = water_Interpolated

    if water_Content is None:
        st.warning(
            "No hay dato de agua para ese asentamiento y TMN (fuera del rango de la tabla). "
            "Puedes cambiar a modo Manual para ingresarla."
        )
        st.stop()
    else:
        st.write(f"Agua de mezcla: **{water_Content:.1f} kg/m³**")

else:
    # Default is the interpolated value (if any), adjustable
    water_Content = st.number_input(
        "Agua de mezcla (kg/m³)",
        min_value=0.0,
        value=round(water_Interpolated, 1) if water_Interpolated is not None else 180.0,
        step=1.0
    )
    st.write(f"Agua de mezcla (manual): **{water_Content:.1f} kg/m³**")

water_Content_Vol = water.water_volume(water_Content)

# ---------- RELACION AGUA CEMENTO - WATER/CEMENT RATIO ----------

st.header("Cálculo Relación Agua/Cemento (a/c)")

concrete_Strength_Mode = st.radio(
    "Resistencia del concreto",
    STRENGTH_UNITS,
    horizontal=True
)

fc_Concrete_Strength = st.number_input(
    "Resistencia del Concreto",
    min_value=0.0,
    step=STRENGTH_STEPS[concrete_Strength_Mode],
)

concrete_Strength_DataFrame = water_cement_ratio_table(concrete_Strength_Mode)

st.dataframe(
    concrete_Strength_DataFrame,
    width="stretch",
    hide_index=True
)

water_Cement_Ratio = cement.get_water_cement_ratio(
    fc_Concrete_Strength,
    has_Added_Air,
    concrete_Strength_DataFrame
)

if water_Cement_Ratio is None:
    st.warning("La resistencia está fuera del rango de la tabla, no se puede obtener la relación a/c.")
    st.stop()
else:
    air_Label = "con aire" if has_Added_Air else "sin aire"
    st.write(f"Relación a/c ({air_Label}): **{water_Cement_Ratio:.3f}**")

# ---------- CONTENIDO DE CEMENTO - CEMENT CONTENT ----------

st.header("Cálculo Cantidad de Cemento")

cement_Density = st.number_input("Ingrese la densidad del cemento en kg/m3: ", min_value=0.0, step=100.0)

if cement_Density <= 0:
    st.warning("Ingresa la densidad del cemento (mayor que cero) para continuar.")
    st.stop()

cement_Weight = cement.cement_weight(water_Content, water_Cement_Ratio)
cement_Vol = cement.cement_volume(cement_Weight, cement_Density)

st.write(f"Con la cantidad de agua determinada: **{water_Content:.1f} kg/m3** y con la relacion **agua/cemento de: {water_Cement_Ratio:.3f},** la cantidad de **cemento necesaria es de {cement_Weight:.0f} kg/m3**")

st.write(f"El volumen de cemento es de: {cement_Vol:.4f} m3/m3 de concreto")

# ---------- CANTIDAD DE GRAVA - GRAVEL CONTENT ----------

st.header("Cálculo Cantidad de Grava")

st.subheader("Relación b/b0 para diferentes modulos de finura MF de la arena")

st.table(COARSE_AGGREGATE_FACTOR_TABLE)

coarse_Factor = aggregates.get_coarse_aggregate_factor(tmn_Selected, sand_Mf)

if coarse_Factor is None:
    st.warning("El TMN o el módulo de finura están fuera del rango de la tabla.")
    st.stop()
else:
    st.write(f"Relación b/b0: **{coarse_Factor:.3f}**")

if gravel_Dg <= 0:
    st.warning("Ingresa la densidad aparente (dg) de la grava (mayor que cero) para continuar.")
    st.stop()

b0_Value = aggregates.b0_value(gravel_Muc, gravel_Dg)

st.write(f"EL valor de b0 es igual al **MUC/dg**. Por lo tanto, el valor de b0 en este análisis es de: **{b0_Value:.4f}**")

b_Value = aggregates.coarse_aggregate_volume(coarse_Factor, b0_Value)

st.write(f"Luego, el valor del volumen de agregado grueso por cada m3 de concreto se calcula de la siguiente manera: b = (b/b0)*b0. Por lo mismo, el valor de b es igual a: {b_Value:.4f} m3/m3")

gravel_Weight = aggregates.coarse_aggregate_weight(b_Value, gravel_Dg)

st.write(f"Finalmente, el peso de agregado grueso por cada m3 de concreto se calcula de la siguiente manera: W = b*dg Por lo mismo, el valor del peso de agregado grueso es de: {gravel_Weight:.0f} kg/m3 de concreto")

# ---------- CANTIDAD DE ARENA - SAND CONTENT ----------

st.header("Cálculo Cantidad de Agregado Fino")

sand_Vol = aggregates.fine_aggregate_volume(cement_Vol, water_Content_Vol, b_Value, air_Percentage_Vol)

st.write(f"La cantidad de agregado fino se define hallando la diferencia entre 1 m3 y la sumatoria de todos los demás volumenes hallados durante el diseño. Luego, el **volumen de agregado fino es de {sand_Vol:.4f} m3/m3 de concreto**")

sand_Weight = aggregates.fine_aggregate_weight(sand_Vol, sand_Df)

st.write(f"El peso del agregado fino es de {sand_Weight:.0f} kg/m3 de concreto")

# ---------- CORRECCION POR HUMEDAD - MOISTURE ADJUSTMENT ----------

st.header("Corrección por Humedad y Dosificación Final")

# Base: 1 m3 of concrete
if not moisture.has_valid_dry_weights(gravel_Sample, sand_Sample):
    st.error("Ingresa pesos secos mayores que cero para ambos agregados y verifica los pesos húmedos y SSS.")

elif moisture.has_negative_design_quantities(gravel_Weight, sand_Weight, water_Content):
    st.error("Las cantidades de diseño no pueden ser negativas.")

else:
    if moisture.has_suspicious_lab_weights(gravel_Sample, sand_Sample):
        st.warning("Hay pesos húmedos o SSS menores que el peso seco. Revisa los datos de laboratorio.")

    correction = moisture.correct_for_moisture(
        gravel_Weight, sand_Weight, water_Content, gravel_Sample, sand_Sample
    )

    # ---------- CORRECCION POR AGREGADO - CORRECTION PER AGGREGATE ----------

    st.subheader("Corrección por humedad de los agregados")

    col1, col2 = st.columns(2)

    for column, title, aggregate in (
        (col1, "Agregado grueso", correction.gravel),
        (col2, "Agregado fino", correction.sand),
    ):
        with column:
            st.markdown(f"#### {title}")
            st.write(f"Humedad: {aggregate.moisture * 100:.2f} %")
            st.write(f"Absorción: {aggregate.absorption * 100:.2f} %")
            st.write(f"Peso húmedo de diseño: {aggregate.wet_weight_mix:.2f} kg/m³")
            st.write(f"Corrección de agua: {aggregate.water_correction:+.2f} kg/m³")

    st.divider()

    st.metric("Corrección total de agua", f"{correction.total_water_correction:+.2f} kg/m³")

    if correction.corrected_water < 0:
        st.error("El agua corregida es negativa. Revisa los datos de diseño, humedad y absorción.")
    else:
        # ---------- DOSIFICACION FINAL - FINAL BATCHING ----------

        st.subheader("Dosificación final corregida")

        col1, col2, col3 = st.columns(3)

        col1.metric("Grava húmeda", f"{correction.gravel.wet_weight_mix:.2f} kg/m³")
        col2.metric("Arena húmeda", f"{correction.sand.wet_weight_mix:.2f} kg/m³")
        col3.metric("Agua corregida", f"{correction.corrected_water:.2f} kg/m³")

        st.caption(
            "Las masas húmedas son las cantidades de agregado que "
            "se deben dosificar. El agua corregida es la cantidad "
            "que se añade, considerando el agua aportada o absorbida "
            "por los agregados."
        )

        # ---------- TABLA RESUMEN - SUMMARY TABLE ----------

        mix_Table = summary.build_mix_summary(
            cement_Weight, cement_Vol,
            gravel_Weight, b_Value,
            sand_Weight, sand_Vol,
            water_Content, water_Content_Vol,
            air_Percentage_Vol,
            correction,
        )

        st.subheader("Tabla resumen de dosificación por 1 m³")

        st.dataframe(
            mix_Table,
            width="stretch",
            hide_index=True
        )

        st.download_button(
            label="Descargar tabla de dosificación (CSV)",
            data=summary.summary_to_csv(mix_Table),
            file_name=summary.CSV_FILE_NAME,
            mime="text/csv"
        )

# ---------- AJUSTE DE MEZCLAS DE PRUEBA - TRIAL BATCH ADJUSTMENT ----------
