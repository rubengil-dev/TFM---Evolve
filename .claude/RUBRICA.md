# Metadatos

## Qué contiene
La rúbrica de madurez MLOps del profesor, con la que se revisa el TFM desde el punto de vista de MLOps: dimensiones, ítems, fórmula e interpretación. Copiada del repositorio `franciscosanchezoliveredu/mlops_rubrica-madurez` (README y `rubrica-madurez.md`), con las erratas corregidas.

Solo los criterios, tal cual los da el profesor: qué cumple el proyecto y qué falta no va aquí, va a `PLAN.md` como casillas.

Lo que no encaje en esta descripción no va aquí.

## Actualización
Solo si el profesor cambia la rúbrica: se vuelve a copiar del repositorio. No se marcan las casillas.


# Contenido

## Qué es
- Puntúa el **nivel de madurez MLOps** del proyecto (de 0 a 10), con independencia de su tema, del tipo de modelo y de la calidad del análisis.
- Es el criterio con el que se revisa el TFM desde el punto de vista de MLOps y produce un **diagnóstico de 0 a 10**.
- No es la rúbrica de nota del Proyecto modular: es un diagnóstico aparte, que llega con la puntuación y los puntos de mejora.
- Antes de la entrega, se revisa el proyecto punto a punto: cada ítem debe estar cumplido **y verificado** en el repositorio.

## Cómo se puntúa

| Valor | Significado |
| --- | --- |
| 0 | No cumplido o sin evidencia verificable |
| 1 | Cumplido y verificado en el repositorio |

1. Primero se confirma qué dimensiones aplican (Operación y LLMOps son condicionales: solo se evalúan si el proyecto las tiene). Lo que no aplica se excluye del cálculo.
2. Cada ítem aplicable vale 0 o 1 según su evidencia en el repositorio.
3. Puntuación global:

```
madurez_0_10 = (ítems cumplidos / ítems aplicables) × 10
```

4. Para lectura rápida, cada dimensión se resume en la escala 0-2: **0** si no hay ningún ítem cumplido, **1** si el cumplimiento es parcial (por debajo del 80 %), **2** si se cumple el 80 % o más de sus ítems.

**Ejemplo:** Base profesional = 31/39, Ciclo del modelo = 20/26, Operación no aplica, Observabilidad = 5/6 y LLMOps no aplica: 56 ítems cumplidos sobre 71 aplicables, `(56 / 71) × 10 = 7,9`.

### Reglas de aplicación
- **Aplicabilidad primero:** si una dimensión no aplica, se excluye del cálculo y nunca puntúa en contra.
- **Sin evidencia, sin puntos:** si la evidencia no está en el repositorio o no se ejecuta, el ítem vale 0 aunque esté descrito en el README.
- **El informe cita los ítems no cumplidos**, para saber exactamente qué falta.

---

## Base profesional

### Estructura del proyecto
- [ ] Se utiliza una estructura profesional: src layout o flat layout.
- [ ] Tiene `pyproject.toml` o `setup.py`.
    - [ ] Nombre del proyecto documentado.
    - [ ] Versión documentada.
    - [ ] Entry points de la aplicación definidos.
- [ ] Hay tests ejecutables.
    - [ ] Está especificado dónde viven los tests y cómo se ejecutan.
    - [ ] Hay una cobertura de más del 50 % (por ejemplo).
- [ ] Hay una carpeta para los datos.
    - [ ] Los datos están documentados: su **origen** y **cómo se usan**.
- [ ] Hay una carpeta para los notebooks, fuera del paquete.
    - [ ] Los notebooks contienen análisis del caso de uso (EDA, ejemplos) ejecutados.
- [ ] Hay una carpeta para las ejecuciones repetibles del proyecto (scripts).
    - [ ] Reproducción: ejecutar los comandos documentados (entrenar, predecir) no produce errores.

### Documentación
- [ ] El README describe **funcionalmente** el caso de uso: qué problema resuelve y para quién.
- [ ] El README explica **cómo se ejecuta** el proyecto: cómo preparar el entorno.
- [ ] El README explica cómo entrenar el modelo.
- [ ] El README explica cómo obtener una predicción.
- [ ] El README documenta **qué pasos se ejecutan en Docker**: qué imagen corre y cómo.
- [ ] El README declara el **tipo de inferencia**: batch u online.
- [ ] Si el modelo es **online**: los endpoints expuestos están documentados (ruta, método, entrada y salida).
- [ ] Describe la **arquitectura desplegada**: qué servicios tiene y dónde corren (Docker, Kubernetes o solo local).
- [ ] Documenta los **artefactos y metadatos** que genera además del modelo (predicciones, logs, reportes, runs, versiones).
- [ ] **Model card** del modelo: métricas, datos de entrenamiento, limitaciones y uso previsto.
- [ ] `LICENSE` presente.
- [ ] CONTRIBUTING (o guía de contribución) presente.
- [ ] `.gitignore` completo: sin artefactos basura versionados.

### Reproducibilidad
- [ ] Dependencias con versiones fijadas.
- [ ] Datos versionados y recuperables (snapshots, DVC, hashes o equivalente).
- [ ] El entrenamiento referencia la versión de datos usada.
- [ ] **Tests de datos**: esquema, shape, rangos e integridad del versionado (snapshot o catálogo).
- [ ] El entorno se reconstruye desde cero siguiendo el README.

### Empaquetado con Docker
- [ ] `Dockerfile` presente.
- [ ] La imagen construye.
- [ ] La imagen arranca y ejecuta el paso previsto.
- [ ] **Health check** del contenedor (`HEALTHCHECK` o endpoint de salud verificado).
- [ ] `docker-compose.yml` si el proyecto tiene varios servicios.

### Publicación y distribución
- [ ] El proyecto está publicado en un **repositorio de GitHub**.
- [ ] El paquete se distribuye en **PyPI** (wheel publicado).
- [ ] La imagen de Docker está publicada en **Docker Hub**.

## Ciclo del modelo

### Experiment tracking
- [ ] Los experimentos tienen **seguimiento recuperable** (MLflow, una bitácora o una carpeta de resultados).
    - [ ] Los resultados incluyen **métricas comparables** entre ejecuciones.
    - [ ] Cada ejecución deja **artefactos** además del modelo (gráficas, informes, markdowns, PDFs).
- [ ] El modelo está **registrado con al menos una versión** y la primera queda identificada como **baseline**: Model Registry o carpetas versionadas, con la forma de versionar documentada.
- [ ] El modelo registrado tiene **firma** (esquema de entrada y salida).

### Gestión y promoción del modelo
- [ ] Alias **challenger** asignado a la mejor candidata.
- [ ] Alias **champion** asignado al modelo en producción.
- [ ] Existe un **mecanismo de promoción** definido (script o job).
- [ ] La promoción compara **challenger vs champion** con métricas antes de asignar.
- [ ] La **promoción está documentada**: si es manual o automática y bajo qué criterio.

### Inferencia consumible
- [ ] API de inferencia con endpoint de salud o script batch ejecutable, probada con un input de ejemplo.
- [ ] Interfaz definida: entrada y salida tipadas.
- [ ] El modelo se carga desde su registro o artefacto, no desde un notebook.
- [ ] Test de la API.
- [ ] Test de contrato: **rechaza entradas inválidas** con error controlado.
- [ ] Test de **latencia acotada** del endpoint.

### CI/CD con Quality Gates
- [ ] Workflow de CI presente en `.github/workflows/`.
- [ ] El workflow ejecuta los tests.
- [ ] Ejecuciones reales en verde en el historial.
- [ ] **Lint** de código (ruff u otro) en el gate y en verde.
- [ ] **Cobertura** con umbral definido y cumplido.
- [ ] **pip-audit** (seguridad de dependencias) en el gate.
- [ ] **detect-secrets** (escaneo de secretos) en el gate.
- [ ] El gate **bloquea**: un run con calidad en rojo queda en rojo.
- [ ] **Smoke test del entrenamiento** en CI: el pipeline ejecuta un entrenamiento mínimo.
- [ ] El flujo de trabajo de ramas está documentado.

## Operación (condicional)
- [ ] El **despliegue está documentado**: cómo se aplica y cómo se verifica.
- [ ] Manifiestos de despliegue (Kubernetes u orquestador equivalente).
- [ ] El servicio está expuesto (service, puerto o equivalente).
- [ ] Health check configurado en el despliegue.
- [ ] Tarea programada si aplica pipeline recurrente (CronJob, cron o equivalente).
- [ ] La operación está verificada: evidencia de ejecución real.

## Observabilidad
- [ ] Logging **estructurado y parseable**: niveles, mensaje, datos relevantes y formato legible por máquina (JSON o equivalente).
- [ ] Al ejecutar la inferencia se producen logs.
- [ ] Existe al menos una métrica derivada de los logs (volumen, distribución).
- [ ] **Alerta con test** del umbral (detección de drift o alerta simple).
- [ ] Drift medido contra un **baseline**.
- [ ] Estrategia de reentrenamiento definida.

## LLMOps (condicional)
- [ ] Prompts versionados en el repositorio **con historial recuperable**.
- [ ] Trazas de las conversaciones o llamadas registradas.
- [ ] Evaluación de respuestas con **umbral numérico** ejecutable.
- [ ] Control del coste de inferencia.
- [ ] Versión del modelo LLM y del entorno de inferencia documentada.

---

## Interpretación del resultado

| Rango | Nivel | Perfil |
| --- | --- | --- |
| 0 - 2 | Manual | El proyecto depende de pasos ejecutados a mano y no deja rastro comprobable |
| 3 - 5 | Definido | Las bases están puestas (estructura, entorno, registro) pero faltan automatización y operación |
| 6 - 8 | Automatizado | El ciclo del modelo está automatizado y verificado, con observabilidad razonable |
| 9 - 10 | Ciclo cerrado | Todo el ciclo está automatizado, operado y monitorizado de punta a punta |

Los tramos son una guía de interpretación, no escalones automáticos: una puntuación intermedia vale lo mismo que cualquier otro punto de la escala.

## Recuento

| Dimensión | Aplicables |
| --- | ---: |
| Base profesional | 39 |
| Ciclo del modelo | 26 |
| Operación (condicional) | 6 |
| Observabilidad | 6 |
| LLMOps (condicional) | 5 |
| **Total** | **82** |

Nota: la lista de Base profesional tiene 40 casillas, no 39; el recuento es el que da el profesor.
