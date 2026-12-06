"""Informe del diseño de mezcla en PDF, con la misma estética de la app.

Sin dependencias de interfaz: recibe las entradas y el resultado de
``design_mix`` y devuelve los bytes del PDF, listos para descargar o guardar.

    from core.report import build_report
    pdf_bytes = build_report(inputs, result, gravel_gradation=tabla, field=batch)

Usa fpdf2 y las fuentes DejaVu que ya trae matplotlib (soportan tildes, ³, ·, ±),
así que no hay que distribuir archivos de fuentes.
"""

import io
import os
from contextvars import ContextVar
from datetime import date as _date

import matplotlib
from fpdf import FPDF

from . import __version__
from .i18n import translate
from .plots import gradation_curve

# Idioma del informe que se está armando (ContextVar: cada sesión/hilo tiene el suyo)
_LANG = ContextVar("report_lang", default="es")


def _t(text):
    return translate(text, _LANG.get())

# Paleta de la app (ui/style.py)
INK = (17, 17, 17)
GRAPHITE = (32, 32, 32)
STEEL = (77, 77, 77)
SLATE = (130, 130, 130)
MIST = (232, 232, 232)
FOG = (245, 245, 245)
EMBER = (255, 104, 44)
WHITE = (255, 255, 255)

_FONT_DIR = os.path.join(matplotlib.get_data_path(), "fonts", "ttf")

DISCLAIMER = ("Los resultados son una guía de diseño basada en las tablas del ACI 211.1. Toda dosificación "
              "debe validarse con mezclas de prueba en laboratorio antes de usarse en obra.")


def _fmt(value, decimals=2, unit=""):
    if value is None:
        return "—"
    if isinstance(value, str):
        text = value
    else:
        text = f"{value:,.{decimals}f}"
    return f"{text} {unit}".strip()


class _Report(FPDF):
    def __init__(self, title, project, report_date):
        super().__init__(format="A4", unit="mm")
        self.report_title = title
        self.project = project
        self.report_date = report_date
        self.section_no = 0
        self.add_font("Sans", "", os.path.join(_FONT_DIR, "DejaVuSans.ttf"))
        self.add_font("Sans", "B", os.path.join(_FONT_DIR, "DejaVuSans-Bold.ttf"))
        self.add_font("Mono", "", os.path.join(_FONT_DIR, "DejaVuSansMono.ttf"))
        self.set_auto_page_break(True, margin=20)
        self.set_margins(16, 16, 16)
        self.alias_nb_pages()

    # ---------- cabecera y pie ----------
    def header(self):
        if self.page_no() == 1:
            self._cover_header()
            return
        self.set_y(8)
        self.set_font("Mono", size=7)
        self.set_text_color(*SLATE)
        self.cell(0, 5, f"CONCREBASICS · {self.report_title.upper()}", align="L")
        self.set_x(self.l_margin)
        self.cell(0, 5, self.project or "", align="R")
        self.set_draw_color(*MIST)
        self.line(self.l_margin, 14, self.w - self.r_margin, 14)
        self.set_y(20)

    def _cover_header(self):
        self.set_fill_color(*INK)
        self.rect(0, 0, self.w, 62, "F")
        self.set_fill_color(*EMBER)
        self.rect(self.l_margin, 14, 3.2, 3.2, "F")
        self.set_xy(self.l_margin + 5, 12.6)
        self.set_text_color(*WHITE)
        self.set_font("Sans", "B", 11)
        self.cell(self.get_string_width("Concre"), 6, "Concre")
        self.set_font("Sans", "", 11)
        self.cell(30, 6, "Basics")
        self.set_font("Mono", size=7.5)
        self.set_text_color(181, 181, 181)
        self.set_xy(self.l_margin, 13)
        self.cell(0, 5, f"ACI 211.1 · v{__version__}", align="R")
        self.set_draw_color(44, 44, 44)
        self.line(self.l_margin, 22, self.w - self.r_margin, 22)

        self.set_xy(self.l_margin, 28)
        self.set_font("Mono", size=7.5)
        self.set_text_color(*EMBER)
        self.cell(0, 4, _t("INFORME DE DISEÑO DE MEZCLA · CONCRETO DE PESO NORMAL"))
        self.set_xy(self.l_margin, 34)
        self.set_font("Sans", "", 20)
        self.set_text_color(*WHITE)
        self.cell(0, 9, self.project or _t("Diseño de mezcla de concreto"))
        self.set_xy(self.l_margin, 47)
        self.set_font("Mono", size=7.5)
        self.set_text_color(143, 143, 143)
        specs = [(_t("Método"), "ACI 211.1"), (_t("Unidad"), _t("1 m³ de concreto")), (_t("Fecha"), self.report_date)]
        x = self.l_margin
        for label, value in specs:
            self.set_xy(x, 47)
            self.set_text_color(143, 143, 143)
            self.cell(45, 4, label)
            self.set_xy(x, 51.5)
            self.set_text_color(*WHITE)
            self.set_font("Mono", size=9)
            self.cell(45, 5, value)
            self.set_font("Mono", size=7.5)
            x += 50
        self.set_y(72)

    def footer(self):
        self.set_y(-14)
        self.set_draw_color(*MIST)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.set_y(-12)
        self.set_font("Sans", size=6.5)
        self.set_text_color(*SLATE)
        self.multi_cell(150, 3.2, _t(DISCLAIMER))
        self.set_xy(self.l_margin, -12)
        self.set_font("Mono", size=7)
        self.cell(0, 4, f"{self.page_no()} / {{nb}}", align="R")

    # ---------- bloques ----------
    def section(self, title, description=None, min_space=40):
        if self.get_y() + min_space > self.h - self.b_margin:
            self.add_page()
        self.section_no += 1
        self.ln(3)
        y = self.get_y()
        self.set_font("Mono", size=7.5)
        self.set_text_color(*EMBER)
        self.cell(8, 4, f"{self.section_no:02d}")
        self.set_draw_color(214, 214, 214)
        self.line(self.l_margin + 9, y + 2, self.w - self.r_margin, y + 2)
        self.ln(6)
        self.set_font("Sans", "", 15)
        self.set_text_color(*GRAPHITE)
        self.cell(0, 7, title, new_x="LMARGIN", new_y="NEXT")
        if description:
            self.set_font("Sans", size=8.5)
            self.set_text_color(*STEEL)
            self.multi_cell(0, 4.4, description, new_x="LMARGIN", new_y="NEXT")
        self.ln(2.5)

    def sheet(self, title, rows, code="", x=None, width=None):
        """Ficha técnica: cabecera grafito y filas etiqueta / valor. Devuelve la y final."""
        x = self.l_margin if x is None else x
        width = (self.w - self.l_margin - self.r_margin) if width is None else width
        y = y_start = self.get_y()
        self.set_fill_color(*GRAPHITE)
        self.rect(x, y, width, 7, "F")
        self.set_xy(x + 4, y + 1.5)
        self.set_font("Mono", size=7)
        self.set_text_color(*WHITE)
        self.cell(width - 8, 4, title.upper())
        if code:
            self.set_xy(x + 4, y + 1.5)
            self.set_text_color(*EMBER)
            self.cell(width - 8, 4, code, align="R")
        y += 7
        self.set_draw_color(*MIST)
        for label, value in rows:
            self.set_xy(x + 4, y + 1.6)
            self.set_font("Sans", size=8.5)
            self.set_text_color(*STEEL)
            self.cell(width * 0.6, 4.5, label)
            self.set_xy(x + 4, y + 1.6)
            self.set_font("Mono", size=8.5)
            self.set_text_color(*GRAPHITE)
            self.cell(width - 8, 4.5, value, align="R")
            y += 7.5
            self.line(x, y, x + width, y)
        self.rect(x, y_start, width, y - y_start)
        self.set_y(y)
        return y

    def two_sheets(self, left, right, min_space=None):
        rows = max(len(left[1]), len(right[1]))
        need = 7 + 7.5 * rows + 6
        if self.get_y() + (min_space or need) > self.h - self.b_margin:
            self.add_page()
        gap = 5
        width = (self.w - self.l_margin - self.r_margin - gap) / 2
        y0 = self.get_y()
        y1 = self.sheet(*left, x=self.l_margin, width=width)
        self.set_y(y0)
        y2 = self.sheet(*right, x=self.l_margin + width + gap, width=width)
        self.set_y(max(y1, y2) + 5)

    def stats(self, items):
        """Fila de cifras clave: [(etiqueta, valor, unidad)]."""
        if self.get_y() + 28 > self.h - self.b_margin:
            self.add_page()
        width = (self.w - self.l_margin - self.r_margin) / len(items)
        y = self.get_y()
        self.set_draw_color(*MIST)
        self.rect(self.l_margin, y, width * len(items), 24)
        for i, (label, value, unit) in enumerate(items):
            x = self.l_margin + i * width
            if i:
                self.line(x, y, x, y + 24)
            self.set_xy(x + 4, y + 3.5)
            self.set_font("Sans", size=6.5)
            self.set_text_color(*SLATE)
            self.cell(width - 8, 3.5, label.upper())
            self.set_xy(x + 4, y + 3.5)
            self.set_font("Mono", size=6.5)
            self.set_text_color(*EMBER)
            self.cell(width - 8, 3.5, f"{i + 1:02d}", align="R")
            size = 15
            self.set_font("Mono", size=size)
            while size > 8 and self.get_string_width(value) > width - 8:
                size -= 0.5
                self.set_font("Mono", size=size)
            self.set_xy(x + 4, y + 9.5)
            self.set_text_color(*GRAPHITE)
            self.cell(width - 8, 7, value)
            self.set_xy(x + 4, y + 17.5)
            self.set_font("Mono", size=7)
            self.set_text_color(*SLATE)
            self.cell(width - 8, 3.5, unit)
        self.set_y(y + 29)

    def table(self, columns, rows, widths=None, align_first="L"):
        """Tabla simple: cabecera gris claro, filas con línea fina."""
        total = self.w - self.l_margin - self.r_margin
        widths = widths or [total / len(columns)] * len(columns)
        if self.get_y() + 8 + 6.5 * min(len(rows), 4) > self.h - self.b_margin:
            self.add_page()
        self.set_fill_color(239, 239, 239)
        self.set_draw_color(*MIST)
        self.set_font("Sans", "B", 7.5)
        self.set_text_color(*GRAPHITE)
        for i, (col, w) in enumerate(zip(columns, widths)):
            self.cell(w, 7, f" {col} ", border="B", fill=True, align=align_first if i == 0 else "R")
        self.ln(7)
        for row in rows:
            for i, (value, w) in enumerate(zip(row, widths)):
                self.set_font("Sans" if i == 0 else "Mono", size=8)
                self.set_text_color(*(STEEL if i == 0 else GRAPHITE))
                self.cell(w, 6.5, f" {value} ", border="B", align=align_first if i == 0 else "R")
            self.ln(6.5)
        self.ln(4)

    def note(self, text):
        self.set_font("Sans", size=7.5)
        self.set_text_color(*SLATE)
        self.multi_cell(0, 3.8, text, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def figures(self, items):
        """Figuras de matplotlib lado a lado, cada una con su rótulo: [(rótulo, figura)]."""
        gap = 5
        width = (self.w - self.l_margin - self.r_margin - gap * (len(items) - 1)) / len(items)
        height = max(width * fig.get_figheight() / fig.get_figwidth() for _, fig in items)
        if self.get_y() + height + 8 > self.h - self.b_margin:
            self.add_page()
        y = self.get_y()
        for n, (label, fig) in enumerate(items):
            x = self.l_margin + n * (width + gap)
            self.set_xy(x, y)
            self.set_font("Mono", size=7)
            self.set_text_color(*SLATE)
            self.cell(width, 4, label.upper())
            buffer = io.BytesIO()
            fig.savefig(buffer, format="png", dpi=220)
            buffer.seek(0)
            self.image(buffer, x=x, y=y + 5, w=width)
        self.set_y(y + 5 + height + 4)


def build_report(inputs, result, gravel_gradation=None, sand_gradation=None, field=None,
                 project_name="", report_date=None, lang="es") -> bytes:
    """Arma el informe PDF completo.

    inputs:            ``MixDesignInputs`` usados en el diseño.
    result:            ``MixDesignResult`` de ``design_mix``.
    gravel_gradation:  tabla de porcentajes de la grava (opcional, para la curva).
    sand_gradation:    tabla de porcentajes de la arena (opcional, para la curva).
    field:             ``FieldBatch`` de ``core.field`` (opcional, sección para obra).
    lang:              idioma del informe, "es" (por defecto) o "en".
    """
    token = _LANG.set(lang)
    try:
        return _build_report(inputs, result, gravel_gradation, sand_gradation, field, project_name, report_date)
    finally:
        _LANG.reset(token)


def _build_report(inputs, result, gravel_gradation, sand_gradation, field, project_name, report_date):
    i, r, c = inputs, result, result.correction
    report_date = report_date or _date.today().strftime("%d/%m/%Y")
    pdf = _Report(_t("Informe de diseño de mezcla"), project_name.strip(), report_date)
    pdf.add_page()

    # 01 · Datos de entrada
    pdf.section(_t("Datos de entrada"), _t("Propiedades de laboratorio de los materiales y parámetros de diseño."))
    pdf.two_sheets(
        (_t("Agregado grueso"), [
            (_t("Seco / húmedo / SSS"), f"{i.gravel_sample.dry_weight:g} / {i.gravel_sample.wet_weight:g} / "
                                         f"{i.gravel_sample.sss_weight:g} g"),
            (_t("Masa unitaria compacta (MUC)"), _fmt(i.gravel_muc, 0, "kg/m³")),
            (_t("Densidad aparente (dg)"), _fmt(i.gravel_dg, 0, "kg/m³")),
            (_t("TMN"), _fmt(i.tmn_mm, 1, "mm")),
        ], "M-01"),
        (_t("Agregado fino y cemento"), [
            (_t("Seco / húmedo / SSS"), f"{i.sand_sample.dry_weight:g} / {i.sand_sample.wet_weight:g} / "
                                         f"{i.sand_sample.sss_weight:g} g"),
            (_t("Módulo de finura (MF)"), _fmt(i.sand_mf, 2)),
            (_t("Densidad aparente (df)"), _fmt(i.sand_df, 0, "kg/m³")),
            (_t("Densidad del cemento"), _fmt(i.cement_density, 0, "kg/m³")),
        ], "M-02"),
    )
    pdf.sheet(_t("Parámetros de diseño"), [
        (_t("Asentamiento"), f"{i.slump_cm:g} cm"),
        (_t("Aire incluido"), _t("Sí · exposición {level}").format(level=_t(i.exposure_level).lower()) if i.has_added_air else _t("No (aire atrapado)")),
        (_t("Resistencia especificada f'c"), f"{i.strength:g} {i.strength_unit}"),
        (_t("Agua de mezcla"), _t("Manual") if i.water_content is not None else _t("Interpolada de la tabla ACI")),
    ], "D-01")
    pdf.ln(5)

    # 02 · Granulometría
    if gravel_gradation is not None or sand_gradation is not None:
        pdf.section(_t("Granulometría"), _t("Curvas granulométricas de los agregados (% que pasa)."), min_space=75)
        pdf.figures([(title, gradation_curve(table, lang=_LANG.get()))
                     for title, table in ((_t("Agregado grueso"), gravel_gradation), (_t("Agregado fino"), sand_gradation))
                     if table is not None])

    # 03 · Pasos del diseño
    pdf.section(_t("Pasos del diseño ACI 211.1"), _t("Valores obtenidos en cada paso para 1 m³ de concreto."))
    pdf.two_sheets(
        (_t("Aire, agua y cemento"), [
            (_t("Contenido de aire"), _fmt(r.air_percentage, 2, "%")),
            (_t("Agua de mezcla"), _fmt(r.water_content, 1, "kg/m³")),
            (_t("Relación agua/cemento"), _fmt(r.water_cement_ratio, 3)),
            (_t("Cemento"), _fmt(r.cement_weight, 1, "kg/m³")),
            (_t("Volumen de cemento"), _fmt(r.cement_vol, 4, "m³")),
        ], "C-01"),
        (_t("Agregados"), [
            (_t("Relación b/b0 (tabla)"), _fmt(r.coarse_factor, 3)),
            (_t("b0 = MUC / dg"), _fmt(r.b0, 4)),
            (_t("Grava: volumen / peso"), f"{r.gravel_vol:.4f} m³ · {r.gravel_weight:,.0f} kg"),
            (_t("Arena: volumen / peso"), f"{r.sand_vol:.4f} m³ · {r.sand_weight:,.0f} kg"),
            (_t("Volumen de agua / aire"), f"{r.water_vol:.4f} / {r.air_vol:.4f} m³"),
        ], "G-01"),
    )

    # 04 · Corrección por humedad
    pdf.section(_t("Corrección por humedad"), _t("Ajuste de pesos y agua por la humedad y absorción de los agregados."))
    pdf.two_sheets(
        (_t("Agregado grueso"), [
            (_t("Humedad / absorción"), f"{c.gravel.moisture * 100:.2f} % / {c.gravel.absorption * 100:.2f} %"),
            (_t("Peso húmedo de diseño"), _fmt(c.gravel.wet_weight_mix, 2, "kg/m³")),
            (_t("Corrección de agua"), f"{c.gravel.water_correction:+.2f} kg/m³"),
        ], "H-01"),
        (_t("Agregado fino"), [
            (_t("Humedad / absorción"), f"{c.sand.moisture * 100:.2f} % / {c.sand.absorption * 100:.2f} %"),
            (_t("Peso húmedo de diseño"), _fmt(c.sand.wet_weight_mix, 2, "kg/m³")),
            (_t("Corrección de agua"), f"{c.sand.water_correction:+.2f} kg/m³"),
        ], "H-02"),
    )
    for message in r.warnings:
        pdf.note(_t("Aviso: {message}").format(message=_t(message)))

    # 05 · Dosificación final
    pdf.section(_t("Dosificación final por m³"), _t("Cantidades corregidas que se deben dosificar."), min_space=90)
    pdf.stats([
        (_t("Cemento"), _fmt(r.cement_weight, 1), "kg/m³"),
        (_t("Grava húmeda"), _fmt(c.gravel.wet_weight_mix, 1), "kg/m³"),
        (_t("Arena húmeda"), _fmt(c.sand.wet_weight_mix, 1), "kg/m³"),
        (_t("Agua corregida"), _fmt(c.corrected_water, 1), "kg/m³"),
    ])
    columns = list(r.summary.columns)
    rows = [[_t(row[0])] + [f"{v:.4f}" if "Volumen" in col else f"{v:,.2f}" for col, v in zip(columns[1:], row[1:])]
            for row in r.summary.itertuples(index=False)]
    total = pdf.w - pdf.l_margin - pdf.r_margin
    headers = [_t(col.replace(" (kg/m³)", "").replace(" (m³/m³)", "")) for col in columns]
    pdf.table(headers, rows, widths=[total * 0.24] + [total * 0.19] * (len(columns) - 1))
    pdf.note(_t("Pesos en kg por m³ de concreto; volúmenes en m³ por m³."))

    # 06 · Para obra
    if field is not None:
        f = field
        total_volume = f.volume_m3 * (1 + f.waste_pct / 100)
        pdf.section(_t("Cantidades para obra"),
                    _t("Para {volume} m³ con {waste} % de desperdicio ({total} m³), bultos de {bag} kg.").format(
                        volume=f"{f.volume_m3:g}", waste=f"{f.waste_pct:g}", total=f"{total_volume:.2f}",
                        bag=f"{f.bag_kg:g}"), min_space=80)
        pdf.stats([
            (_t("Proporción c:a:g"), f.proportion_text(), _t("en peso")),
            (_t("Cemento"), _fmt(f.cement_bags, 1), _t("bultos · {kg} kg").format(kg=f"{f.cement_kg:,.0f}")),
            (_t("Arena / grava"), f"{f.sand_kg:,.0f} / {f.gravel_kg:,.0f}", "kg"),
            (_t("Agua"), _fmt(f.water_l, 0), _t("litros")),
        ])
        pdf.sheet(_t("Por cada bulto de {bag} kg de cemento").format(bag=f"{f.bag_kg:g}"), [
            (_t("Arena húmeda"), _fmt(f.sand_per_bag_kg, 1, "kg")),
            (_t("Grava húmeda"), _fmt(f.gravel_per_bag_kg, 1, "kg")),
            (_t("Agua"), _fmt(f.water_per_bag_l, 1, _t("litros"))),
        ], "OB-01")

    return bytes(pdf.output())
