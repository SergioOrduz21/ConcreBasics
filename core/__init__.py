"""Lógica de negocio de ConcreBasics (diseño de mezclas ACI 211.1).

Este paquete NO depende de ninguna interfaz gráfica (no importa Streamlit).
Cualquier frontend (Streamlit, Flask, FastAPI, Qt, CLI...) puede usarlo:

    from core.mix_design import MixDesignInputs, design_mix
    result = design_mix(MixDesignInputs(...))

Módulos:
    tables        Tablas de referencia ACI (datos).
    gradation     Granulometría y TMN.
    air           Contenido de aire.
    water         Agua de mezcla.
    cement        Relación a/c y cemento.
    aggregates    Agregado grueso (b/b0) y fino (volumen absoluto).
    moisture      Corrección por humedad y absorción.
    summary       Tabla resumen de dosificación y exportación CSV.
    presentation  Versiones "para mostrar" de las tablas (pandas puro).
    plots         Curva granulométrica (matplotlib, sin UI).
    mix_design    Orquestador: entradas -> resultado completo.
    examples      Datos de ejemplo para precargar el formulario.
    field         Resultados para obra: proporción 1:x:y, bultos y cantidades por volumen.
    report        Informe del diseño en PDF (fpdf2).
    persistence   Guardar y cargar un diseño como JSON.
    validation    Revisión de rangos típicos de los datos de entrada.
"""

__version__ = "2.7.0"
