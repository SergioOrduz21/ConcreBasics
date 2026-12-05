"""Versiones de las tablas listas para mostrar (pandas puro, sin UI)."""

import numpy as np
import pandas as pd


def format_interval(r):
    return f"{r.left:g} - {r.right:g}"          # 0.0 -> "0", 3.5 -> "3.5"


def format_list(items):
    return "; ".join(items)


def format_range(interval):
    if np.isinf(interval.right):
        return f"≥ {interval.left:g}"
    return f"{interval.left:g} - {interval.right:g}"


def settlement_table_view(table):
    view = table.copy()
    view["Asentamiento (cm)"] = view["Asentamiento (cm)"].apply(format_interval)
    view["Tipo de estructura y condiciones de colocación"] = (
        view["Tipo de estructura y condiciones de colocación"].apply(format_list)
    )
    return view


def tmn_construction_table_view(table):
    view = table.copy()
    view["Dimensión Mínima del Elemento (cm)"] = (
        view["Dimensión Mínima del Elemento (cm)"].apply(format_range)
    )
    return view


def air_content_table_view(table):
    """Copia con encabezados de dos niveles."""
    view = table.copy()
    view.columns = pd.MultiIndex.from_tuples([
        ("Agregado grueso", "Pulg."),
        ("Agregado grueso", "mm"),
        ("Aire atrapado", "Promedio aprox. (%)"),
        ("Aire total recomendado (%) según grado de exposición", "Suave"),
        ("Aire total recomendado (%) según grado de exposición", "Moderado"),
        ("Aire total recomendado (%) según grado de exposición", "Severo"),
    ])
    return view


def water_table_view(table, has_added_air):
    """Copy of a water table with two-level headers for display."""
    label = "Concreto con aire" if has_added_air else "Concreto sin aire"
    view = table.copy()
    first = view.columns[0]
    view[first] = view[first].apply(lambda r: format_interval(r) if isinstance(r, pd.Interval) else r)
    view.columns = pd.MultiIndex.from_tuples(
        [(label, "Asentamiento (cm)")]
        + [("Tamaño Máximo Nominal", f"{sieve} mm") for sieve in table.columns[1:]]
    )
    return view


def format_standard_sieve(mm, standard_sieves):
    return f'{mm:g} mm ({standard_sieves[mm]})'


def gradation_curve_alt(title, percentages_table):
    """Texto alternativo de la curva granulométrica (WCAG 1.1.1): describe la curva en palabras."""
    data = percentages_table[percentages_table["Abertura (mm)"].notna()]
    points = "; ".join(f"{row['Tamiz']}: {row['% Pasa']:.0f} %" for _, row in data.iterrows())
    return (
        f"{title}: curva del porcentaje que pasa por cada tamiz, en escala logarítmica. "
        f"{points}. Los valores exactos están en la tabla de arriba."
    )
