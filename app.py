"""Interfaz Streamlit de ConcreBasics.

Este archivo SOLO contiene la interfaz: captura de datos, mensajes y
visualización. Todos los cálculos y tablas viven en el paquete ``core``
(sin dependencias de Streamlit), de modo que se puede cambiar de framework
reescribiendo únicamente este archivo.
"""

import math
import re

import streamlit as st

from core import (__version__, admixtures, cement, cylinders, examples, gradation, history, persistence,
                  presentation, water)
from core.air import air_column, get_air_content
from core.budget import DEFAULT_GRAVEL_LOOSE_DENSITY, DEFAULT_SAND_LOOSE_DENSITY, Prices, budget_from_result
from core.field import BAG_SIZES_KG, field_batch_from_result
from core.mix_design import MixDesignError, MixDesignInputs, design_mix
from core.moisture import LabSample
from core.plots import strength_gain_chart
from core.report import build_report
from core.validation import check_typical_ranges, gradation_difference_ok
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
from ui import charts, history_store, state as form_state, style

st.set_page_config(
    page_title="ConcreBasics · Diseño de mezclas ACI",
    page_icon="🏗️",
    layout="wide",
    menu_items={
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

for form_key, default_value in FORM_DEFAULTS.items():
    st.session_state.setdefault(form_key, default_value)
st.session_state.setdefault("gravel_retained", {})   # pesos retenidos base de los editores {tamiz: g}
st.session_state.setdefault("sand_retained", {})
st.session_state.setdefault("design_file_message", None)
st.session_state.setdefault("editor_version", 0)   # changing it resets the gradation editors
st.session_state.setdefault("flow_tab", TAB_MATERIALS)
form_state.register_form_keys([*FORM_DEFAULTS, "flow_tab"])   # para conservarlos al cambiar de página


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
        "gravel_initial_mass": float(sum(examples.EXAMPLE_GRAVEL_RETAINED.values())),
        "sand_initial_mass": float(sum(examples.EXAMPLE_SAND_RETAINED.values())),
        "has_added_air": "Si" if d["has_added_air"] else "No",
        "strength_unit": d["strength_unit"],
        "strength": d["strength"],
        "exposure_level": EXPOSURE_LEVELS[0],
        "water_mode": WATER_MODE_AUTO,
        "gravel_retained": dict(examples.EXAMPLE_GRAVEL_RETAINED),
        "sand_retained": dict(examples.EXAMPLE_SAND_RETAINED),
    })
    st.session_state["editor_version"] += 1


def clear_form():
    st.session_state.update(FORM_DEFAULTS)
    st.session_state.update({"gravel_retained": {}, "sand_retained": {}})
    st.session_state["editor_version"] += 1


# Opciones válidas de los campos de selección (para validar un diseño cargado)
FORM_CHOICES = {
    "tmn_mode": [TMN_MODE_GRADATION, TMN_MODE_CONSTRUCTION],
    "has_added_air": ["Si", "No"],
    "strength_unit": list(STRENGTH_UNITS),
    "tmn_construction": [float(mm) for mm in STANDARD_SIEVES],
    "exposure_level": list(EXPOSURE_LEVELS),
    "water_mode": [WATER_MODE_AUTO, WATER_MODE_MANUAL],
    "field_bag": list(BAG_SIZES_KG),
}


def load_design_file():
    """Carga un diseño guardado (JSON) en el formulario."""
    uploaded = st.session_state.get("design_file")
    if uploaded is None:
        return
    try:
        fields, gravel, sand, skipped = persistence.design_from_json(
            uploaded.getvalue().decode("utf-8"), FORM_DEFAULTS, FORM_CHOICES)
    except (persistence.DesignFileError, UnicodeDecodeError) as error:
        st.session_state["design_file_message"] = ("error", str(error))
        return
    st.session_state.update(FORM_DEFAULTS)
    st.session_state.update(fields)
    st.session_state.update({"gravel_retained": gravel, "sand_retained": sand})
    st.session_state["editor_version"] += 1
    note = f" Se ignoraron campos inválidos: {', '.join(skipped)}." if skipped else ""
    st.session_state["design_file_message"] = ("ok", f"Diseño «{uploaded.name}» cargado.{note}")


# ---------- BARRA LATERAL - SIDEBAR ----------

with st.sidebar:
    style.sidebar_brand("Diseño de mezclas de concreto de peso normal por el método ACI 211.1.")
    live_summary = st.container()   # se llena al final, cuando ya están todos los cálculos
    design_file_box = st.container()   # guardar / cargar diseño (también al final)
    history_box = st.container()       # historial de diseños en el navegador (también al final)
    st.divider()
    st.page_link("pages/comparar.py", label="Comparar dos diseños", icon=":material/compare_arrows:")
    st.page_link("pages/metodologia.py", label="Metodología y tablas de referencia", icon=":material/menu_book:")
    st.caption(f"Versión {__version__}")

# ---------- CABECERA - HERO ----------

with style.hero(
    "Diseño de mezclas de concreto de peso normal",
    "Calcula la dosificación por metro cúbico con el método ACI 211.1: granulometría, "
    "agua, relación a/c, cemento, agregados y corrección por humedad.",
    __version__,
    specs=[("Método", "ACI 211.1"), ("Ensayos", "INV-E-222 / 223"), ("Unidad", "1 m³ de concreto"),
           ("Salida", "Informe PDF · CSV")],
):
    col_example, col_clear, col_compare, col_method, _ = st.columns([1.3, 1.1, 1.1, 1.1, 0.8])
    col_example.button("Cargar datos de ejemplo", on_click=load_example, type="primary", width="stretch")
    col_clear.button("Limpiar formulario", on_click=clear_form, width="stretch")
    col_compare.page_link("pages/comparar.py", label="Comparar →", width="stretch")
    col_method.page_link("pages/metodologia.py", label="Metodología →", width="stretch")

mobile_summary = st.container(key="mobile-summary")   # resumen compacto, solo visible en móvil

# ---------- PESTAÑAS DEL FLUJO - FLOW TABS ----------

tab_materials, tab_gradation, tab_design, tab_results, tab_cylinders = st.tabs(
    FLOW_TABS, key="flow_tab", on_change="rerun", width="stretch"
)


def step_nav(previous=None, following=None, key=""):
    """Botones Anterior / Siguiente al pie de cada pestaña."""
    col_prev, _, col_next = st.columns([1, 2, 1])
    if previous:
        col_prev.button(f"← {previous.split(' · ')[1]}", key=f"prev_{key}", on_click=go_to, args=(previous,),
                        width="stretch")
    if following:
        col_next.button(f"Siguiente: {following.split(' · ')[1]} →", key=f"next_{key}", on_click=go_to,
                        args=(following,), type="primary", width="stretch")


def show_range_warnings(warnings):
    for warning in warnings:
        st.warning(warning.message, icon=":material/rule:")


# ---------- DATOS INICIALES - INITIAL DATA ----------

with tab_materials, style.section(1, "Datos iniciales", "Propiedades de laboratorio de los agregados y del cemento."):

    col_gravel, col_sand = st.columns(2)

    with col_gravel:
        st.subheader("Agregado grueso")
        st.number_input("Peso seco (g) · INV-E-223", min_value=0.0, step=1.0, key="gravel_dry")
        st.number_input("Peso húmedo (g) · INV-E-223", min_value=0.0, step=1.0, key="gravel_wet")
        st.number_input("Peso saturado y superficialmente seco, SSS (g) · INV-E-223", min_value=0.0, step=1.0, key="gravel_sss")
        st.number_input("MUC, masa unitaria compacta (kg/m³)", min_value=0.0, step=10.0, key="gravel_muc")
        st.number_input("Densidad aparente, dg (kg/m³)", min_value=0.0, step=10.0, key="gravel_dg")

    with col_sand:
        st.subheader("Agregado fino")
        st.number_input("Peso seco (g) · INV-E-222", min_value=0.0, step=1.0, key="sand_dry")
        st.number_input("Peso húmedo (g) · INV-E-222", min_value=0.0, step=1.0, key="sand_wet")
        st.number_input("Peso saturado y superficialmente seco, SSS (g) · INV-E-222", min_value=0.0, step=1.0, key="sand_sss")
        st.number_input("MF, módulo de finura", min_value=0.0, step=0.01, format="%.2f", key="sand_mf",
                        help="Valores típicos entre 2.3 y 3.1.")
        st.number_input("Densidad aparente, df (kg/m³)", min_value=0.0, step=10.0, key="sand_df")

    st.subheader("Cemento")
    cement_density = st.number_input("Densidad del cemento (kg/m³)", min_value=0.0, step=10.0, key="cement_density",
                                     help="Para cemento Portland suele estar alrededor de 3150 kg/m³.")

    # Revisión de rangos típicos (avisos, no bloquean el diseño)
    range_warnings = check_typical_ranges(
        {key: st.session_state[key]
         for key in ("sand_mf", "gravel_muc", "gravel_dg", "sand_df", "cement_density", "slump_cm")},
        LabSample(st.session_state.gravel_dry, st.session_state.gravel_wet, st.session_state.gravel_sss),
        LabSample(st.session_state.sand_dry, st.session_state.sand_wet, st.session_state.sand_sss),
    )
    material_warnings = [w for w in range_warnings if w.field != "slump_cm"]
    if material_warnings:
        st.subheader("Revisión de rangos típicos")
        show_range_warnings(material_warnings)
        st.caption("Son avisos, no errores: el diseño se calcula igual. Revisa digitación y unidades.")

    step_nav(following=TAB_GRADATION, key="materials")

state = st.session_state
materials_ok = min(state.gravel_dry, state.sand_dry, state.sand_mf, state.gravel_muc, state.gravel_dg,
                   state.sand_df, cement_density) > 0
gravel_sample = LabSample(state.gravel_dry, state.gravel_wet, state.gravel_sss)
sand_sample = LabSample(state.sand_dry, state.sand_wet, state.sand_sss)


# ---------- TMN - NMAS (NOMINAL MAXIMUM AGGREGATE SIZE) ----------


def show_gradation(title, initial_mass_label, initial_mass_key, base_table, editor_key):
    """Captura los pesos retenidos de un agregado y muestra su granulometría.

    Devuelve (tabla de porcentajes o None, tabla de pesos editada).
    """
    st.subheader(title)

    initial_mass = st.number_input(initial_mass_label, min_value=0.0, step=1.0, key=initial_mass_key)

    # Only the weight column is editable
    table_edited = st.data_editor(
        base_table,
        disabled=["Tamiz", "Abertura (mm)"],
        column_config={gradation.RETAINED_COLUMN: st.column_config.NumberColumn(min_value=0.0, format="%.2f")},
        hide_index=True,
        key=f"{editor_key}_{st.session_state.editor_version}",
    )

    percentages_table = gradation.compute_gradation(table_edited)

    if percentages_table is not None:
        total = gradation.total_retained(table_edited)
        st.dataframe(percentages_table.round(1), hide_index=True)

        if initial_mass > 0:
            difference = gradation.mass_difference_percent(initial_mass, total)
            text = f"Total retenido: {total:.1f} g | Diferencia vs. masa inicial: {difference:.2f} %"
            if gradation_difference_ok(difference):
                st.caption(text)
            else:
                st.warning(f"{text}. Supera el ±0.3 % admisible (INV-E-213): revisa los pesos o repite el tamizado.",
                           icon=":material/rule:")

        # Grading curve
        st.altair_chart(
            charts.gradation_chart(
                percentages_table,
                description=presentation.gradation_curve_alt(title, percentages_table),
            ),
            width="stretch",
        )
    else:
        st.info("Ingresa los pesos retenidos para ver los resultados.")

    return percentages_table, table_edited


tmn_mm = 0
gravel_percentages_table = sand_percentages_table = None
# Pesos retenidos actuales (para guardar el diseño); si no se muestran los editores, los guardados
gravel_retained_now, sand_retained_now = st.session_state.gravel_retained, st.session_state.sand_retained
with tab_gradation, style.section(2, "Tamaño máximo nominal (TMN)", "A partir de la granulometría del agregado grueso o del tipo de construcción."):

    tmn_mode = st.radio(
        "¿Cómo desea calcular el TMN?",
        [TMN_MODE_GRADATION, TMN_MODE_CONSTRUCTION],
        horizontal=True,
        key="tmn_mode",
    )

    if tmn_mode == TMN_MODE_GRADATION:
        col_gravel, col_sand = st.columns(2)

        with col_gravel:
            gravel_percentages_table, gravel_table = show_gradation(
                "Granulometría Agregado Grueso", "Masa inicial seca gravas (g)", "gravel_initial_mass",
                gradation.fill_retained(gradation.empty_gravel_table(), st.session_state.gravel_retained),
                "gravel_editor",
            )

        with col_sand:
            sand_percentages_table, sand_table = show_gradation(
                "Granulometría Agregado Fino", "Masa inicial seca finos (g)", "sand_initial_mass",
                gradation.fill_retained(gradation.empty_sand_table(), st.session_state.sand_retained),
                "sand_editor",
            )

        gravel_retained_now = gradation.retained_weights(gravel_table)
        sand_retained_now = gradation.retained_weights(sand_table)
        # Base de los editores = lo capturado, para no perderlo al visitar otra página
        st.session_state.gravel_retained, st.session_state.sand_retained = gravel_retained_now, sand_retained_now

        # ---------- RESULTADO TMN - TMN RESULT ----------

        st.subheader("TMN - Tamaño Máximo Nominal")

        if gravel_percentages_table is not None:
            tmn_result = gradation.find_tmn(gravel_percentages_table)

            if tmn_result.empty:
                st.warning("Ningún tamiz cumple: % retenido entre 5 y 10 % después del último con 100 % pasante.")
            else:
                tmn_sieve = tmn_result["Tamiz"].iloc[0]
                tmn_mm = float(tmn_result["Abertura (mm)"].iloc[0])

                style.readout("Tamaño máximo nominal (TMN)", tmn_sieve, f"{tmn_mm:g} mm",
                              note="Primer tamiz con 5 a 10 % retenido después del 100 % pasante.", accent=True)
                st.dataframe(tmn_result.round(1), hide_index=True)
        else:
            st.info("Ingresa la granulometría del agregado grueso para calcular el TMN.")
    else:

        st.subheader("Valores Recomendados de TMN según el tipo de construcción")
        st.table(presentation.tmn_construction_table_view(TMN_CONSTRUCTION_TYPE_TABLE))

        tmn_mm = st.selectbox(
            "TMN Elegido",
            list(STANDARD_SIEVES),
            format_func=lambda mm: presentation.format_standard_sieve(mm, STANDARD_SIEVES),
            key="tmn_construction",
        )

    step_nav(previous=TAB_MATERIALS, following=TAB_DESIGN, key="gradation")

NEED_TMN = "Define el TMN en la pestaña Granulometría para ver este resultado."

# ---------- PESTAÑA DISEÑO - DESIGN TAB ----------

with tab_design:

    # ---------- ASENTAMIENTO - SETTLEMENT ----------

    with style.section(3, "Asentamiento", "Selecciona el asentamiento según el tipo de estructura y la colocación."):
        st.table(presentation.settlement_table_view(SETTLEMENT_TABLE))

        slump_cm = st.number_input("Asentamiento elegido (cm)", min_value=0.0, max_value=15.0, step=0.1, key="slump_cm")

        slump_in = water.slump_cm_to_in(slump_cm)

        style.readout("Asentamiento de diseño", slump_cm, "cm",
                      note=f"Equivale a {slump_in:.2f} in", decimals=1)
        show_range_warnings([w for w in range_warnings if w.field == "slump_cm"])


    # ---------- CONTENIDO DE AIRE - AIR CONTENT ----------

    with style.section(4, "Contenido de aire", "Aire atrapado o aire total incluido según el grado de exposición."):

        air_mode = st.radio(
            "¿El concreto tiene aire incluido?",
            ["Si", "No"],
            horizontal=True,
            key="has_added_air",
        )
        has_added_air = air_mode == "Si"

        # With added air: total air by exposure. Without: trapped air.
        exposure_level = EXPOSURE_LEVELS[0]
        if has_added_air:
            exposure_level = st.radio(
                "Grado de exposición",
                EXPOSURE_LEVELS,
                horizontal=True,
                key="exposure_level",
            )
        percentage_column, air_result_label = air_column(has_added_air, exposure_level)

        st.subheader("Contenido aproximado de aire en el concreto para varios grados de exposición")

        st.dataframe(
            presentation.air_content_table_view(AIR_CONTENT_TABLE),
            width="stretch",
            hide_index=True
        )

        # Air always uses the TMN defined above (same value as the rest of the design)
        air = get_air_content(tmn_mm, percentage_column) if tmn_mm else None

        if air is None:
            st.info(NEED_TMN)
        else:
            decimals = 2 if air.exact else 3
            style.readout(
                f"{'Porcentaje' if air.exact else 'Porcentaje estimado'} de {air_result_label}",
                air.percentage, "%", decimals=decimals,
                note=(f"TMN = {tmn_mm:g} mm · {air.volume:.{decimals + 2}f} m³ aire/m³ ccto · "
                      + ("valor exacto de la tabla" if air.exact else "interpolación lineal en la tabla")),
            )

    # ---------- CANTIDAD DE AGUA - WATER CONTENT ----------

    with style.section(5, "Agua de mezcla", "Interpolada en la tabla ACI según asentamiento y TMN, o ingresada a mano."):

        water_table_selected = water.water_table(has_added_air)

        st.subheader("Agua de mezcla (kg/m³) según asentamiento y TMN")

        st.dataframe(
            presentation.water_table_view(water_table_selected, has_added_air),
            width="stretch",
            hide_index=True
        )

        # Water from the previously selected settlement and TMN
        water_interpolated = (water.get_water_content(slump_cm, tmn_mm, water_table_selected)
                              if tmn_mm else None)

        water_mode = st.radio(
            "Cantidad de agua de mezcla",
            [WATER_MODE_AUTO, WATER_MODE_MANUAL],
            horizontal=True,
            key="water_mode",
        )

        manual_water = None   # None = the design uses the table value
        water_ok = False

        if water_mode == WATER_MODE_AUTO:
            if not tmn_mm:
                st.info(NEED_TMN)
            elif water_interpolated is None:
                st.warning(
                    "No hay dato de agua para ese asentamiento y TMN (fuera del rango de la tabla). "
                    "Puedes cambiar a modo Manual para ingresarla."
                )
            else:
                water_ok = True
                style.readout("Agua de mezcla", water_interpolated, "kg/m³", decimals=1,
                              note=f"Asentamiento {slump_cm:g} cm · TMN {tmn_mm:g} mm")

        else:
            # Manual value, adjustable (starts at 180 kg/m³)
            manual_water = st.number_input("Agua de mezcla (kg/m³)", min_value=0.0, step=1.0, key="manual_water")
            if water_interpolated is not None:
                st.caption(f"Valor de la tabla para estos datos: {water_interpolated:.1f} kg/m³")
            water_ok = manual_water > 0
            style.readout("Agua de mezcla (manual)", manual_water, "kg/m³", decimals=1)

    # ---------- RELACION AGUA CEMENTO - WATER/CEMENT RATIO ----------

    with style.section(6, "Relación agua/cemento", "Según la resistencia a la compresión f'c especificada."):

        strength_unit = st.radio(
            "Unidades de resistencia",
            STRENGTH_UNITS,
            horizontal=True,
            key="strength_unit",
        )

        fc_strength = st.number_input(
            f"Resistencia a la compresión f'c ({strength_unit})",
            min_value=0.0,
            step=STRENGTH_STEPS[strength_unit],
            key="strength",
        )

        strength_table = water_cement_ratio_table(strength_unit)

        st.dataframe(
            strength_table,
            width="stretch",
            hide_index=True
        )

        water_cement_ratio = cement.get_water_cement_ratio(
            fc_strength,
            has_added_air,
            strength_table
        )

        if water_cement_ratio is None:
            if fc_strength > 0:
                st.warning("La resistencia está fuera del rango de la tabla, no se puede obtener la relación a/c.")
            else:
                st.info("Ingresa la resistencia f'c para obtener la relación a/c.")
        else:
            air_label = "con aire" if has_added_air else "sin aire"
            style.readout(f"Relación a/c ({air_label})", water_cement_ratio, decimals=3,
                          note=f"f'c = {fc_strength:g} {strength_unit}")

        # ---------- ADITIVOS Y ADICIONES - ADMIXTURES (core.admixtures) ----------

        for adm_key, adm_default in {
            "adm_chemical": admixtures.NONE, "adm_water_reduction": 0.0, "adm_dose": 0.0,
            "adm_addition": admixtures.NONE, "adm_replacement": 0.0,
        }.items():
            st.session_state.setdefault(adm_key, adm_default)

        with st.expander("Aditivos y adiciones (opcional)",
                         expanded=st.session_state.adm_chemical != admixtures.NONE
                         or st.session_state.adm_addition != admixtures.NONE):
            col_chem, col_add = st.columns(2)
            with col_chem:
                chemical = st.selectbox("Aditivo químico", list(admixtures.CHEMICAL_ADMIXTURES), key="adm_chemical")
                low, high = admixtures.CHEMICAL_ADMIXTURES[chemical]
                if chemical != admixtures.NONE:
                    st.number_input("Reducción de agua (%)", min_value=0.0, max_value=45.0, step=1.0,
                                    key="adm_water_reduction", help=f"Típico para este aditivo: {low} a {high} %.")
                    st.number_input("Dosis (% de la masa de cementante)", min_value=0.0, max_value=5.0, step=0.1,
                                    format="%.2f", key="adm_dose", help="Según la ficha técnica del fabricante.")
            with col_add:
                addition = st.selectbox("Adición mineral", list(admixtures.MINERAL_ADDITIONS), key="adm_addition")
                addition_density, (low, high) = admixtures.MINERAL_ADDITIONS[addition]
                if addition != admixtures.NONE:
                    st.number_input("Reemplazo de cemento (% en masa)", min_value=0.0, max_value=75.0, step=1.0,
                                    key="adm_replacement", help=f"Típico: {low} a {high} %.")
                    st.caption(f"Densidad usada: {addition_density:g} kg/m³")
            st.caption("El reductor baja el agua manteniendo la relación a/c, así que también baja el cemento. "
                       "Con adición, la a/c se toma como agua / (cemento + adición). Verifica con mezclas de prueba.")

        use_chemical = st.session_state.adm_chemical != admixtures.NONE
        use_addition = st.session_state.adm_addition != admixtures.NONE
        admixture_inputs = admixtures.AdmixtureInputs(
            water_reduction_pct=st.session_state.adm_water_reduction if use_chemical else 0.0,
            dose_pct=st.session_state.adm_dose if use_chemical else 0.0,
            addition_name=st.session_state.adm_addition,
            replacement_pct=st.session_state.adm_replacement if use_addition else 0.0,
            addition_density=admixtures.MINERAL_ADDITIONS[st.session_state.adm_addition][0],
        )

        step_nav(previous=TAB_GRADATION, following=TAB_RESULTS, key="design")


# ---------- DISEÑO COMPLETO - FULL DESIGN (core.mix_design) ----------

design_ok = bool(tmn_mm) and water_ok and water_cement_ratio is not None
result, design_error = None, None
st.session_state["current_design"] = None   # diseño A de la página Comparar

if materials_ok and design_ok:
    try:
        design_inputs = MixDesignInputs(
            slump_cm=slump_cm,
            tmn_mm=tmn_mm,
            has_added_air=has_added_air,
            exposure_level=exposure_level,
            water_content=manual_water,
            strength=fc_strength,
            strength_unit=strength_unit,
            cement_density=cement_density,
            sand_mf=state.sand_mf,
            gravel_muc=state.gravel_muc,
            gravel_dg=state.gravel_dg,
            sand_df=state.sand_df,
            gravel_sample=gravel_sample,
            sand_sample=sand_sample,
            admixtures=admixture_inputs,
        )
        result = design_mix(design_inputs)
        st.session_state["current_design"] = design_inputs
    except MixDesignError as error:
        design_error = str(error)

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

        if result.admixtures.active:
            a = result.admixtures
            rows = [("Agua de la tabla (sin aditivo)", result.table_water_content, "kg/m³", 1)]
            if a.water_reduction_pct:
                rows.append(("Reducción de agua", a.water_reduction_pct, "%", 1))
            rows.append(("Cementante total (cemento + adición)", result.cementitious_weight, "kg/m³", 0))
            if result.addition_weight:
                rows += [(f"{a.addition_name} ({a.replacement_pct:g} %)", result.addition_weight, "kg/m³", 1),
                         ("Volumen de adición", result.addition_vol, "m³/m³", 4)]
            if result.admixture_weight:
                rows += [(f"Aditivo químico ({a.dose_pct:g} % del cementante)", result.admixture_weight, "kg/m³", 2),
                         ("Aditivo por bulto de 50 kg de cemento",
                          result.admixture_weight / result.cement_weight * 50, "kg", 3)]
            style.spec_sheet("Aditivos y adiciones", rows, code="C-02")

    # ---------- CANTIDAD DE GRAVA - GRAVEL CONTENT ----------

    with style.section(8, "Agregado grueso", "Volumen y peso de grava con la relación b/b0 de la tabla ACI."):

        st.subheader("Relación b/b0 para diferentes módulos de finura MF de la arena")

        # st.dataframe (no st.table): con 13 columnas hace scroll en móvil y debe poder recorrerse con teclado.
        st.dataframe(COARSE_AGGREGATE_FACTOR_TABLE.rename(columns=str), hide_index=True)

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
        show_range_warnings(range_warnings)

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

        col_volume, col_waste, col_bag = st.columns(3)
        col_volume.number_input("Volumen de concreto (m³)", min_value=0.0, step=0.5, format="%.2f",
                                key="field_volume")
        col_waste.number_input("Desperdicio (%)", min_value=0.0, max_value=50.0, step=1.0, format="%.1f",
                               key="field_waste", help="Pérdidas típicas en obra: 3 a 10 %.")
        col_bag.selectbox("Bulto de cemento", BAG_SIZES_KG, format_func=lambda kg: f"{kg:g} kg", key="field_bag")

        batch = field_batch_from_result(result, state.field_volume, state.field_waste, state.field_bag)

        style.readout("Proporción en peso  cemento : arena : grava", batch.proportion_text(), accent=True,
                      note=(f"Agua / cemento = {batch.water_cement:.2f} (con el agua corregida) · "
                            f"{batch.bags_per_m3:.2f} bultos de {batch.bag_kg:g} kg por m³"))

        total_volume = batch.volume_m3 * (1 + batch.waste_pct / 100)
        st.subheader(f"Para {batch.volume_m3:g} m³ (+{batch.waste_pct:g} % de desperdicio = {total_volume:.2f} m³)")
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

        col_name, col_pdf = st.columns([2, 1], vertical_alignment="bottom")
        project_name = col_name.text_input("Nombre del proyecto u obra (opcional)", key="project_name",
                                           placeholder="Ej.: Edificio Los Pinos · placa piso 3")

        def make_pdf(inputs=design_inputs, result=result, gravel=gravel_percentages_table,
                     sand=sand_percentages_table, batch=batch, name=project_name):
            return build_report(inputs, result, gravel_gradation=gravel, sand_gradation=sand,
                                field=batch, project_name=name)

        col_pdf.download_button(
            label="Descargar informe (PDF)",
            data=make_pdf,
            file_name="informe_concrebasics.pdf",
            mime="application/pdf",
            width="stretch",
        )


# Precios de referencia editables (pesos colombianos, diciembre 2026); el usuario los ajusta a su zona.
BUDGET_DEFAULTS = {
    "price_cement_bag": 33000.0, "price_sand_m3": 90000.0, "price_gravel_m3": 100000.0,
    "price_water_m3": 6000.0, "price_currency": "$",
    "sand_loose_density": DEFAULT_SAND_LOOSE_DENSITY, "gravel_loose_density": DEFAULT_GRAVEL_LOOSE_DENSITY,
}
for budget_key, budget_default in BUDGET_DEFAULTS.items():
    st.session_state.setdefault(budget_key, budget_default)


def show_budget(result):
    """Sección 13: costo de materiales por m³ y para el volumen de la obra (core.budget)."""
    with style.section(13, "Presupuesto de materiales",
                       "Costo por m³ y total de la obra con los precios de tu zona."):
        state = st.session_state
        col_price_cement, col_price_sand, col_price_gravel, col_price_water = st.columns(4)
        col_price_cement.number_input(f"Cemento ($ por bulto de {state.field_bag:g} kg)", min_value=0.0, step=500.0,
                                key="price_cement_bag")
        col_price_sand.number_input("Arena ($ por m³ suelto)", min_value=0.0, step=1000.0, key="price_sand_m3")
        col_price_gravel.number_input("Grava ($ por m³ suelto)", min_value=0.0, step=1000.0, key="price_gravel_m3")
        col_price_water.number_input("Agua ($ por m³)", min_value=0.0, step=500.0, key="price_water_m3")

        with st.expander("Masas unitarias sueltas y moneda"):
            col_ls, col_lg, col_cur = st.columns(3)
            col_ls.number_input("Arena suelta (kg/m³)", min_value=1.0, step=10.0, key="sand_loose_density",
                                help="Para pasar los kg de arena húmeda a m³ de volqueta. Típico: 1400 a 1600.")
            col_lg.number_input("Grava suelta (kg/m³)", min_value=1.0, step=10.0, key="gravel_loose_density",
                                help="Típico: 1350 a 1550 kg/m³.")
            col_cur.text_input("Símbolo de moneda", max_chars=4, key="price_currency")

        prices = Prices(state.price_cement_bag, state.price_sand_m3, state.price_gravel_m3, state.price_water_m3,
                        state.field_bag, state.sand_loose_density, state.gravel_loose_density)
        budget = budget_from_result(result, prices, state.field_volume, state.field_waste)
        cur = state.price_currency

        col_m3, col_total = st.columns(2)
        with col_m3:
            style.readout("Costo de materiales por m³", f"{cur} {budget.cost_per_m3:,.0f}", accent=True)
        with col_total:
            style.readout(f"Total para {budget.volume_m3:g} m³ (+{budget.waste_pct:g} %)",
                          f"{cur} {budget.total_cost:,.0f}")

        rows = [{
            "Material": line.material,
            "Cantidad por m³": line.quantity_per_m3,
            "Unidad": line.unit,
            f"Precio unitario ({cur})": line.unit_price,
            f"Costo por m³ ({cur})": line.cost_per_m3,
            "Cantidad total": line.total_quantity,
            f"Costo total ({cur})": line.total_cost,
            "% del costo": budget.share(line.material) * 100,
        } for line in budget.lines]
        st.dataframe(rows, hide_index=True, width="stretch", column_config={
            "Cantidad por m³": st.column_config.NumberColumn(format="%.3f"),
            "Cantidad total": st.column_config.NumberColumn(format="%.2f"),
            f"Precio unitario ({cur})": st.column_config.NumberColumn(format="localized"),
            f"Costo por m³ ({cur})": st.column_config.NumberColumn(format="localized"),
            f"Costo total ({cur})": st.column_config.NumberColumn(format="localized"),
            "% del costo": st.column_config.ProgressColumn(format="%.0f %%", min_value=0, max_value=100),
        })
        st.caption("Solo materiales: no incluye mano de obra, equipo, transporte ni aditivos. El volumen y el "
                   "desperdicio son los de Cantidades para obra. Los precios iniciales son de referencia.")


def show_pending():
    """Qué falta para completar el diseño, con atajos a cada pestaña."""
    with style.section(7, "Resultados", "La dosificación aparece aquí cuando el diseño está completo."):
        if design_error:
            st.warning(f"{design_error} Revisa los datos para ver el resto del diseño.")
        pending = [
            (TAB_MATERIALS, "Completa los datos de laboratorio de los agregados y del cemento.", materials_ok),
            (TAB_GRADATION, "Define el tamaño máximo nominal (TMN).", bool(tmn_mm)),
            (TAB_DESIGN, "Define el agua de mezcla y una resistencia f'c dentro de la tabla.", design_ok),
        ]
        for tab, text, done in pending:
            col_text, col_go = st.columns([4, 1], vertical_alignment="center")
            col_text.markdown(f"{'✅' if done else '⬜'}  **{tab.split(' · ')[1]}:** {text}")
            if not done:
                col_go.button("Ir →", key=f"goto_{tab}", on_click=go_to, args=(tab,), width="stretch")
        st.caption("¿Solo quieres explorar? Pulsa **Cargar datos de ejemplo** en la cabecera.")


with tab_results:
    if result is not None:
        show_results(result)
        show_budget(result)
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


air_percentage = result.air_percentage if result else (air.percentage if air else None)
water_value = result.water_content if result else (
    manual_water if water_mode == WATER_MODE_MANUAL else water_interpolated)

field_batch = (field_batch_from_result(result, bag_kg=st.session_state.field_bag) if result else None)

with live_summary:
    style.live_summary(
        steps=[
            (TAB_MATERIALS, materials_ok),
            (TAB_GRADATION, bool(tmn_mm)),
            (TAB_DESIGN, design_ok),
            (TAB_RESULTS, result is not None),
        ],
        rows=[
            ("Asentamiento", f"{slump_cm:g} cm" if slump_cm else "—"),
            ("TMN", f"{tmn_mm:g} mm" if tmn_mm else "—"),
            ("Aire", _value(air_percentage, 2, "%")),
            ("Agua de mezcla", _value(water_value, 1, "kg/m³")),
            ("Relación a/c", _value(water_cement_ratio, 3)),
            ("Cemento", _value(result.cement_weight if result else None, 0, "kg/m³")),
            ("Grava húmeda", _value(result.correction.gravel.wet_weight_mix if result else None, 0, "kg/m³")),
            ("Arena húmeda", _value(result.correction.sand.wet_weight_mix if result else None, 0, "kg/m³")),
            ("Agua corregida", _value(result.correction.corrected_water if result else None, 1, "kg/m³")),
            ("Proporción", field_batch.proportion_text() if field_batch else "—"),
            ("Bultos por m³", _value(field_batch.bags_per_m3 if field_batch else None, 2)),
            ("Datos fuera de rango", str(len(range_warnings)) if range_warnings else "ninguno"),
        ],
    )

steps_done = sum([materials_ok, bool(tmn_mm), design_ok, result is not None])
with mobile_summary:
    style.mini_summary([
        ("Pasos listos", f"{steps_done} / 4"),
        ("Relación a/c", _value(water_cement_ratio, 3)),
        ("Cemento", _value(result.cement_weight if result else None, 0, "kg/m³")),
        ("Proporción", field_batch.proportion_text() if field_batch else "—"),
    ])

# ---------- GUARDAR / CARGAR DISEÑO - SAVE / LOAD (core.persistence) ----------

with design_file_box:
    st.markdown("**Archivo del diseño**")
    st.download_button(
        "Guardar diseño (JSON)",
        data=persistence.design_to_json({key: st.session_state[key] for key in FORM_DEFAULTS},
                                        gravel_retained_now, sand_retained_now),
        file_name=persistence.FILE_NAME,
        mime="application/json",
        width="stretch",
        help="Guarda los datos capturados para seguir después o compartir el diseño.",
    )
    st.file_uploader("Cargar diseño guardado", type=["json"], key="design_file", on_change=load_design_file)
    message = st.session_state.pop("design_file_message", None)
    if message:
        (st.success if message[0] == "ok" else st.error)(message[1])

# ---------- HISTORIAL DE DISEÑOS - DESIGN HISTORY (core.history + ui.history_store) ----------

# Foto del diseño visible, para que el botón Guardar la use en la siguiente ejecución
st.session_state["history_snapshot"] = {
    "design": persistence.design_to_json({key: st.session_state[key] for key in FORM_DEFAULTS},
                                         gravel_retained_now, sand_retained_now),
    "metrics": {} if result is None else {
        "Cemento (kg/m³)": result.cement_weight,
        "Relación a/c": result.water_cement_ratio,
    },
}
st.session_state.setdefault("history_name", "")
st.session_state.setdefault("history_nonce", 0)


def _queue_history(op):
    st.session_state["history_nonce"] += 1
    op["nonce"] = f"{op['kind']}-{st.session_state['history_nonce']}"
    st.session_state["history_op"] = op


def save_to_history():
    snapshot = st.session_state["history_snapshot"]
    entry = history.make_entry(st.session_state.history_name, snapshot["design"], snapshot["metrics"])
    _queue_history({"kind": "save", "entry": entry})
    st.session_state["history_name"] = ""
    st.toast(f"Guardado en el historial: {entry['name']}")


def load_from_history(entry):
    try:
        fields, gravel, sand, skipped = persistence.design_from_json(entry["design"], FORM_DEFAULTS, FORM_CHOICES)
    except persistence.DesignFileError as error:
        st.toast(f"No se pudo cargar: {error}")
        return
    st.session_state.update(FORM_DEFAULTS)
    st.session_state.update(fields)
    st.session_state.update({"gravel_retained": gravel, "sand_retained": sand})
    st.session_state["editor_version"] += 1
    note = " (se ignoraron campos inválidos)" if skipped else ""
    st.toast(f"Cargado: {entry['name']}{note}")


def delete_from_history(entry_id):
    _queue_history({"kind": "delete", "id": entry_id})


with history_box:
    st.markdown("**Historial de diseños**")
    raw_history = history_store.sync(st.session_state.pop("history_op", None),
                                     st.session_state.get("history_known_ids"))
    if raw_history is not None:
        st.session_state["history_known_ids"] = history.entry_ids(raw_history)
    entries = history.parse_entries(raw_history)
    st.text_input("Nombre del diseño", key="history_name", placeholder="Ej.: Losa 3 · f'c 28 MPa",
                  max_chars=history.NAME_MAX)
    st.button("Guardar en el historial", on_click=save_to_history, width="stretch",
              help="Se guarda solo en este navegador (localStorage), no en un servidor.")
    if not entries:
        st.caption("Aún no hay diseños guardados en este navegador.")
    for entry in entries:
        with st.container(border=True):
            cement_kg = entry["metrics"].get("Cemento (kg/m³)")
            detail = f" · {cement_kg:,.0f} kg/m³ de cemento" if cement_kg else ""
            # El nombre viene del navegador: se escapa para que no se interprete como Markdown
            safe_name = re.sub(r"([\\`*_{}\[\]()#+\-.!|<>~$:])", r"\\\1", entry["name"])
            st.markdown(f"**{safe_name}**  \n{entry['saved_at']}{detail}")
            col_load, col_delete = st.columns(2)
            col_load.button("Cargar", key=f"hist_load_{entry['id']}", on_click=load_from_history, args=(entry,),
                            width="stretch")
            col_delete.button("Borrar", key=f"hist_del_{entry['id']}", on_click=delete_from_history,
                              args=(entry["id"],), help="Borrar del historial", width="stretch")

# Tras un botón Anterior / Siguiente, sube hasta la barra de pestañas
if st.session_state.pop("scroll_to_tabs", False):
    style.scroll_to_tabs()

# ---------- PIE DE PAGINA - FOOTER ----------

style.footer(__version__)
