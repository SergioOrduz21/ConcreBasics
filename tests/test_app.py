"""Pruebas de humo de la interfaz Streamlit (sin navegador, con streamlit.testing)."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")
TIMEOUT = 60


def run_app():
    return AppTest.from_file(APP, default_timeout=TIMEOUT).run()


def test_app_loads_empty_form_without_errors():
    at = run_app()
    assert not at.exception
    labels = [b.label for b in at.button]
    assert "Cargar datos de ejemplo" in labels


def test_example_data_produces_full_design():
    at = run_app()
    next(b for b in at.button if b.label == "Cargar datos de ejemplo").click().run()
    assert not at.exception
    assert not at.error
    # La dosificación final y su descarga solo aparecen si el diseño se completó
    assert any(d.proto.label == "Descargar tabla de dosificación (CSV)" for d in at.get("download_button"))


def test_flow_is_split_in_four_tabs():
    at = run_app()
    assert [t.label for t in at.tabs] == ["01 · Materiales", "02 · Granulometría", "03 · Diseño", "04 · Resultados"]


def test_empty_form_shows_pending_steps_instead_of_stopping():
    at = run_app()
    # Sin datos ya no se corta la página: la pestaña Resultados lista lo que falta con atajos
    assert sum(b.label == "Ir →" for b in at.button) == 3
    assert any(b.label.startswith("Siguiente:") for b in at.button)
