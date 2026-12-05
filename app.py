"""Interfaz Streamlit de ConcreBasics.

Este archivo SOLO contiene la interfaz: captura de datos, mensajes y
visualización. Todos los cálculos y tablas viven en el paquete ``core``
(sin dependencias de Streamlit), de modo que se puede cambiar de framework
reescribiendo únicamente este archivo.
"""

import math

import streamlit as st

from core import __version__, cement, cylinders, examples, gradation, presentation, water
from core.air import air_column, get_air_content
from core.field import BAG_SIZES_KG, field_batch_from_result
from core.mix_design import MixDesignError, MixDesignInputs, design_mix
from core.moisture import LabSample
from core.plots import gradation_curve, strength_gain_chart
from core.report import build_report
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
from ui import style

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

# ---------- ESTILO - STYLE (ui/style.py) ----------

style.apply_style()
style.reset_sections()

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
    "tmn_construction": 19.0,
    "exposure_level": EXPOSURE_LEVELS[0],
    "water_mode": WATER_MODE_AUTO,
    "manual_water": 180.0,
    "field_volume": 1.0,
    "field_waste": 5.0,
    "field_bag": BAG_SIZES_KG[0],
    "project_name": "",
}

FLOW_TABS = ["01 · Materiales", "02 · Granulometría", "03 · Diseño", "04 · Resultados", "05 · Cilindros"]
TAB_MATERIALS, TAB_GRADATION, TAB_DESIGN, TAB_RESULTS, TAB_CYLINDERS = FLOW_TABS

for form_Key, default_Value in FORM_DEFAULTS.items():
    st.session_state.setdefault(form_Key, default_Value)
st.session_state.setdefault("use_example_tables", False)
st.session_state.setdefault("editor_version", 0)   # changing it resets the gradation editors
st.session_state.setdefault("flow_tab", TAB_MATERIALS)


def go_to(tab):
    """Cambia de pestaña desde un botón (st.tabs con key guarda la pestaña activa)."""
    st.session_state["flow_tab"] = tab
    st.session_state["scroll_to_tabs"] = True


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
        "exposure_level": EXPOSURE_LEVELS[0],
        "water_mode": WATER_MODE_AUTO,
        "use_example_tables": True,
    })
    st.session_state["editor_version"] += 1


def clear_form():
    st.session_state.update(FORM_DEFAULTS)
    st.session_state["use_example_tables"] = False
    st.session_state["editor_version"] += 1


# ---------- BARRA LATERAL - SIDEBAR ----------

with st.sidebar:
    style.sidebar_brand("Diseño de mezclas de concreto de peso normal por el método ACI 211.1.")
    live_Summary = st.container()   # se llena al final, cuando ya están todos los cálculos
    st.divider()
    st.caption(f"Versión {__version__} · [Código fuente]({REPO_URL})")

# ---------- CABECERA - HERO ----------

with style.hero(
    "Diseño de mezclas de concreto de peso normal",
    "Calcula la dosificación por metro cúbico con el método ACI 211.1: granulometría, "
    "agua, relación a/c, cemento, agregados y corrección por humedad.",
    __version__,
    REPO_URL,
    specs=[("Método", "ACI 211.1"), ("Ensayos", "INV-E-222 / 223"), ("Unidad", "1 m³ de concreto"),
           ("Salida", "Informe PDF · CSV")],
):
    col_Example, col_Clear, _ = st.columns([1.3, 1.1, 3])
    col_Example.button("Cargar datos de ejemplo", on_click=load_example, type="primary", width="stretch")
    col_Clear.button("Limpiar formulario", on_click=clear_form, width="stretch")

# ---------- PESTAÑAS DEL FLUJO - FLOW TABS ----------

tab_Materials, tab_Gradation, tab_Design, tab_Results, tab_cylinders = st.tabs(
    FLOW_TABS, key="flow_tab", on_change="rerun", width="stretch"
)


def step_nav(previous=None, following=None, key=""):
    """Botones Anterior / Siguiente al pie de cada pestaña."""
    col_Prev, _, col_Next = st.columns([1, 2, 1])
    if previous:
        col_Prev.button(f"← {previous.split(' · ')[1]}", key=f"prev_{key}", on_click=go_to, args=(previous,),
                        width="stretch")
    if following:
        col_Next.button(f"Siguiente: {following.split(' · ')[1]} →", key=f"next_{key}", on_click=go_to,
                        args=(following,), type="primary", width="stretch")


# ---------- DATOS INICIALES - INITIAL DATA ----------

with tab_Materials, style.section(1, "Datos iniciales", "Propiedades de laboratorio de los agregados y del cemento."):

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

    step_nav(following=TAB_GRADATION, key="materials")

state = st.session_state
materials_Ok = min(state.gravel_dry, state.sand_dry, state.sand_mf, state.gravel_muc, state.gravel_dg,
                   state.sand_df, cement_Density) > 0
gravel_Sample = LabSample(state.gravel_dry, state.gravel_wet, state.gravel_sss)
sand_Sample = LabSample(state.sand_dry, state.sand_wet, state.sand_sss)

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
gravel_Percentages_Table = sand_Percentages_Table = None
with tab_Gradation, style.section(2, "Tamaño máximo nominal (TMN)", "A partir de la granulometría del agregado grueso o del tipo de construcción."):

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
            sand_Percentages_Table = show_gradation(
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

                style.readout("Tamaño máximo nominal (TMN)", tmn_Sieve, f"{tmn_Mm:g} mm",
                              note="Primer tamiz con 5 a 10 % retenido después del 100 % pasante.", accent=True)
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
            key="tmn_construction",
        )

    step_nav(previous=TAB_MATERIALS, following=TAB_DESIGN, key="gradation")

NEED_TMN = "Define el TMN en la pestaña Granulometría para ver este resultado."

# ---------- PESTAÑA DISEÑO - DESIGN TAB ----------

with tab_Design:

    # ---------- ASENTAMIENTO - SETTLEMENT ----------

    with style.section(3, "Asentamiento", "Selecciona el asentamiento según el tipo de estructura y la colocación."):
        st.table(presentation.settlement_table_view(SETTLEMENT_TABLE))

        selected_Settlement = st.number_input("Asentamiento elegido (cm)", min_value=0.0, max_value=15.0, step=0.1, key="slump_cm")

        selected_Settlement_In = water.slump_cm_to_in(selected_Settlement)

        style.readout("Asentamiento de diseño", selected_Settlement, "cm",
                      note=f"Equivale a {selected_Settlement_In:.2f} in", decimals=1)


    # ---------- CONTENIDO DE AIRE - AIR CONTENT ----------

    with style.section(4, "Contenido de aire", "Aire atrapado o aire total incluido según el grado de exposición."):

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
                horizontal=True,
                key="exposure_level",
            )
        percentage_Column, air_Result_Label = air_column(has_Added_Air, exposure_Level)

        st.subheader("Contenido aproximado de aire en el concreto para varios grados de exposición")

        st.dataframe(
            presentation.air_content_table_view(AIR_CONTENT_TABLE),
            width="stretch",
            hide_index=True
        )

        # Air always uses the TMN defined above (same value as the rest of the design)
        air = get_air_content(tmn_Selected, percentage_Column) if tmn_Selected else None

        if air is None:
            st.info(NEED_TMN)
        else:
            decimals = 2 if air.exact else 3
            style.readout(
                f"{'Porcentaje' if air.exact else 'Porcentaje estimado'} de {air_Result_Label}",
                air.percentage, "%", decimals=decimals,
                note=(f"TMN = {tmn_Selected:g} mm · {air.volume:.{decimals + 2}f} m³ aire/m³ ccto · "
                      + ("valor exacto de la tabla" if air.exact else "interpolación lineal en la tabla")),
            )

    # ---------- CANTIDAD DE AGUA - WATER CONTENT ----------

    with style.section(5, "Agua de mezcla", "Interpolada en la tabla ACI según asentamiento y TMN, o ingresada a mano."):

        water_Table_Selected = water.water_table(has_Added_Air)

        st.subheader("Agua de mezcla (kg/m³) según asentamiento y TMN")

        st.dataframe(
            presentation.water_table_view(water_Table_Selected, has_Added_Air),
            width="stretch",
            hide_index=True
        )

        # Water from the previously selected settlement and TMN
        water_Interpolated = (water.get_water_content(selected_Settlement, tmn_Selected, water_Table_Selected)
                              if tmn_Selected else None)

        water_Mode = st.radio(
            "Cantidad de agua de mezcla",
            [WATER_MODE_AUTO, WATER_MODE_MANUAL],
            horizontal=True,
            key="water_mode",
        )

        manual_Water = None   # None = the design uses the table value
        water_Ok = False

        if water_Mode == WATER_MODE_AUTO:
            if not tmn_Selected:
                st.info(NEED_TMN)
            elif water_Interpolated is None:
                st.warning(
                    "No hay dato de agua para ese asentamiento y TMN (fuera del rango de la tabla). "
                    "Puedes cambiar a modo Manual para ingresarla."
                )
            else:
                water_Ok = True
                style.readout("Agua de mezcla", water_Interpolated, "kg/m³", decimals=1,
                              note=f"Asentamiento {selected_Settlement:g} cm · TMN {tmn_Selected:g} mm")

        else:
            # Manual value, adjustable (starts at 180 kg/m³)
            manual_Water = st.number_input("Agua de mezcla (kg/m³)", min_value=0.0, step=1.0, key="manual_water")
            if water_Interpolated is not None:
                st.caption(f"Valor de la tabla para estos datos: {water_Interpolated:.1f} kg/m³")
            water_Ok = manual_Water > 0
            style.readout("Agua de mezcla (manual)", manual_Water, "kg/m³", decimals=1)

    # ---------- RELACION AGUA CEMENTO - WATER/CEMENT RATIO ----------

    with style.section(6, "Relación agua/cemento", "Según la resistencia a la compresión f'c especificada."):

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
            if fc_Concrete_Strength > 0:
                st.warning("La resistencia está fuera del rango de la tabla, no se puede obtener la relación a/c.")
            else:
                st.info("Ingresa la resistencia f'c para obtener la relación a/c.")
        else:
            air_Label = "con aire" if has_Added_Air else "sin aire"
            style.readout(f"Relación a/c ({air_Label})", water_Cement_Ratio, decimals=3,
                          note=f"f'c = {fc_Concrete_Strength:g} {concrete_Strength_Mode}")

        step_nav(previous=TAB_GRADATION, following=TAB_RESULTS, key="design")


# ---------- DISEÑO COMPLETO - FULL DESIGN (core.mix_design) ----------

design_Ok = bool(tmn_Selected) and water_Ok and water_Cement_Ratio is not None
result, design_Error = None, None

if materials_Ok and design_Ok:
    try:
        design_Inputs = MixDesignInputs(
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
        )
        result = design_mix(design_Inputs)
    except MixDesignError as error:
        design_Error = str(error)

# ---------- RESULTADOS - RESULTS ----------


def show_results(result):
    """Secciones 7 a 10: cemento, agregados, corrección por humedad y dosificación final."""
    # ---------- CONTENIDO DE CEMENTO - CEMENT CONTENT ----------

    with style.section(7, "Cemento", "Contenido de cemento a partir del agua y la relación a/c."):

        st.write("Cemento = agua de mezcla ÷ relación a/c; su volumen = peso ÷ densidad del cemento.")
        style.spec_sheet("Contenido de cemento", [
            ("Agua de mezcla", result.water_content, "kg/m³", 1),
            ("Relación agua/cemento", result.water_cement_ratio, "", 3),
            ("Cemento necesario", result.cement_weight, "kg/m³", 0),
            ("Volumen de cemento", result.cement_vol, "m³/m³", 4),
        ], code="C-01")

    # ---------- CANTIDAD DE GRAVA - GRAVEL CONTENT ----------

    with style.section(8, "Agregado grueso", "Volumen y peso de grava con la relación b/b0 de la tabla ACI."):

        st.subheader("Relación b/b0 para diferentes módulos de finura MF de la arena")

        st.table(COARSE_AGGREGATE_FACTOR_TABLE)

        style.spec_sheet("Agregado grueso", [
            ("Relación b/b0 (tabla)", result.coarse_factor, "", 3),
            ("b0 = MUC / dg", result.b0, "", 4),
            ("Volumen  b = (b/b0)·b0", result.gravel_vol, "m³/m³", 4),
            ("Peso  W = b·dg", result.gravel_weight, "kg/m³", 0),
        ], code="G-01")

    # ---------- CANTIDAD DE ARENA - SAND CONTENT ----------

    with style.section(9, "Agregado fino", "Volumen restante hasta completar 1 m³ de concreto."):

        st.write("El volumen de agregado fino es la diferencia entre 1 m³ y la suma de los demás volúmenes del diseño.")
        style.spec_sheet("Agregado fino", [
            ("Volumen de agregado fino", result.sand_vol, "m³/m³", 4),
            ("Peso de agregado fino", result.sand_weight, "kg/m³", 0),
        ], code="F-01")

    # ---------- CORRECCION POR HUMEDAD - MOISTURE ADJUSTMENT ----------

    with style.section(10, "Corrección por humedad y dosificación final", "Ajuste del agua y de los pesos por la humedad y absorción de los agregados."):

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
                style.spec_sheet(title, [
                    ("Humedad", aggregate.moisture * 100, "%", 2),
                    ("Absorción", aggregate.absorption * 100, "%", 2),
                    ("Peso húmedo de diseño", aggregate.wet_weight_mix, "kg/m³", 2),
                    ("Corrección de agua", f"{aggregate.water_correction:+.2f}", "kg/m³", 2),
                ], code="H-01" if aggregate is correction.gravel else "H-02")

        style.readout("Corrección total de agua", f"{correction.total_water_correction:+.2f}", "kg/m³")

        # ---------- DOSIFICACION FINAL - FINAL BATCHING ----------

        st.subheader("Dosificación final corregida")

        style.stat_grid([
            ("01", "Cemento", result.cement_weight, "kg/m³", 2),
            ("02", "Grava húmeda", correction.gravel.wet_weight_mix, "kg/m³", 2),
            ("03", "Arena húmeda", correction.sand.wet_weight_mix, "kg/m³", 2),
            ("04", "Agua corregida", correction.corrected_water, "kg/m³", 2),
        ])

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

    # ---------- CANTIDADES PARA OBRA - FIELD QUANTITIES (core.field) ----------

    with style.section(11, "Cantidades para obra",
                       "Proporción en peso, bultos de cemento y lo que hay que pedir para el volumen a vaciar."):

        col_Volume, col_Waste, col_Bag = st.columns(3)
        col_Volume.number_input("Volumen de concreto (m³)", min_value=0.0, step=0.5, format="%.2f",
                                key="field_volume")
        col_Waste.number_input("Desperdicio (%)", min_value=0.0, max_value=50.0, step=1.0, format="%.1f",
                               key="field_waste", help="Pérdidas típicas en obra: 3 a 10 %.")
        col_Bag.selectbox("Bulto de cemento", BAG_SIZES_KG, format_func=lambda kg: f"{kg:g} kg", key="field_bag")

        batch = field_batch_from_result(result, state.field_volume, state.field_waste, state.field_bag)

        style.readout("Proporción en peso  cemento : arena : grava", batch.proportion_text(), accent=True,
                      note=(f"Agua / cemento = {batch.water_cement:.2f} (con el agua corregida) · "
                            f"{batch.bags_per_m3:.2f} bultos de {batch.bag_kg:g} kg por m³"))

        total_Volume = batch.volume_m3 * (1 + batch.waste_pct / 100)
        st.subheader(f"Para {batch.volume_m3:g} m³ (+{batch.waste_pct:g} % de desperdicio = {total_Volume:.2f} m³)")
        style.stat_grid([
            ("01", "Cemento (bultos)", batch.cement_bags, f"{batch.cement_kg:,.0f} kg", 1),
            ("02", "Arena húmeda", batch.sand_kg, "kg", 0),
            ("03", "Grava húmeda", batch.gravel_kg, "kg", 0),
            ("04", "Agua", batch.water_l, "litros", 0),
        ])
        st.caption(f"Pide {math.ceil(batch.cement_bags)} bultos de cemento (redondeado hacia arriba).")

        style.spec_sheet(f"Por cada bulto de {batch.bag_kg:g} kg de cemento", [
            ("Cemento", batch.bag_kg, "kg", 1),
            ("Arena húmeda", batch.sand_per_bag_kg, "kg", 1),
            ("Grava húmeda", batch.gravel_per_bag_kg, "kg", 1),
            ("Agua", batch.water_per_bag_l, "litros", 1),
        ], code="OB-01")
        st.caption("Las cantidades son en peso, con los agregados en su humedad actual. Si la humedad de la "
                   "arena o la grava cambia en obra, vuelve a medirla y actualiza los datos de laboratorio.")

    # ---------- INFORME PDF - PDF REPORT (core.report) ----------

    with style.section(12, "Informe en PDF",
                       "Datos de entrada, curvas granulométricas, pasos del diseño, dosificación y cantidades para obra."):

        col_Name, col_Pdf = st.columns([2, 1], vertical_alignment="bottom")
        project_Name = col_Name.text_input("Nombre del proyecto u obra (opcional)", key="project_name",
                                           placeholder="Ej.: Edificio Los Pinos · placa piso 3")

        def make_pdf(inputs=design_Inputs, result=result, gravel=gravel_Percentages_Table,
                     sand=sand_Percentages_Table, batch=batch, name=project_Name):
            return build_report(inputs, result, gravel_gradation=gravel, sand_gradation=sand,
                                field=batch, project_name=name)

        col_Pdf.download_button(
            label="Descargar informe (PDF)",
            data=make_pdf,
            file_name="informe_concrebasics.pdf",
            mime="application/pdf",
            width="stretch",
        )


def show_pending():
    """Qué falta para completar el diseño, con atajos a cada pestaña."""
    with style.section(7, "Resultados", "La dosificación aparece aquí cuando el diseño está completo."):
        if design_Error:
            st.warning(f"{design_Error} Revisa los datos para ver el resto del diseño.")
        pending = [
            (TAB_MATERIALS, "Completa los datos de laboratorio de los agregados y del cemento.", materials_Ok),
            (TAB_GRADATION, "Define el tamaño máximo nominal (TMN).", bool(tmn_Selected)),
            (TAB_DESIGN, "Define el agua de mezcla y una resistencia f'c dentro de la tabla.", design_Ok),
        ]
        for tab, text, done in pending:
            col_Text, col_Go = st.columns([4, 1], vertical_alignment="center")
            col_Text.markdown(f"{'✅' if done else '⬜'}  **{tab.split(' · ')[1]}:** {text}")
            if not done:
                col_Go.button("Ir →", key=f"goto_{tab}", on_click=go_to, args=(tab,), width="stretch")
        st.caption("¿Solo quieres explorar? Pulsa **Cargar datos de ejemplo** en la cabecera.")


with tab_Results:
    if result is not None:
        show_results(result)
    else:
        show_pending()
    step_nav(previous=TAB_DESIGN, following=TAB_CYLINDERS, key="results")

# ---------- SEGUIMIENTO DE CILINDROS - CYLINDER TRACKING (core.cylinders) ----------

st.session_state.setdefault("cyl_unit", STRENGTH_UNITS[0])
st.session_state.setdefault("cyl_fc", 0.0)
st.session_state.setdefault("cyl_version", 0)   # changing it resets the cylinder editor


def use_design_fc():
    st.session_state["cyl_unit"] = st.session_state.strength_unit
    st.session_state["cyl_fc"] = float(st.session_state.strength)


def show_cylinders():
    """Sección 14: roturas de cilindros a 7, 14 y 28 días frente a f'c."""
    with style.section(14, "Seguimiento de cilindros",
                       "Registra las roturas y revisa si la mezcla va camino a alcanzar el f'c."):
        state = st.session_state
        col_unit, col_fc, col_use = st.columns([2, 2, 1.4], vertical_alignment="bottom")
        col_unit.radio("Unidades", STRENGTH_UNITS, horizontal=True, key="cyl_unit")
        col_fc.number_input(f"f'c especificado ({state.cyl_unit})", min_value=0.0,
                            step=STRENGTH_STEPS[state.cyl_unit], key="cyl_fc")
        col_use.button("Usar f'c del diseño", on_click=use_design_fc, disabled=state.strength <= 0,
                       width="stretch")

        st.subheader("Roturas")
        st.caption("Una fila por cilindro. Las filas con carga 0 se ignoran; agrega filas para más ensayos.")
        table = st.data_editor(
            cylinders.empty_cylinder_table(),
            num_rows="dynamic",
            hide_index=True,
            column_config={
                cylinders.AGE_COLUMN: st.column_config.NumberColumn(min_value=1, step=1, format="%d"),
                cylinders.LOAD_COLUMN: st.column_config.NumberColumn(min_value=0.0, format="%.1f"),
                cylinders.DIAMETER_COLUMN: st.column_config.NumberColumn(min_value=1.0, format="%.1f",
                                                                          help="150 mm o 100 mm típicos."),
            },
            key=f"cyl_editor_{state.cyl_version}",
        )

        if state.cyl_fc <= 0:
            st.info("Ingresa el f'c especificado para comparar las roturas.")
            return

        unit = state.cyl_unit
        fc_mpa = cylinders.to_mpa(state.cyl_fc, unit)
        rows = table[[cylinders.AGE_COLUMN, cylinders.LOAD_COLUMN, cylinders.DIAMETER_COLUMN]].fillna(0).itertuples(
            index=False, name=None)
        try:
            results, summary, acceptance = cylinders.evaluate_cylinders(rows, fc_mpa)
        except ValueError as error:
            st.warning(str(error))
            return

        if not results:
            st.info("Ingresa la carga de rotura de al menos un cilindro.")
        else:
            st.dataframe([{
                "Edad (días)": int(s.age_days),
                "Cilindros": s.count,
                f"Promedio ({unit})": cylinders.from_mpa(s.mean_mpa, unit),
                f"Esperado ({unit})": cylinders.from_mpa(s.expected_mpa, unit),
                "% de f'c": s.percent_of_fc,
                "% esperado": cylinders.expected_ratio(s.age_days) * 100,
                "Estado": "✅ En curva" if s.mean_mpa >= 0.95 * s.expected_mpa else "⚠️ Por debajo",
            } for s in summary], hide_index=True, width="stretch", column_config={
                f"Promedio ({unit})": st.column_config.NumberColumn(format="%.1f"),
                f"Esperado ({unit})": st.column_config.NumberColumn(format="%.1f"),
                "% de f'c": st.column_config.NumberColumn(format="%.0f %%"),
                "% esperado": st.column_config.NumberColumn(format="%.0f %%"),
            })

        if acceptance.evaluated:
            low_mean = cylinders.from_mpa(acceptance.best_low_mean_mpa, unit)
            min_single = cylinders.from_mpa(acceptance.min_individual_mpa, unit)
            limit = cylinders.from_mpa(acceptance.limit_individual_mpa, unit)
            style.readout(
                "Aceptación a 28 días", "CUMPLE" if acceptance.ok else "NO CUMPLE", accent=acceptance.ok,
                note=(f"Promedio de 3 consecutivos (mínimo) {low_mean:.1f} vs f'c {state.cyl_fc:g} "
                      f"{'✓' if acceptance.mean_ok else '✗'} · Ensayo más bajo {min_single:.1f} vs límite "
                      f"{limit:.1f} {'✓' if acceptance.individual_ok else '✗'} ({unit})"),
            )
        elif results:
            st.caption("Aún no hay roturas a 28 días: la aceptación se evalúa con ellas.")

        st.pyplot(strength_gain_chart(results, state.cyl_fc, unit))
        st.caption("Curva esperada: ACI 209R para cemento tipo I con curado húmedo (≈70 % a 7 días y ≈88 % a 14 "
                   "días). Aceptación según ACI 318 / NSR-10 C.5.6.3.3, tomando cada cilindro de 28 días como un "
                   "ensayo; si promedias pares de cilindros, ingresa el promedio como una sola fila.")


with tab_cylinders:
    show_cylinders()
    step_nav(previous=TAB_RESULTS, key="cylinders")

# ---------- RESUMEN EN VIVO - LIVE SUMMARY (barra lateral) ----------


def _value(value, decimals, unit=""):
    return "—" if value is None else f"{value:,.{decimals}f}{(' ' + unit) if unit else ''}"


air_Percentage = result.air_percentage if result else (air.percentage if air else None)
water_Value = result.water_content if result else (
    manual_Water if water_Mode == WATER_MODE_MANUAL else water_Interpolated)

field_Batch = (field_batch_from_result(result, bag_kg=st.session_state.field_bag) if result else None)

with live_Summary:
    style.live_summary(
        steps=[
            (TAB_MATERIALS, materials_Ok),
            (TAB_GRADATION, bool(tmn_Selected)),
            (TAB_DESIGN, design_Ok),
            (TAB_RESULTS, result is not None),
        ],
        rows=[
            ("Asentamiento", f"{selected_Settlement:g} cm" if selected_Settlement else "—"),
            ("TMN", f"{tmn_Selected:g} mm" if tmn_Selected else "—"),
            ("Aire", _value(air_Percentage, 2, "%")),
            ("Agua de mezcla", _value(water_Value, 1, "kg/m³")),
            ("Relación a/c", _value(water_Cement_Ratio, 3)),
            ("Cemento", _value(result.cement_weight if result else None, 0, "kg/m³")),
            ("Grava húmeda", _value(result.correction.gravel.wet_weight_mix if result else None, 0, "kg/m³")),
            ("Arena húmeda", _value(result.correction.sand.wet_weight_mix if result else None, 0, "kg/m³")),
            ("Agua corregida", _value(result.correction.corrected_water if result else None, 1, "kg/m³")),
            ("Proporción", field_Batch.proportion_text() if field_Batch else "—"),
            ("Bultos por m³", _value(field_Batch.bags_per_m3 if field_Batch else None, 2)),
        ],
    )

# Tras un botón Anterior / Siguiente, sube hasta la barra de pestañas
if st.session_state.pop("scroll_to_tabs", False):
    style.scroll_to_tabs()

# ---------- PIE DE PAGINA - FOOTER ----------

style.footer(__version__, REPO_URL)
