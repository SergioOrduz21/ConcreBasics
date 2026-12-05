"""Tabla resumen de dosificación por 1 m3 y exportación."""

import pandas as pd

CSV_FILE_NAME = "dosificacion_concreto_corregida.csv"


def build_mix_summary(
    cement_weight, cement_vol,
    gravel_weight, gravel_vol,
    sand_weight, sand_vol,
    water_content, water_vol,
    air_vol,
    correction,
):
    """DataFrame resumen. Los volúmenes son de diseño (no cambian por humedad) y suman 1 m3/m3."""
    materials = [
        {
            "Material": "Cemento",
            "Peso de diseño (kg/m³)": cement_weight,
            "Corrección de peso (kg/m³)": 0.0,
            "Peso final (kg/m³)": cement_weight,
            "Volumen (m³/m³)": cement_vol,
        },
        {
            "Material": "Agregado grueso",
            "Peso de diseño (kg/m³)": gravel_weight,
            "Corrección de peso (kg/m³)": correction.gravel.wet_weight_mix - gravel_weight,
            "Peso final (kg/m³)": correction.gravel.wet_weight_mix,
            "Volumen (m³/m³)": gravel_vol,
        },
        {
            "Material": "Agregado fino",
            "Peso de diseño (kg/m³)": sand_weight,
            "Corrección de peso (kg/m³)": correction.sand.wet_weight_mix - sand_weight,
            "Peso final (kg/m³)": correction.sand.wet_weight_mix,
            "Volumen (m³/m³)": sand_vol,
        },
        {
            "Material": "Agua",
            "Peso de diseño (kg/m³)": water_content,
            "Corrección de peso (kg/m³)": correction.total_water_correction,
            "Peso final (kg/m³)": correction.corrected_water,
            "Volumen (m³/m³)": water_vol,
        },
        {
            "Material": "Aire",
            "Peso de diseño (kg/m³)": 0.0,
            "Corrección de peso (kg/m³)": 0.0,
            "Peso final (kg/m³)": 0.0,
            "Volumen (m³/m³)": air_vol,
        },
    ]
    return pd.DataFrame(materials)


def add_extra_materials(mix_table, rows):
    """Agrega filas (material, peso kg/m³, volumen m³/m³) antes del agua: adiciones y aditivos."""
    extra = pd.DataFrame([{
        "Material": name,
        "Peso de diseño (kg/m³)": weight,
        "Corrección de peso (kg/m³)": 0.0,
        "Peso final (kg/m³)": weight,
        "Volumen (m³/m³)": volume,
    } for name, weight, volume in rows])
    water_at = int(mix_table.index[mix_table["Material"] == "Agua"][0])
    return pd.concat([mix_table.iloc[:water_at], extra, mix_table.iloc[water_at:]], ignore_index=True)


def summary_to_csv(mix_table):
    """CSV en bytes (UTF-8 con BOM, abre bien en Excel)."""
    return mix_table.to_csv(index=False).encode("utf-8-sig")
