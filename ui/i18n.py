"""Idioma de la interfaz en Streamlit: selector y atajo ``t()``.

El idioma se guarda en ``st.session_state["lang"]`` y en la URL (``?lang=en``), así
que un enlace compartido abre en el mismo idioma.
"""

import streamlit as st

from core.i18n import DEFAULT_LANGUAGE, LANGUAGES, normalize, translate, translate_frame

LANG_KEY = "lang"


def init_language():
    """Toma el idioma de la URL la primera vez; después manda el selector."""
    if LANG_KEY not in st.session_state:
        st.session_state[LANG_KEY] = normalize(st.query_params.get("lang", DEFAULT_LANGUAGE))


def current():
    return normalize(st.session_state.get(LANG_KEY, DEFAULT_LANGUAGE))


def t(text, **values):
    """Texto en el idioma actual; con ``values`` rellena la plantilla (``{nombre}``)."""
    translated = translate(text, current())
    return translated.format(**values) if values else translated


def tf(frame):
    """Tabla con encabezados y celdas en el idioma actual."""
    return translate_frame(frame, current())


def _sync_query_param():
    lang = current()
    if lang == DEFAULT_LANGUAGE:
        st.query_params.pop("lang", None)
    else:
        st.query_params["lang"] = lang


def language_selector():
    """Selector Español / English (para la barra lateral)."""
    init_language()
    st.radio("Idioma · Language", list(LANGUAGES), format_func=LANGUAGES.get, key=LANG_KEY, horizontal=True,
             on_change=_sync_query_param, label_visibility="collapsed")
    _sync_query_param()


def formatter():
    """``format_func`` para selectores, fijado al idioma de esta ejecución (no depende del estado al llamarse)."""
    lang = current()
    return lambda value: translate(value, lang)
