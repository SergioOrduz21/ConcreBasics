"""Guardar y cargar un diseño como JSON, independiente de la interfaz.

El archivo guarda los datos que el usuario capturó (no los resultados), así que
al cargarlo el diseño se recalcula con la versión actual de la app:

    {
      "format": "concrebasics.design",
      "version": 1,
      "app_version": "2.5.0",
      "saved_at": "2026-12-05T18:30:00",
      "fields": {"slump_cm": 7.5, "strength": 28.0, ...},
      "gradation": {"gravel": {"3/4\\"": 80.0, ...}, "sand": {"No. 4": 20.0, ...}}
    }
"""

import json
from datetime import datetime

from . import __version__

FORMAT = "concrebasics.design"
VERSION = 1
FILE_NAME = "diseno_concrebasics.json"


class DesignFileError(ValueError):
    """El archivo no es un diseño válido de ConcreBasics."""


def design_to_json(fields, gravel_retained=None, sand_retained=None) -> str:
    """Serializa los campos del formulario y los pesos retenidos ({tamiz: gramos})."""
    document = {
        "format": FORMAT,
        "version": VERSION,
        "app_version": __version__,
        "saved_at": datetime.now().isoformat(timespec="seconds"),
        "fields": dict(fields),
        "gradation": {"gravel": dict(gravel_retained or {}), "sand": dict(sand_retained or {})},
    }
    return json.dumps(document, ensure_ascii=False, indent=2)


def _coerce(value, default, allowed):
    """Valor cargado convertido al tipo del valor por defecto; None si no es válido."""
    if isinstance(default, bool):
        return value if isinstance(value, bool) else None
    if isinstance(default, (int, float)):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
            return None
        if allowed is not None and float(value) not in allowed:
            return None
        return float(value)
    if isinstance(default, str):
        if not isinstance(value, str):
            return None
        return value if allowed is None or value in allowed else None
    return value


def design_from_json(text, defaults, choices=None):
    """Lee un diseño guardado.

    defaults: {campo: valor por defecto}; define qué campos se aceptan y su tipo.
    choices:  {campo: opciones válidas} para campos de selección.

    Devuelve (fields, gravel_retained, sand_retained, skipped). ``fields`` solo trae
    los campos válidos; ``skipped`` lista los que se ignoraron por inválidos.
    """
    choices = choices or {}
    try:
        document = json.loads(text)
    except (json.JSONDecodeError, UnicodeDecodeError, TypeError) as error:
        raise DesignFileError("El archivo no es un JSON válido.") from error
    if not isinstance(document, dict) or document.get("format") != FORMAT:
        raise DesignFileError("El archivo no es un diseño de ConcreBasics.")
    if not isinstance(document.get("version"), int) or document["version"] > VERSION:
        raise DesignFileError("El diseño se guardó con una versión más nueva de la app.")

    raw_fields = document.get("fields") or {}
    fields, skipped = {}, []
    for key, value in raw_fields.items():
        if key not in defaults:
            continue
        coerced = _coerce(value, defaults[key], choices.get(key))
        if coerced is None:
            skipped.append(key)
        else:
            fields[key] = coerced

    def retained(part):
        data = (document.get("gradation") or {}).get(part) or {}
        if not isinstance(data, dict):
            return {}
        return {str(k): float(v) for k, v in data.items()
                if isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0}

    return fields, retained("gravel"), retained("sand"), skipped
