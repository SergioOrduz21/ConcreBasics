"""Pruebas de la versión en inglés: todo texto marcado tiene traducción y la app corre en inglés."""

import ast
from pathlib import Path

import pandas as pd
import pytest

from core import admixtures, gradation, presentation, tables, validation
from core.i18n import translate, translate_frame
from core.i18n_en import EN

ROOT = Path(__file__).resolve().parent.parent
SOURCES = [ROOT / "app.py", *sorted((ROOT / "pages").glob("*.py")), *sorted((ROOT / "ui").glob("*.py")),
           *sorted((ROOT / "core").glob("*.py"))]


def _literals(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [node.value]
    if isinstance(node, ast.IfExp):
        return _literals(node.body) + _literals(node.orelse)
    return []


def marked_texts():
    """Textos literales dentro de t(...), _t(...), translate(...) y tr(...) en el código."""
    found = {}
    for path in SOURCES:
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call) and node.args:
                func = node.func
                name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", None)
                if name in ("t", "_t", "translate", "tr"):
                    for text in _literals(node.args[0]):
                        found.setdefault(text, path.name)
    return found


def test_every_marked_text_has_an_english_translation():
    missing = {text: where for text, where in marked_texts().items() if text not in EN}
    assert not missing, f"Sin traducción: {missing}"


def test_methodology_steps_are_translated():
    tree = ast.parse((ROOT / "pages" / "metodologia.py").read_text(encoding="utf-8"))
    steps = next(n for n in ast.walk(tree) if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "steps")
    texts = [c.value for c in ast.walk(steps.value) if isinstance(c, ast.Constant) and isinstance(c.value, str)]
    assert texts and all(text in EN for text in texts), [text for text in texts if text not in EN]


def frame_texts(frame):
    texts = set()
    columns = frame.columns
    for column in columns:
        texts.update(column if isinstance(column, tuple) else [column])
    for position in range(frame.shape[1]):
        for value in frame.iloc[:, position]:
            if isinstance(value, str):
                texts.update(value.split("; "))
    return {t for t in texts if isinstance(t, str) and any(ch.isalpha() for ch in t) and not t.endswith(" mm")}


@pytest.mark.parametrize("frame", [
    presentation.settlement_table_view(tables.SETTLEMENT_TABLE),
    presentation.tmn_construction_table_view(tables.TMN_CONSTRUCTION_TYPE_TABLE),
    presentation.air_content_table_view(tables.AIR_CONTENT_TABLE),
    presentation.water_table_view(tables.WATER_NO_AIR_TABLE, False),
    presentation.water_table_view(tables.WATER_WITH_AIR_TABLE, True),
    tables.water_cement_ratio_table("MPa"),
    tables.COARSE_AGGREGATE_FACTOR_TABLE.rename(columns=str),
])
def test_reference_tables_are_fully_translated(frame):
    texts = frame_texts(frame) - {"Pulg."} | {"Pulg."}
    assert all(text in EN for text in texts), sorted(text for text in texts if text not in EN)
    assert not (frame_texts(translate_frame(frame, "en")) & set(EN) - set(EN.values()))


def test_core_names_and_messages_are_translated():
    names = [*tables.EXPOSURE_LEVELS, *admixtures.CHEMICAL_ADMIXTURES, *admixtures.MINERAL_ADDITIONS,
             gradation.RETAINED_COLUMN]
    for limits in validation.TYPICAL_RANGES.values():
        names += [limits.label, limits.hint]
    assert all(name in EN for name in names), [name for name in names if name not in EN]


def test_translate_falls_back_and_fills_patterns():
    assert translate("Cemento", "en") == "Cement"
    assert translate("Cemento", "es") == "Cemento"
    assert translate("texto que no existe", "en") == "texto que no existe"
    assert translate("Bultos de 42.5 kg", "en") == "42.5 kg bags"
    frame = pd.DataFrame({"Material": ["Cemento", "Agua"], "Volumen (m³/m³)": [0.1, 0.2]})
    assert list(translate_frame(frame, "en").columns) == ["Material", "Volume (m³/m³)"]
    assert list(translate_frame(frame, "en")["Material"]) == ["Cement", "Water"]


def test_range_warning_in_english():
    warning = validation.check_typical_ranges({"sand_mf": 5.0}, None, None)[0]
    assert warning.message.startswith("Módulo de finura de la arena: 5")
    assert warning.message_in("en").startswith("Sand fineness modulus: 5 is high")


def test_pdf_report_in_english():
    from core import examples
    from core.field import field_batch_from_result
    from core.mix_design import MixDesignInputs, design_mix
    from core.report import build_report

    m, d = examples.EXAMPLE_MATERIALS, examples.EXAMPLE_DESIGN
    inputs = MixDesignInputs(slump_cm=d["slump_cm"], tmn_mm=19.0, strength=d["strength"],
                             strength_unit=d["strength_unit"], **{k: m[k] for k in (
                                 "cement_density", "sand_mf", "gravel_muc", "gravel_dg", "sand_df",
                                 "gravel_sample", "sand_sample")})
    result = design_mix(inputs)
    pdf = build_report(inputs, result, field=field_batch_from_result(result), lang="en")
    assert pdf.startswith(b"%PDF")
    assert build_report(inputs, result).startswith(b"%PDF")   # el español sigue siendo el idioma por defecto
