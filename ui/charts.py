"""Gráficas interactivas para la interfaz (Altair, que ya viene con Streamlit).

El PDF sigue usando la figura estática de ``core.plots``; aquí solo está la
versión con zoom y tooltips para la pantalla.
"""

import altair as alt

from core.gradation import curve_data

from .i18n import t
from .style import EMBER, GRAPHITE, MIST, SLATE


def gradation_chart(percentages_table, description=None):
    """Curva granulométrica interactiva: eje logarítmico invertido, tooltips por tamiz y zoom.

    ``description`` es el texto alternativo (WCAG 1.1.1): Vega lo pone como ``aria-label`` del gráfico.
    """
    data = curve_data(percentages_table)[["Tamiz", "Abertura (mm)", "% Pasa", "% Retenido"]].copy()
    data.columns = ["tamiz", "abertura", "pasa", "retenido"]
    sieves = data["abertura"].tolist()
    labels = dict(zip(data["abertura"], data["tamiz"]))
    label_expr = " : ".join(f"datum.value == {mm} ? '{labels[mm]}'" for mm in sieves) + " : ''"

    x = alt.X("abertura:Q", title=t("Denominación tamiz"),
              scale=alt.Scale(type="log", reverse=True, nice=False, padding=12),
              axis=alt.Axis(values=sieves, labelExpr=label_expr, labelAngle=-90, grid=True))
    y = alt.Y("pasa:Q", title=t("% que pasa"), scale=alt.Scale(domain=[0, 100]))
    tooltip = [
        alt.Tooltip("tamiz:N", title=t("Tamiz")),
        alt.Tooltip("abertura:Q", title=t("Abertura (mm)"), format=".3~f"),
        alt.Tooltip("retenido:Q", title=t("% retenido"), format=".1f"),
        alt.Tooltip("pasa:Q", title=t("% que pasa"), format=".1f"),
    ]
    base = alt.Chart(data).encode(x=x, y=y, tooltip=tooltip)
    line = base.mark_line(color=EMBER, strokeWidth=1.6)
    points = base.mark_point(shape="circle", filled=True, fill="white", stroke=EMBER, size=46, strokeWidth=1.4)

    return (
        (line + points)
        .properties(height=320, **({"description": description} if description else {}))
        .configure_axis(gridColor=MIST, domainColor=GRAPHITE, tickColor=GRAPHITE, labelColor=GRAPHITE,
                        titleColor=SLATE, titleFontWeight="normal", labelFontSize=10, titleFontSize=11)
        .configure_view(stroke=None)
        .interactive(bind_y=False)
    )


def comparison_chart(rows, description=None):
    """Barras agrupadas A vs. B de los materiales por m³ (``rows`` = core.compare.ComparisonRow)."""
    name_a, name_b = t("Diseño A"), t("Diseño B")
    data = [{"material": t(r.label), "diseno": name, "valor": value}
            for r in rows for name, value in ((name_a, r.a), (name_b, r.b))]
    order = [t(r.label) for r in rows]
    chart = (
        alt.Chart(alt.Data(values=data))
        .mark_bar()
        .encode(
            y=alt.Y("material:N", title=None, sort=order),
            yOffset=alt.YOffset("diseno:N"),
            x=alt.X("valor:Q", title="kg/m³"),
            color=alt.Color("diseno:N", title=None, scale=alt.Scale(domain=[name_a, name_b],
                                                                   range=[GRAPHITE, EMBER]),
                            legend=alt.Legend(orient="top")),
            tooltip=[alt.Tooltip("material:N", title=t("Material")), alt.Tooltip("diseno:N", title=t("Diseño")),
                     alt.Tooltip("valor:Q", title="kg/m³", format=",.1f")],
        )
        .properties(height=alt.Step(14), **({"description": description} if description else {}))
    )
    return (
        chart.configure_axis(gridColor=MIST, domainColor=GRAPHITE, tickColor=GRAPHITE, labelColor=GRAPHITE,
                             titleColor=SLATE, titleFontWeight="normal", labelFontSize=11, titleFontSize=11)
        .configure_legend(labelColor=GRAPHITE, labelFontSize=11)
        .configure_view(stroke=None)
    )
