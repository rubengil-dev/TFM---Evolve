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
- [x] **Fase 5, despliegue:** web pública y gratis en `bioage-es.vercel.app`.
  - [x] FastAPI sirve el React compilado; Python 3.12; Vercel con el servidor en París y Docker como plan B.
  - [x] Probada con PDFs reales desde el ordenador y el móvil; la letra pequeña dice qué guarda el hosting.
- [x] **Fase 6, textos:** revisión completa de los textos de todas las pantallas, con la ventana de peso y talla, la corona y "¿De dónde sale tu edad?" en el resultado.
- [*] **Fase 7, MLOps:** lo que pide la rúbrica de madurez (`RUBRICA.md`); los tests, la CI y la trazabilidad ya están hechos en la fase 3.
  - [x] Repasar el proyecto ítem a ítem con `RUBRICA.md` y pasar a casillas lo que falte.
  - [x] Rúbrica, lo barato: comandos `bioage-train` y `bioage-predict`; README con inferencia, endpoints, artefactos, arquitectura, despliegue y ramas; model card; CONTRIBUTING; manifest en git con su test; logs con `severity` y `message`; test de latencia; CI con cobertura, pip-audit, detect-secrets y smoke del entrenamiento; `HEALTHCHECK` y salud diaria de la web.
  - [x] Probar la imagen de Docker con todos los cambios.
  - [x] Publicar la imagen en Docker Hub (`rgg06/bioage`).
  - [x] Publicar el paquete en PyPI (`bioage-es`), solo, al pasar la CI en `main`.
  - [*] MLflow, con la base de datos en git:
    - [x] Base de datos y seguimiento: un run por nivel con métricas de validación cruzada en train y sus informes.
    - [ ] Registro y promoción: baseline, firma, alias challenger y champion, y `bioage-promote` (con `--force` para correcciones).
    - [ ] Reentreno, primera promoción y documentación.
  - [ ] Monitorización y drift, sin almacenar datos de salud: una métrica de los logs, alerta con test, drift contra baseline y estrategia de reentrenamiento; antes, comprobar cuánto guarda los logs el plan gratis de Vercel.
  - [x] En los textos de los notebooks, "Base" pasa a "Routine" y las cifras escritas, al día con sus salidas.
