"""Traducción de la interfaz (español → inglés), independiente del framework.

El texto en español es la clave: ``translate("Cemento", "en") == "Cement"``. Si un
texto no tiene traducción se devuelve tal cual, así que nunca falla, solo queda en
español. Las traducciones están en ``core/i18n_en.py`` y una prueba revisa que
todo texto marcado con ``t(...)`` en la interfaz tenga la suya.

Plantillas con datos: ``translate("Para {volume} m³", "en").format(volume=2)``.
"""

import re

import pandas as pd

from .i18n_en import EN, EN_PATTERNS

DEFAULT_LANGUAGE = "es"
LANGUAGES = {"es": "Español", "en": "English"}
_TABLES = {"en": EN}
_PATTERNS = {"en": [(re.compile(pattern), repl) for pattern, repl in EN_PATTERNS]}


def normalize(lang):
    """Código de idioma válido ("es" si no se reconoce)."""
    return lang if lang in LANGUAGES else DEFAULT_LANGUAGE


def translate(text, lang=DEFAULT_LANGUAGE):
    """Texto en ``lang``. Primero busca la frase exacta y luego los patrones con datos variables."""
    if lang == DEFAULT_LANGUAGE or not isinstance(text, str):
        return text
    table = _TABLES.get(lang, {})
    if text in table:
        return table[text]
    for pattern, repl in _PATTERNS.get(lang, []):
        if pattern.fullmatch(text):
            return pattern.sub(repl, text)
    return text


def _translate_cell(value, lang):
    """Celda de tabla: las listas unidas con "; " se traducen elemento por elemento."""
    if isinstance(value, str) and "; " in value and value not in _TABLES.get(lang, {}):
        return "; ".join(translate(part, lang) for part in value.split("; "))
    return translate(value, lang)


def translate_frame(frame: pd.DataFrame, lang=DEFAULT_LANGUAGE) -> pd.DataFrame:
    """Copia de una tabla con encabezados (también de dos niveles) y textos de las celdas traducidos."""
    if lang == DEFAULT_LANGUAGE:
        return frame
    view = frame.copy()
    if isinstance(view.columns, pd.MultiIndex):
        view.columns = pd.MultiIndex.from_tuples(
            [tuple(translate(part, lang) for part in column) for column in view.columns])
    else:
        view.columns = [translate(column, lang) for column in view.columns]
    for position in range(view.shape[1]):
        column = view.iloc[:, position]
        if column.dtype == object or pd.api.types.is_string_dtype(column.dtype):
            view.iloc[:, position] = column.map(lambda value: _translate_cell(value, lang))
    return view
