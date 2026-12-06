"""Estilo visual "ingeniería" de ConcreBasics.

Híbrido entre el DESIGN.md (superficies blanco/gris cálido, texto grafito,
títulos delgados, naranja solo como acento, sin sombras) y la línea de
autodesk.com (cabecera negra, franjas alternas, botones rectangulares).

Todo lo que es Streamlit-específico (CSS inyectado, HTML de tarjetas) vive aquí
para que ``app.py`` solo arme el flujo y ``core`` siga sin dependencias de UI.
"""

from contextlib import contextmanager
from html import escape

import streamlit as st

from .i18n import t

# Paleta (DESIGN.md)
GRAPHITE = "#202020"
STEEL = "#4d4d4d"
SLATE = "#6b6b6b"  # antes #828282 (3,8:1); #6b6b6b da 5,3:1 sobre blanco y ≥ 4,5:1 sobre gris (WCAG 1.4.3)
ASH = "#efefef"
FOG = "#f5f5f5"
MIST = "#e8e8e8"
EMBER = "#ff682c"
# Naranja oscurecido para texto pequeño sobre fondo claro (≥ 4,5:1 sobre blanco y gris; WCAG 1.4.3).
# EMBER (2,9:1 sobre blanco) queda para acentos, bordes y texto sobre la cabecera negra.
EMBER_TEXT = "#c2410c"
BRASS = "#816729"

MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
DISPLAY = "'Inter Tight', 'Inter', ui-sans-serif, system-ui, sans-serif"

_CSS = f"""
<style>
:root {{
  --graphite: {GRAPHITE}; --steel: {STEEL}; --slate: {SLATE};
  --ash: {ASH}; --fog: {FOG}; --mist: {MIST};
  --ember: {EMBER}; --ember-text: {EMBER_TEXT}; --brass: {BRASS};
  --mono: {MONO}; --display: {DISPLAY};
}}

/* ---------- Lienzo ---------- */
.block-container {{ max-width: 1200px; padding-top: 0 !important; padding-bottom: 4rem; }}
[data-testid="stHeader"] {{ background: transparent; }}
/* La cabecera de Streamlit queda sobre el hero negro: sus botones (abrir la barra
   lateral, menú) van en claro para que se vean, con foco visible en naranja */
[data-testid="stHeader"] [data-testid="stExpandSidebarButton"],
[data-testid="stHeader"] [data-testid="stToolbar"] button {{ color: #ffffff; }}
[data-testid="stHeader"] [data-testid="stExpandSidebarButton"] [data-testid="stIconMaterial"],
[data-testid="stHeader"] [data-testid="stToolbar"] button [data-testid="stIconMaterial"],
[data-testid="stHeader"] [data-testid="stToolbar"] button svg {{ color: #ffffff; fill: currentColor; }}
[data-testid="stHeader"] [data-testid="stExpandSidebarButton"]:hover,
[data-testid="stHeader"] [data-testid="stToolbar"] button:hover {{ background: rgba(255, 255, 255, 0.14); }}
[data-testid="stHeader"] [data-testid="stExpandSidebarButton"]:focus-visible,
[data-testid="stHeader"] [data-testid="stToolbar"] button:focus-visible {{
  outline: 2px solid var(--ember); outline-offset: 2px; }}
[data-testid="stMain"] {{ overflow-x: clip; }}

/* Títulos: delgados y con tracking negativo */
h1, h2, h3, h4 {{ letter-spacing: -0.02em; }}
[data-testid="stMain"] h3 {{ font-size: 1.35rem; color: var(--graphite); }}
[data-testid="stMain"] h4 {{ font-size: 1.05rem; color: var(--graphite); }}

/* Links: texto grafito con subrayado naranja */
[data-testid="stMain"] a, [data-testid="stSidebar"] a {{
  text-decoration-color: var(--ember) !important; text-underline-offset: 3px;
}}

/* ---------- Franjas alternas a todo lo ancho ---------- */
[class*="st-key-band-"] {{
  padding: 3.5rem 0 3rem 0;
  box-shadow: 0 0 0 100vmax var(--band-bg);
  clip-path: inset(0 -100vmax);
  background: var(--band-bg);
}}
[class*="st-key-band-white-"] {{ --band-bg: #ffffff; }}
[class*="st-key-band-ash-"] {{ --band-bg: {FOG}; }}
[class*="st-key-band-ash-"] [data-testid="stDataFrame"],
[class*="st-key-band-ash-"] [data-testid="stTable"] {{ background: #ffffff; }}

/* Encabezado de sección: índice monoespaciado + título delgado */
.cb-section {{ margin: 0 0 1.75rem 0; }}
.cb-section .cb-index {{
  font-family: var(--mono); font-size: 0.8rem; color: var(--ember-text);
  letter-spacing: 0.08em; display: flex; align-items: center; gap: 0.75rem;
}}
.cb-section .cb-index::after {{ content: ""; flex: 1; height: 1px; background: #d6d6d6; }}
.cb-section h2 {{
  font-family: var(--display); font-weight: 400; font-size: 2.4rem; line-height: 1.1;
  letter-spacing: -0.02em; color: var(--graphite); margin: 0.6rem 0 0 0; padding: 0;
}}
.cb-section p {{ color: var(--steel); font-size: 1rem; margin: 0.6rem 0 0 0; max-width: 46rem; }}

/* ---------- Cabecera negra (hero) ---------- */
.st-key-hero {{
  background: #111111; box-shadow: 0 0 0 100vmax #111111; clip-path: inset(0 -100vmax);
  padding: 0 0 3.5rem 0; margin-bottom: 0;
}}
.cb-nav {{
  display: flex; align-items: center; justify-content: space-between;
  padding: 3.6rem 0 1.1rem 0; border-bottom: 1px solid #2c2c2c;
}}
.cb-brand {{ display: flex; align-items: center; gap: 0.6rem; color: #fff; font-family: var(--display);
  font-size: 1.15rem; letter-spacing: -0.01em; }}
.cb-brand .cb-mark {{ width: 14px; height: 14px; background: var(--ember); display: inline-block; }}
.cb-brand b {{ font-weight: 600; }}
.cb-nav-links {{ display: flex; gap: 1.75rem; font-size: 0.85rem; }}
.cb-nav-links span, .cb-nav-links a {{ color: #b5b5b5 !important; text-decoration: none !important; }}
.cb-nav-links a:hover {{ color: #fff !important; }}
.cb-eyebrow {{ font-family: var(--mono); font-size: 0.78rem; color: var(--ember); letter-spacing: 0.1em;
  text-transform: uppercase; margin-top: 3.25rem; }}
.cb-hero-title {{ font-family: var(--display); font-weight: 300; color: #fff; font-size: 4.1rem;
  line-height: 0.98; letter-spacing: -0.03em; margin: 1rem 0 0 0; max-width: 54rem; }}
.cb-hero-sub {{ color: #bdbdbd; font-size: 1.125rem; line-height: 1.45; margin: 1.4rem 0 2rem 0; max-width: 40rem; }}
.cb-hero-specs {{ display: flex; gap: 2.5rem; margin-top: 2.6rem; padding-top: 1.25rem; border-top: 1px solid #2c2c2c;
  font-family: var(--mono); font-size: 0.78rem; color: #8f8f8f; flex-wrap: wrap; }}
.cb-hero-specs b {{ color: #fff; font-weight: 400; display: block; font-size: 0.95rem; margin-top: 0.2rem; }}

/* Botones dentro de la cabecera: blanco relleno + fantasma */
.st-key-hero [data-testid="stBaseButton-primary"] {{
  background: #fff; color: #111; border: 1px solid #fff;
}}
.st-key-hero [data-testid="stBaseButton-primary"]:hover {{ background: #e8e8e8; border-color: #e8e8e8; color: #111; }}
.st-key-hero [data-testid="stBaseButton-secondary"] {{
  background: transparent; color: #fff; border: 1px solid #6b6b6b;
}}
.st-key-hero [data-testid="stBaseButton-secondary"]:hover {{ border-color: #fff; color: #fff; }}

/* Enlaces de página (st.page_link) dentro de la cabecera: botón fantasma */
.st-key-hero [data-testid="stPageLink"] a {{
  border: 1px solid #6b6b6b; border-radius: 0; padding: 0.55rem 1.25rem; justify-content: center;
  min-height: 42px; box-sizing: border-box; margin-top: 4px;
  background: transparent; text-decoration: none !important;
}}
.st-key-hero [data-testid="stPageLink"] a:hover {{ border-color: #fff; background: transparent; }}
.st-key-hero [data-testid="stPageLink"] a p, .st-key-hero [data-testid="stPageLink"] a span {{ color: #fff !important; }}

/* Fórmulas y listas de la página de metodología */
.cb-formula {{ font-family: var(--mono); font-size: 0.9rem; color: var(--graphite); background: #fff;
  border: 1px solid var(--mist); border-left: 2px solid var(--ember); padding: 0.55rem 0.9rem; margin: 0.35rem 0 0.9rem 0;
  white-space: pre-wrap; line-height: 1.7; }}

/* ---------- Botones generales: rectangulares, sin sombra ---------- */
[data-testid^="stBaseButton"] {{ border-radius: 0 !important; box-shadow: none !important;
  padding: 0.55rem 1.25rem; font-weight: 500; }}
[data-testid="stDownloadButton"] button {{ background: var(--graphite); color: #fff; border-color: var(--graphite); }}
[data-testid="stDownloadButton"] button:hover {{ background: #000; color: #fff; border-color: var(--ember); }}

/* Foco visible con teclado (WCAG 2.4.7). La regla de arriba quita la sombra de Streamlit,
   que era su indicador de foco, así que aquí se reemplaza por un contorno. */
[data-testid^="stBaseButton"]:focus-visible, [data-testid="stDownloadButton"] button:focus-visible {{
  outline: 2px solid var(--graphite) !important; outline-offset: 2px;
}}
.st-key-hero [data-testid^="stBaseButton"]:focus-visible, .st-key-hero a:focus-visible {{
  outline: 2px solid #fff !important; outline-offset: 3px;
}}
/* Las etiquetas de los botones de la cabecera pasan a otra línea en vez de cortarse con "…". */
.st-key-hero [data-testid^="stBaseButton"] * {{
  white-space: normal !important; overflow: visible !important; text-overflow: clip !important;
}}

/* ---------- Avisos: neutros, con filo de color ---------- */
[data-testid="stAlert"] > div {{ border-radius: 0; border-left: 3px solid var(--graphite); }}
[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) > div,
[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) > div {{ border-left-color: var(--ember); }}

/* Tablas estáticas centradas */
[data-testid="stTable"] th, [data-testid="stTable"] td {{ text-align: center !important; }}
[data-testid="stTable"] td {{ font-variant-numeric: tabular-nums; }}

/* ---------- Lecturas (resultado puntual) ---------- */
.cb-readout {{
  background: #fff; border: 1px solid var(--mist); border-top: 2px solid var(--graphite);
  border-radius: 6px 0 0 0; padding: 1.1rem 1.4rem 1.2rem; margin: 0.75rem 0 1rem 0;
  display: flex; align-items: center; justify-content: space-between; gap: 1.5rem; flex-wrap: wrap;
}}
.cb-readout .cb-label {{ font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.09em; color: var(--slate); font-weight: 500; }}
.cb-readout .cb-note {{ font-size: 0.85rem; color: var(--steel); margin-top: 0.3rem; }}
.cb-readout .cb-value {{ font-family: var(--mono); font-size: 1.9rem; color: var(--graphite); white-space: nowrap; }}
.cb-readout .cb-value small {{ font-size: 0.9rem; color: var(--slate); margin-left: 0.35rem; }}
.cb-readout.cb-accent {{ border-top-color: var(--ember); }}

/* ---------- Ficha técnica (tarjetas de datos) ---------- */
.cb-sheet {{ background: #fff; border: 1px solid var(--mist); border-radius: 6px 0 0 0; margin: 0.75rem 0 1.25rem 0; }}
.cb-sheet-head {{ display: flex; justify-content: space-between; align-items: center;
  padding: 0.7rem 1.25rem; background: var(--graphite); color: #fff; border-radius: 6px 0 0 0;
  font-family: var(--mono); font-size: 0.74rem; letter-spacing: 0.08em; text-transform: uppercase; }}
.cb-sheet-head span:last-child {{ color: var(--ember); }}
.cb-sheet-row {{ display: grid; grid-template-columns: 1fr auto; gap: 1rem; align-items: baseline;
  padding: 0.7rem 1.25rem; border-top: 1px solid var(--mist); }}
.cb-sheet-row:first-of-type {{ border-top: none; }}
.cb-sheet-row .k {{ color: var(--steel); font-size: 0.92rem; }}
.cb-sheet-row .v {{ font-family: var(--mono); font-size: 0.98rem; color: var(--graphite); text-align: right; white-space: nowrap; }}
.cb-sheet-row .v small {{ color: var(--slate); font-size: 0.78rem; margin-left: 0.35rem; }}

.cb-stats {{ display: grid; grid-template-columns: repeat(4, 1fr); border: 1px solid var(--mist);
  background: #fff; margin: 0.75rem 0 1rem 0; }}
.cb-stat {{ padding: 1.4rem 1.4rem 1.5rem; border-left: 1px solid var(--mist); }}
.cb-stat:first-child {{ border-left: none; }}
.cb-stat .cb-label {{ font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.09em; color: var(--slate); font-weight: 500; }}
.cb-stat .cb-code {{ font-family: var(--mono); font-size: 0.72rem; color: var(--ember-text); float: right; }}
.cb-stat .cb-value {{ font-family: var(--mono); font-size: 2.1rem; color: var(--graphite); margin-top: 0.9rem; line-height: 1; }}
.cb-stat .cb-unit {{ font-family: var(--mono); font-size: 0.8rem; color: var(--slate); margin-top: 0.45rem; }}
@media (max-width: 900px) {{
  .cb-stats {{ grid-template-columns: repeat(2, 1fr); }}
  .cb-stat:nth-child(3) {{ border-left: none; }}
  .cb-stat:nth-child(n+3) {{ border-top: 1px solid var(--mist); }}
  .cb-hero-title {{ font-size: 2.8rem; }}
}}
@media (max-width: 480px) {{
  .cb-nav-links span:first-child {{ display: none; }}  /* en móvil solo queda la versión */
}}

/* ---------- Barra lateral ---------- */
[data-testid="stSidebar"] .cb-side-brand {{ display: flex; align-items: center; gap: 0.55rem; font-family: var(--display);
  font-size: 1.2rem; color: var(--graphite); margin-bottom: 0.4rem; }}
[data-testid="stSidebar"] .cb-side-brand .cb-mark {{ width: 12px; height: 12px; background: var(--ember); display: inline-block; }}

/* ---------- Pestañas del flujo (Materiales -> Resultados) ---------- */
[data-testid="stMain"] [data-testid="stTabs"] [role="tablist"] {{
  position: sticky; top: 0; z-index: 50; background: #fff; gap: 0;
  box-shadow: 0 0 0 100vmax #fff; clip-path: inset(0 -100vmax);
  border-bottom: 1px solid var(--mist);
}}
[data-testid="stMain"] [data-testid="stTabs"] [role="tab"] {{
  font-family: var(--mono); font-size: 0.8rem; letter-spacing: 0.06em; text-transform: uppercase;
  color: var(--slate); padding: 1.15rem 1.6rem 1.05rem 0; margin-right: 1.6rem; height: auto;
}}
[data-testid="stMain"] [data-testid="stTabs"] [role="tab"] p {{ font-size: 0.8rem; }}
[data-testid="stMain"] [data-testid="stTabs"] [role="tab"]:hover,
[data-testid="stMain"] [data-testid="stTabs"] [role="tab"][aria-selected="true"] {{ color: var(--graphite); }}
[data-testid="stMain"] [data-testid="stTabs"] .react-aria-SelectionIndicator {{ background: var(--ember) !important; height: 2px; }}
[data-testid="stMain"] [data-testid="stTabs"] [role="tabpanel"] {{ padding-top: 0; }}

/* ---------- Móvil: pestañas desplazables, sin chocar con el botón de la barra lateral ---------- */
@media (max-width: 768px) {{
  [data-testid="stMain"] [data-testid="stTabs"] [role="tablist"] {{
    padding-left: 2.4rem; padding-right: 2.4rem; overflow-x: auto; scrollbar-width: none;
  }}
  [data-testid="stMain"] [data-testid="stTabs"] [role="tablist"]::-webkit-scrollbar {{ display: none; }}
  [data-testid="stMain"] [data-testid="stTabs"] [role="tab"] {{ margin-right: 1.1rem; padding-right: 0; flex-shrink: 0; }}
  [data-testid="stMain"] [data-testid="stTabs"] [role="tab"] p {{ font-size: 0.72rem; white-space: nowrap; }}
  .cb-stat .cb-code {{ display: none; }}
  .cb-stat {{ padding: 1.1rem 1rem 1.2rem; }}
  .cb-stat .cb-value {{ font-size: 1.6rem; }}
  .cb-section h2 {{ font-size: 1.9rem; }}
  [class*="st-key-band-"] {{ padding: 2.5rem 0 2rem 0; }}
}}

/* ---------- Resumen compacto (solo móvil, donde la barra lateral está cerrada) ---------- */
.st-key-mobile-summary {{ display: none; }}
@media (max-width: 768px) {{ .st-key-mobile-summary {{ display: block; }} }}
.cb-mini {{ display: grid; grid-template-columns: repeat(2, 1fr); border: 1px solid var(--mist); background: #fff;
  margin: 1.25rem 0 0.5rem 0; }}
.cb-mini div {{ padding: 0.65rem 0.9rem; border-top: 1px solid var(--mist); }}
.cb-mini div:nth-child(-n+2) {{ border-top: none; }}
.cb-mini div:nth-child(even) {{ border-left: 1px solid var(--mist); }}
.cb-mini span {{ display: block; font-size: 0.66rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--slate); }}
.cb-mini b {{ font-family: var(--mono); font-weight: 400; font-size: 1rem; color: var(--graphite); }}

/* ---------- Resumen en vivo (barra lateral) ---------- */
.cb-live {{ background: #fff; border: 1px solid var(--mist); border-radius: 6px 0 0 0; margin: 0.9rem 0 0.25rem 0; }}
.cb-live-head {{ display: flex; justify-content: space-between; align-items: center; padding: 0.6rem 0.9rem;
  background: var(--graphite); color: #fff; border-radius: 6px 0 0 0;
  font-family: var(--mono); font-size: 0.7rem; letter-spacing: 0.08em; text-transform: uppercase; }}
.cb-live-head .cb-dot {{ width: 7px; height: 7px; background: var(--ember); display: inline-block; }}
.cb-live-steps {{ display: grid; grid-template-columns: repeat(4, 1fr); border-bottom: 1px solid var(--mist); }}
.cb-live-steps div {{ padding: 0.55rem 0.2rem 0.5rem; text-align: center; font-family: var(--mono); font-size: 0.66rem;
  color: var(--slate); border-left: 1px solid var(--mist); border-top: 2px solid transparent; }}
.cb-live-steps div:first-child {{ border-left: none; }}
.cb-live-steps div.done {{ color: var(--graphite); border-top-color: var(--ember); }}
.cb-live-steps div b {{ display: block; font-weight: 400; font-size: 0.6rem; letter-spacing: 0.06em;
  text-transform: uppercase; margin-top: 0.15rem; }}
.cb-live-steps div.done b {{ color: var(--ember-text); }}
.cb-live-row {{ display: flex; justify-content: space-between; gap: 0.75rem; padding: 0.5rem 0.9rem;
  border-top: 1px solid var(--mist); font-size: 0.82rem; }}
.cb-live-row:first-of-type {{ border-top: none; }}
.cb-live-row .k {{ color: var(--steel); }}
.cb-live-row .v {{ font-family: var(--mono); color: var(--graphite); white-space: nowrap; }}
.cb-live-row .v.empty {{ color: #b5b5b5; }}

/* ---------- Pie ---------- */
.cb-footer {{ display: flex; justify-content: space-between; gap: 1rem; flex-wrap: wrap; padding: 1.5rem 0 0;
  border-top: 1px solid var(--mist); font-size: 0.8rem; color: var(--slate); margin-top: 3rem; }}
.cb-footer .cb-mono {{ font-family: var(--mono); }}
.cb-footer .cb-privacy {{ flex-basis: 100%; font-size: 0.75rem; }}
.cb-footer a {{ color: var(--graphite) !important; }}
</style>
"""


def apply_style():
    """Inyecta la hoja de estilos. Llamar una vez, justo después de set_page_config."""
    st.html(_CSS)


def _fmt(value, decimals):
    return f"{value:,.{decimals}f}"


@contextmanager
def hero(title, subtitle, version, specs, eyebrow="Diseño de mezclas · Concreto de peso normal"):
    """Cabecera negra a todo lo ancho. Lo que se ponga dentro del ``with`` (botones) queda en la franja negra."""
    specs_html = "".join(f"<div>{escape(k)}<b>{escape(v)}</b></div>" for k, v in specs)
    with st.container(key="hero"):
        st.html(f"""
        <div class="cb-nav">
          <div class="cb-brand"><span class="cb-mark"></span><span><b>Concre</b>Basics</span></div>
          <div class="cb-nav-links">
            <span>{escape(t("Método ACI 211.1"))}</span><span>v{escape(version)}</span>
          </div>
        </div>
        <div class="cb-eyebrow">{escape(eyebrow)}</div>
        <h1 class="cb-hero-title">{escape(title)}</h1>
        <p class="cb-hero-sub">{escape(subtitle)}</p>
        """)
        yield
        st.html(f'<div class="cb-hero-specs">{specs_html}</div>')


_band_counter = {"n": 0}


@contextmanager
def section(index, title, description=None):
    """Sección en franja a todo lo ancho; alterna blanco / gris automáticamente."""
    _band_counter["n"] += 1
    tone = "white" if _band_counter["n"] % 2 else "ash"
    with st.container(key=f"band-{tone}-{_band_counter['n']}"):
        desc = f"<p>{escape(description)}</p>" if description else ""
        st.html(
            f'<div class="cb-section"><div class="cb-index">{index:02d}</div>'
            f"<h2>{escape(title)}</h2>{desc}</div>"
        )
        yield


def reset_sections():
    """Reinicia la alternancia de franjas (llamar al inicio de cada ejecución del script)."""
    _band_counter["n"] = 0


def readout(label, value, unit="", note=None, decimals=2, accent=False):
    """Lectura destacada: etiqueta a la izquierda, valor monoespaciado a la derecha."""
    shown = _fmt(value, decimals) if isinstance(value, (int, float)) else escape(str(value))
    note_html = f'<div class="cb-note">{escape(note)}</div>' if note else ""
    unit_html = f"<small>{escape(unit)}</small>" if unit else ""
    st.html(
        f'<div class="cb-readout{" cb-accent" if accent else ""}">'
        f'<div><div class="cb-label">{escape(label)}</div>{note_html}</div>'
        f'<div class="cb-value">{shown}{unit_html}</div></div>'
    )


def spec_sheet(title, rows, code=""):
    """Ficha técnica: filas (etiqueta, valor, unidad, decimales)."""
    body = []
    for label, value, unit, decimals in rows:
        shown = _fmt(value, decimals) if isinstance(value, (int, float)) else escape(str(value))
        unit_html = f"<small>{escape(unit)}</small>" if unit else ""
        body.append(f'<div class="cb-sheet-row"><span class="k">{escape(label)}</span>'
                    f'<span class="v">{shown}{unit_html}</span></div>')
    st.html(
        f'<div class="cb-sheet"><div class="cb-sheet-head"><span>{escape(title)}</span>'
        f'<span>{escape(code)}</span></div>{"".join(body)}</div>'
    )


def stat_grid(items):
    """Fila de cifras clave: (código, etiqueta, valor, unidad, decimales)."""
    cells = "".join(
        f'<div class="cb-stat"><span class="cb-code">{escape(code)}</span>'
        f'<div class="cb-label">{escape(label)}</div>'
        f'<div class="cb-value">{_fmt(value, decimals)}</div>'
        f'<div class="cb-unit">{escape(unit)}</div></div>'
        for code, label, value, unit, decimals in items
    )
    st.html(f'<div class="cb-stats">{cells}</div>')


def sidebar_brand(caption):
    st.html('<div class="cb-side-brand"><span class="cb-mark"></span><span><b>Concre</b>Basics</span></div>')
    st.caption(caption)


# Aviso de privacidad (checklist L-06 / L-21): la app no recoge datos personales, pero la
# plataforma de alojamiento sí pone cookies de analítica propias.
PRIVACY_NOTE = (
    "ConcreBasics no pide ni guarda datos personales; los datos que ingresas solo se usan para el cálculo. "
    "La app está alojada en Streamlit Community Cloud, que usa sus propias cookies de analítica."
)
PRIVACY_URL = "https://streamlit.io/privacy"


def footer(version):
    st.html(
        f'<div class="cb-footer"><span class="cb-mono">ConcreBasics v{escape(version)} · ACI 211.1</span>'
        f'<span>{escape(t("Los resultados son una guía de diseño y deben validarse con mezclas de prueba"))}</span>'
        f'<span class="cb-privacy">{escape(t(PRIVACY_NOTE))} '
        f'<a href="{PRIVACY_URL}" target="_blank">{escape(t("Política de privacidad de Streamlit"))}</a></span></div>'
    )


def live_summary(steps, rows):
    """Resumen en vivo para la barra lateral.

    steps: [(etiqueta de pestaña "01 · Materiales", completada?)]
    rows:  [(etiqueta, valor ya formateado o "—")]
    """
    steps_html = "".join(
        f'<div class="{"done" if done else ""}" title="{escape(label.split(" · ")[1])}">'
        f'{escape(label.split(" · ")[0])}<b>{t("listo") if done else t("falta")}</b></div>'
        for label, done in steps
    )
    rows_html = "".join(
        f'<div class="cb-live-row"><span class="k">{escape(k)}</span>'
        f'<span class="v{" empty" if v == "—" else ""}">{escape(v)}</span></div>'
        for k, v in rows
    )
    st.html(
        '<div class="cb-live"><div class="cb-live-head"><span>' + escape(t("Resumen en vivo")) + '</span><span class="cb-dot"></span></div>'
        f'<div class="cb-live-steps">{steps_html}</div>{rows_html}</div>'
    )


def scroll_to_tabs():
    """Desplaza la página hasta la barra de pestañas (después de cambiar de paso con un botón)."""
    st.html(
        """<script>
        setTimeout(() => {
          const tabs = document.querySelector('[data-testid="stMain"] [data-testid="stTabs"]');
          if (tabs) tabs.scrollIntoView({behavior: "smooth", block: "start"});
        }, 150);
        </script>""",
        unsafe_allow_javascript=True,
    )


def mini_summary(items):
    """Resumen compacto en la página (se muestra solo en móvil): [(etiqueta, valor)]."""
    cells = "".join(f"<div><span>{escape(k)}</span><b>{escape(v)}</b></div>" for k, v in items)
    st.html(f'<div class="cb-mini">{cells}</div>')


def formula(*lines):
    """Fórmulas monoespaciadas con filo naranja, una por línea."""
    st.html('<div class="cb-formula">' + "<br>".join(escape(line) for line in lines) + "</div>")
