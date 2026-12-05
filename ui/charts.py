"""Gráficas interactivas para la interfaz (Altair, que ya viene con Streamlit).

El PDF sigue usando la figura estática de ``core.plots``; aquí solo está la
versión con zoom y tooltips para la pantalla.
"""

import altair as alt

from core.gradation import curve_data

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

    x = alt.X("abertura:Q", title="Denominación tamiz",
              scale=alt.Scale(type="log", reverse=True, nice=False, padding=12),
              axis=alt.Axis(values=sieves, labelExpr=label_expr, labelAngle=-90, grid=True))
    y = alt.Y("pasa:Q", title="% que pasa", scale=alt.Scale(domain=[0, 100]))
    tooltip = [
        alt.Tooltip("tamiz:N", title="Tamiz"),
        alt.Tooltip("abertura:Q", title="Abertura (mm)", format=".3~f"),
        alt.Tooltip("retenido:Q", title="% retenido", format=".1f"),
        alt.Tooltip("pasa:Q", title="% que pasa", format=".1f"),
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
