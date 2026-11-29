# Metadatos

## Qué contiene
Qué hay que construir para completar el MVP y en qué orden, como una checklist por fases. Solo cosas que construir, programar o diseñar.

Lo que no encaje en esta descripción no va aquí. Las decisiones pendientes no son casillas: van a `NOTAS.md` o, si bloquean algo, a `ESTADO.md`.

## Actualización
- Cada fase es una casilla grande con sus casillas dentro. Las casillas son frases cortas.
- Estados de una casilla: `[ ]` pendiente, `[*]` activa, `[x]` hecha, `[/]` bloqueada (el motivo va en `ESTADO.md`).
- Al terminar algo se marca su casilla. La fase se marca cuando todas las suyas lo están.
- Al terminar una fase, sus casillas se condensan en menos casillas, más gruesas (como las de las fases lejanas), para que el archivo se mantenga corto.
- Las fases son lineales: solo hay una activa a la vez.
- El plan no es inamovible: cuando aparece algo nuevo, se añaden, parten o reordenan casillas y fases.
- La fase activa se detalla casilla a casilla. Las lejanas van más gruesas, con la nota "se afina al llegar", y se desglosan al llegar a ellas.


# Contenido

## Fases
- [x] **Fase 0, arranque:** repo, entorno de Python y estructura de carpetas.
  - [x] Entrega 01: ideas de producto.
- [x] **Fase 1, datos:** descarga de NHANES y de su mortalidad a Bronze.
- [x] **Fase 2, preparación:** de Bronze a la tabla del modelo.
  - [x] Silver raw y Silver clean.
  - [x] Gold, con sus features derivadas y su validación.
  - [x] Entrega 02: datos y preparación.
- [x] **Fase 3, modelo:** del riesgo de mortalidad a la edad biológica.
  - [x] Split, preprocesado, algoritmos y evaluación.
  - [x] Niveles 1 a 4, traducción del riesgo a edad y comparación con PhenoAge.
  - [x] Evaluación final en test y modelo final de cada nivel guardado.
  - [x] Tests, CI y trazabilidad de los modelos.
  - [x] Entrega 03: Machine Learning.
- [*] **Fase 4, app:** lectura del PDF, pantalla de revisión, cuestionario, resultado y front.
  - [*] Front en React, completo: portada con la elección de modo, preguntas, revisión, carga, errores y resultado, con el diseño visual definitivo. Primero con datos de ejemplo y después conectado al backend.
  - [x] API: leer el PDF y calcular, conectada al front.
  - [x] Elección del modelo: Extras desde 3, o 4 con cuestionario, medido al entrenar.
  - [x] Edad fuera de 18-79: no se calcula, con el error de menor o mayor de edad.
  - [x] Entrega 04: `docs/entregas/04_diseno_frontal_ux.md` con capturas de la app.
  - [x] IMC imposible: corregir peso y talla en la misma pantalla del ogro.
  - [x] Pregunta de la edad de 10 a 100 años, con el error al contestarla si queda fuera de 18-79.
  - [x] Índice de pantallas: un `?demo=` por pantalla (también preguntas y cargas), listados en `frontend/README.md`.
  - [*] Parser del PDF, con la normalización de nombres y unidades, probado con mis PDFs.
    - [x] Paso 0: rama `feat/pdf-parser` y PyMuPDF.
    - [x] Paso 1: PDF → filas de celdas, con los superíndices recompuestos; un escaneo da `unreadable`.
    - [x] Paso 2: diccionario de nombres de cada variable, con exclusiones (lo revisa Rubén).
    - [x] Paso 3: emparejar nombres (normalizar, prefijos solo en nombres de varias palabras, exclusiones).
    - [x] Paso 4: tabla de unidades por variable, con sus variantes y factores (la revisa Rubén).
    - [x] Paso 5: leer una fila: valor, unidad y rango; coma o punto; "<5" cuenta como falta; % y absolutos de la fórmula; vitamina D total, o D3 + D2.
    - [x] Paso 6: secciones: lo de orina, heces y otros líquidos no entra; el cociente albúmina/creatinina, solo de la orina.
    - [x] Paso 7: edad (directa, o con la fecha de nacimiento y la de la analítica; si no, se pregunta) y sexo.
    - [x] Paso 8: conectar el parser a `read_pdf`, sin la persona inventada.
    - [x] Paso 9: unidades de lo corregido desde la tabla; `factor` deja de viajar al front.
    - [*] Paso 10: prueba con los 5 PDFs digitales, cotejados a mano con su imagen (hecho), y de punta a punta en el front.
    - [x] Test de regresión: lo cotejado a mano de cada PDF real, en `private/values/`.
    - [x] Un PDF que no es una analítica da `unreadable`; una analítica sin nuestros valores, `too_few`.
    - [x] Valores que faltan, calculados desde su pareja con fórmulas exactas.
    - [ ] Revisión completa del parser: huecos, duplicidades y tests que sobran.
  - [x] `POST /api/correct` mínimo, para la v1: el backend convierte lo corregido con el factor de su unidad y comprueba que ya es posible; si no, se vuelve a preguntar en la misma ventana.
  - [ ] Pantalla de revisión, solo para los valores que el parser marca como dudosos, y solo si las pruebas del parser muestran que hace falta.
  - [x] Preguntas de sexo y edad, solo si el PDF no las trae.
  - [x] Pantallas de error: PDF ilegible o que no es una analítica, faltan demasiados datos y valor imposible.
  - [x] Letra pequeña de la portada (privacidad y cómo se calcula).
  - [x] Logo: icono de la pestaña y marca de agua de la imagen compartida.
  - [x] Validación de lo que entra al modelo: columnas, tipos, categorías, edades, valores imposibles, IMC imposible y mínimo de datos (5 valores de Routine que faltan, u 8 con cuestionario), también al leer el PDF.
  - [x] Cuestionario de hábitos.
  - [x] Pantalla de resultado, presentada como edad equivalente según la referencia de NHANES: edad ± X, tabla de grupos y, con cuestionario, tabla de hábitos.
  - [x] Aportación en años de cada grupo de variables frente a la persona típica de su edad y sexo.
  - [x] Margen ± de la edad, medido al entrenar (`modeling/s7_margin.py`) y guardado en cada modelo, con el error base como curva continua según el riesgo y el aviso gris si llega a 5 años.
  - [x] Línea "De 18 a 79 años" en la portada.
  - [x] Logs de la app en JSON, sin nada del usuario: petición, modo, nivel, resultado, código de error, cuántos valores faltan y tiempo.
  - [x] Librerías del stack en `pyproject.toml` y README al día; la del PDF entra con el parser.
  - [ ] Revisión completa de todos los textos de todas las pantallas, también las de error. Lo último, con la app acabada.
- [ ] **Fase 5, despliegue:** web pública en un hosting gratuito *(se afina al llegar)*
- [ ] **Fase 6, MLOps:** versionado de datos y de modelos; los tests, la CI y la trazabilidad ya están hechos en la fase 3. Va después de la Entrega 04, salvo que el profesor lo pida antes *(se afina al llegar)*
  - [/] DVC para los datos y el pipeline: una etapa por paso, llamando al código actual; los modelos siguen en git y DVC solo anota su huella; la descarga no se borra al repetir. Es el versionado de datos que pide el máster: liga cada modelo a sus datos y detecta cambios en los ficheros de la CDC. Al añadirlo, quitar `code_version` de `utils/provenance.py`: DVC ya anota la huella del código.
  - [/] MLflow: una función de registro llamada desde los notebooks y desde el paso del modelo, sin tocar la evaluación. Hoy los resultados solo viven en las salidas de los notebooks.
  - [ ] En los textos de los notebooks, "Base" pasa a "Routine" y las cifras escritas se ponen al día con la reejecución de noviembre (C-index, controles de edad, ±0,85 → ±1,05 al reentrenar).
  - [ ] Documentación final: horizonte del riesgo (10 años), población de referencia, un ejemplo de entrada y salida y qué es "edad equivalente".
  - [ ] Entrega final.
