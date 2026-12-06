# 🏗️ ConcreBasics

**Diseño de mezclas de concreto por el método ACI 211.1:** dosificación, informe PDF y cantidades para obra.

[![Pruebas](https://github.com/SergioOrduz21/ConcreBasics/actions/workflows/tests.yml/badge.svg)](https://github.com/SergioOrduz21/ConcreBasics/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.50%2B-FF4B4B?logo=streamlit&logoColor=white)
![Licencia: todos los derechos reservados](https://img.shields.io/badge/licencia-todos%20los%20derechos%20reservados-lightgrey)
[![Abrir en Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://concrebasics-g3iahk6d97touiwkgtgjt8.streamlit.app/)

ConcreBasics automatiza el diseño de una mezcla de concreto según la práctica estándar del comité 211 del ACI. A partir de los ensayos de laboratorio de los agregados calcula, paso a paso, las cantidades de cemento, agua, agregado grueso y agregado fino por metro cúbico, y las corrige por humedad y absorción.

**👉 Pruébala en línea: [abrir ConcreBasics en Streamlit Cloud](https://concrebasics-g3iahk6d97touiwkgtgjt8.streamlit.app/)** (sin instalar nada).

![Datos iniciales](docs/captura-datos.png)

## Características

- **Flujo por pestañas** (Materiales → Granulometría → Diseño → Resultados) con un **resumen en vivo** en la barra lateral: TMN, aire, agua, a/c, cemento y dosificación se actualizan mientras escribes.
- **En español o en inglés:** selector de idioma en la barra lateral (o `?lang=en` en el enlace). Traduce la calculadora, las tablas, la metodología, la comparación y el informe PDF.
- **Comparar dos diseños lado a lado:** el diseño actual frente a una variante (otro f'c, asentamiento, aire o agua) o frente a un diseño fijado antes, con la diferencia en cemento, bultos, agregados y agua.
- **Página de metodología:** el método, cada paso con su fórmula, las 7 tablas de referencia que usa el cálculo, supuestos, limitaciones y aviso de responsabilidad.
- **Flujo completo ACI 211.1:** asentamiento, TMN, contenido de aire, agua de mezcla, relación a/c, cemento, agregado grueso (b/b0) y agregado fino por volumen absoluto.
- **Granulometría integrada:** ingresa los pesos retenidos, obtén los porcentajes, la curva granulométrica interactiva (zoom y valores por tamiz) y el TMN calculado automáticamente.
- **Guardar y cargar diseños** en un archivo JSON desde la barra lateral, para retomarlos después o compartirlos.
- **Revisión de rangos típicos:** avisa si un dato es raro para concreto de peso normal (por ejemplo, un MF de 5, una humedad de 30 % o una diferencia de tamizado mayor a ±0.3 %), sin bloquear el diseño.
- **Resistencia en MPa, kg/cm² o PSI.**
- **Corrección por humedad y absorción** de ambos agregados, con la dosificación final lista para obra.
- **Cantidades para obra:** proporción en peso 1 : x : y, bultos de cemento (50, 42.5 o 25 kg), cantidades para el volumen a vaciar con desperdicio, y lo que lleva cada bulto en la mezcladora.
- **Datos de ejemplo** con un clic para ver la app funcionando de inmediato.
- **Informe en PDF** con la estética de la app: datos de entrada, curvas granulométricas, pasos del diseño, dosificación final y cantidades para obra.
- **Exportación** de la tabla de dosificación a CSV (abre directo en Excel).
- **Lógica separada de la interfaz:** todo el cálculo vive en `core/`, probado con pytest y reutilizable desde cualquier framework o script.

| Granulometría y TMN | Dosificación final |
| --- | --- |
| ![Granulometría](docs/captura-granulometria.png) | ![Resultados](docs/captura-resultados.png) |

## Instalación

Requiere Python 3.11 o superior. `requirements.txt` tiene las versiones fijas (lockfile); para cambiar una dependencia edita `requirements.in` y regenera el lock con `uv pip compile requirements.in --universal --python-version 3.11 -o requirements.txt`.

```bash
git clone https://github.com/SergioOrduz21/ConcreBasics.git
cd ConcreBasics
python -m venv .venv
# Windows: .venv\Scripts\activate    ·    Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

## Uso

```bash
streamlit run app.py
```

Se abre en `http://localhost:8501`. Si solo quieres explorar, pulsa **Cargar datos de ejemplo** en la cabecera.

## Estructura del proyecto

La lógica de cálculo está separada de la interfaz, para poder cambiar Streamlit por otro framework (Flask, FastAPI, Django, Qt, una CLI...) sin tocar los cálculos:

```
app.py              Interfaz Streamlit (solo captura de datos y visualización)
pages/metodologia.py  Página de metodología y tablas de referencia
pages/comparar.py   Página para comparar dos diseños lado a lado
.streamlit/         Tema de Streamlit (colores, fuentes, esquinas)
ui/style.py         Estilo visual: CSS, cabecera, franjas y fichas técnicas (solo Streamlit)
ui/charts.py        Gráficas interactivas (Altair) para la pantalla
ui/state.py         Conserva los datos del formulario al cambiar de página
ui/i18n.py          Selector de idioma y atajo t() para los textos
core/               Lógica de negocio, sin dependencias de Streamlit
  tables.py         Tablas de referencia ACI 211.1
  gradation.py      Granulometría y TMN
  air.py            Contenido de aire
  water.py          Agua de mezcla
  cement.py         Relación a/c y cemento
  aggregates.py     Agregado grueso (b/b0) y fino
  moisture.py       Corrección por humedad y absorción
  compare.py        Comparación de dos diseños (variante y diferencias)
  i18n.py, i18n_en.py  Traducción español → inglés (clave = texto en español)
  summary.py        Tabla resumen y exportación CSV
  presentation.py   Tablas formateadas para mostrar (pandas)
  plots.py          Curva granulométrica (devuelve una figura de matplotlib)
  examples.py       Datos de ejemplo para precargar el formulario
  field.py          Resultados para obra: proporción 1:x:y, bultos y cantidades por volumen
  report.py         Informe del diseño en PDF (fpdf2, sin interfaz)
  persistence.py    Guardar / cargar un diseño como JSON
  validation.py     Revisión de rangos típicos de los datos de entrada
  mix_design.py     Orquestador: entradas -> diseño completo en una llamada
tests/              Pruebas de la lógica (pytest)
docs/               Capturas de pantalla
```

La app usa el mismo orquestador `design_mix` que puedes llamar desde un script:

```python
from core.mix_design import MixDesignInputs, design_mix
from core.moisture import LabSample

resultado = design_mix(MixDesignInputs(
    slump_cm=7.5, tmn_mm=19.0, strength=280, strength_unit="kg/cm²", cement_density=3150,
    sand_mf=2.8, gravel_muc=1600, gravel_dg=2650, sand_df=2600,
    gravel_sample=LabSample(dry_weight=1000, wet_weight=1020, sss_weight=1030),
    sand_sample=LabSample(dry_weight=500, wet_weight=512, sss_weight=510),
))
print(resultado.summary)
```

## Pruebas

```bash
pip install -r requirements-dev.txt
pytest
```

Incluye pruebas de la lógica (`tests/test_core.py`) y pruebas de humo de la interfaz con `streamlit.testing` (`tests/test_app.py`). GitHub Actions las corre en cada *push* a `main` y en cada *Pull Request*, con Python 3.11, 3.12 y 3.13, y auditan las dependencias con `pip-audit`. Dependabot propone actualizaciones cada semana.

## Publicación en Streamlit Community Cloud

La versión pública está en https://concrebasics-g3iahk6d97touiwkgtgjt8.streamlit.app/.

Para volver a publicarla, el repositorio ya está listo para publicarse tal cual (`requirements.txt` y `.streamlit/config.toml` en la raíz):

1. Entra a [share.streamlit.io](https://share.streamlit.io) con tu cuenta de GitHub.
2. **Create app** → **Deploy a public app from GitHub**.
3. Repositorio `SergioOrduz21/ConcreBasics`, rama `main`, archivo principal `app.py`.
4. En **Advanced settings** elige Python 3.12 y pulsa **Deploy**.

Cada *push* a `main` vuelve a publicar la app automáticamente.

## Aviso

Los resultados son una guía de diseño basada en las tablas del ACI 211.1. Toda dosificación debe validarse con mezclas de prueba en laboratorio antes de usarse en obra.

## Reportes y sugerencias

Para reportar un error o proponer una mejora, abre un [issue](https://github.com/SergioOrduz21/ConcreBasics/issues).

## Licencia

© 2026 Sergio Orduz. Todos los derechos reservados. El código es visible para consulta, pero no se permite copiarlo, modificarlo, redistribuirlo ni usarlo comercialmente sin autorización por escrito. Consulta [LICENSE](LICENSE).
