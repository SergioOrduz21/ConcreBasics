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
from core.i18n import LANGUAGES, translate
from ui import charts, history_store, state as form_state, style
from ui.i18n import current as current_language, formatter, init_language, language_selector, t, tf

init_language()
label_for = formatter()   # muestra las opciones en el idioma actual (el valor guardado sigue en español)
st.set_page_config(
    page_title=t("ConcreBasics · Diseño de mezclas ACI"),
    page_icon="🏗️",
    layout="wide",
    menu_items={
        "About": f"**ConcreBasics v{__version__}** · " + t("Diseño de mezclas de concreto por el método ACI 211.1."),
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
form_state.register_form_keys([*FORM_DEFAULTS, "flow_tab", "lang"])   # para conservarlos al cambiar de página


def go_to(tab):
    """Cambia de pestaña desde un botón (st.tabs con key guarda la pestaña activa)."""
    st.session_state["flow_tab"] = t(tab)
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
        st.session_state["design_file_message"] = ("error", t(str(error)))
        return
    st.session_state.update(FORM_DEFAULTS)
    st.session_state.update(fields)
    st.session_state.update({"gravel_retained": gravel, "sand_retained": sand})
    st.session_state["editor_version"] += 1
    note = t(" Se ignoraron campos inválidos: {fields}.", fields=", ".join(skipped)) if skipped else ""
    st.session_state["design_file_message"] = ("ok", t("Diseño «{name}» cargado.", name=uploaded.name) + note)


# ---------- BARRA LATERAL - SIDEBAR ----------

with st.sidebar:
    style.sidebar_brand(t("Diseño de mezclas de concreto de peso normal por el método ACI 211.1."))
    language_selector()
    live_summary = st.container()   # se llena al final, cuando ya están todos los cálculos
    design_file_box = st.container()   # guardar / cargar diseño (también al final)
    history_box = st.container()       # historial de diseños en el navegador (también al final)
    st.divider()
    st.page_link("pages/comparar.py", label=t("Comparar dos diseños"), icon=":material/compare_arrows:")
    st.page_link("pages/metodologia.py", label=t("Metodología y tablas de referencia"), icon=":material/menu_book:")
    st.caption(t("Versión {version}", version=__version__))

# ---------- CABECERA - HERO ----------

with style.hero(
    t("Diseño de mezclas de concreto de peso normal"),
    t("Calcula la dosificación por metro cúbico con el método ACI 211.1: granulometría, "
      "agua, relación a/c, cemento, agregados y corrección por humedad."),
    __version__,
    specs=[(t("Método"), "ACI 211.1"), (t("Ensayos"), t("INV-E-222 / 223")), (t("Unidad"), t("1 m³ de concreto")),
           (t("Salida"), t("Informe PDF · CSV"))],
    eyebrow=t("Diseño de mezclas · Concreto de peso normal"),
):
    col_example, col_clear, col_compare, col_method, _ = st.columns([1.3, 1.1, 1.1, 1.1, 0.8])
    col_example.button(t("Cargar datos de ejemplo"), on_click=load_example, type="primary", width="stretch")
    col_clear.button(t("Limpiar formulario"), on_click=clear_form, width="stretch")
    col_compare.page_link("pages/comparar.py", label=t("Comparar →"), width="stretch")
    col_method.page_link("pages/metodologia.py", label=t("Metodología →"), width="stretch")

mobile_summary = st.container(key="mobile-summary")   # resumen compacto, solo visible en móvil

# ---------- PESTAÑAS DEL FLUJO - FLOW TABS ----------

# La pestaña activa se guarda por su etiqueta: si cambió el idioma, se busca la misma pestaña en el nuevo
tab_labels = [t(tab) for tab in FLOW_TABS]
if st.session_state.flow_tab not in tab_labels:
    known = {translate(tab, lang): index for lang in LANGUAGES for index, tab in enumerate(FLOW_TABS)}
    st.session_state.flow_tab = tab_labels[known.get(st.session_state.flow_tab, 0)]

tab_materials, tab_gradation, tab_design, tab_results, tab_cylinders = st.tabs(
    tab_labels, key="flow_tab", on_change="rerun", width="stretch"
)


def step_nav(previous=None, following=None, key=""):
    """Botones Anterior / Siguiente al pie de cada pestaña."""
    col_prev, _, col_next = st.columns([1, 2, 1])
    if previous:
        col_prev.button(f"← {t(previous).split(' · ')[1]}", key=f"prev_{key}", on_click=go_to, args=(previous,),
                        width="stretch")
    if following:
        col_next.button(t("Siguiente: {step} →", step=t(following).split(" · ")[1]), key=f"next_{key}", on_click=go_to,
                        args=(following,), type="primary", width="stretch")


def show_range_warnings(warnings):
    for warning in warnings:
        st.warning(warning.message_in(current_language()), icon=":material/rule:")


# ---------- DATOS INICIALES - INITIAL DATA ----------

with tab_materials, style.section(1, t("Datos iniciales"), t("Propiedades de laboratorio de los agregados y del cemento.")):

    col_gravel, col_sand = st.columns(2)

    with col_gravel:
        st.subheader(t("Agregado grueso"))
        st.number_input(t("Peso seco (g) · INV-E-223"), min_value=0.0, step=1.0, key="gravel_dry")
        st.number_input(t("Peso húmedo (g) · INV-E-223"), min_value=0.0, step=1.0, key="gravel_wet")
        st.number_input(t("Peso saturado y superficialmente seco, SSS (g) · INV-E-223"), min_value=0.0, step=1.0, key="gravel_sss")
        st.number_input(t("MUC, masa unitaria compacta (kg/m³)"), min_value=0.0, step=10.0, key="gravel_muc")
        st.number_input(t("Densidad aparente, dg (kg/m³)"), min_value=0.0, step=10.0, key="gravel_dg")

    with col_sand:
        st.subheader(t("Agregado fino"))
        st.number_input(t("Peso seco (g) · INV-E-222"), min_value=0.0, step=1.0, key="sand_dry")
        st.number_input(t("Peso húmedo (g) · INV-E-222"), min_value=0.0, step=1.0, key="sand_wet")
        st.number_input(t("Peso saturado y superficialmente seco, SSS (g) · INV-E-222"), min_value=0.0, step=1.0, key="sand_sss")
        st.number_input(t("MF, módulo de finura"), min_value=0.0, step=0.01, format="%.2f", key="sand_mf",
                        help=t("Valores típicos entre 2.3 y 3.1."))
        st.number_input(t("Densidad aparente, df (kg/m³)"), min_value=0.0, step=10.0, key="sand_df")

    st.subheader(t("Cemento"))
    cement_density = st.number_input(t("Densidad del cemento (kg/m³)"), min_value=0.0, step=10.0, key="cement_density",
                                     help=t("Para cemento Portland suele estar alrededor de 3150 kg/m³."))

    # Revisión de rangos típicos (avisos, no bloquean el diseño)
    range_warnings = check_typical_ranges(
        {key: st.session_state[key]
         for key in ("sand_mf", "gravel_muc", "gravel_dg", "sand_df", "cement_density", "slump_cm")},
        LabSample(st.session_state.gravel_dry, st.session_state.gravel_wet, st.session_state.gravel_sss),
        LabSample(st.session_state.sand_dry, st.session_state.sand_wet, st.session_state.sand_sss),
    )
    material_warnings = [w for w in range_warnings if w.field != "slump_cm"]
    if material_warnings:
        st.subheader(t("Revisión de rangos típicos"))
        show_range_warnings(material_warnings)
        st.caption(t("Son avisos, no errores: el diseño se calcula igual. Revisa digitación y unidades."))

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
        column_config={
            "Tamiz": st.column_config.TextColumn(t("Tamiz")),
            "Abertura (mm)": st.column_config.NumberColumn(t("Abertura (mm)")),
            gradation.RETAINED_COLUMN: st.column_config.NumberColumn(t(gradation.RETAINED_COLUMN), min_value=0.0,
                                                                     format="%.2f"),
        },
        hide_index=True,
        key=f"{editor_key}_{st.session_state.editor_version}",
    )

    percentages_table = gradation.compute_gradation(table_edited)

    if percentages_table is not None:
        total = gradation.total_retained(table_edited)
        st.dataframe(tf(percentages_table.round(1)), hide_index=True)

        if initial_mass > 0:
            difference = gradation.mass_difference_percent(initial_mass, total)
            text = t("Total retenido: {total} g | Diferencia vs. masa inicial: {difference} %",
                     total=f"{total:.1f}", difference=f"{difference:.2f}")
            if gradation_difference_ok(difference):
                st.caption(text)
            else:
                st.warning(text + t(". Supera el ±0.3 % admisible (INV-E-213): revisa los pesos o repite el tamizado."),
                           icon=":material/rule:")

        # Grading curve
        st.altair_chart(
            charts.gradation_chart(
                percentages_table,
                description=t(presentation.gradation_curve_alt(title, percentages_table)),
            ),
            width="stretch",
        )
    else:
        st.info(t("Ingresa los pesos retenidos para ver los resultados."))

    return percentages_table, table_edited


tmn_mm = 0
gravel_percentages_table = sand_percentages_table = None
# Pesos retenidos actuales (para guardar el diseño); si no se muestran los editores, los guardados
gravel_retained_now, sand_retained_now = st.session_state.gravel_retained, st.session_state.sand_retained
with tab_gradation, style.section(2, t("Tamaño máximo nominal (TMN)"), t("A partir de la granulometría del agregado grueso o del tipo de construcción.")):

    tmn_mode = st.radio(
        t("¿Cómo desea calcular el TMN?"),
        [TMN_MODE_GRADATION, TMN_MODE_CONSTRUCTION],
        format_func=label_for,
        horizontal=True,
        key="tmn_mode",
    )

    if tmn_mode == TMN_MODE_GRADATION:
        col_gravel, col_sand = st.columns(2)

        with col_gravel:
            gravel_percentages_table, gravel_table = show_gradation(
                t("Granulometría Agregado Grueso"), t("Masa inicial seca gravas (g)"), "gravel_initial_mass",
                gradation.fill_retained(gradation.empty_gravel_table(), st.session_state.gravel_retained),
                "gravel_editor",
            )

        with col_sand:
            sand_percentages_table, sand_table = show_gradation(
                t("Granulometría Agregado Fino"), t("Masa inicial seca finos (g)"), "sand_initial_mass",
                gradation.fill_retained(gradation.empty_sand_table(), st.session_state.sand_retained),
                "sand_editor",
            )

        gravel_retained_now = gradation.retained_weights(gravel_table)
        sand_retained_now = gradation.retained_weights(sand_table)
        # Base de los editores = lo capturado, para no perderlo al visitar otra página
        st.session_state.gravel_retained, st.session_state.sand_retained = gravel_retained_now, sand_retained_now

        # ---------- RESULTADO TMN - TMN RESULT ----------

        st.subheader(t("TMN - Tamaño Máximo Nominal"))

        if gravel_percentages_table is not None:
            tmn_result = gradation.find_tmn(gravel_percentages_table)

            if tmn_result.empty:
                st.warning(t("Ningún tamiz cumple: % retenido entre 5 y 10 % después del último con 100 % pasante."))
            else:
                tmn_sieve = tmn_result["Tamiz"].iloc[0]
                tmn_mm = float(tmn_result["Abertura (mm)"].iloc[0])

                style.readout(t("Tamaño máximo nominal (TMN)"), tmn_sieve, f"{tmn_mm:g} mm",
                              note=t("Primer tamiz con 5 a 10 % retenido después del 100 % pasante."), accent=True)
                st.dataframe(tf(tmn_result.round(1)), hide_index=True)
        else:
            st.info(t("Ingresa la granulometría del agregado grueso para calcular el TMN."))
    else:

        st.subheader(t("Valores Recomendados de TMN según el tipo de construcción"))
        st.table(tf(presentation.tmn_construction_table_view(TMN_CONSTRUCTION_TYPE_TABLE)))

        tmn_mm = st.selectbox(
            t("TMN Elegido"),
            list(STANDARD_SIEVES),
            format_func=lambda mm: presentation.format_standard_sieve(mm, STANDARD_SIEVES),
            key="tmn_construction",
        )

    step_nav(previous=TAB_MATERIALS, following=TAB_DESIGN, key="gradation")

NEED_TMN = t("Define el TMN en la pestaña Granulometría para ver este resultado.")

# ---------- PESTAÑA DISEÑO - DESIGN TAB ----------

with tab_design:

    # ---------- ASENTAMIENTO - SETTLEMENT ----------

    with style.section(3, t("Asentamiento"), t("Selecciona el asentamiento según el tipo de estructura y la colocación.")):
        st.table(tf(presentation.settlement_table_view(SETTLEMENT_TABLE)))

        slump_cm = st.number_input(t("Asentamiento elegido (cm)"), min_value=0.0, max_value=15.0, step=0.1, key="slump_cm")

        slump_in = water.slump_cm_to_in(slump_cm)

        style.readout(t("Asentamiento de diseño"), slump_cm, "cm",
                      note=t("Equivale a {inches} in", inches=f"{slump_in:.2f}"), decimals=1)
        show_range_warnings([w for w in range_warnings if w.field == "slump_cm"])


    # ---------- CONTENIDO DE AIRE - AIR CONTENT ----------

    with style.section(4, t("Contenido de aire"), t("Aire atrapado o aire total incluido según el grado de exposición.")):

        air_mode = st.radio(
            t("¿El concreto tiene aire incluido?"),
            ["Si", "No"],
            format_func=label_for,
            horizontal=True,
            key="has_added_air",
        )
        has_added_air = air_mode == "Si"

        # With added air: total air by exposure. Without: trapped air.
        exposure_level = EXPOSURE_LEVELS[0]
        if has_added_air:
            exposure_level = st.radio(
                t("Grado de exposición"),
                EXPOSURE_LEVELS,
                format_func=label_for,
                horizontal=True,
                key="exposure_level",
            )
        percentage_column, air_result_label = air_column(has_added_air, exposure_level)

        st.subheader(t("Contenido aproximado de aire en el concreto para varios grados de exposición"))

        st.dataframe(
            tf(presentation.air_content_table_view(AIR_CONTENT_TABLE)),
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
                t("Porcentaje de {label}" if air.exact else "Porcentaje estimado de {label}",
                  label=t(air_result_label)),
                air.percentage, "%", decimals=decimals,
                note=(t("TMN = {tmn} mm · {volume} m³ aire/m³ ccto · ", tmn=f"{tmn_mm:g}",
                        volume=f"{air.volume:.{decimals + 2}f}")
                      + t("valor exacto de la tabla" if air.exact else "interpolación lineal en la tabla")),
            )

    # ---------- CANTIDAD DE AGUA - WATER CONTENT ----------

    with style.section(5, t("Agua de mezcla"), t("Interpolada en la tabla ACI según asentamiento y TMN, o ingresada a mano.")):

        water_table_selected = water.water_table(has_added_air)

        st.subheader(t("Agua de mezcla (kg/m³) según asentamiento y TMN"))

        st.dataframe(
            tf(presentation.water_table_view(water_table_selected, has_added_air)),
            width="stretch",
            hide_index=True
        )

        # Water from the previously selected settlement and TMN
        water_interpolated = (water.get_water_content(slump_cm, tmn_mm, water_table_selected)
                              if tmn_mm else None)

        water_mode = st.radio(
            t("Cantidad de agua de mezcla"),
            [WATER_MODE_AUTO, WATER_MODE_MANUAL],
            format_func=label_for,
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
                    t("No hay dato de agua para ese asentamiento y TMN (fuera del rango de la tabla). "
                    "Puedes cambiar a modo Manual para ingresarla.")
                )
            else:
                water_ok = True
                style.readout(t("Agua de mezcla"), water_interpolated, "kg/m³", decimals=1,
                              note=t("Asentamiento {slump} cm · TMN {tmn} mm", slump=f"{slump_cm:g}", tmn=f"{tmn_mm:g}"))

        else:
            # Manual value, adjustable (starts at 180 kg/m³)
            manual_water = st.number_input(t("Agua de mezcla (kg/m³)"), min_value=0.0, step=1.0, key="manual_water")
            if water_interpolated is not None:
                st.caption(t("Valor de la tabla para estos datos: {water} kg/m³", water=f"{water_interpolated:.1f}"))
            water_ok = manual_water > 0
            style.readout(t("Agua de mezcla (manual)"), manual_water, "kg/m³", decimals=1)

    # ---------- RELACION AGUA CEMENTO - WATER/CEMENT RATIO ----------

    with style.section(6, t("Relación agua/cemento"), t("Según la resistencia a la compresión f'c especificada.")):

        strength_unit = st.radio(
            t("Unidades de resistencia"),
            STRENGTH_UNITS,
            horizontal=True,
            key="strength_unit",
        )

        fc_strength = st.number_input(
            t("Resistencia a la compresión f'c ({unit})", unit=strength_unit),
            min_value=0.0,
            step=STRENGTH_STEPS[strength_unit],
            key="strength",
        )

        strength_table = water_cement_ratio_table(strength_unit)

        st.dataframe(
            tf(strength_table),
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
                st.warning(t("La resistencia está fuera del rango de la tabla, no se puede obtener la relación a/c."))
            else:
                st.info(t("Ingresa la resistencia f'c para obtener la relación a/c."))
        else:
            air_label = "con aire" if has_added_air else "sin aire"
            style.readout(t("Relación a/c ({label})", label=t(air_label)), water_cement_ratio, decimals=3,
                          note=f"f'c = {fc_strength:g} {strength_unit}")

        # ---------- ADITIVOS Y ADICIONES - ADMIXTURES (core.admixtures) ----------

        for adm_key, adm_default in {
            "adm_chemical": admixtures.NONE, "adm_water_reduction": 0.0, "adm_dose": 0.0,
            "adm_addition": admixtures.NONE, "adm_replacement": 0.0,
        }.items():
            st.session_state.setdefault(adm_key, adm_default)

        with st.expander(t("Aditivos y adiciones (opcional)"),
                         expanded=st.session_state.adm_chemical != admixtures.NONE
                         or st.session_state.adm_addition != admixtures.NONE):
            col_chem, col_add = st.columns(2)
            with col_chem:
                chemical = st.selectbox(t("Aditivo químico"), list(admixtures.CHEMICAL_ADMIXTURES),
                                        format_func=label_for, key="adm_chemical")
                low, high = admixtures.CHEMICAL_ADMIXTURES[chemical]
                if chemical != admixtures.NONE:
                    st.number_input(t("Reducción de agua (%)"), min_value=0.0, max_value=45.0, step=1.0,
                                    key="adm_water_reduction",
                                    help=t("Típico para este aditivo: {low} a {high} %.", low=low, high=high))
                    st.number_input(t("Dosis (% de la masa de cementante)"), min_value=0.0, max_value=5.0, step=0.1,
                                    format="%.2f", key="adm_dose", help=t("Según la ficha técnica del fabricante."))
            with col_add:
                addition = st.selectbox(t("Adición mineral"), list(admixtures.MINERAL_ADDITIONS),
                                        format_func=label_for, key="adm_addition")
                addition_density, (low, high) = admixtures.MINERAL_ADDITIONS[addition]
                if addition != admixtures.NONE:
                    st.number_input(t("Reemplazo de cemento (% en masa)"), min_value=0.0, max_value=75.0, step=1.0,
                                    key="adm_replacement",
                                    help=t("Típico: {low} a {high} %.", low=low, high=high))
                    st.caption(t("Densidad usada: {density} kg/m³", density=f"{addition_density:g}"))
            st.caption(t("El reductor baja el agua manteniendo la relación a/c, así que también baja el cemento. "
                       "Con adición, la a/c se toma como agua / (cemento + adición). Verifica con mezclas de prueba."))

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

    with style.section(7, t("Cemento"), t("Contenido de cemento a partir del agua y la relación a/c.")):

        st.write(t("Cemento = agua de mezcla ÷ relación a/c; su volumen = peso ÷ densidad del cemento."))
        style.spec_sheet(t("Contenido de cemento"), [
            (t("Agua de mezcla"), result.water_content, "kg/m³", 1),
            (t("Relación agua/cemento"), result.water_cement_ratio, "", 3),
            (t("Cemento necesario"), result.cement_weight, "kg/m³", 0),
            (t("Volumen de cemento"), result.cement_vol, "m³/m³", 4),
        ], code="C-01")

        if result.admixtures.active:
            a = result.admixtures
            rows = [(t("Agua de la tabla (sin aditivo)"), result.table_water_content, "kg/m³", 1)]
            if a.water_reduction_pct:
                rows.append((t("Reducción de agua"), a.water_reduction_pct, "%", 1))
            rows.append((t("Cementante total (cemento + adición)"), result.cementitious_weight, "kg/m³", 0))
            if result.addition_weight:
                rows += [(f"{t(a.addition_name)} ({a.replacement_pct:g} %)", result.addition_weight, "kg/m³", 1),
                         (t("Volumen de adición"), result.addition_vol, "m³/m³", 4)]
            if result.admixture_weight:
                rows += [(t("Aditivo químico ({dose} % del cementante)", dose=f"{a.dose_pct:g}"),
                          result.admixture_weight, "kg/m³", 2),
                         (t("Aditivo por bulto de 50 kg de cemento"),
                          result.admixture_weight / result.cement_weight * 50, "kg", 3)]
            style.spec_sheet(t("Aditivos y adiciones"), rows, code="C-02")

    # ---------- CANTIDAD DE GRAVA - GRAVEL CONTENT ----------

    with style.section(8, t("Agregado grueso"), t("Volumen y peso de grava con la relación b/b0 de la tabla ACI.")):

        st.subheader(t("Relación b/b0 para diferentes módulos de finura MF de la arena"))

        # st.dataframe (no st.table): con 13 columnas hace scroll en móvil y debe poder recorrerse con teclado.
        st.dataframe(tf(COARSE_AGGREGATE_FACTOR_TABLE.rename(columns=str)), hide_index=True)

        style.spec_sheet(t("Agregado grueso"), [
            (t("Relación b/b0 (tabla)"), result.coarse_factor, "", 3),
            (t("b0 = MUC / dg"), result.b0, "", 4),
            (t("Volumen  b = (b/b0)·b0"), result.gravel_vol, "m³/m³", 4),
            (t("Peso  W = b·dg"), result.gravel_weight, "kg/m³", 0),
        ], code="G-01")

    # ---------- CANTIDAD DE ARENA - SAND CONTENT ----------

    with style.section(9, t("Agregado fino"), t("Volumen restante hasta completar 1 m³ de concreto.")):

        st.write(t("El volumen de agregado fino es la diferencia entre 1 m³ y la suma de los demás volúmenes del diseño."))
        style.spec_sheet(t("Agregado fino"), [
            (t("Volumen de agregado fino"), result.sand_vol, "m³/m³", 4),
            (t("Peso de agregado fino"), result.sand_weight, "kg/m³", 0),
        ], code="F-01")

    # ---------- CORRECCION POR HUMEDAD - MOISTURE ADJUSTMENT ----------

    with style.section(10, t("Corrección por humedad y dosificación final"), t("Ajuste del agua y de los pesos por la humedad y absorción de los agregados.")):

        for message in result.warnings:
            st.warning(t(message))
        show_range_warnings(range_warnings)

        correction = result.correction

        st.subheader(t("Corrección por humedad de los agregados"))

        col1, col2 = st.columns(2)

        for column, title, aggregate in (
            (col1, t("Agregado grueso"), correction.gravel),
            (col2, t("Agregado fino"), correction.sand),
        ):
            with column:
                style.spec_sheet(title, [
                    (t("Humedad"), aggregate.moisture * 100, "%", 2),
                    (t("Absorción"), aggregate.absorption * 100, "%", 2),
                    (t("Peso húmedo de diseño"), aggregate.wet_weight_mix, "kg/m³", 2),
                    (t("Corrección de agua"), f"{aggregate.water_correction:+.2f}", "kg/m³", 2),
                ], code="H-01" if aggregate is correction.gravel else "H-02")

        style.readout(t("Corrección total de agua"), f"{correction.total_water_correction:+.2f}", "kg/m³")

        # ---------- DOSIFICACION FINAL - FINAL BATCHING ----------

        st.subheader(t("Dosificación final corregida"))

        style.stat_grid([
            ("01", t("Cemento"), result.cement_weight, "kg/m³", 2),
            ("02", t("Grava húmeda"), correction.gravel.wet_weight_mix, "kg/m³", 2),
            ("03", t("Arena húmeda"), correction.sand.wet_weight_mix, "kg/m³", 2),
            ("04", t("Agua corregida"), correction.corrected_water, "kg/m³", 2),
        ])

        st.caption(
            t("Las masas húmedas son las cantidades de agregado que "
            "se deben dosificar. El agua corregida es la cantidad "
            "que se añade, considerando el agua aportada o absorbida "
            "por los agregados.")
        )

        # ---------- TABLA RESUMEN - SUMMARY TABLE ----------

        st.subheader(t("Tabla resumen de dosificación por 1 m³"))

        st.dataframe(
            tf(result.summary),
            width="stretch",
            hide_index=True,
            column_config={
                t(column): st.column_config.NumberColumn(format="%.4f" if "Volumen" in column else "%.2f")
                for column in result.summary.columns if column != "Material"
            },
        )

        st.download_button(
            label=t("Descargar tabla de dosificación (CSV)"),
            data=summary_to_csv(tf(result.summary)),
            file_name=CSV_FILE_NAME,
            mime="text/csv"
        )

    # ---------- CANTIDADES PARA OBRA - FIELD QUANTITIES (core.field) ----------

    with style.section(11, t("Cantidades para obra"),
                       t("Proporción en peso, bultos de cemento y lo que hay que pedir para el volumen a vaciar.")):

        col_volume, col_waste, col_bag = st.columns(3)
        col_volume.number_input(t("Volumen de concreto (m³)"), min_value=0.0, step=0.5, format="%.2f",
                                key="field_volume")
        col_waste.number_input(t("Desperdicio (%)"), min_value=0.0, max_value=50.0, step=1.0, format="%.1f",
                               key="field_waste", help=t("Pérdidas típicas en obra: 3 a 10 %."))
        col_bag.selectbox(t("Bulto de cemento"), BAG_SIZES_KG, format_func=lambda kg: f"{kg:g} kg", key="field_bag")

        batch = field_batch_from_result(result, state.field_volume, state.field_waste, state.field_bag)

        style.readout(t("Proporción en peso  cemento : arena : grava"), batch.proportion_text(), accent=True,
                      note=t("Agua / cemento = {wc} (con el agua corregida) · {bags} bultos de {bag} kg por m³",
                             wc=f"{batch.water_cement:.2f}", bags=f"{batch.bags_per_m3:.2f}", bag=f"{batch.bag_kg:g}"))

        total_volume = batch.volume_m3 * (1 + batch.waste_pct / 100)
        st.subheader(t("Para {volume} m³ (+{waste} % de desperdicio = {total} m³)", volume=f"{batch.volume_m3:g}",
                       waste=f"{batch.waste_pct:g}", total=f"{total_volume:.2f}"))
        style.stat_grid([
            ("01", t("Cemento (bultos)"), batch.cement_bags, f"{batch.cement_kg:,.0f} kg", 1),
            ("02", t("Arena húmeda"), batch.sand_kg, "kg", 0),
            ("03", t("Grava húmeda"), batch.gravel_kg, "kg", 0),
            ("04", t("Agua"), batch.water_l, t("litros"), 0),
        ])
        st.caption(t("Pide {bags} bultos de cemento (redondeado hacia arriba).", bags=math.ceil(batch.cement_bags)))

        style.spec_sheet(t("Por cada bulto de {bag} kg de cemento", bag=f"{batch.bag_kg:g}"), [
            (t("Cemento"), batch.bag_kg, "kg", 1),
            (t("Arena húmeda"), batch.sand_per_bag_kg, "kg", 1),
            (t("Grava húmeda"), batch.gravel_per_bag_kg, "kg", 1),
            (t("Agua"), batch.water_per_bag_l, t("litros"), 1),
        ], code="OB-01")
        st.caption(t("Las cantidades son en peso, con los agregados en su humedad actual. Si la humedad de la "
                   "arena o la grava cambia en obra, vuelve a medirla y actualiza los datos de laboratorio."))

    # ---------- INFORME PDF - PDF REPORT (core.report) ----------

    with style.section(12, t("Informe en PDF"),
                       t("Datos de entrada, curvas granulométricas, pasos del diseño, dosificación y cantidades para obra.")):

        col_name, col_pdf = st.columns([2, 1], vertical_alignment="bottom")
        project_name = col_name.text_input(t("Nombre del proyecto u obra (opcional)"), key="project_name",
                                           placeholder=t("Ej.: Edificio Los Pinos · placa piso 3"))

        def make_pdf(inputs=design_inputs, result=result, gravel=gravel_percentages_table,
                     sand=sand_percentages_table, batch=batch, name=project_name, lang=current_language()):
            return build_report(inputs, result, gravel_gradation=gravel, sand_gradation=sand,
                                field=batch, project_name=name, lang=lang)

        col_pdf.download_button(
            label=t("Descargar informe (PDF)"),
            data=make_pdf,
            file_name=t("informe_concrebasics.pdf"),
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
    with style.section(13, t("Presupuesto de materiales"),
                       t("Costo por m³ y total de la obra con los precios de tu zona.")):
        state = st.session_state
        col_price_cement, col_price_sand, col_price_gravel, col_price_water = st.columns(4)
        col_price_cement.number_input(t("Cemento ($ por bulto de {bag} kg)", bag=f"{state.field_bag:g}"), min_value=0.0, step=500.0,
                                key="price_cement_bag")
        col_price_sand.number_input(t("Arena ($ por m³ suelto)"), min_value=0.0, step=1000.0, key="price_sand_m3")
        col_price_gravel.number_input(t("Grava ($ por m³ suelto)"), min_value=0.0, step=1000.0, key="price_gravel_m3")
        col_price_water.number_input(t("Agua ($ por m³)"), min_value=0.0, step=500.0, key="price_water_m3")

        with st.expander(t("Masas unitarias sueltas y moneda")):
            col_ls, col_lg, col_cur = st.columns(3)
            col_ls.number_input(t("Arena suelta (kg/m³)"), min_value=1.0, step=10.0, key="sand_loose_density",
                                help=t("Para pasar los kg de arena húmeda a m³ de volqueta. Típico: 1400 a 1600."))
            col_lg.number_input(t("Grava suelta (kg/m³)"), min_value=1.0, step=10.0, key="gravel_loose_density",
                                help=t("Típico: 1350 a 1550 kg/m³."))
            col_cur.text_input(t("Símbolo de moneda"), max_chars=4, key="price_currency")

        prices = Prices(state.price_cement_bag, state.price_sand_m3, state.price_gravel_m3, state.price_water_m3,
                        state.field_bag, state.sand_loose_density, state.gravel_loose_density)
        budget = budget_from_result(result, prices, state.field_volume, state.field_waste)
        cur = state.price_currency

        col_m3, col_total = st.columns(2)
        with col_m3:
            style.readout(t("Costo de materiales por m³"), f"{cur} {budget.cost_per_m3:,.0f}", accent=True)
        with col_total:
            style.readout(t("Total para {volume} m³ (+{waste} %)", volume=f"{budget.volume_m3:g}",
                            waste=f"{budget.waste_pct:g}"),
                          f"{cur} {budget.total_cost:,.0f}")

        unit_price, cost_m3, cost_total = (t("Precio unitario ({cur})", cur=cur), t("Costo por m³ ({cur})", cur=cur),
                                           t("Costo total ({cur})", cur=cur))
        rows = [{
            t("Material"): t(line.material),
            t("Cantidad por m³"): line.quantity_per_m3,
            t("Unidad"): t(line.unit),
            unit_price: line.unit_price,
            cost_m3: line.cost_per_m3,
            t("Cantidad total"): line.total_quantity,
            cost_total: line.total_cost,
            t("% del costo"): budget.share(line.material) * 100,
        } for line in budget.lines]
        st.dataframe(rows, hide_index=True, width="stretch", column_config={
            t("Cantidad por m³"): st.column_config.NumberColumn(format="%.3f"),
            t("Cantidad total"): st.column_config.NumberColumn(format="%.2f"),
            unit_price: st.column_config.NumberColumn(format="localized"),
            cost_m3: st.column_config.NumberColumn(format="localized"),
            cost_total: st.column_config.NumberColumn(format="localized"),
            t("% del costo"): st.column_config.ProgressColumn(format="%.0f %%", min_value=0, max_value=100),
        })
        st.caption(t("Solo materiales: no incluye mano de obra, equipo, transporte ni aditivos. El volumen y el "
                   "desperdicio son los de Cantidades para obra. Los precios iniciales son de referencia."))


def show_pending():
    """Qué falta para completar el diseño, con atajos a cada pestaña."""
    with style.section(7, t("Resultados"), t("La dosificación aparece aquí cuando el diseño está completo.")):
        if design_error:
            st.warning(t(design_error) + t(" Revisa los datos para ver el resto del diseño."))
        pending = [
            (TAB_MATERIALS, t("Completa los datos de laboratorio de los agregados y del cemento."), materials_ok),
            (TAB_GRADATION, t("Define el tamaño máximo nominal (TMN)."), bool(tmn_mm)),
            (TAB_DESIGN, t("Define el agua de mezcla y una resistencia f'c dentro de la tabla."), design_ok),
        ]
        for tab, text, done in pending:
            col_text, col_go = st.columns([4, 1], vertical_alignment="center")
            col_text.markdown(f"{'✅' if done else '⬜'}  **{t(tab).split(' · ')[1]}:** {text}")
            if not done:
                col_go.button(t("Ir →"), key=f"goto_{tab}", on_click=go_to, args=(tab,), width="stretch")
        st.caption(t("¿Solo quieres explorar? Pulsa **Cargar datos de ejemplo** en la cabecera."))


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
    with style.section(14, t("Seguimiento de cilindros"),
                       t("Registra las roturas y revisa si la mezcla va camino a alcanzar el f'c.")):
        state = st.session_state
        col_unit, col_fc, col_use = st.columns([2, 2, 1.4], vertical_alignment="bottom")
        col_unit.radio(t("Unidades"), STRENGTH_UNITS, horizontal=True, key="cyl_unit")
        col_fc.number_input(t("f'c especificado ({unit})", unit=state.cyl_unit), min_value=0.0,
                            step=STRENGTH_STEPS[state.cyl_unit], key="cyl_fc")
        col_use.button(t("Usar f'c del diseño"), on_click=use_design_fc, disabled=state.strength <= 0,
                       width="stretch")

        st.subheader(t("Roturas"))
        st.caption(t("Una fila por cilindro. Las filas con carga 0 se ignoran; agrega filas para más ensayos."))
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
            st.info(t("Ingresa el f'c especificado para comparar las roturas."))
            return

        unit = state.cyl_unit
        fc_mpa = cylinders.to_mpa(state.cyl_fc, unit)
        rows = table[[cylinders.AGE_COLUMN, cylinders.LOAD_COLUMN, cylinders.DIAMETER_COLUMN]].fillna(0).itertuples(
            index=False, name=None)
        try:
            results, summary, acceptance = cylinders.evaluate_cylinders(rows, fc_mpa)
        except ValueError as error:
            st.warning(t(str(error)))
            return

        if not results:
            st.info(t("Ingresa la carga de rotura de al menos un cilindro."))
        else:
            mean_col, expected_col = t("Promedio ({unit})", unit=unit), t("Esperado ({unit})", unit=unit)
            st.dataframe([{
                t("Edad (días)"): int(s.age_days),
                t("Cilindros"): s.count,
                mean_col: cylinders.from_mpa(s.mean_mpa, unit),
                expected_col: cylinders.from_mpa(s.expected_mpa, unit),
                t("% de f'c"): s.percent_of_fc,
                t("% esperado"): cylinders.expected_ratio(s.age_days) * 100,
                t("Estado"): t("✅ En curva") if s.mean_mpa >= 0.95 * s.expected_mpa else t("⚠️ Por debajo"),
            } for s in summary], hide_index=True, width="stretch", column_config={
                mean_col: st.column_config.NumberColumn(format="%.1f"),
                expected_col: st.column_config.NumberColumn(format="%.1f"),
                t("% de f'c"): st.column_config.NumberColumn(format="%.0f %%"),
                t("% esperado"): st.column_config.NumberColumn(format="%.0f %%"),
            })

        if acceptance.evaluated:
            low_mean = cylinders.from_mpa(acceptance.best_low_mean_mpa, unit)
            min_single = cylinders.from_mpa(acceptance.min_individual_mpa, unit)
            limit = cylinders.from_mpa(acceptance.limit_individual_mpa, unit)
            style.readout(
                t("Aceptación a 28 días"), t("CUMPLE") if acceptance.ok else t("NO CUMPLE"), accent=acceptance.ok,
                note=t("Promedio de 3 consecutivos (mínimo) {low_mean} vs f'c {fc} {mean_ok} · Ensayo más bajo "
                       "{min_single} vs límite {limit} {single_ok} ({unit})",
                       low_mean=f"{low_mean:.1f}", fc=f"{state.cyl_fc:g}", mean_ok="✓" if acceptance.mean_ok else "✗",
                       min_single=f"{min_single:.1f}", limit=f"{limit:.1f}",
                       single_ok="✓" if acceptance.individual_ok else "✗", unit=unit),
            )
        elif results:
            st.caption(t("Aún no hay roturas a 28 días: la aceptación se evalúa con ellas."))

        st.pyplot(strength_gain_chart(results, state.cyl_fc, unit, lang=current_language()))
        st.caption(t("Curva esperada: ACI 209R para cemento tipo I con curado húmedo (≈70 % a 7 días y ≈88 % a 14 "
                   "días). Aceptación según ACI 318 / NSR-10 C.5.6.3.3, tomando cada cilindro de 28 días como un "
                   "ensayo; si promedias pares de cilindros, ingresa el promedio como una sola fila."))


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
            (t(TAB_MATERIALS), materials_ok),
            (t(TAB_GRADATION), bool(tmn_mm)),
            (t(TAB_DESIGN), design_ok),
            (t(TAB_RESULTS), result is not None),
        ],
        rows=[
            (t("Asentamiento"), f"{slump_cm:g} cm" if slump_cm else "—"),
            (t("TMN"), f"{tmn_mm:g} mm" if tmn_mm else "—"),
            (t("Aire"), _value(air_percentage, 2, "%")),
            (t("Agua de mezcla"), _value(water_value, 1, "kg/m³")),
            (t("Relación a/c"), _value(water_cement_ratio, 3)),
            (t("Cemento"), _value(result.cement_weight if result else None, 0, "kg/m³")),
            (t("Grava húmeda"), _value(result.correction.gravel.wet_weight_mix if result else None, 0, "kg/m³")),
            (t("Arena húmeda"), _value(result.correction.sand.wet_weight_mix if result else None, 0, "kg/m³")),
            (t("Agua corregida"), _value(result.correction.corrected_water if result else None, 1, "kg/m³")),
            (t("Proporción"), field_batch.proportion_text() if field_batch else "—"),
            (t("Bultos por m³"), _value(field_batch.bags_per_m3 if field_batch else None, 2)),
            (t("Datos fuera de rango"), str(len(range_warnings)) if range_warnings else t("ninguno")),
        ],
    )

steps_done = sum([materials_ok, bool(tmn_mm), design_ok, result is not None])
with mobile_summary:
    style.mini_summary([
        (t("Pasos listos"), f"{steps_done} / 4"),
        (t("Relación a/c"), _value(water_cement_ratio, 3)),
        (t("Cemento"), _value(result.cement_weight if result else None, 0, "kg/m³")),
        (t("Proporción"), field_batch.proportion_text() if field_batch else "—"),
    ])

# ---------- GUARDAR / CARGAR DISEÑO - SAVE / LOAD (core.persistence) ----------

with design_file_box:
    st.markdown(t("**Archivo del diseño**"))
    st.download_button(
        t("Guardar diseño (JSON)"),
        data=persistence.design_to_json({key: st.session_state[key] for key in FORM_DEFAULTS},
                                        gravel_retained_now, sand_retained_now),
        file_name=persistence.FILE_NAME,
        mime="application/json",
        width="stretch",
        help=t("Guarda los datos capturados para seguir después o compartir el diseño."),
    )
    st.file_uploader(t("Cargar diseño guardado"), type=["json"], key="design_file", on_change=load_design_file)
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
    st.toast(t("Guardado en el historial: {name}", name=entry["name"]))


def load_from_history(entry):
    try:
        fields, gravel, sand, skipped = persistence.design_from_json(entry["design"], FORM_DEFAULTS, FORM_CHOICES)
    except persistence.DesignFileError as error:
        st.toast(t("No se pudo cargar: {error}", error=t(str(error))))
        return
    st.session_state.update(FORM_DEFAULTS)
    st.session_state.update(fields)
    st.session_state.update({"gravel_retained": gravel, "sand_retained": sand})
    st.session_state["editor_version"] += 1
    note = t(" (se ignoraron campos inválidos)") if skipped else ""
    st.toast(t("Cargado: {name}", name=entry["name"]) + note)


def delete_from_history(entry_id):
    _queue_history({"kind": "delete", "id": entry_id})


with history_box:
    st.markdown(t("**Historial de diseños**"))
    raw_history = history_store.sync(st.session_state.pop("history_op", None),
                                     st.session_state.get("history_known_ids"))
    if raw_history is not None:
        st.session_state["history_known_ids"] = history.entry_ids(raw_history)
    entries = history.parse_entries(raw_history)
    st.text_input(t("Nombre del diseño"), key="history_name", placeholder=t("Ej.: Losa 3 · f'c 28 MPa"),
                  max_chars=history.NAME_MAX)
    st.button(t("Guardar en el historial"), on_click=save_to_history, width="stretch",
              help=t("Se guarda solo en este navegador (localStorage), no en un servidor."))
    if not entries:
        st.caption(t("Aún no hay diseños guardados en este navegador."))
    for entry in entries:
        with st.container(border=True):
            cement_kg = entry["metrics"].get("Cemento (kg/m³)")
            detail = t(" · {cement} kg/m³ de cemento", cement=f"{cement_kg:,.0f}") if cement_kg else ""
            # El nombre viene del navegador: se escapa para que no se interprete como Markdown
            safe_name = re.sub(r"([\\`*_{}\[\]()#+\-.!|<>~$:])", r"\\\1", entry["name"])
            st.markdown(f"**{safe_name}**  \n{entry['saved_at']}{detail}")
            col_load, col_delete = st.columns(2)
            col_load.button(t("Cargar"), key=f"hist_load_{entry['id']}", on_click=load_from_history, args=(entry,),
                            width="stretch")
            col_delete.button(t("Borrar"), key=f"hist_del_{entry['id']}", on_click=delete_from_history,
                              args=(entry["id"],), help=t("Borrar del historial"), width="stretch")

# Tras un botón Anterior / Siguiente, sube hasta la barra de pestañas
if st.session_state.pop("scroll_to_tabs", False):
    style.scroll_to_tabs()

# ---------- PIE DE PAGINA - FOOTER ----------

style.footer(__version__)
