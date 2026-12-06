from core import persistence
from core.history import DESIGN_MAX_CHARS, MAX_ENTRIES, entry_ids, make_entry, parse_entries

DEFAULTS = {"slump_cm": 0.0, "strength_unit": "MPa"}


def test_entry_round_trip_with_persistence():
    design = persistence.design_to_json({"slump_cm": 7.5, "strength_unit": "PSI"}, {'3/4"': 80.0}, {})
    e = make_entry("  Losa piso 2 ", design, {"Cemento": 350, "bad": "x"}, now=1_700_000_000)
    assert e["name"] == "Losa piso 2" and e["metrics"] == {"Cemento": 350.0}
    [back] = parse_entries([e])
    fields, gravel, _, skipped = persistence.design_from_json(back["design"], DEFAULTS)
    assert fields == {"slump_cm": 7.5, "strength_unit": "PSI"} and gravel == {'3/4"': 80.0} and not skipped


def test_parse_rejects_untrusted_shapes():
    raw = ["basura", {"id": 3, "design": "{}"}, {"id": "d1"}, {"id": "d2", "design": "x" * (DESIGN_MAX_CHARS + 1)},
           {"id": "d3", "design": "{}", "name": "<b>x</b>" * 50, "metrics": {"a": "b", "c": True, "d": 2}},
           {"id": "d3", "design": "{}"}]
    [e] = parse_entries(raw)
    assert e["id"] == "d3" and len(e["name"]) == 60 and e["metrics"] == {"d": 2.0}
    assert parse_entries({"x": 1}) == []
    assert entry_ids(raw) == ["", "", "d1", "d2", "d3", "d3"]


def test_limit_and_order():
    raw = [make_entry(str(i), "{}", now=1_700_000_000 + i) for i in range(MAX_ENTRIES + 5)]
    entries = parse_entries(raw)
    assert len(entries) == MAX_ENTRIES and entries[0]["name"] == str(MAX_ENTRIES + 4)
