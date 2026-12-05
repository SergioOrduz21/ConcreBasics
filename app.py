"""Interfaz Streamlit de ConcreBasics.

Este archivo SOLO contiene la interfaz: captura de datos, mensajes y
visualización. Todos los cálculos y tablas viven en el paquete ``core``
(sin dependencias de Streamlit), de modo que se puede cambiar de framework
reescribiendo únicamente este archivo.
"""

import streamlit as st

from core import __version__, cement, examples, gradation, presentation, water
from core.air import air_column, get_air_content
from core.mix_design import MixDesignError, MixDesignInputs, design_mix
from core.moisture import LabSample
from core.plots import gradation_curve
from core.summary import CSV_FILE_NAME, summary_to_csv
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

REPO_URL = "https://github.com/SergioOrduz21/ConcreBasics"

st.set_page_config(
    page_title="ConcreBasics · Diseño de mezclas ACI",
    page_icon="🏗️",
    layout="wide",
    menu_items={
        "Report a bug": f"{REPO_URL}/issues",
        "About": f"**ConcreBasics v{__version__}** · Diseño de mezclas de concreto por el método ACI 211.1.",
    },
)

# ---------- ESTILO - STYLE ----------

# Centers headings, captions, radios, metrics and static tables
st.markdown("""
<style>
h1, h2, h3, h4 { text-align: center; }
[data-testid="stHeadingWithActionElements"] { display: flex; justify-content: center; }
[data-testid="stMain"] [data-testid="stCaptionContainer"] { text-align: center; }
[data-testid="stMain"] [data-testid="stRadio"] { display: flex; flex-direction: column; align-items: center; }
[data-testid="stMetric"] { text-align: center; align-items: center; }
[data-testid="stMetricLabel"], [data-testid="stMetricValue"] { justify-content: center; }
[data-testid="stTable"] th, [data-testid="stTable"] td { text-align: center !important; }
.block-container { max-width: 1200px; padding-top: 2rem; }
</style>
""", unsafe_allow_html=True)

# ---------- ESTADO DEL FORMULARIO - FORM STATE ----------

TMN_MODE_GRADATION = "Ingresar pesos retenidos y calcular granulometría"
TMN_MODE_CONSTRUCTION = "Seleccionar un tamaño según el tipo de construcción"
WATER_MODE_AUTO = "Automática (interpolada de la tabla)"
WATER_MODE_MANUAL = "Manual"

FORM_DEFAULTS = {
    "gravel_dry": 0.0, "gravel_wet": 0.0, "gravel_sss": 0.0,
    "sand_dry": 0.0, "sand_wet": 0.0, "sand_sss": 0.0,
    "sand_mf": 0.0, "gravel_muc": 0.0, "gravel_dg": 0.0, "sand_df": 0.0,
    "cement_density": 0.0,
    "slump_cm": 0.0,
    "tmn_mode": TMN_MODE_GRADATION,
    "gravel_initial_mass": 0.0, "sand_initial_mass": 0.0,
    "has_added_air": "No",
    "strength_unit": STRENGTH_UNITS[0],
    "strength": 0.0,
}

for form_Key, default_Value in FORM_DEFAULTS.items():
    st.session_state.setdefault(form_Key, default_Value)
st.session_state.setdefault("use_example_tables", False)
st.session_state.setdefault("editor_version", 0)   # changing it resets the gradation editors


def load_example():
    m, d = examples.EXAMPLE_MATERIALS, examples.EXAMPLE_DESIGN
    gravel, sand = m["gravel_sample"], m["sand_sample"]
    st.session_state.update({
        "gravel_dry": gravel.dry_weight, "gravel_wet": gravel.wet_weight, "gravel_sss": gravel.sss_weight,
        "sand_dry": sand.dry_weight, "sand_wet": sand.wet_weight, "sand_sss": sand.sss_weight,
        "sand_mf": m["sand_mf"], "gravel_muc": m["gravel_muc"], "gravel_dg": m["gravel_dg"],
        "sand_df": m["sand_df"], "cement_density": m["cement_density"],
        "slump_cm": d["slump_cm"],
        "tmn_mode": TMN_MODE_GRADATION,
        "gravel_initial_mass": float(examples.example_gravel_table()[gradation.RETAINED_COLUMN].sum()),
        "sand_initial_mass": float(examples.example_sand_table()[gradation.RETAINED_COLUMN].sum()),
        "has_added_air": "Si" if d["has_added_air"] else "No",
        "strength_unit": d["strength_unit"],
        "strength": d["strength"],
        "use_example_tables": True,
    })
    st.session_state["editor_version"] += 1


def clear_form():
    st.session_state.update(FORM_DEFAULTS)
    st.session_state["use_example_tables"] = False
    st.session_state["editor_version"] += 1


# ---------- BARRA LATERAL - SIDEBAR ----------

with st.sidebar:
    st.markdown("## 🏗️ ConcreBasics")
    st.caption("Diseño de mezclas de concreto de peso normal por el método ACI 211.1.")

    st.button("Cargar datos de ejemplo", on_click=load_example, type="primary", width="stretch")
    st.button("Limpiar formulario", on_click=clear_form, width="stretch")

    st.markdown(
        "**Cómo usarla**\n"
        "1. Ingresa los datos de laboratorio de los agregados.\n"
        "2. Define asentamiento, TMN, aire y resistencia.\n"
        "3. Revisa la dosificación final y descárgala."
    )
    st.divider()
    st.caption(f"Versión {__version__} · [Código fuente]({REPO_URL})")

st.title("Diseño de Mezclas de Concreto de Peso Normal")
st.caption("Cálculo de la mezcla de concreto según el Método ACI 211.1")

# ---------- DATOS INICIALES - INITIAL DATA ----------

st.header("Datos Iniciales")

col_Gravel, col_Sand = st.columns(2)

with col_Gravel:
    st.subheader("Agregado grueso")
    st.number_input("Peso seco (g) · INV-E-223", min_value=0.0, step=1.0, key="gravel_dry")
    st.number_input("Peso húmedo (g) · INV-E-223", min_value=0.0, step=1.0, key="gravel_wet")
    st.number_input("Peso saturado y superficialmente seco, SSS (g) · INV-E-223", min_value=0.0, step=1.0, key="gravel_sss")
    st.number_input("MUC, masa unitaria compacta (kg/m³)", min_value=0.0, step=10.0, key="gravel_muc")
    st.number_input("Densidad aparente, dg (kg/m³)", min_value=0.0, step=10.0, key="gravel_dg")

with col_Sand:
    st.subheader("Agregado fino")
    st.number_input("Peso seco (g) · INV-E-222", min_value=0.0, step=1.0, key="sand_dry")
    st.number_input("Peso húmedo (g) · INV-E-222", min_value=0.0, step=1.0, key="sand_wet")
    st.number_input("Peso saturado y superficialmente seco, SSS (g) · INV-E-222", min_value=0.0, step=1.0, key="sand_sss")
    st.number_input("MF, módulo de finura", min_value=0.0, step=0.01, format="%.2f", key="sand_mf",
                    help="Valores típicos entre 2.3 y 3.1.")
    st.number_input("Densidad aparente, df (kg/m³)", min_value=0.0, step=10.0, key="sand_df")

st.subheader("Cemento")
cement_Density = st.number_input("Densidad del cemento (kg/m³)", min_value=0.0, step=10.0, key="cement_density",
                                 help="Para cemento Portland suele estar alrededor de 3150 kg/m³.")

state = st.session_state
gravel_Sample = LabSample(state.gravel_dry, state.gravel_wet, state.gravel_sss)
sand_Sample = LabSample(state.sand_dry, state.sand_wet, state.sand_sss)

# ---------- ASENTAMIENTO - SETTLEMENT ----------

st.header("Cálculo del Asentamiento")
st.table(presentation.settlement_table_view(SETTLEMENT_TABLE))

selected_Settlement = st.number_input("Asentamiento elegido (cm)", min_value=0.0, max_value=15.0, step=0.1, key="slump_cm")

selected_Settlement_In = water.slump_cm_to_in(selected_Settlement)

st.info(f"Asentamiento seleccionado en {selected_Settlement} cm / {selected_Settlement_In:.2f} in.")

# ---------- TMN - NMAS (NOMINAL MAXIMUM AGGREGATE SIZE) ----------


def show_gradation(title, initial_Mass_Label, initial_Mass_Key, base_Table, editor_Key):
    """Captures retained weights for one aggregate and shows its gradation. Returns the percentages table (or None)."""
    st.subheader(title)

    initial_Mass = st.number_input(initial_Mass_Label, min_value=0.0, step=1.0, key=initial_Mass_Key)

    # Only the weight column is editable
    table_Edited = st.data_editor(
        base_Table,
        disabled=["Tamiz", "Abertura (mm)"],
        column_config={gradation.RETAINED_COLUMN: st.column_config.NumberColumn(min_value=0.0, format="%.2f")},
        hide_index=True,
        key=f"{editor_Key}_{st.session_state.editor_version}",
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
    [TMN_MODE_GRADATION, TMN_MODE_CONSTRUCTION],
    horizontal=True,
    key="tmn_mode",
)

if tmn_Mode == TMN_MODE_GRADATION:
    use_Example = st.session_state.use_example_tables
    col_Gravel, col_Sand = st.columns(2)

    with col_Gravel:
        gravel_Percentages_Table = show_gradation(
            "Granulometría Agregado Grueso", "Masa inicial seca gravas (g)", "gravel_initial_mass",
            examples.example_gravel_table() if use_Example else gradation.empty_gravel_table(),
            "gravel_editor",
        )

    with col_Sand:
        show_gradation(
            "Granulometría Agregado Fino", "Masa inicial seca finos (g)", "sand_initial_mass",
            examples.example_sand_table() if use_Example else gradation.empty_sand_table(),
            "sand_editor",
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

if not tmn_Selected:
    st.warning("Define el TMN para continuar con el diseño.")
    st.stop()

# ---------- CONTENIDO DE AIRE - AIR CONTENT ----------

st.header("Contenido de Aire en el Concreto")

concrete_Air_Mode = st.radio(
    "¿El concreto tiene aire incluido?",
    ["Si", "No"],
    horizontal=True,
    key="has_added_air",
)
has_Added_Air = concrete_Air_Mode == "Si"

# With added air: total air by exposure. Without: trapped air.
exposure_Level = EXPOSURE_LEVELS[0]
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

# Air always uses the TMN defined above (same value as the rest of the design)
air = get_air_content(tmn_Selected, percentage_Column)
decimals = 2 if air.exact else 3

st.success(
    f"Porcentaje {'' if air.exact else 'estimado '}de {air_Result_Label} para TMN = {tmn_Selected:g} mm: "
    f"{air.percentage:.{decimals}f} % ({air.volume:.{decimals + 2}f} m³ aire/m³ ccto)"
)
st.caption("Valor exacto de la tabla." if air.exact else "Calculado mediante interpolación lineal en la tabla.")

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
    [WATER_MODE_AUTO, WATER_MODE_MANUAL],
    horizontal=True
)

manual_Water = None   # None = the design uses the table value

if water_Mode == WATER_MODE_AUTO:
    if water_Interpolated is None:
        st.warning(
            "No hay dato de agua para ese asentamiento y TMN (fuera del rango de la tabla). "
            "Puedes cambiar a modo Manual para ingresarla."
        )
        st.stop()
    st.write(f"Agua de mezcla: **{water_Interpolated:.1f} kg/m³**")

else:
    # Default is the interpolated value (if any), adjustable
    manual_Water = st.number_input(
        "Agua de mezcla (kg/m³)",
        min_value=0.0,
        value=round(water_Interpolated, 1) if water_Interpolated is not None else 180.0,
        step=1.0
    )
    st.write(f"Agua de mezcla (manual): **{manual_Water:.1f} kg/m³**")

# ---------- RELACION AGUA CEMENTO - WATER/CEMENT RATIO ----------

st.header("Cálculo Relación Agua/Cemento (a/c)")

concrete_Strength_Mode = st.radio(
    "Unidades de resistencia",
    STRENGTH_UNITS,
    horizontal=True,
    key="strength_unit",
)

fc_Concrete_Strength = st.number_input(
    f"Resistencia a la compresión f'c ({concrete_Strength_Mode})",
    min_value=0.0,
    step=STRENGTH_STEPS[concrete_Strength_Mode],
    key="strength",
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

air_Label = "con aire" if has_Added_Air else "sin aire"
st.write(f"Relación a/c ({air_Label}): **{water_Cement_Ratio:.3f}**")

# ---------- DISEÑO COMPLETO - FULL DESIGN (core.mix_design) ----------

try:
    result = design_mix(MixDesignInputs(
        slump_cm=selected_Settlement,
        tmn_mm=tmn_Selected,
        has_added_air=has_Added_Air,
        exposure_level=exposure_Level,
        water_content=manual_Water,
        strength=fc_Concrete_Strength,
        strength_unit=concrete_Strength_Mode,
        cement_density=cement_Density,
        sand_mf=state.sand_mf,
        gravel_muc=state.gravel_muc,
        gravel_dg=state.gravel_dg,
        sand_df=state.sand_df,
        gravel_sample=gravel_Sample,
        sand_sample=sand_Sample,
    ))
except MixDesignError as error:
    st.warning(f"{error} Completa o revisa los datos iniciales para ver el resto del diseño.")
    st.stop()

# ---------- CONTENIDO DE CEMENTO - CEMENT CONTENT ----------

st.header("Cálculo Cantidad de Cemento")

st.write(
    f"Con la cantidad de agua determinada: **{result.water_content:.1f} kg/m³** y con la relación "
    f"**agua/cemento de {result.water_cement_ratio:.3f}**, la cantidad de **cemento necesaria es de "
    f"{result.cement_weight:.0f} kg/m³**."
)
st.write(f"El volumen de cemento es de: {result.cement_vol:.4f} m³/m³ de concreto.")

# ---------- CANTIDAD DE GRAVA - GRAVEL CONTENT ----------

st.header("Cálculo Cantidad de Grava")

st.subheader("Relación b/b0 para diferentes módulos de finura MF de la arena")

st.table(COARSE_AGGREGATE_FACTOR_TABLE)

st.write(f"Relación b/b0: **{result.coarse_factor:.3f}**")
st.write(f"El valor de b0 es igual a **MUC/dg**. En este análisis b0 = **{result.b0:.4f}**.")
st.write(f"Volumen de agregado grueso por m³ de concreto: b = (b/b0)·b0 = **{result.gravel_vol:.4f} m³/m³**.")
st.write(f"Peso de agregado grueso por m³ de concreto: W = b·dg = **{result.gravel_weight:.0f} kg/m³**.")

# ---------- CANTIDAD DE ARENA - SAND CONTENT ----------

st.header("Cálculo Cantidad de Agregado Fino")

st.write(
    "El volumen de agregado fino es la diferencia entre 1 m³ y la suma de los demás volúmenes "
    f"del diseño: **{result.sand_vol:.4f} m³/m³ de concreto**."
)
st.write(f"El peso del agregado fino es de **{result.sand_weight:.0f} kg/m³** de concreto.")

# ---------- CORRECCION POR HUMEDAD - MOISTURE ADJUSTMENT ----------

st.header("Corrección por Humedad y Dosificación Final")

for message in result.warnings:
    st.warning(message)

correction = result.correction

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

# ---------- DOSIFICACION FINAL - FINAL BATCHING ----------

st.subheader("Dosificación final corregida")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Cemento", f"{result.cement_weight:.2f} kg/m³")
col2.metric("Grava húmeda", f"{correction.gravel.wet_weight_mix:.2f} kg/m³")
col3.metric("Arena húmeda", f"{correction.sand.wet_weight_mix:.2f} kg/m³")
col4.metric("Agua corregida", f"{correction.corrected_water:.2f} kg/m³")

st.caption(
    "Las masas húmedas son las cantidades de agregado que "
    "se deben dosificar. El agua corregida es la cantidad "
    "que se añade, considerando el agua aportada o absorbida "
    "por los agregados."
)

# ---------- TABLA RESUMEN - SUMMARY TABLE ----------

st.subheader("Tabla resumen de dosificación por 1 m³")

st.dataframe(
    result.summary,
    width="stretch",
    hide_index=True,
    column_config={
        column: st.column_config.NumberColumn(format="%.4f" if "Volumen" in column else "%.2f")
        for column in result.summary.columns if column != "Material"
    },
)

st.download_button(
    label="Descargar tabla de dosificación (CSV)",
    data=summary_to_csv(result.summary),
    file_name=CSV_FILE_NAME,
    mime="text/csv"
)

# ---------- PIE DE PAGINA - FOOTER ----------

st.divider()
st.caption(
    f"ConcreBasics v{__version__} · Método ACI 211.1 · "
    f"[Código fuente]({REPO_URL}) · Los resultados son una guía de diseño y deben validarse con mezclas de prueba."
)
