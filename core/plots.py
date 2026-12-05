"""Gráficas (matplotlib). Devuelven una Figure; cada UI decide cómo mostrarla."""

import matplotlib.pyplot as plt

from .gradation import curve_data


def gradation_curve(percentages_table):
    """Curva granulométrica en escala semilogarítmica."""
    data = curve_data(percentages_table)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.semilogx(data["Abertura (mm)"], data["% Pasa"], marker="o")
    ax.invert_xaxis()
    ax.set_xticks(data["Abertura (mm)"])
    ax.set_xticklabels(data["Tamiz"], rotation=90)
    ax.minorticks_off()
    ax.set_xlabel("Denominación Tamiz")
    ax.set_ylabel("% que pasa")
    ax.grid(True, which="both")
    return fig
