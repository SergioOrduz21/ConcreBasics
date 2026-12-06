"""Página para comparar dos diseños lado a lado.

Diseño A = el de la calculadora (lo publica app.py en ``st.session_state["current_design"]``).
Diseño B = una variante de A (otro f'c, asentamiento, aire o agua) o un diseño fijado antes.
Solo interfaz: el cálculo y la tabla de diferencias están en ``core.compare``.
"""

from datetime import datetime

import streamlit as st

from core import __version__
from core.compare import comparison_rows, compare_results, describe_inputs, variant_inputs
from core.mix_design import MixDesignError, design_mix
from core.tables import EXPOSURE_LEVELS, STRENGTH_STEPS
from ui import charts, state as form_state, style
from ui.i18n import current as current_language, formatter, init_language, language_selector, t, tf

init_language()
label_for = formatter()   # muestra las opciones en el idioma actual (el valor guardado sigue en español)
st.set_page_config(page_title=t("Comparar diseños · ConcreBasics"), page_icon="🏗️", layout="wide")
style.apply_style()
style.reset_sections()
form_state.keep_form_state()   # no perder lo capturado en la calculadora

SOURCE_VARIANT = "Variante del diseño actual"
SOURCE_PINNED = "Diseño fijado"
WATER_TABLE, WATER_MANUAL = "Tabla ACI", "Manual"
VARIANT_KEYS = ("cmp_strength", "cmp_slump", "cmp_air", "cmp_exposure", "cmp_water_mode", "cmp_water")

design_a = st.session_state.get("current_design")
pinned = st.session_state.get("pinned_design")   # {"inputs": MixDesignInputs, "label": str}


def variant_defaults(inputs):
    """Valores iniciales de la variante: los mismos del diseño A."""
    return {
        "cmp_strength": float(inputs.strength),
        "cmp_slump": float(inputs.slump_cm),
        "cmp_air": "Si" if inputs.has_added_air else "No",
        "cmp_exposure": inputs.exposure_level,
        "cmp_water_mode": WATER_TABLE if inputs.water_content is None else WATER_MANUAL,
        "cmp_water": float(inputs.water_content or 180.0),
        "cmp_unit": inputs.strength_unit,
    }


def reset_variant():
    st.session_state.update(variant_defaults(design_a))


def pin_current():
    st.session_state["pinned_design"] = {
        "inputs": design_a,
        "time": f"{datetime.now():%H:%M}",
    }
    st.session_state["cmp_source"] = st.session_state["cmp_source_saved"] = SOURCE_PINNED


with st.sidebar:
    style.sidebar_brand(t("Diseño de mezclas de concreto de peso normal por el método ACI 211.1."))
    language_selector()
    st.page_link("app.py", label=t("Volver a la calculadora"), icon=":material/arrow_back:")
    st.page_link("pages/metodologia.py", label=t("Metodología y tablas de referencia"), icon=":material/menu_book:")
    st.divider()
    st.markdown(t("**En esta página**"))
    st.markdown(t("01 · Diseño B  \n02 · Comparación"))
    st.caption(t("Versión {version}", version=__version__))

with style.hero(
    t("Comparar dos diseños"),
    t("Pon el diseño de la calculadora junto a una variante (otro f'c, asentamiento, aire o agua) o junto a un "
    "diseño que fijaste antes, y mira cuánto cambian el cemento, los agregados y el agua."),
    __version__,
    specs=[(t("Diseño A"), t("La calculadora")), (t("Diseño B"), t("Variante o fijado")), (t("Base"), t("1 m³ de concreto")),
           (t("Diferencia"), t("B − A"))],
    eyebrow=t("Diseño de mezclas · Comparación"),
):
    col_back, _ = st.columns([1.3, 4.5])
    col_back.page_link("app.py", label=t("← Volver a la calculadora"), width="stretch")

if design_a is None:
    with style.section(1, t("Primero completa un diseño"), t("La comparación parte del diseño de la calculadora.")):
        st.info(t("Todavía no hay un diseño completo en la calculadora. Llena los datos (o carga el ejemplo) hasta "
                "ver la dosificación en la pestaña Resultados y vuelve aquí."), icon=":material/info:")
        st.page_link("app.py", label=t("Ir a la calculadora"), icon=":material/arrow_back:")
    style.footer(__version__)
    st.stop()

# Valores de la variante: se conservan entre visitas en "cmp_saved" (Streamlit borra el estado de los
# widgets al cambiar de página). Si cambió la unidad de f'c en A, se arranca de nuevo desde A.
saved = st.session_state.get("cmp_saved")
if saved is None or saved.get("cmp_unit") != design_a.strength_unit:
    saved = variant_defaults(design_a)
for key in (*VARIANT_KEYS, "cmp_unit"):
    st.session_state.setdefault(key, saved[key])
st.session_state.setdefault("cmp_source", st.session_state.get("cmp_source_saved", SOURCE_VARIANT))

# ---------- 01 DISEÑO B ----------

design_b, b_label = None, ""
with style.section(1, t("Diseño B"), t("Cambia los datos de diseño de A o compáralo con uno que fijaste antes.")):
    col_a, col_b = st.columns(2, gap="large")
    with col_a:
        st.subheader(t("Diseño A · calculadora"))
        style.spec_sheet(t("Datos de diseño"), [(k, v, "", 0) for k, v in describe_inputs(design_a, current_language())], code="A")
        st.button(t("Fijar este diseño para comparar después"), on_click=pin_current, width="stretch",
                  help=t("Guarda el diseño actual como B. Luego cambia la calculadora y vuelve: verás A nuevo vs. "
                       "el fijado."))

    with col_b:
        st.subheader(t("Diseño B"))
        source = st.radio(t("Origen del diseño B"), [SOURCE_VARIANT, SOURCE_PINNED], format_func=label_for, horizontal=True,
                          key="cmp_source")
        st.session_state["cmp_source_saved"] = source
        if source == SOURCE_VARIANT:
            unit = design_a.strength_unit
            c1, c2 = st.columns(2)
            c1.number_input(f"f'c ({unit})", min_value=0.0, step=STRENGTH_STEPS[unit], key="cmp_strength")
            c2.number_input(t("Asentamiento (cm)"), min_value=0.0, max_value=15.0, step=0.1, key="cmp_slump")
            air = st.radio(t("¿Aire incluido?"), ["Si", "No"], format_func=label_for, horizontal=True, key="cmp_air")
            if air == "Si":
                st.radio(t("Grado de exposición"), EXPOSURE_LEVELS, format_func=label_for, horizontal=True,
                         key="cmp_exposure")
            water_mode = st.radio(t("Agua de mezcla"), [WATER_TABLE, WATER_MANUAL], format_func=label_for, horizontal=True,
                                  key="cmp_water_mode")
            if water_mode == WATER_MANUAL:
                st.number_input(t("Agua de mezcla (kg/m³)"), min_value=0.0, step=1.0, key="cmp_water")
            st.button(t("Copiar los valores de A"), on_click=reset_variant)
            st.session_state["cmp_saved"] = {key: st.session_state[key] for key in (*VARIANT_KEYS, "cmp_unit")}

            design_b = variant_inputs(
                design_a,
                strength=st.session_state.cmp_strength,
                slump_cm=st.session_state.cmp_slump,
                has_added_air=air == "Si",
                exposure_level=st.session_state.cmp_exposure if air == "Si" else EXPOSURE_LEVELS[0],
                water_content=st.session_state.cmp_water if water_mode == WATER_MANUAL else None,
            )
            b_label = t("Variante de A")
        elif pinned is None:
            st.info(t("Aún no has fijado un diseño. Usa «Fijar este diseño para comparar después» en la columna "
                    "de A, cambia la calculadora y vuelve."), icon=":material/push_pin:")
        else:
            design_b = pinned["inputs"]
            b_label = t("Fijado a las {time}", time=pinned["time"]) + " · " + " · ".join(
                value for _, value in describe_inputs(design_b, current_language())[:2])
            style.spec_sheet(t("Datos de diseño"), [(k, v, "", 0) for k, v in describe_inputs(design_b, current_language())], code="B")
            st.caption(b_label)
            if design_b.gravel_sample != design_a.gravel_sample or design_b.sand_sample != design_a.sand_sample \
                    or design_b.cement_density != design_a.cement_density:
                st.caption(t("Los materiales (ensayos de agregados o cemento) también son distintos a los de A."))

# ---------- 02 COMPARACIÓN ----------

with style.section(2, t("Comparación"), t("Cantidades por 1 m³ de concreto. Diferencia = B − A.")):
    result_a = design_mix(design_a)
    result_b, error_b = None, None
    if design_b is not None:
        try:
            result_b = design_mix(design_b)
        except MixDesignError as error:
            error_b = str(error)

    if design_b is None:
        st.info(t("Define el diseño B para ver la comparación."))
    elif error_b:
        st.warning(t("No se pudo calcular el diseño B: {error}", error=t(error_b)), icon=":material/warning:")
    else:
        rows = comparison_rows(result_a, result_b)
        by_label = {r.label: r for r in rows}
        cement = by_label["Cemento"]
        style.stat_grid([
            ("A", t("Cemento A"), cement.a, "kg/m³", 1),
            ("B", t("Cemento B"), cement.b, "kg/m³", 1),
            ("Δ", t("Diferencia"), cement.delta, "kg/m³", 1),
            ("Δ", t("Diferencia (%)"), cement.delta_pct or 0.0, "%", 1),
        ])

        table = compare_results(result_a, result_b)
        decimals = {r.label: r.decimals for r in rows}
        shown = table.copy()
        for column in ("Diseño A", "Diseño B", "Diferencia"):
            shown[column] = [f"{value:+,.{decimals[label]}f}" if column == "Diferencia"
                             else f"{value:,.{decimals[label]}f}"
                             for label, value in zip(table["Parámetro"], table[column])]
        shown["Diferencia (%)"] = ["—" if pct is None or pct != pct else f"{pct:+.1f} %"
                                   for pct in table["Diferencia (%)"]]
        st.dataframe(tf(shown), hide_index=True, width="stretch")

        materials = [by_label[name] for name in ("Cemento", "Grava húmeda", "Arena húmeda", "Agua corregida")]
        st.altair_chart(
            charts.comparison_chart(
                materials,
                description=t("Barras de cemento, grava húmeda, arena húmeda y agua corregida por m³, diseño A "
                              "frente a diseño B: ") + "; ".join(f"{t(r.label)} {r.a:.0f} vs {r.b:.0f} kg/m³"
                                                              for r in materials),
            ),
            width="stretch",
        )
        st.caption(t("Las masas húmedas y el agua corregida son lo que se dosifica en obra (con la humedad de los "
                   "ensayos). Valida cualquier cambio con mezclas de prueba."))

style.footer(__version__)
