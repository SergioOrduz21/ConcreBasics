"""Gráficas (matplotlib). Devuelven una Figure; cada UI decide cómo mostrarla."""

from matplotlib.figure import Figure

from .gradation import curve_data

# Estilo "ficha técnica": línea fina naranja, rejilla clara, ejes grafito.
LINE_COLOR = "#ff682c"
GRID_COLOR = "#e8e8e8"
AXIS_COLOR = "#202020"
MUTED_COLOR = "#828282"


def gradation_curve(percentages_table, lang="es"):
    """Curva granulométrica en escala semilogarítmica."""
    from .i18n import translate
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
    ax.set_xlabel(translate("Denominación tamiz", lang), color=MUTED_COLOR, fontsize=9)
    ax.set_ylabel(translate("% que pasa", lang), color=MUTED_COLOR, fontsize=9)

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


def strength_gain_chart(results, fc, unit="MPa", max_age=None, lang="es"):
    """Curva esperada de ganancia de resistencia, f'c y las roturas medidas (en la unidad dada)."""
    from .i18n import translate

    def t(text):
        return translate(text, lang)
    from .cylinders import DESIGN_AGE_DAYS, expected_ratio, from_mpa

    ages = [r.age_days for r in results]
    top = max([DESIGN_AGE_DAYS + 7] + [a + 3 for a in ages]) if max_age is None else max_age
    xs = [i * top / 200 for i in range(1, 201)]

    fig = Figure(figsize=(8, 4.2))
    ax = fig.subplots()
    fig.patch.set_facecolor("white")
    ax.plot(xs, [fc * expected_ratio(x) for x in xs], color=MUTED_COLOR, linewidth=1.1, linestyle="--",
            label=t("Ganancia esperada (ACI 209)"))
    ax.axhline(fc, color=AXIS_COLOR, linewidth=0.9, label=f"f'c = {fc:g} {unit}")
    if results:
        ax.plot(ages, [from_mpa(r.strength_mpa, unit) for r in results], linestyle="none",
                marker="o", markersize=6, markerfacecolor="white", markeredgecolor=LINE_COLOR,
                markeredgewidth=1.5, label=t("Roturas"))
    ax.set_xlim(0, top)
    ax.set_ylim(0, None)
    ax.set_xlabel(t("Edad (días)"), color=MUTED_COLOR, fontsize=9)
    ax.set_ylabel(t("Resistencia ({unit})").format(unit=unit), color=MUTED_COLOR, fontsize=9)
    ax.grid(True, color=GRID_COLOR, linewidth=0.7)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS_COLOR)
        ax.spines[side].set_linewidth(0.8)
    ax.tick_params(colors=AXIS_COLOR, labelsize=8, length=3, width=0.6)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    fig.tight_layout()
    return fig
