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
    assert [t.label for t in at.tabs] == ["01 · Materiales", "02 · Granulometría", "03 · Diseño", "04 · Resultados",
                                     "05 · Cilindros"]


def test_empty_form_shows_pending_steps_instead_of_stopping():
    at = run_app()
    # Sin datos ya no se corta la página: la pestaña Resultados lista lo que falta con atajos
    assert sum(b.label == "Ir →" for b in at.button) == 3
    assert any(b.label.startswith("Siguiente:") for b in at.button)


def test_example_data_shows_field_quantities():
    at = run_app()
    next(b for b in at.button if b.label == "Cargar datos de ejemplo").click().run()
    assert [n.label for n in at.number_input if n.key == "field_volume"] == ["Volumen de concreto (m³)"]
    at.number_input(key="field_volume").set_value(3.0).run()
    assert not at.exception
    assert any("Pide" in c.value and "bultos" in c.value for c in at.caption)


def test_admixtures_change_design():
    at = run_app()
    next(b for b in at.button if b.label == "Cargar datos de ejemplo").click().run()
    at.selectbox(key="adm_addition").set_value("Ceniza volante (clase F)").run()
    at.number_input(key="adm_replacement").set_value(20.0).run()
    assert not at.exception
    assert any("Aditivos y adiciones" in str(h.proto) for h in at.get("html"))


def test_cylinder_tab_evaluates_breaks():
    at = run_app()
    next(b for b in at.button if b.label == "Cargar datos de ejemplo").click().run()
    next(b for b in at.button if b.label == "Usar f'c del diseño").click().run()
    assert at.number_input(key="cyl_fc").value == 28.0
    assert not at.exception
    assert any("Ingresa la carga de rotura" in i.value for i in at.info)


def test_example_data_shows_budget():
    at = run_app()
    next(b for b in at.button if b.label == "Cargar datos de ejemplo").click().run()
    assert not at.exception
    at.number_input(key="price_cement_bag").set_value(40000.0).run()
    assert not at.exception
    assert any("Costo de materiales por m³" in str(h.proto) for h in at.get("html"))


def test_example_data_offers_pdf_report():
    at = run_app()
    next(b for b in at.button if b.label == "Cargar datos de ejemplo").click().run()
    assert any(d.proto.label == "Descargar informe (PDF)" for d in at.get("download_button"))


def test_sidebar_offers_saving_the_design():
    at = run_app()
    assert any(d.proto.label == "Guardar diseño (JSON)" for d in at.get("download_button"))


def test_mobile_summary_is_rendered():
    at = run_app()
    next(b for b in at.button if b.label == "Cargar datos de ejemplo").click().run()
    assert not at.exception
    assert any("Pasos listos" in str(getattr(h, "proto", "")) for h in at.get("html"))


def test_history_panel_renders_in_sidebar():
    at = run_app()
    assert not at.exception
    assert any(b.label == "Guardar en el historial" for b in at.sidebar.button)
    next(b for b in at.button if b.label == "Cargar datos de ejemplo").click().run()
    next(b for b in at.sidebar.button if b.label == "Guardar en el historial").click().run()
    assert not at.exception


def test_out_of_range_data_shows_review_warnings():
    at = run_app()
    next(b for b in at.button if b.label == "Cargar datos de ejemplo").click().run()
    assert not any("Módulo de finura" in w.value for w in at.warning)
    at.number_input(key="sand_mf").set_value(3.6).run()
    assert not at.exception
    assert any("Módulo de finura de la arena" in w.value for w in at.warning)


def test_methodology_page_renders_reference_tables():
    at = run_app()
    at.switch_page("pages/metodologia.py").run()
    assert not at.exception
    titles = [s.value for s in at.subheader]
    assert sum(t.startswith("Tabla ") for t in titles) == 7


def test_form_data_survives_a_visit_to_the_methodology_page():
    at = run_app()
    next(b for b in at.button if b.label == "Cargar datos de ejemplo").click().run()
    at.switch_page("pages/metodologia.py").run()
    at.switch_page("app.py").run()
    assert not at.exception
    assert at.session_state["strength"] == 28.0
    assert any(d.proto.label == "Descargar informe (PDF)" for d in at.get("download_button"))


def test_compare_page_without_design_asks_to_complete_one():
    at = run_app()
    at.switch_page("pages/comparar.py").run()
    assert not at.exception
    assert any("Todavía no hay un diseño completo" in i.value for i in at.info)


def test_compare_page_variant_and_pinned_design():
    at = run_app()
    next(b for b in at.button if b.label == "Cargar datos de ejemplo").click().run()
    at.switch_page("pages/comparar.py").run()
    assert not at.exception
    assert len(at.dataframe) == 1                       # misma variante = A: tabla con diferencias en cero
    at.number_input(key="cmp_strength").set_value(31.0).run()
    assert not at.exception
    table = at.dataframe[0].value
    cement = table[table["Parámetro"] == "Cemento"].iloc[0]
    assert cement["Diferencia"].startswith("+")

    # Fijar A, volver, cambiar f'c en la calculadora y comparar contra el fijado
    next(b for b in at.button if b.label.startswith("Fijar este diseño")).click().run()
    at.switch_page("app.py").run()
    at.number_input(key="strength").set_value(21.0).run()
    at.switch_page("pages/comparar.py").run()
    assert not at.exception
    assert at.radio(key="cmp_source").value == "Diseño fijado"
    table = at.dataframe[0].value
    cement = table[table["Parámetro"] == "Cemento"].iloc[0]
    assert cement["Diferencia"].startswith("+")        # B (28 MPa fijado) lleva más cemento que A (21 MPa)
    assert at.session_state["strength"] == 21.0


def run_app_in_english():
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    at.query_params["lang"] = "en"
    return at.run()


def test_app_runs_in_english_with_the_sample_design():
    from core.i18n_en import EN

    at = run_app_in_english()
    assert not at.exception
    assert at.session_state["lang"] == "en"
    next(b for b in at.button if b.label == "Load sample data").click().run()
    assert not at.exception
    texts = [s.value for s in at.subheader] + [b.label for b in at.button] + [n.label for n in at.number_input]
    untranslated = [text for text in texts if text in EN and EN[text] != text]
    assert not untranslated, untranslated
    assert "Corrected final batch" in [s.value for s in at.subheader]
    assert any(d.proto.label == "Download report (PDF)" for d in at.get("download_button"))


def test_switching_language_keeps_the_active_tab_and_the_form():
    at = run_app()
    next(b for b in at.button if b.label == "Cargar datos de ejemplo").click().run()
    next(b for b in at.button if b.label.startswith("Siguiente")).click().run()   # -> Granulometría
    at.radio(key="lang").set_value("en").run()
    assert not at.exception
    assert at.session_state["flow_tab"] == "02 · Gradation"
    assert at.session_state["strength"] == 28.0


def test_other_pages_in_english():
    at = run_app_in_english()
    next(b for b in at.button if b.label == "Load sample data").click().run()
    at.switch_page("pages/metodologia.py").run()
    assert not at.exception
    assert "Table 1 · Recommended slumps" in [s.value for s in at.subheader]
    at.switch_page("pages/comparar.py").run()
    assert not at.exception
    assert "Design B" in [s.value for s in at.subheader]
    assert at.session_state["lang"] == "en"
