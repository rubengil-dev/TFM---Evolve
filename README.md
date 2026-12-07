# Biological age calculator

This project is a biological age calculator based on a real blood test.

You can calculate your age for free at [BioAge](https://bioage-es.vercel.app) by uploading a PDF with your blood test.

Or, once installed (see below), from a JSON file with your values, like [docs/example_person.json](docs/example_person.json), using:

```bash
uv run bioage-predict docs/example_person.json
```

**It is not medical advice or a diagnosis.**

## Quick context
- **Data:** NHANES 1999-2018 (United States) with its linked mortality up to 2019. Limited to adults aged 18 to 79.

- **Model:** following the [PhenoAge](https://doi.org/10.18632/aging.101414) approach, I trained a survival model (Cox) and turned its risk into biological age. More in the [model card](docs/MODEL_CARD.md).

  - **Four model levels**: designed to adapt to what the user brings: basic or extended blood test, each with an optional questionnaire.

- **Privacy:** as stated in the legal disclaimers, the app processes everything in memory and stores nothing.

## Structure
```
TFM/
├── src/bioage/     # The package: pipeline, model steps, app, trained models, configuration and shared functions
├── frontend/       # The web interface (React); how to run it is in its README
├── notebooks/      # Exploration, model comparison per level, biological age, PhenoAge and final evaluation
├── tests/          # Tests with pytest, mirroring src/
├── docs/           # Model card, example input, import graph and deliverables of the master's programme
├── data/           # Bronze → Silver → Gold layers; only the Bronze manifest is in git
├── mlflow/         # MLflow database (runs and model registry) and reports of each run, in git
├── monitoring/     # Baseline of the drift, measured on real blood tests (counts only)
└── private/        # Real blood tests in PDF to try the app; not in git
```

## API Endpoints

- **`POST /api/read?mode=quick|full`:** extracts from the PDF the lab values, age and sex if found, and the impossible values to check.
- **`POST /api/correct`:** the impossible values as the user rewrote them → the ones now valid, in model units, and those still impossible.
- **`POST /api/calculate`:** from lab values, age, sex, weight, height and, optionally, habits, calculates biological age, its margin ± and the years each group adds or takes away. The level of the model is chosen from the data sent.
- **`GET /api/health`:** `{"status": "ok"}` if the server is up; it is checked every day by `.github/workflows/health.yml`.

Errors answer with status 422: `{"error": code}` when the app cannot calculate (for example `too_young` or `too_few`), or `{"invalid": [fields]}` when the data do not match the schema, without repeating the values sent.

## Install and run it
1. Install [uv](https://docs.astral.sh/uv/), which also installs Python 3.12.

```bash
pip install uv
```

2. Download the repository.

```bash
git clone https://github.com/rubengil-dev/TFM---Evolve.git
cd TFM---Evolve
```

3. Create the environment with the exact versions of `uv.lock`.

```bash
uv sync
```

4. Calculate your age from a JSON file with your values.

```bash
uv run bioage-predict docs/example_person.json
```

Steps 5 to 7 are only needed to upload your PDF on the web interface.

5. Build the web interface. It needs [Node.js](https://nodejs.org/) 20 or newer, installed from its website.

```bash
cd frontend
npm install
npm run build
cd ..
```

6. Start the app.

```bash
uv run uvicorn bioage.app.api:app
```

7. Open http://localhost:8000 in your browser.

### Useful commands
- Run the tests, with their coverage:

```bash
uv run pytest --cov
```

- Check and format the code:

```bash
uv run ruff check
uv run ruff format
```

- Install the hooks that check the code before every commit (once):

```bash
uv run pre-commit install
```

- Download NHANES (about 400 MB, resumable), build the data layers and retrain the four models, registered in MLflow as challengers (the app's models do not change yet):

```bash
uv run bioage-train
```

- Promote each challenger that beats its champion: it becomes the model the app loads ([how](#model-registry-and-promotion)):

```bash
uv run bioage-promote
```

- Promote even if it is worse, for a correction (e.g. people that should never have been in the data), with the reason:

```bash
uv run bioage-promote --force "Remove pregnant women"
```

- See the runs, their metrics and reports, and the registered versions, at http://localhost:5000:

```bash
uv run mlflow ui --backend-store-uri sqlite:///mlflow/mlflow.db
```

- Work on the web interface with live reload, at http://localhost:5173 (the app from step 6 must be running):

```bash
cd frontend
npm run dev
```

## Deployment
The public web runs on [Vercel](https://vercel.com), with the server in Paris.

  - `app.py` is its entry point
  - [vercel.json](vercel.json) builds the web interface
  - [.vercelignore](.vercelignore) lists the only files uploaded, so no data or real blood test leaves the computer.

1. Log in to Vercel on their web (once).

2. Publish a new version from the root.

```bash
npx vercel --prod
```

3. Check that the web answers. GitHub does it every day with [health.yml](.github/workflows/health.yml); to do it by hand:

```bash
curl https://bioage-es.vercel.app/api/health
```

### Docker
The [Dockerfile](Dockerfile) builds an image of the whole app, the plan B for a host that runs containers. It needs [Docker](https://www.docker.com/) running.

1. Download the image from [Docker Hub](https://hub.docker.com/r/rgg06/bioage), or build it yourself with `docker build -t rgg06/bioage .`

```bash
docker pull rgg06/bioage
```

2. Start it.

```bash
docker run -p 7860:7860 rgg06/bioage
```

3. Open http://localhost:7860 in your browser. Docker checks `/api/health` every 30 seconds and marks the container as `healthy`.

### Releases
When ci passes on `main`, [release.yml](.github/workflows/release.yml) publishes the version of `pyproject.toml` to [PyPI](https://pypi.org/project/bioage-es) and [Docker Hub](https://hub.docker.com/r/rgg06/bioage), unless it is already there. A new release is a new `version`.

## Artifacts
What the project leaves behind besides the code: the trained models and the logs of the app.

- **Models:** `src/bioage/models/<level>.joblib`, each with the data fingerprint, code commit and library versions it was trained with; details in the [model card](docs/MODEL_CARD.md).
- **MLflow runs:** one per level each time the models are trained, in `mlflow/` (in git): what it was trained with (algorithm, variables, people, deaths, data fingerprint), the cross-validated metrics of train (C-index, same-age C-index, calibration) and the margin, and its reports (calibration plot and table, C-index by age and by fold, columns, library versions and margin).
- **Registered models:** one per level, `bioage-<level>`, with its versions, aliases and promotion tags ([below](#model-registry-and-promotion)).
- **Logs:** one line of JSON per request, with time, severity, endpoint, status, mode, model level, error code (and why a PDF was unreadable), how many values were missing, how many were left out for an unknown unit and duration; never values, age, sex or anything else of the user ([logs.py](src/bioage/app/logs.py)).

## Model registry and promotion
Each level has its registered model in MLflow (`bioage-routine`, `bioage-extras`, `bioage-questionnaire`, `bioage-full`). Every version is the whole bundle (pipeline, biological age reference, groups and margin) as a `pyfunc` model, with its signature (the columns of the level → biological age) and the exact library versions it needs.

- **Versions:** version 1 is the **baseline**, a Cox with age and sex only (the biological age is the real age); every `bioage-train` adds a new version per level.
- **Aliases:** `champion` is the version in production, whose bundle is `src/bioage/models/<level>.joblib`; `challenger` is the last one trained, trying to beat it. The baseline starts as champion.
- **Promotion (`bioage-promote`), run by hand after training, decided by the metric:** the challenger becomes champion if its same-age C-index (5-fold cross-validation on train) beats the champion's by at least 0.002; then it stops being challenger and its bundle is copied to `src/bioage/models/`. Otherwise the champion stays.
- **Corrections:** `--force "reason"` promotes even if worse, and keeps the reason in the version: a fix to the data must go in whatever its metric.
- **Different data:** if champion and challenger were trained on different data, it warns and tags the version (`data_changed`), but does not stop: the gain may come from the data.
- Each version keeps its tags: `role` (baseline or challenger) and `promotion` (won, lost or forced).

NOTE: MLflow stores the absolute path of the reports: in another folder, `mlflow ui` shows the metrics and parameters but not the reports, which are still in `mlflow/artifacts/`.

## Monitoring
The model never gets its outcome (whether someone dies in 10 years), so monitoring does not check accuracy: it checks that people get an age and, above all, that the PDF reader understands the blood tests that arrive.

```bash
uv run bioage-monitor logs.jsonl
```

It reads the logs of the app (one JSON line per request, also wrapped by the hosting or as a JSON list), prints the metrics and **exits 1 if an alert fires**, so a job running it turns red. Vercel's free plan keeps the logs for 1 hour: export them from its dashboard to run it.

- **Metrics from the logs:** requests per endpoint, crashes, outcome of each read (an unreadable PDF by its reason: not a PDF, damaged, a scan, no biomarker), reads the parser failed, Routine values missing, level of each calculation and latency p95.
- **Parser failure:** a PDF with text where no biomarker is found, or values left out for an unknown unit. A `too_few` with neither is a blood test that really lacks values, not a parser problem.
- **Alerts** ([config/monitoring.py](src/bioage/config/monitoring.py)), from 20 requests on: the parser failed more than 20 % of the reads, the code failed in more than 2 % of the requests, or drift.
- **Drift against a baseline:** PSI of the Routine values missing per PDF against [monitoring/baseline.json](monitoring/baseline.json), measured on 16 real blood tests from several Spanish labs (counts only); above 0.25, alert. Measure it again with `uv run bioage-monitor --write-baseline` (needs `private/`).
- **Tests:** each alert fires above its limit and not below, and the lines the app really writes are the ones the monitor reads ([test_monitor.py](tests/app/test_monitor.py), [test_cmd_monitor.py](tests/app/test_cmd_monitor.py)).

### Retraining strategy
The model learns from NHANES, which does not change with the use of the app, so the app's drift does not trigger a retraining:

- **Retrain** when NHANES publishes new cycles with linked mortality, or the CDC corrects the data. Run `bioage-train`; each level becomes a challenger, and `bioage-promote` makes it champion only if it beats the current one ([above](#model-registry-and-promotion)).
- **Fix the PDF reader**, not the model, when the parser alert fires: get a blood test from the lab that fails, add it with its checked values to the regression test, and extend the names or units.
- **Review the data rules** (most values missing, Extras needed) when the drift alert holds: the blood tests that arrive lack more values than the ones they were set with.

## Main limitations
- Reference population from the United States: it is assumed to be equivalent to the Spanish one.
- Some analytes change method between cycles with no official correction (for example RDW, which is left out of the model).
- Biological age is less precise in young people at low risk.

## Links
- **Web:** https://bioage-es.vercel.app
- **Code:** https://github.com/rubengil-dev/TFM---Evolve
- **Docker image:** https://hub.docker.com/r/rgg06/bioage
- **Python package (PyPI):** https://pypi.org/project/bioage-es

## License
[AGPL-3.0](LICENSE), because the PDF reader (PyMuPDF) is AGPL.
