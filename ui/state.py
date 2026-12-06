"""Estado del formulario entre páginas (solo Streamlit).

Streamlit borra el estado de un widget cuando una ejecución no lo dibuja, así que
al visitar la página de metodología se perderían los datos capturados. La página
principal publica la lista de claves del formulario y las demás páginas las
"re-asignan", lo que las conserva como estado normal hasta volver.
"""

import streamlit as st

FORM_KEYS = "_form_keys"


def register_form_keys(keys):
    """Llamar en la página principal con las claves de los widgets del formulario."""
    st.session_state[FORM_KEYS] = list(keys)


def keep_form_state():
    """Llamar al inicio de las otras páginas para no perder los datos del formulario."""
    for key in st.session_state.get(FORM_KEYS, []):
        if key in st.session_state:
            st.session_state[key] = st.session_state[key]
