"""Traducciones al inglés de la interfaz y del informe (clave = texto en español).

Para agregar un texto nuevo: márcalo con ``t("...")`` en la interfaz y agrega aquí su
traducción; ``tests/test_i18n.py`` falla si alguno queda sin traducir.
"""

EN = {
    # ---------- Página principal: cabecera, barra lateral y pestañas ----------
    "ConcreBasics · Diseño de mezclas ACI": "ConcreBasics · ACI concrete mix design",
    "Diseño de mezclas de concreto por el método ACI 211.1.": "Concrete mix design with the ACI 211.1 method.",
    "Diseño de mezclas de concreto de peso normal por el método ACI 211.1.":
        "Normal-weight concrete mix design with the ACI 211.1 method.",
    "Versión {version}": "Version {version}",
    "Diseño de mezclas de concreto de peso normal": "Normal-weight concrete mix design",
    "Calcula la dosificación por metro cúbico con el método ACI 211.1: granulometría, agua, relación a/c, "
    "cemento, agregados y corrección por humedad.":
        "Work out the batch quantities per cubic metre with the ACI 211.1 method: gradation, water, w/c ratio, "
        "cement, aggregates and moisture correction.",
    "Diseño de mezclas · Concreto de peso normal": "Mix design · Normal-weight concrete",
    "Método": "Method",
    "Ensayos": "Tests",
    "Unidad": "Unit",
    "Salida": "Output",
    "1 m³ de concreto": "1 m³ of concrete",
    "Informe PDF · CSV": "PDF report · CSV",
    "INV-E-222 / 223": "INV-E-222 / 223",
    "Cargar datos de ejemplo": "Load sample data",
    "Limpiar formulario": "Clear form",
    "Comparar →": "Compare →",
    "Metodología →": "Methodology →",
    "Comparar dos diseños": "Compare two designs",
    "Metodología y tablas de referencia": "Methodology and reference tables",
    "01 · Materiales": "01 · Materials",
    "02 · Granulometría": "02 · Gradation",
    "03 · Diseño": "03 · Design",
    "04 · Resultados": "04 · Results",
    "05 · Cilindros": "05 · Cylinders",
    "Siguiente: {step} →": "Next: {step} →",
    "Método ACI 211.1": "ACI 211.1 method",
    "Resumen en vivo": "Live summary",
    "listo": "done",
    "falta": "to do",
    "Los resultados son una guía de diseño y deben validarse con mezclas de prueba":
        "Results are a design guide and must be validated with trial batches",
    "ConcreBasics no pide ni guarda datos personales; los datos que ingresas solo se usan para el cálculo. "
    "La app está alojada en Streamlit Community Cloud, que usa sus propias cookies de analítica.":
        "ConcreBasics does not ask for or store personal data; what you enter is only used for the calculation. "
        "The app is hosted on Streamlit Community Cloud, which uses its own analytics cookies.",
    "Política de privacidad de Streamlit": "Streamlit privacy policy",

    # ---------- 01 Datos iniciales ----------
    "Datos iniciales": "Initial data",
    "Propiedades de laboratorio de los agregados y del cemento.": "Lab properties of the aggregates and the cement.",
    "Agregado grueso": "Coarse aggregate",
    "Agregado fino": "Fine aggregate",
    "Cemento": "Cement",
    "Peso seco (g) · INV-E-223": "Dry weight (g) · INV-E-223",
    "Peso húmedo (g) · INV-E-223": "Wet weight (g) · INV-E-223",
    "Peso saturado y superficialmente seco, SSS (g) · INV-E-223": "Saturated surface-dry weight, SSD (g) · INV-E-223",
    "Peso seco (g) · INV-E-222": "Dry weight (g) · INV-E-222",
    "Peso húmedo (g) · INV-E-222": "Wet weight (g) · INV-E-222",
    "Peso saturado y superficialmente seco, SSS (g) · INV-E-222": "Saturated surface-dry weight, SSD (g) · INV-E-222",
    "MUC, masa unitaria compacta (kg/m³)": "Dry-rodded unit weight (kg/m³)",
    "Densidad aparente, dg (kg/m³)": "Bulk density, dg (kg/m³)",
    "MF, módulo de finura": "FM, fineness modulus",
    "Valores típicos entre 2.3 y 3.1.": "Typical values between 2.3 and 3.1.",
    "Densidad aparente, df (kg/m³)": "Bulk density, df (kg/m³)",
    "Densidad del cemento (kg/m³)": "Cement density (kg/m³)",
    "Para cemento Portland suele estar alrededor de 3150 kg/m³.": "Portland cement is usually around 3150 kg/m³.",
    "Revisión de rangos típicos": "Typical range check",
    "Son avisos, no errores: el diseño se calcula igual. Revisa digitación y unidades.":
        "These are warnings, not errors: the design is still calculated. Check for typos and units.",

    # ---------- 02 Granulometría y TMN ----------
    "Tamaño máximo nominal (TMN)": "Nominal maximum size (NMS)",
    "TMN": "NMS",
    "A partir de la granulometría del agregado grueso o del tipo de construcción.":
        "From the coarse aggregate gradation or from the type of construction.",
    "¿Cómo desea calcular el TMN?": "How do you want to get the NMS?",
    "Ingresar pesos retenidos y calcular granulometría": "Enter retained weights and compute the gradation",
    "Seleccionar un tamaño según el tipo de construcción": "Pick a size by type of construction",
    "Granulometría Agregado Grueso": "Coarse aggregate gradation",
    "Granulometría Agregado Fino": "Fine aggregate gradation",
    "Masa inicial seca gravas (g)": "Initial dry mass, gravel (g)",
    "Masa inicial seca finos (g)": "Initial dry mass, sand (g)",
    "Total retenido: {total} g | Diferencia vs. masa inicial: {difference} %":
        "Total retained: {total} g | Difference vs. initial mass: {difference} %",
    ". Supera el ±0.3 % admisible (INV-E-213): revisa los pesos o repite el tamizado.":
        ". Exceeds the allowed ±0.3 % (INV-E-213): check the weights or repeat the sieving.",
    "Ingresa los pesos retenidos para ver los resultados.": "Enter the retained weights to see the results.",
    "TMN - Tamaño Máximo Nominal": "NMS - Nominal Maximum Size",
    "Ningún tamiz cumple: % retenido entre 5 y 10 % después del último con 100 % pasante.":
        "No sieve qualifies: 5 to 10 % retained after the last sieve with 100 % passing.",
    "Primer tamiz con 5 a 10 % retenido después del 100 % pasante.":
        "First sieve with 5 to 10 % retained after 100 % passing.",
    "Ingresa la granulometría del agregado grueso para calcular el TMN.":
        "Enter the coarse aggregate gradation to compute the NMS.",
    "Valores Recomendados de TMN según el tipo de construcción": "Recommended NMS by type of construction",
    "TMN Elegido": "Chosen NMS",
    "Define el TMN en la pestaña Granulometría para ver este resultado.":
        "Set the NMS in the Gradation tab to see this result.",
    "Tamiz": "Sieve",
    "Abertura (mm)": "Opening (mm)",
    "Retenido (g)": "Retained (g)",
    "% Retenido": "% Retained",
    "% Ret. acum.": "% Cum. retained",
    "% Pasa": "% Passing",
    "Fondo": "Pan",
    "Denominación tamiz": "Sieve size",
    "% que pasa": "% passing",
    "% retenido": "% retained",

    # ---------- 03 Diseño: asentamiento, aire, agua, a/c, aditivos ----------
    "Asentamiento": "Slump",
    "Selecciona el asentamiento según el tipo de estructura y la colocación.":
        "Choose the slump for the type of structure and placement.",
    "Asentamiento elegido (cm)": "Chosen slump (cm)",
    "Asentamiento de diseño": "Design slump",
    "Equivale a {inches} in": "Equals {inches} in",
    "Contenido de aire": "Air content",
    "Aire atrapado o aire total incluido según el grado de exposición.":
        "Entrapped air, or total entrained air by exposure level.",
    "¿El concreto tiene aire incluido?": "Is the concrete air-entrained?",
    "Si": "Yes",
    "Sí": "Yes",
    "No": "No",
    "Grado de exposición": "Exposure level",
    "Suave": "Mild",
    "Moderado": "Moderate",
    "Severo": "Severe",
    "Contenido aproximado de aire en el concreto para varios grados de exposición":
        "Approximate air content of concrete for several exposure levels",
    "Porcentaje de {label}": "Percentage of {label}",
    "Porcentaje estimado de {label}": "Estimated percentage of {label}",
    "aire total": "total air",
    "aire atrapado": "entrapped air",
    "TMN = {tmn} mm · {volume} m³ aire/m³ ccto · ": "NMS = {tmn} mm · {volume} m³ air/m³ concrete · ",
    "valor exacto de la tabla": "exact table value",
    "interpolación lineal en la tabla": "linear interpolation in the table",
    "Agua de mezcla": "Mixing water",
    "Interpolada en la tabla ACI según asentamiento y TMN, o ingresada a mano.":
        "Interpolated from the ACI table by slump and NMS, or entered by hand.",
    "Agua de mezcla (kg/m³) según asentamiento y TMN": "Mixing water (kg/m³) by slump and NMS",
    "Cantidad de agua de mezcla": "Mixing water amount",
    "Automática (interpolada de la tabla)": "Automatic (interpolated from the table)",
    "Manual": "Manual",
    "manual": "manual",
    "No hay dato de agua para ese asentamiento y TMN (fuera del rango de la tabla). "
    "Puedes cambiar a modo Manual para ingresarla.":
        "There is no water value for that slump and NMS (outside the table range). "
        "You can switch to Manual to enter it.",
    "Asentamiento {slump} cm · TMN {tmn} mm": "Slump {slump} cm · NMS {tmn} mm",
    "Agua de mezcla (kg/m³)": "Mixing water (kg/m³)",
    "Valor de la tabla para estos datos: {water} kg/m³": "Table value for these inputs: {water} kg/m³",
    "Agua de mezcla (manual)": "Mixing water (manual)",
    "Relación agua/cemento": "Water/cement ratio",
    "Según la resistencia a la compresión f'c especificada.": "From the specified compressive strength f'c.",
    "Unidades de resistencia": "Strength units",
    "Resistencia a la compresión f'c ({unit})": "Compressive strength f'c ({unit})",
    "La resistencia está fuera del rango de la tabla, no se puede obtener la relación a/c.":
        "The strength is outside the table range, so the w/c ratio can't be found.",
    "Ingresa la resistencia f'c para obtener la relación a/c.": "Enter the strength f'c to get the w/c ratio.",
    "Relación a/c ({label})": "w/c ratio ({label})",
    "con aire": "air-entrained",
    "sin aire": "non-air-entrained",
    "Aditivos y adiciones (opcional)": "Admixtures and SCMs (optional)",
    "Aditivo químico": "Chemical admixture",
    "Adición mineral": "Mineral addition",
    "Ninguna": "None",
    "Plastificante (reductor de agua)": "Plasticizer (water reducer)",
    "Superplastificante (alto rango)": "Superplasticizer (high-range)",
    "Ceniza volante (clase F)": "Fly ash (class F)",
    "Ceniza volante (clase C)": "Fly ash (class C)",
    "Escoria de alto horno": "Slag cement (GGBFS)",
    "Humo de sílice": "Silica fume",
    "Puzolana natural": "Natural pozzolan",
    "Reducción de agua (%)": "Water reduction (%)",
    "Típico para este aditivo: {low} a {high} %.": "Typical for this admixture: {low} to {high} %.",
    "Dosis (% de la masa de cementante)": "Dose (% of cementitious mass)",
    "Según la ficha técnica del fabricante.": "Per the manufacturer's data sheet.",
    "Reemplazo de cemento (% en masa)": "Cement replacement (% by mass)",
    "Típico: {low} a {high} %.": "Typical: {low} to {high} %.",
    "Densidad usada: {density} kg/m³": "Density used: {density} kg/m³",
    "El reductor baja el agua manteniendo la relación a/c, así que también baja el cemento. "
    "Con adición, la a/c se toma como agua / (cemento + adición). Verifica con mezclas de prueba.":
        "The water reducer lowers the water at the same w/c ratio, so the cement drops too. "
        "With an addition, w/c is taken as water / (cement + addition). Check with trial batches.",

    # ---------- 04 Resultados ----------
    "Resultados": "Results",
    "La dosificación aparece aquí cuando el diseño está completo.": "The batch quantities show up here once the design is complete.",
    "Completa los datos de laboratorio de los agregados y del cemento.":
        "Fill in the lab data for the aggregates and the cement.",
    "Define el tamaño máximo nominal (TMN).": "Set the nominal maximum size (NMS).",
    "Define el agua de mezcla y una resistencia f'c dentro de la tabla.":
        "Set the mixing water and a strength f'c within the table.",
    "Ir →": "Go →",
    "¿Solo quieres explorar? Pulsa **Cargar datos de ejemplo** en la cabecera.":
        "Just exploring? Press **Load sample data** in the header.",
    " Revisa los datos para ver el resto del diseño.": " Check the inputs to see the rest of the design.",
    "Contenido de cemento a partir del agua y la relación a/c.": "Cement content from the water and the w/c ratio.",
    "Cemento = agua de mezcla ÷ relación a/c; su volumen = peso ÷ densidad del cemento.":
        "Cement = mixing water ÷ w/c ratio; its volume = weight ÷ cement density.",
    "Contenido de cemento": "Cement content",
    "Cemento necesario": "Cement required",
    "Volumen de cemento": "Cement volume",
    "Aditivos y adiciones": "Admixtures and SCMs",
    "Agua de la tabla (sin aditivo)": "Table water (no admixture)",
    "Reducción de agua": "Water reduction",
    "Cementante total (cemento + adición)": "Total cementitious (cement + addition)",
    "Volumen de adición": "Addition volume",
    "Aditivo químico ({dose} % del cementante)": "Chemical admixture ({dose} % of cementitious)",
    "Aditivo por bulto de 50 kg de cemento": "Admixture per 50 kg bag of cement",
    "Volumen y peso de grava con la relación b/b0 de la tabla ACI.":
        "Gravel volume and weight from the ACI b/b0 table.",
    "Relación b/b0 para diferentes módulos de finura MF de la arena":
        "b/b0 ratio for different sand fineness moduli FM",
    "Relación b/b0 (tabla)": "b/b0 ratio (table)",
    "b0 = MUC / dg": "b0 = DRUW / dg",
    "Volumen  b = (b/b0)·b0": "Volume  b = (b/b0)·b0",
    "Peso  W = b·dg": "Weight  W = b·dg",
    "Volumen restante hasta completar 1 m³ de concreto.": "Remaining volume to complete 1 m³ of concrete.",
    "El volumen de agregado fino es la diferencia entre 1 m³ y la suma de los demás volúmenes del diseño.":
        "The fine aggregate volume is 1 m³ minus the sum of the other design volumes.",
    "Volumen de agregado fino": "Fine aggregate volume",
    "Peso de agregado fino": "Fine aggregate weight",
    "Corrección por humedad y dosificación final": "Moisture correction and final batch",
    "Ajuste del agua y de los pesos por la humedad y absorción de los agregados.":
        "Water and weight adjustment for aggregate moisture and absorption.",
    "Corrección por humedad de los agregados": "Aggregate moisture correction",
    "Humedad": "Moisture",
    "Absorción": "Absorption",
    "Peso húmedo de diseño": "Design wet weight",
    "Corrección de agua": "Water correction",
    "Corrección total de agua": "Total water correction",
    "Dosificación final corregida": "Corrected final batch",
    "Grava húmeda": "Wet gravel",
    "Arena húmeda": "Wet sand",
    "Agua corregida": "Corrected water",
    "Las masas húmedas son las cantidades de agregado que se deben dosificar. El agua corregida es la cantidad "
    "que se añade, considerando el agua aportada o absorbida por los agregados.":
        "The wet masses are the aggregate amounts to batch. The corrected water is the amount to add, "
        "accounting for the water the aggregates bring in or absorb.",
    "Tabla resumen de dosificación por 1 m³": "Batch summary for 1 m³",
    "Descargar tabla de dosificación (CSV)": "Download batch table (CSV)",
    "Material": "Material",
    "Agua": "Water",
    "Aire": "Air",
    "Peso de diseño (kg/m³)": "Design weight (kg/m³)",
    "Corrección de peso (kg/m³)": "Weight correction (kg/m³)",
    "Peso final (kg/m³)": "Final weight (kg/m³)",
    "Volumen (m³/m³)": "Volume (m³/m³)",
    "Peso de diseño": "Design weight",
    "Corrección de peso": "Weight correction",
    "Peso final": "Final weight",
    "Volumen": "Volume",
    "Hay pesos húmedos o SSS menores que el peso seco. Revisa los datos de laboratorio.":
        "Some wet or SSD weights are lower than the dry weight. Check the lab data.",

    # ---------- Cantidades para obra ----------
    "Cantidades para obra": "Site quantities",
    "Proporción en peso, bultos de cemento y lo que hay que pedir para el volumen a vaciar.":
        "Proportion by weight, cement bags and what to order for the volume to pour.",
    "Volumen de concreto (m³)": "Concrete volume (m³)",
    "Desperdicio (%)": "Waste (%)",
    "Pérdidas típicas en obra: 3 a 10 %.": "Typical site losses: 3 to 10 %.",
    "Bulto de cemento": "Cement bag",
    "Proporción en peso  cemento : arena : grava": "Proportion by weight  cement : sand : gravel",
    "Agua / cemento = {wc} (con el agua corregida) · {bags} bultos de {bag} kg por m³":
        "Water / cement = {wc} (with the corrected water) · {bags} bags of {bag} kg per m³",
    "Para {volume} m³ (+{waste} % de desperdicio = {total} m³)": "For {volume} m³ (+{waste} % waste = {total} m³)",
    "Cemento (bultos)": "Cement (bags)",
    "litros": "litres",
    "Pide {bags} bultos de cemento (redondeado hacia arriba).": "Order {bags} bags of cement (rounded up).",
    "Por cada bulto de {bag} kg de cemento": "Per {bag} kg bag of cement",
    "Las cantidades son en peso, con los agregados en su humedad actual. Si la humedad de la arena o la grava "
    "cambia en obra, vuelve a medirla y actualiza los datos de laboratorio.":
        "Quantities are by weight, with the aggregates at their current moisture. If the sand or gravel moisture "
        "changes on site, measure it again and update the lab data.",

    # ---------- Informe PDF ----------
    "Informe en PDF": "PDF report",
    "Datos de entrada, curvas granulométricas, pasos del diseño, dosificación y cantidades para obra.":
        "Inputs, gradation curves, design steps, batch quantities and site quantities.",
    "Nombre del proyecto u obra (opcional)": "Project or site name (optional)",
    "Ej.: Edificio Los Pinos · placa piso 3": "E.g.: Pine Tower · level 3 slab",
    "Descargar informe (PDF)": "Download report (PDF)",
    "informe_concrebasics.pdf": "concrebasics_report.pdf",

    # ---------- Presupuesto ----------
    "Presupuesto de materiales": "Material budget",
    "Costo por m³ y total de la obra con los precios de tu zona.": "Cost per m³ and project total at your local prices.",
    "Cemento ($ por bulto de {bag} kg)": "Cement ($ per {bag} kg bag)",
    "Arena ($ por m³ suelto)": "Sand ($ per loose m³)",
    "Grava ($ por m³ suelto)": "Gravel ($ per loose m³)",
    "Agua ($ por m³)": "Water ($ per m³)",
    "Masas unitarias sueltas y moneda": "Loose unit weights and currency",
    "Arena suelta (kg/m³)": "Loose sand (kg/m³)",
    "Para pasar los kg de arena húmeda a m³ de volqueta. Típico: 1400 a 1600.":
        "To turn kg of wet sand into truck m³. Typical: 1400 to 1600.",
    "Grava suelta (kg/m³)": "Loose gravel (kg/m³)",
    "Típico: 1350 a 1550 kg/m³.": "Typical: 1350 to 1550 kg/m³.",
    "Símbolo de moneda": "Currency symbol",
    "Costo de materiales por m³": "Material cost per m³",
    "Total para {volume} m³ (+{waste} %)": "Total for {volume} m³ (+{waste} %)",
    "Cantidad por m³": "Quantity per m³",
    "Precio unitario ({cur})": "Unit price ({cur})",
    "Costo por m³ ({cur})": "Cost per m³ ({cur})",
    "Cantidad total": "Total quantity",
    "Costo total ({cur})": "Total cost ({cur})",
    "% del costo": "% of cost",
    "Arena": "Sand",
    "Grava": "Gravel",
    "bultos": "bags",
    "m³ suelto": "loose m³",
    "Solo materiales: no incluye mano de obra, equipo, transporte ni aditivos. El volumen y el desperdicio son "
    "los de Cantidades para obra. Los precios iniciales son de referencia.":
        "Materials only: no labour, equipment, transport or admixtures. Volume and waste come from Site "
        "quantities. The starting prices are only a reference.",

    # ---------- Cilindros ----------
    "Seguimiento de cilindros": "Cylinder tracking",
    "Registra las roturas y revisa si la mezcla va camino a alcanzar el f'c.":
        "Log the breaks and check whether the mix is on track to reach f'c.",
    "Unidades": "Units",
    "f'c especificado ({unit})": "Specified f'c ({unit})",
    "Usar f'c del diseño": "Use the design f'c",
    "Roturas": "Breaks",
    "Una fila por cilindro. Las filas con carga 0 se ignoran; agrega filas para más ensayos.":
        "One row per cylinder. Rows with a load of 0 are ignored; add rows for more tests.",
    "Ingresa el f'c especificado para comparar las roturas.": "Enter the specified f'c to compare the breaks.",
    "Ingresa la carga de rotura de al menos un cilindro.": "Enter the breaking load of at least one cylinder.",
    "Edad (días)": "Age (days)",
    "Cilindros": "Cylinders",
    "Promedio ({unit})": "Average ({unit})",
    "Esperado ({unit})": "Expected ({unit})",
    "% de f'c": "% of f'c",
    "% esperado": "% expected",
    "Estado": "Status",
    "✅ En curva": "✅ On track",
    "⚠️ Por debajo": "⚠️ Below",
    "Aceptación a 28 días": "28-day acceptance",
    "CUMPLE": "PASSES",
    "NO CUMPLE": "FAILS",
    "Promedio de 3 consecutivos (mínimo) {low_mean} vs f'c {fc} {mean_ok} · Ensayo más bajo {min_single} vs "
    "límite {limit} {single_ok} ({unit})":
        "Average of 3 consecutive (lowest) {low_mean} vs f'c {fc} {mean_ok} · Lowest test {min_single} vs "
        "limit {limit} {single_ok} ({unit})",
    "Aún no hay roturas a 28 días: la aceptación se evalúa con ellas.":
        "No 28-day breaks yet: acceptance is checked with them.",
    "Curva esperada: ACI 209R para cemento tipo I con curado húmedo (≈70 % a 7 días y ≈88 % a 14 días). "
    "Aceptación según ACI 318 / NSR-10 C.5.6.3.3, tomando cada cilindro de 28 días como un ensayo; si promedias "
    "pares de cilindros, ingresa el promedio como una sola fila.":
        "Expected curve: ACI 209R for type I cement with moist curing (≈70 % at 7 days and ≈88 % at 14 days). "
        "Acceptance per ACI 318 / NSR-10 C.5.6.3.3, taking each 28-day cylinder as one test; if you average "
        "pairs of cylinders, enter the average as a single row.",
    "Ganancia esperada (ACI 209)": "Expected gain (ACI 209)",
    "Resistencia ({unit})": "Strength ({unit})",

    # ---------- Resumen en vivo y móvil ----------
    "Relación a/c": "w/c ratio",
    "Proporción": "Proportion",
    "Bultos por m³": "Bags per m³",
    "Datos fuera de rango": "Out-of-range inputs",
    "ninguno": "none",
    "Pasos listos": "Steps done",

    # ---------- Archivo e historial ----------
    "**Archivo del diseño**": "**Design file**",
    "Guardar diseño (JSON)": "Save design (JSON)",
    "Guarda los datos capturados para seguir después o compartir el diseño.":
        "Saves your inputs so you can continue later or share the design.",
    "Cargar diseño guardado": "Load a saved design",
    " Se ignoraron campos inválidos: {fields}.": " Invalid fields were ignored: {fields}.",
    "Diseño «{name}» cargado.": "Design “{name}” loaded.",
    "**Historial de diseños**": "**Design history**",
    "Nombre del diseño": "Design name",
    "Ej.: Losa 3 · f'c 28 MPa": "E.g.: Slab 3 · f'c 28 MPa",
    "Guardar en el historial": "Save to history",
    "Se guarda solo en este navegador (localStorage), no en un servidor.":
        "Saved only in this browser (localStorage), not on a server.",
    "Aún no hay diseños guardados en este navegador.": "No designs saved in this browser yet.",
    "Guardado en el historial: {name}": "Saved to history: {name}",
    "No se pudo cargar: {error}": "Couldn't load: {error}",
    " (se ignoraron campos inválidos)": " (invalid fields were ignored)",
    "Cargado: {name}": "Loaded: {name}",
    " · {cement} kg/m³ de cemento": " · {cement} kg/m³ of cement",
    "Cargar": "Load",
    "Borrar": "Delete",
    "Borrar del historial": "Delete from history",

    # ---------- Comparar ----------
    "Comparar diseños · ConcreBasics": "Compare designs · ConcreBasics",
    "Volver a la calculadora": "Back to the calculator",
    "← Volver a la calculadora": "← Back to the calculator",
    "Ir a la calculadora": "Go to the calculator",
    "**En esta página**": "**On this page**",
    "01 · Diseño B  \n02 · Comparación": "01 · Design B  \n02 · Comparison",
    "Pon el diseño de la calculadora junto a una variante (otro f'c, asentamiento, aire o agua) o junto a un "
    "diseño que fijaste antes, y mira cuánto cambian el cemento, los agregados y el agua.":
        "Put the calculator design next to a variant (another f'c, slump, air or water) or next to a design you "
        "pinned earlier, and see how much the cement, aggregates and water change.",
    "Diseño de mezclas · Comparación": "Mix design · Comparison",
    "Diseño A": "Design A",
    "Diseño B": "Design B",
    "La calculadora": "The calculator",
    "Variante o fijado": "Variant or pinned",
    "Base": "Basis",
    "Diferencia": "Difference",
    "Diferencia (%)": "Difference (%)",
    "B − A": "B − A",
    "Primero completa un diseño": "Complete a design first",
    "La comparación parte del diseño de la calculadora.": "The comparison starts from the calculator design.",
    "Todavía no hay un diseño completo en la calculadora. Llena los datos (o carga el ejemplo) hasta ver la "
    "dosificación en la pestaña Resultados y vuelve aquí.":
        "There is no complete design in the calculator yet. Fill in the inputs (or load the sample) until the "
        "batch shows in the Results tab, then come back.",
    "Cambia los datos de diseño de A o compáralo con uno que fijaste antes.":
        "Change A's design inputs or compare it with one you pinned earlier.",
    "Diseño A · calculadora": "Design A · calculator",
    "Datos de diseño": "Design inputs",
    "Fijar este diseño para comparar después": "Pin this design to compare later",
    "Guarda el diseño actual como B. Luego cambia la calculadora y vuelve: verás A nuevo vs. el fijado.":
        "Saves the current design as B. Then change the calculator and come back: you'll see the new A vs. the "
        "pinned one.",
    "Origen del diseño B": "Source of design B",
    "Variante del diseño actual": "Variant of the current design",
    "Diseño fijado": "Pinned design",
    "Tabla ACI": "ACI table",
    "Asentamiento (cm)": "Slump (cm)",
    "¿Aire incluido?": "Air-entrained?",
    "Copiar los valores de A": "Copy A's values",
    "Variante de A": "Variant of A",
    "Aún no has fijado un diseño. Usa «Fijar este diseño para comparar después» en la columna de A, cambia la "
    "calculadora y vuelve.":
        "You haven't pinned a design yet. Use “Pin this design to compare later” in A's column, change the "
        "calculator and come back.",
    "Fijado a las {time}": "Pinned at {time}",
    "Los materiales (ensayos de agregados o cemento) también son distintos a los de A.":
        "The materials (aggregate or cement tests) are also different from A's.",
    "Comparación": "Comparison",
    "Cantidades por 1 m³ de concreto. Diferencia = B − A.": "Quantities per 1 m³ of concrete. Difference = B − A.",
    "Define el diseño B para ver la comparación.": "Set design B to see the comparison.",
    "No se pudo calcular el diseño B: {error}": "Design B couldn't be calculated: {error}",
    "Cemento A": "Cement A",
    "Cemento B": "Cement B",
    "Parámetro": "Parameter",
    "Grava (SSS)": "Gravel (SSD)",
    "Arena (SSS)": "Sand (SSD)",
    "bultos/m³": "bags/m³",
    "Barras de cemento, grava húmeda, arena húmeda y agua corregida por m³, diseño A frente a diseño B: ":
        "Bars of cement, wet gravel, wet sand and corrected water per m³, design A vs. design B: ",
    "Las masas húmedas y el agua corregida son lo que se dosifica en obra (con la humedad de los ensayos). "
    "Valida cualquier cambio con mezclas de prueba.":
        "The wet masses and corrected water are what gets batched on site (at the tested moisture). Validate any "
        "change with trial batches.",
    "Aire incluido": "Air-entrained",
    "Diseño": "Design",

    # ---------- Metodología ----------
    "Metodología · ConcreBasics": "Methodology · ConcreBasics",
    "Metodología": "Methodology",
    "Metodología · Tablas de referencia": "Methodology · Reference tables",
    "01 · Alcance  \n02 · Procedimiento  \n03 · Tablas de referencia  \n04 · Supuestos y limitaciones  \n"
    "05 · Aviso  \n06 · Referencias":
        "01 · Scope  \n02 · Procedure  \n03 · Reference tables  \n04 · Assumptions and limitations  \n"
        "05 · Disclaimer  \n06 · References",
    "Cómo calcula ConcreBasics la dosificación: el método, cada paso con su fórmula, las tablas que usa y los "
    "límites de lo que puede decir un cálculo de escritorio.":
        "How ConcreBasics works out the mix: the method, each step with its formula, the tables it uses and the "
        "limits of what a desk calculation can tell you.",
    "Concreto": "Concrete",
    "Peso normal": "Normal weight",
    "Base de cálculo": "Calculation basis",
    "1 m³, volumen absoluto": "1 m³, absolute volume",
    "INV-E-213 / 217 / 222 / 223": "INV-E-213 / 217 / 222 / 223",
    "Alcance": "Scope",
    "Qué tipo de mezcla diseña la app y con qué datos.": "What kind of mix the app designs and from which inputs.",
    "ConcreBasics aplica el **método de volumen absoluto del ACI 211.1** (*Standard Practice for Selecting "
    "Proportions for Normal, Heavyweight, and Mass Concrete*, del comité 211 del American Concrete Institute) "
    "para **concreto de peso normal** sin adiciones minerales ni aditivos que modifiquen el agua de mezcla.\n\n"
    "Los datos de entrada son los ensayos habituales de laboratorio de los agregados:":
        "ConcreBasics applies the **ACI 211.1 absolute volume method** (*Standard Practice for Selecting "
        "Proportions for Normal, Heavyweight, and Mass Concrete*, by American Concrete Institute committee 211) "
        "to **normal-weight concrete** without mineral additions or admixtures that change the mixing water.\n\n"
        "The inputs are the usual lab tests of the aggregates:",
    "- **Granulometría** de grava y arena (INV-E-213 / ASTM C136), de la que se obtienen el TMN y el módulo de "
    "finura.\n- **Masa unitaria compacta** de la grava (INV-E-217 / ASTM C29).\n- **Densidad y absorción** de la "
    "arena (INV-E-222 / ASTM C128) y de la grava (INV-E-223 / ASTM C127), con los pesos seco, húmedo y saturado "
    "superficialmente seco (SSS).\n- **Densidad del cemento**, el **asentamiento** requerido y la **resistencia "
    "especificada f'c** a 28 días.":
        "- **Gradation** of gravel and sand (INV-E-213 / ASTM C136), which gives the NMS and the fineness "
        "modulus.\n- **Dry-rodded unit weight** of the gravel (INV-E-217 / ASTM C29).\n- **Density and "
        "absorption** of the sand (INV-E-222 / ASTM C128) and the gravel (INV-E-223 / ASTM C127), with the dry, "
        "wet and saturated surface-dry (SSD) weights.\n- **Cement density**, the required **slump** and the "
        "**specified strength f'c** at 28 days.",
    "Procedimiento paso a paso": "Step-by-step procedure",
    "Las mismas operaciones que hace el código en core/, en orden.": "The same operations the code in core/ runs, in order.",
    "Tablas de referencia": "Reference tables",
    "Las tablas que usa el cálculo. Agua, aire y a/c son adaptaciones en unidades métricas; b/b0 es la oficial.":
        "The tables the calculation uses. Water, air and w/c are metric adaptations; b/b0 is the official one.",
    "Tabla 1 · Asentamientos recomendados": "Table 1 · Recommended slumps",
    "Tabla 2 · TMN recomendado según el tipo de construcción (mm)": "Table 2 · Recommended NMS by type of construction (mm)",
    "Tabla 3 · Contenido aproximado de aire": "Table 3 · Approximate air content",
    "Tabla 4 · Agua (kg/m³), sin aire incluido": "Table 4 · Water (kg/m³), non-air-entrained",
    "Tabla 5 · Agua (kg/m³), con aire incluido": "Table 5 · Water (kg/m³), air-entrained",
    "Tabla 6 · Relación agua/cemento por resistencia a 28 días": "Table 6 · Water/cement ratio by 28-day strength",
    "Tabla 7 · Relación b/b0 según TMN y módulo de finura de la arena": "Table 7 · b/b0 ratio by NMS and sand fineness modulus",
    "Valores oficiales de la tabla 6.3.6 del ACI 211.1 (MF 2.4 a 3.0), extendidos linealmente a 2.0–3.1.":
        "Official values from ACI 211.1 table 6.3.6 (FM 2.4 to 3.0), extended linearly to 2.0–3.1.",
    "Supuestos y limitaciones": "Assumptions and limitations",
    "Lo que la app no verifica y conviene revisar aparte.": "What the app doesn't check and you should review separately.",
    "- **Interpolación lineal** entre los valores de las tablas. Fuera del rango de una tabla la app no "
    "extrapola: avisa y pide revisar el dato.\n- La relación a/c sale **solo por resistencia**. No se comprueban "
    "los límites máximos de a/c ni los mínimos de cemento por **durabilidad** (exposición a sulfatos, cloruros, "
    "congelamiento), que pueden exigir una a/c menor.\n- No se aplica un **sobrediseño** de resistencia (f'cr) "
    "por la dispersión de la producción. Si se requiere, ingresa directamente la resistencia promedio requerida."
    "\n- No se consideran **aditivos** (reductores de agua, plastificantes) ni **adiciones** (ceniza, escoria, "
    "microsílice), ni concreto liviano o pesado.\n- Las densidades son las **aparentes** reportadas por los "
    "ensayos. Se supone que la humedad medida es representativa del acopio al momento de mezclar.\n- La "
    "proporción para obra es **en peso**. Para dosificar por volumen (baldes, carretillas) hace falta la masa "
    "unitaria suelta de cada agregado.":
        "- **Linear interpolation** between table values. Outside a table's range the app does not extrapolate: "
        "it warns and asks you to check the input.\n- The w/c ratio comes **from strength only**. Maximum w/c "
        "and minimum cement limits for **durability** (sulfate, chloride or freeze-thaw exposure), which may "
        "require a lower w/c, are not checked.\n- No strength **overdesign** (f'cr) for production scatter is "
        "applied. If needed, enter the required average strength directly.\n- **Admixtures** (water reducers, "
        "plasticizers), **additions** (fly ash, slag, silica fume) and lightweight or heavyweight concrete are "
        "not covered.\n- Densities are the **bulk** values from the tests. The measured moisture is assumed to "
        "represent the stockpile at mixing time.\n- The site proportion is **by weight**. Batching by volume "
        "(buckets, wheelbarrows) needs the loose unit weight of each aggregate.",
    "Aviso": "Disclaimer",
    "Responsabilidad sobre el uso de los resultados.": "Responsibility for using the results.",
    "Guía de diseño, no reemplaza ensayos": "A design guide, not a substitute for testing",
    "Los resultados son un punto de partida calculado con tablas. Toda dosificación debe verificarse con mezclas "
    "de prueba en laboratorio (asentamiento, contenido de aire, peso unitario y resistencia a compresión) y "
    "ajustarse antes de usarse en obra, bajo la responsabilidad de un profesional competente.":
        "The results are a starting point calculated from tables. Every mix must be verified with lab trial "
        "batches (slump, air content, unit weight and compressive strength) and adjusted before use on site, "
        "under the responsibility of a qualified professional.",
    "Referencias": "References",
    "- ACI Committee 211. *ACI 211.1-91 (Reapproved 2009): Standard Practice for Selecting Proportions for "
    "Normal, Heavyweight, and Mass Concrete*. American Concrete Institute.\n- INVÍAS. *Normas de ensayo de "
    "materiales para carreteras*: INV-E-213 (granulometría), INV-E-217 (masa unitaria), INV-E-222 (densidad y "
    "absorción del agregado fino), INV-E-223 (densidad y absorción del agregado grueso).\n- ASTM C136, C29, C128 "
    "y C127, equivalentes internacionales de los ensayos anteriores.":
        "- ACI Committee 211. *ACI 211.1-91 (Reapproved 2009): Standard Practice for Selecting Proportions for "
        "Normal, Heavyweight, and Mass Concrete*. American Concrete Institute.\n- INVÍAS. *Normas de ensayo de "
        "materiales para carreteras* (Colombian road materials test standards): INV-E-213 (gradation), INV-E-217 "
        "(unit weight), INV-E-222 (fine aggregate density and absorption), INV-E-223 (coarse aggregate density "
        "and absorption).\n- ASTM C136, C29, C128 and C127, the international equivalents of those tests.",
    # Pasos del procedimiento (lista de la metodología)
    "Se elige según el tipo de estructura (tabla 1). Se convierte a pulgadas para entrar a la tabla de agua.":
        "Chosen by type of structure (table 1). Converted to inches to enter the water table.",
    "asentamiento (in) = asentamiento (cm) / 2.54": "slump (in) = slump (cm) / 2.54",
    "Con la granulometría de la grava: primer tamiz con 5 a 10 % retenido después del último tamiz con 100 % "
    "pasante. También puede elegirse por tipo de construcción (tabla 2).":
        "From the gravel gradation: first sieve with 5 to 10 % retained after the last sieve with 100 % passing. "
        "It can also be chosen by type of construction (table 2).",
    "Aire atrapado (sin aire incluido) o aire total según la exposición (tabla 3), con el TMN. Si el TMN no está "
    "en la tabla se interpola linealmente.":
        "Entrapped air (non-air-entrained) or total air by exposure (table 3), with the NMS. If the NMS is not in "
        "the table it is interpolated linearly.",
    "V aire = % aire / 100   [m³/m³]": "V air = % air / 100   [m³/m³]",
    "Según asentamiento y TMN, con o sin aire incluido (tablas 4 y 5), interpolando entre tamices. Se puede "
    "ingresar a mano.":
        "By slump and NMS, air-entrained or not (tables 4 and 5), interpolating between sieves. It can be "
        "entered by hand.",
    "V agua = agua (kg) / 1000   [m³/m³]": "V water = water (kg) / 1000   [m³/m³]",
    "Según f'c a 28 días, con o sin aire (tabla 6), interpolando linealmente.":
        "By 28-day f'c, with or without air (table 6), interpolating linearly.",
    "A partir del agua y la relación a/c.": "From the water and the w/c ratio.",
    "cemento (kg) = agua / (a/c)": "cement (kg) = water / (w/c)",
    "V cemento = cemento / densidad del cemento": "V cement = cement / cement density",
    "La relación b/b0 sale de la tabla 7 según TMN y módulo de finura (interpolación bilineal).":
        "The b/b0 ratio comes from table 7 by NMS and fineness modulus (bilinear interpolation).",
    "b = (b/b0) · b0": "b = (b/b0) · b0",
    "W grava = b · dg": "W gravel = b · dg",
    "Completa el metro cúbico por volumen absoluto.": "Fills up the cubic metre by absolute volume.",
    "V arena = 1 − (V cemento + V agua + V grava + V aire)": "V sand = 1 − (V cement + V water + V gravel + V air)",
    "W arena = V arena · df": "W sand = V sand · df",
    "Corrección por humedad": "Moisture correction",
    "Los pesos de diseño suponen agregados SSS. Se ajustan a la humedad real y se corrige el agua por lo que los "
    "agregados aportan o absorben.":
        "Design weights assume SSD aggregates. They are adjusted to the actual moisture and the water is "
        "corrected for what the aggregates bring in or absorb.",
    "h = (P húmedo − P seco) / P seco          (humedad)": "h = (W wet − W dry) / W dry             (moisture)",
    "a = (P SSS − P seco) / P seco             (absorción)": "a = (W SSD − W dry) / W dry             (absorption)",
    "W húmedo = W · (1 + h)": "W wet = W · (1 + h)",
    "Δagua = W · (a − h)                       (+ añadir, − quitar)": "Δwater = W · (a − h)                    (+ add, − remove)",
    "Dosificación final y obra": "Final batch and site",
    "Agua corregida = agua de diseño + Δagua grava + Δagua arena. La proporción en peso y los bultos se calculan "
    "con los pesos húmedos y el agua corregida.":
        "Corrected water = design water + Δwater gravel + Δwater sand. The proportion by weight and the bags are "
        "calculated with the wet weights and the corrected water.",
    "proporción = 1 : W arena húmeda / cemento : W grava húmeda / cemento":
        "proportion = 1 : W wet sand / cement : W wet gravel / cement",

    # ---------- Tablas de referencia (core.tables) ----------
    "Consistencia (tipo de concreto)": "Consistency (type of concrete)",
    "Grado de trabajabilidad": "Workability",
    "Tipo de estructura y condiciones de colocación": "Type of structure and placing conditions",
    "Dimensión Mínima del Elemento (cm)": "Minimum element dimension (cm)",
    "Muros reforzados, vigas y columnas": "Reinforced walls, beams and columns",
    "Muros sin refuerzo": "Unreinforced walls",
    "Losas muy reforzadas": "Heavily reinforced slabs",
    "Losas sin refuerzo o poco reforzadas": "Unreinforced or lightly reinforced slabs",
    "Pulg.": "in",
    "mm": "mm",
    "Aire atrapado": "Entrapped air",
    "Promedio aprox. (%)": "Approx. average (%)",
    "Aire total recomendado (%) según grado de exposición": "Recommended total air (%) by exposure level",
    "Concreto sin aire": "Non-air-entrained concrete",
    "Concreto con aire": "Air-entrained concrete",
    "Tamaño Máximo Nominal": "Nominal maximum size",
    "Resistencia a la compresión a los 28 dias": "28-day compressive strength",
    "Tamaño Maximo Nominal (mm)": "Nominal maximum size (mm)",
    "Muy seca": "Very dry",
    "Seca": "Dry",
    "Semi-seca": "Semi-dry",
    "Media": "Medium",
    "Húmeda": "Wet",
    "Muy pequeño": "Very low",
    "Pequeño": "Low",
    "Medio": "Medium",
    "Alto": "High",
    "Vigas alta resistencia c/ vibrador formaleta": "High-strength beams with form vibrators",
    "Pilotes alta resistencia c/ vibrador formaleta": "High-strength piles with form vibrators",
    "Pavimentos vibrados con máquina": "Machine-vibrated pavements",
    "Construcciones masas voluminosas": "Mass concrete construction",
    "Losas medianamente reforzadas vibradas": "Vibrated moderately reinforced slabs",
    "Fundaciones en concreto simple": "Plain concrete footings",
    "Pavimentos vibrados normales": "Normally vibrated pavements",
    "Losas medianamente reforzadas compactadas a mano": "Hand-compacted moderately reinforced slabs",
    "Pavimentos compactados a mano": "Hand-compacted pavements",
    "Columnas vibradas": "Vibrated columns",
    "Vigas vibradas": "Vibrated beams",
    "Fundaciones vibradas": "Vibrated footings",
    "Muros vibrados": "Vibrated walls",
    "Secciones con mucho refuerzo": "Heavily reinforced sections",
    "Intervenciones de dificil colocación": "Hard-to-place work",
    "Revestimiento de túneles": "Tunnel linings",
    "No se recomienda con mucha vibración": "Not recommended with heavy vibration",
    "Agregado grueso (pulg.)": "Coarse aggregate (in)",
    "Tamaño (mm)": "Size (mm)",
    "Porcentaje Promedio aproximado de aire atrapado (%)": "Approx. average entrapped air (%)",
    "Aire total - Suave (%)": "Total air - Mild (%)",
    "Aire total - Moderado (%)": "Total air - Moderate (%)",
    "Aire total - Severo (%)": "Total air - Severe (%)",

    # ---------- Rangos típicos (core.validation) ----------
    "bajo": "low",
    "alto": "high",
    "{label}: {value}{unit} es {side} para lo típico ({low} a {high}{unit}). {hint}":
        "{label}: {value}{unit} is {side} compared with the typical range ({low} to {high}{unit}). {hint}",
    "Módulo de finura de la arena": "Sand fineness modulus",
    "ASTM C33 pide entre 2.3 y 3.1; fuera de ahí la tabla b/b0 no aplica bien.":
        "ASTM C33 asks for 2.3 to 3.1; outside that range the b/b0 table doesn't apply well.",
    "Masa unitaria compacta de la grava": "Gravel dry-rodded unit weight",
    "Valores fuera de este rango sugieren agregado liviano/pesado o un error de unidades.":
        "Values outside this range suggest lightweight/heavyweight aggregate or a unit mistake.",
    "Densidad de la grava": "Gravel density",
    "Agregados de peso normal suelen estar entre 2400 y 2900 kg/m³.":
        "Normal-weight aggregates are usually between 2400 and 2900 kg/m³.",
    "Densidad de la arena": "Sand density",
    "Densidad del cemento": "Cement density",
    "El cemento Portland ronda 3150 kg/m³; los adicionados, 2900 a 3100.":
        "Portland cement is around 3150 kg/m³; blended cements 2900 to 3100.",
    "La tabla ACI cubre de 2.5 a 10 cm para la mayoría de estructuras.":
        "The ACI table covers 2.5 to 10 cm for most structures.",
    "Absorción de la grava": "Gravel absorption",
    "Absorciones altas indican agregado poroso; revisa el peso SSS.":
        "High absorption points to porous aggregate; check the SSD weight.",
    "Absorción de la arena": "Sand absorption",
    "Humedad de la grava": "Gravel moisture",
    "Una humedad muy alta suele ser un error en el peso húmedo.": "Very high moisture is usually a mistake in the wet weight.",
    "Humedad de la arena": "Sand moisture",

    # ---------- Errores y avisos del cálculo (core) ----------
    "No hay dato de agua para ese asentamiento y TMN (fuera del rango de la tabla).":
        "There is no water value for that slump and NMS (outside the table range).",
    "La densidad del cemento debe ser mayor que cero.": "The cement density must be greater than zero.",
    "El TMN o el módulo de finura están fuera del rango de la tabla.":
        "The NMS or the fineness modulus is outside the table range.",
    "La densidad aparente de la grava debe ser mayor que cero.": "The gravel bulk density must be greater than zero.",
    "La densidad aparente de la arena debe ser mayor que cero.": "The sand bulk density must be greater than zero.",
    "Ingresa pesos secos mayores que cero para ambos agregados.": "Enter dry weights greater than zero for both aggregates.",
    "Las cantidades de diseño no pueden ser negativas.": "Design quantities can't be negative.",
    "La masa del bulto debe ser mayor que cero.": "The bag mass must be greater than zero.",
    "Las masas unitarias sueltas deben ser mayores que cero.": "Loose unit weights must be greater than zero.",
    "Los precios no pueden ser negativos.": "Prices can't be negative.",
    "El volumen y el desperdicio no pueden ser negativos.": "Volume and waste can't be negative.",
    "El diámetro debe ser mayor que cero.": "The diameter must be greater than zero.",
    "La carga no puede ser negativa.": "The load can't be negative.",
    "f'c debe ser mayor que cero.": "f'c must be greater than zero.",
    "La reducción de agua debe estar entre 0 y 50 %.": "The water reduction must be between 0 and 50 %.",
    "La dosis de aditivo debe estar entre 0 y 5 % del cementante.":
        "The admixture dose must be between 0 and 5 % of the cementitious mass.",
    "El reemplazo de cemento por adición debe estar entre 0 y 80 %.":
        "The cement replacement by an addition must be between 0 and 80 %.",
    "La densidad de la adición mineral debe ser mayor que cero.": "The mineral addition density must be greater than zero.",
    "La densidad del aditivo debe ser mayor que cero.": "The admixture density must be greater than zero.",
    "El archivo no es un JSON válido.": "The file is not valid JSON.",
    "El archivo no es un diseño de ConcreBasics.": "The file is not a ConcreBasics design.",
    "El diseño se guardó con una versión más nueva de la app.": "The design was saved with a newer version of the app.",
    "El contenido de cemento debe ser mayor que cero.": "The cement content must be greater than zero.",

    # ---------- Informe PDF (core.report) ----------
    "Informe de diseño de mezcla": "Mix design report",
    "INFORME DE DISEÑO DE MEZCLA · CONCRETO DE PESO NORMAL": "MIX DESIGN REPORT · NORMAL-WEIGHT CONCRETE",
    "Diseño de mezcla de concreto": "Concrete mix design",
    "Fecha": "Date",
    "Los resultados son una guía de diseño basada en las tablas del ACI 211.1. Toda dosificación debe validarse "
    "con mezclas de prueba en laboratorio antes de usarse en obra.":
        "The results are a design guide based on the ACI 211.1 tables. Every mix must be validated with lab "
        "trial batches before use on site.",
    "Datos de entrada": "Inputs",
    "Propiedades de laboratorio de los materiales y parámetros de diseño.":
        "Lab properties of the materials and design parameters.",
    "Seco / húmedo / SSS": "Dry / wet / SSD",
    "Masa unitaria compacta (MUC)": "Dry-rodded unit weight (DRUW)",
    "Densidad aparente (dg)": "Bulk density (dg)",
    "Agregado fino y cemento": "Fine aggregate and cement",
    "Módulo de finura (MF)": "Fineness modulus (FM)",
    "Densidad aparente (df)": "Bulk density (df)",
    "Parámetros de diseño": "Design parameters",
    "Sí · exposición {level}": "Yes · {level} exposure",
    "No (aire atrapado)": "No (entrapped air)",
    "Resistencia especificada f'c": "Specified strength f'c",
    "Interpolada de la tabla ACI": "Interpolated from the ACI table",
    "Granulometría": "Gradation",
    "Curvas granulométricas de los agregados (% que pasa).": "Aggregate gradation curves (% passing).",
    "Pasos del diseño ACI 211.1": "ACI 211.1 design steps",
    "Valores obtenidos en cada paso para 1 m³ de concreto.": "Values from each step for 1 m³ of concrete.",
    "Aire, agua y cemento": "Air, water and cement",
    "Agregados": "Aggregates",
    "Grava: volumen / peso": "Gravel: volume / weight",
    "Arena: volumen / peso": "Sand: volume / weight",
    "Volumen de agua / aire": "Water / air volume",
    "Ajuste de pesos y agua por la humedad y absorción de los agregados.":
        "Weight and water adjustment for aggregate moisture and absorption.",
    "Humedad / absorción": "Moisture / absorption",
    "Aviso: {message}": "Warning: {message}",
    "Dosificación final por m³": "Final batch per m³",
    "Cantidades corregidas que se deben dosificar.": "Corrected quantities to batch.",
    "Pesos en kg por m³ de concreto; volúmenes en m³ por m³.": "Weights in kg per m³ of concrete; volumes in m³ per m³.",
    "Para {volume} m³ con {waste} % de desperdicio ({total} m³), bultos de {bag} kg.":
        "For {volume} m³ with {waste} % waste ({total} m³), {bag} kg bags.",
    "Proporción c:a:g": "Proportion c:s:g",
    "en peso": "by weight",
    "bultos · {kg} kg": "bags · {kg} kg",
    "Arena / grava": "Sand / gravel",
}

# Textos con datos variables que arma el núcleo (regex de Python → reemplazo)
EN_PATTERNS = [
    (r"Bultos de (\S+) kg", r"\1 kg bags"),
    (r"El dato «(.+)» no es un número válido\.", r"The input “\1” is not a valid number."),
    (r"No se puede cambiar en una variante: (.+)\.", r"Can't be changed in a variant: \1."),
]
