"""Gráficas (matplotlib). Devuelven una Figure; cada UI decide cómo mostrarla."""

from matplotlib.figure import Figure

from .gradation import curve_data

# Estilo "ficha técnica": línea fina naranja, rejilla clara, ejes grafito.
LINE_COLOR = "#ff682c"
GRID_COLOR = "#e8e8e8"
AXIS_COLOR = "#202020"
MUTED_COLOR = "#828282"


def gradation_curve(percentages_table):
    """Curva granulométrica en escala semilogarítmica."""
    data = curve_data(percentages_table)
    # Figure directa (sin pyplot): no queda en el estado global de matplotlib, así que
    # no se acumulan figuras en memoria en un servidor con muchas sesiones.
    fig = Figure(figsize=(8, 4.6))
    ax = fig.subplots()
    fig.patch.set_facecolor("white")

    ax.semilogx(
        data["Abertura (mm)"], data["% Pasa"],
        color=LINE_COLOR, linewidth=1.4,
        marker="o", markersize=4.5, markerfacecolor="white", markeredgecolor=LINE_COLOR, markeredgewidth=1.2,
    )
    ax.invert_xaxis()
    ax.set_xticks(data["Abertura (mm)"])
    ax.set_xticklabels(data["Tamiz"], rotation=90)
    ax.minorticks_off()
    ax.set_ylim(-2, 102)
    ax.set_xlabel("Denominación tamiz", color=MUTED_COLOR, fontsize=9)
    ax.set_ylabel("% que pasa", color=MUTED_COLOR, fontsize=9)

    ax.grid(True, which="both", color=GRID_COLOR, linewidth=0.7)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS_COLOR)
        ax.spines[side].set_linewidth(0.8)
    ax.tick_params(colors=AXIS_COLOR, labelsize=8, length=3, width=0.6)

    fig.tight_layout()
    return fig
