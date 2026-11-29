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
- [x] **Fase 4, app:** lectura del PDF, cuestionario, resultado y front, de punta a punta en local.
  - [x] Front en React con el diseño definitivo: portada, preguntas, cargas, errores, valor imposible, ogro y resultado, con un `?demo=` por pantalla.
  - [x] API (leer, corregir y calcular) con su validación, la elección del modelo por nivel y logs sin nada del usuario.
  - [x] Parser del PDF: nombres, unidades, secciones, edad y sexo, y valores desde su pareja; probado con los PDFs reales y con test de regresión. La pantalla de revisión no hizo falta.
  - [x] Resultado: edad ± margen, tablas de grupos y de hábitos, compartir y descargar.
  - [x] Entrega 04: `docs/entregas/04_diseno_frontal_ux.md` con capturas de la app.
- [*] **Fase 5, despliegue:** web pública en Hugging Face Spaces con Docker.
  - [x] FastAPI sirve el React compilado: una sola URL, probada en local sin Docker.
  - [x] Dockerfile para Spaces: compila el front, instala la app desde el repo con el grupo `web` (así encuentra `models/`, que se busca desde la ruta de `paths.py`) y arranca uvicorn en el puerto 7860.
  - [ ] Primera subida al Space, con el comando que lanzo yo, y prueba de la URL pública con un PDF real desde el móvil.
  - [ ] Letra pequeña: ajustar "no se guarda nada" si el proxy de Hugging Face guarda las IPs.
- [ ] **Fase 6, textos:** revisión completa de todos los textos de todas las pantallas, también las de error, con la app ya desplegada.
- [ ] **Fase 7, MLOps:** versionado de datos y de modelos; los tests, la CI y la trazabilidad ya están hechos en la fase 3. Va después de la Entrega 04, salvo que el profesor lo pida antes *(se afina al llegar)*
  - [/] DVC para los datos y el pipeline: una etapa por paso, llamando al código actual; los modelos siguen en git y DVC solo anota su huella; la descarga no se borra al repetir. Es el versionado de datos que pide el máster: liga cada modelo a sus datos y detecta cambios en los ficheros de la CDC. Al añadirlo, quitar `code_version` de `utils/provenance.py`: DVC ya anota la huella del código.
  - [/] MLflow: una función de registro llamada desde los notebooks y desde el paso del modelo, sin tocar la evaluación. Hoy los resultados solo viven en las salidas de los notebooks.
  - [x] En los textos de los notebooks, "Base" pasa a "Routine" y las cifras escritas, al día con sus salidas.
  - [ ] Entrega final: exponer la app.
