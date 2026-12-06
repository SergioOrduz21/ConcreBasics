"""Historial de diseños guardado en el navegador, independiente de la interfaz.

Cada entrada envuelve un diseño en el mismo formato JSON de ``core.persistence``
(así se valida igual al cargarlo) más un nombre, la fecha y unas cifras clave
para reconocerlo en la lista. Lo que vuelve del navegador se trata como dato no
confiable: ``parse_entries`` descarta todo lo que no tenga la forma esperada.
"""

import time
from datetime import datetime

MAX_ENTRIES = 20
STORAGE_KEY = "concrebasics.history.v1"
NAME_MAX = 60
DESIGN_MAX_CHARS = 20000


def make_entry(name, design_json, metrics=None, now=None):
    now = time.time() if now is None else now
    return {
        "id": f"d{int(now * 1000)}",
        "name": (name or "").strip()[:NAME_MAX] or "Diseño sin nombre",
        "saved_at": datetime.fromtimestamp(now).strftime("%Y-%m-%d %H:%M"),
        "metrics": {str(k): float(v) for k, v in (metrics or {}).items()
                    if isinstance(v, (int, float)) and not isinstance(v, bool)},
        "design": design_json,
    }


def _clean(entry):
    if not isinstance(entry, dict):
        return None
    entry_id, design = entry.get("id"), entry.get("design")
    if not isinstance(entry_id, str) or not entry_id or not isinstance(design, str):
        return None
    if len(design) > DESIGN_MAX_CHARS:
        return None
    metrics = entry.get("metrics") if isinstance(entry.get("metrics"), dict) else {}
    return {
        "id": entry_id[:40],
        "name": str(entry.get("name", ""))[:NAME_MAX] or "Diseño sin nombre",
        "saved_at": str(entry.get("saved_at", ""))[:20],
        "metrics": {str(k)[:30]: float(v) for k, v in metrics.items()
                    if isinstance(v, (int, float)) and not isinstance(v, bool)},
        "design": design,
    }


def parse_entries(raw):
    """Lista saneada, sin ids repetidos, más reciente primero."""
    if not isinstance(raw, list):
        return []
    seen, entries = set(), []
    for item in raw:
        entry = _clean(item)
        if entry and entry["id"] not in seen:
            seen.add(entry["id"])
            entries.append(entry)
    return sorted(entries, key=lambda e: e["id"], reverse=True)[:MAX_ENTRIES]


def entry_ids(raw):
    """Ids tal como vienen del navegador (para saber si la lista cambió)."""
    if not isinstance(raw, list):
        return []
    return [item.get("id", "") if isinstance(item, dict) and isinstance(item.get("id"), str) else ""
            for item in raw]
