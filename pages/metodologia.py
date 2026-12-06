"""Página de metodología: método, procedimiento, tablas de referencia, supuestos y aviso.

Solo interfaz (Streamlit). Las tablas se leen de ``core.tables``, las mismas que usa
el cálculo, así que lo que se muestra aquí es exactamente lo que aplica la app.
"""

import streamlit as st

from core import __version__, presentation
from core.tables import (
    AIR_CONTENT_TABLE,
    COARSE_AGGREGATE_FACTOR_TABLE,
    SETTLEMENT_TABLE,
    TMN_CONSTRUCTION_TYPE_TABLE,
    WATER_NO_AIR_TABLE,
    WATER_WITH_AIR_TABLE,
    water_cement_ratio_table,
)
from ui import state as form_state, style
from ui.i18n import init_language, language_selector, t, tf

init_language()
st.set_page_config(page_title=t("Metodología · ConcreBasics"), page_icon="🏗️", layout="wide")
style.apply_style()
style.reset_sections()
form_state.keep_form_state()   # no perder lo capturado en la calculadora

with st.sidebar:
    style.sidebar_brand(t("Diseño de mezclas de concreto de peso normal por el método ACI 211.1."))
    language_selector()
    st.page_link("app.py", label=t("Volver a la calculadora"), icon=":material/arrow_back:")
    st.divider()
    st.markdown(t("**En esta página**"))
    st.markdown(t("01 · Alcance  \n02 · Procedimiento  \n03 · Tablas de referencia  \n"
                "04 · Supuestos y limitaciones  \n05 · Aviso  \n06 · Referencias"))
    st.caption(t("Versión {version}", version=__version__))

with style.hero(
    t("Metodología"),
    t("Cómo calcula ConcreBasics la dosificación: el método, cada paso con su fórmula, las tablas que usa "
    "y los límites de lo que puede decir un cálculo de escritorio."),
    __version__,
    specs=[(t("Método"), "ACI 211.1"), (t("Concreto"), t("Peso normal")), (t("Base de cálculo"), t("1 m³, volumen absoluto")),
           (t("Ensayos"), t("INV-E-213 / 217 / 222 / 223"))],
    eyebrow=t("Metodología · Tablas de referencia"),
):
    col_back, _ = st.columns([1.3, 4.5])
    col_back.page_link("app.py", label=t("← Volver a la calculadora"), width="stretch")

# ---------- 01 ALCANCE ----------

with style.section(1, t("Alcance"), t("Qué tipo de mezcla diseña la app y con qué datos.")):
    st.markdown(
        t("ConcreBasics aplica el **método de volumen absoluto del ACI 211.1** (*Standard Practice for Selecting "
        "Proportions for Normal, Heavyweight, and Mass Concrete*, del comité 211 del American Concrete Institute) "
        "para **concreto de peso normal** sin adiciones minerales ni aditivos que modifiquen el agua de mezcla.\n\n"
        "Los datos de entrada son los ensayos habituales de laboratorio de los agregados:")
    )
    st.markdown(
        t("- **Granulometría** de grava y arena (INV-E-213 / ASTM C136), de la que se obtienen el TMN y el "
        "módulo de finura.\n"
        "- **Masa unitaria compacta** de la grava (INV-E-217 / ASTM C29).\n"
        "- **Densidad y absorción** de la arena (INV-E-222 / ASTM C128) y de la grava (INV-E-223 / ASTM C127), "
        "con los pesos seco, húmedo y saturado superficialmente seco (SSS).\n"
        "- **Densidad del cemento**, el **asentamiento** requerido y la **resistencia especificada f'c** a 28 días.")
    )

# ---------- 02 PROCEDIMIENTO ----------

with style.section(2, t("Procedimiento paso a paso"), t("Las mismas operaciones que hace el código en core/, en orden.")):
    steps = [
        ("Asentamiento", "Se elige según el tipo de estructura (tabla 1). Se convierte a pulgadas para entrar "
         "a la tabla de agua.", "asentamiento (in) = asentamiento (cm) / 2.54"),
        ("Tamaño máximo nominal (TMN)", "Con la granulometría de la grava: primer tamiz con 5 a 10 % retenido "
         "después del último tamiz con 100 % pasante. También puede elegirse por tipo de construcción (tabla 2).",
         None),
        ("Contenido de aire", "Aire atrapado (sin aire incluido) o aire total según la exposición (tabla 3), "
         "con el TMN. Si el TMN no está en la tabla se interpola linealmente.", "V aire = % aire / 100   [m³/m³]"),
        ("Agua de mezcla", "Según asentamiento y TMN, con o sin aire incluido (tablas 4 y 5), interpolando entre "
         "tamices. Se puede ingresar a mano.", "V agua = agua (kg) / 1000   [m³/m³]"),
        ("Relación agua/cemento", "Según f'c a 28 días, con o sin aire (tabla 6), interpolando linealmente.", None),
        ("Cemento", "A partir del agua y la relación a/c.",
         ("cemento (kg) = agua / (a/c)", "V cemento = cemento / densidad del cemento")),
        ("Agregado grueso", "La relación b/b0 sale de la tabla 7 según TMN y módulo de finura (interpolación "
         "bilineal).", ("b0 = MUC / dg", "b = (b/b0) · b0", "W grava = b · dg")),
        ("Agregado fino", "Completa el metro cúbico por volumen absoluto.",
         ("V arena = 1 − (V cemento + V agua + V grava + V aire)", "W arena = V arena · df")),
        ("Corrección por humedad", "Los pesos de diseño suponen agregados SSS. Se ajustan a la humedad real y se "
         "corrige el agua por lo que los agregados aportan o absorben.",
         ("h = (P húmedo − P seco) / P seco          (humedad)",
          "a = (P SSS − P seco) / P seco             (absorción)",
          "W húmedo = W · (1 + h)",
          "Δagua = W · (a − h)                       (+ añadir, − quitar)")),
        ("Dosificación final y obra", "Agua corregida = agua de diseño + Δagua grava + Δagua arena. La proporción "
         "en peso y los bultos se calculan con los pesos húmedos y el agua corregida.",
         "proporción = 1 : W arena húmeda / cemento : W grava húmeda / cemento"),
    ]
    for number, (title, text, expression) in enumerate(steps, start=1):
        st.markdown(f"**{number}. {t(title)}.** {t(text)}")
        if expression:
            style.formula(*(t(line) for line in ([expression] if isinstance(expression, str) else expression)))

# ---------- 03 TABLAS ----------

with style.section(3, t("Tablas de referencia"),
                   t("Las tablas que usa el cálculo. Agua, aire y a/c son adaptaciones en unidades métricas; b/b0 es la oficial.")):
    st.subheader(t("Tabla 1 · Asentamientos recomendados"))
    st.table(tf(presentation.settlement_table_view(SETTLEMENT_TABLE)))

    st.subheader(t("Tabla 2 · TMN recomendado según el tipo de construcción (mm)"))
    st.table(tf(presentation.tmn_construction_table_view(TMN_CONSTRUCTION_TYPE_TABLE)))

    st.subheader(t("Tabla 3 · Contenido aproximado de aire"))
    st.dataframe(tf(presentation.air_content_table_view(AIR_CONTENT_TABLE)), width="stretch", hide_index=True)

    col_no_air, col_air = st.columns(2)
    with col_no_air:
        st.subheader(t("Tabla 4 · Agua (kg/m³), sin aire incluido"))
        st.dataframe(tf(presentation.water_table_view(WATER_NO_AIR_TABLE, False)), width="stretch", hide_index=True)
    with col_air:
        st.subheader(t("Tabla 5 · Agua (kg/m³), con aire incluido"))
        st.dataframe(tf(presentation.water_table_view(WATER_WITH_AIR_TABLE, True)), width="stretch", hide_index=True)

    st.subheader(t("Tabla 6 · Relación agua/cemento por resistencia a 28 días"))
    unit = st.radio(t("Unidades"), ["kg/cm²", "MPa", "PSI"], horizontal=True, key="method_strength_unit")
    st.dataframe(tf(water_cement_ratio_table(unit)), width="stretch", hide_index=True)

    st.subheader(t("Tabla 7 · Relación b/b0 según TMN y módulo de finura de la arena"))
    st.caption(t("Valores oficiales de la tabla 6.3.6 del ACI 211.1 (MF 2.4 a 3.0), extendidos linealmente a 2.0–3.1."))
    st.table(tf(COARSE_AGGREGATE_FACTOR_TABLE))

# ---------- 04 SUPUESTOS ----------

with style.section(4, t("Supuestos y limitaciones"), t("Lo que la app no verifica y conviene revisar aparte.")):
    st.markdown(
        t("- **Interpolación lineal** entre los valores de las tablas. Fuera del rango de una tabla la app no "
        "extrapola: avisa y pide revisar el dato.\n"
        "- La relación a/c sale **solo por resistencia**. No se comprueban los límites máximos de a/c ni los "
        "mínimos de cemento por **durabilidad** (exposición a sulfatos, cloruros, congelamiento), que pueden "
        "exigir una a/c menor.\n"
        "- No se aplica un **sobrediseño** de resistencia (f'cr) por la dispersión de la producción. Si se "
        "requiere, ingresa directamente la resistencia promedio requerida.\n"
        "- No se consideran **aditivos** (reductores de agua, plastificantes) ni **adiciones** (ceniza, escoria, "
        "microsílice), ni concreto liviano o pesado.\n"
        "- Las densidades son las **aparentes** reportadas por los ensayos. Se supone que la humedad medida es "
        "representativa del acopio al momento de mezclar.\n"
        "- La proporción para obra es **en peso**. Para dosificar por volumen (baldes, carretillas) hace falta la "
        "masa unitaria suelta de cada agregado.")
    )

# ---------- 05 AVISO ----------

with style.section(5, t("Aviso"), t("Responsabilidad sobre el uso de los resultados.")):
    style.readout(
        t("Guía de diseño, no reemplaza ensayos"),
        "ACI 211.1",
        note=(t("Los resultados son un punto de partida calculado con tablas. Toda dosificación debe verificarse "
              "con mezclas de prueba en laboratorio (asentamiento, contenido de aire, peso unitario y resistencia "
              "a compresión) y ajustarse antes de usarse en obra, bajo la responsabilidad de un profesional "
              "competente.")),
        accent=True,
    )

# ---------- 06 REFERENCIAS ----------

with style.section(6, t("Referencias")):
    st.markdown(
        t("- ACI Committee 211. *ACI 211.1-91 (Reapproved 2009): Standard Practice for Selecting Proportions for "
        "Normal, Heavyweight, and Mass Concrete*. American Concrete Institute.\n"
        "- INVÍAS. *Normas de ensayo de materiales para carreteras*: INV-E-213 (granulometría), INV-E-217 "
        "(masa unitaria), INV-E-222 (densidad y absorción del agregado fino), INV-E-223 (densidad y absorción del "
        "agregado grueso).\n"
        "- ASTM C136, C29, C128 y C127, equivalentes internacionales de los ensayos anteriores.")
    )

style.footer(__version__)
