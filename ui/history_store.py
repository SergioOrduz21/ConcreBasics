"""Puente Streamlit <-> localStorage del navegador para el historial de diseños.

Componente ``st.components.v2`` en línea (sin paquetes extra). Python le pasa
una operación pendiente (guardar / borrar / vaciar) y el JS la aplica en
localStorage; luego devuelve la lista guardada como estado ``saved``. Los datos
quedan solo en el navegador del usuario: nada se envía a un servidor.
"""

import streamlit as st
from streamlit.errors import StreamlitAPIException

from core.history import MAX_ENTRIES, STORAGE_KEY

_JS = """
export default function (component) {
  const { data, setStateValue } = component;
  const key = data.key;
  let items = [];
  try { items = JSON.parse(window.localStorage.getItem(key) || "[]"); } catch (e) { items = []; }
  if (!Array.isArray(items)) { items = []; }
  const op = data.op || {};
  if (op.nonce && op.nonce !== window.__cbHistoryNonce) {
    window.__cbHistoryNonce = op.nonce;
    if (op.kind === "save" && op.entry) {
      items = [op.entry, ...items.filter((e) => e && e.id !== op.entry.id)].slice(0, data.max);
    } else if (op.kind === "delete") {
      items = items.filter((e) => e && e.id !== op.id);
    } else if (op.kind === "clear") {
      items = [];
    }
    try { window.localStorage.setItem(key, JSON.stringify(items)); } catch (e) {}
  }
  const ids = JSON.stringify(items.map((e) => (e && e.id) || ""));
  if (ids !== data.known) {
    setStateValue("saved", items);
  }
}
"""

_NAME = "concrebasics_history_store"
_store = st.components.v2.component(_NAME, js=_JS)


def sync(op=None, known_ids=None):
    """Monta el puente y devuelve la lista cruda del navegador (None hasta que responda)."""
    global _store
    try:
        return _mount(op, known_ids)
    except StreamlitAPIException:
        # Algunos entornos (versiones de Streamlit, pruebas con AppTest) reinician el registro de
        # componentes entre ejecuciones: se vuelve a registrar y se monta de nuevo.
        _store = st.components.v2.component(_NAME, js=_JS)
        return _mount(op, known_ids)


def _mount(op, known_ids):
    import json

    result = _store(
        key="history_store",
        data={"key": STORAGE_KEY, "max": MAX_ENTRIES, "op": op or {},
              "known": None if known_ids is None else json.dumps(known_ids, separators=(",", ":"))},
        default={"saved": None},
        on_saved_change=lambda: None,
    )
    return result.get("saved")
