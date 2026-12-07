# mlflow/

The MLflow store of the project, in git as the record of every training and promotion.

- `mlflow.db`: SQLite database with the runs (parameters, metrics and tags) and the model registry (versions, aliases and promotion tags).
- `artifacts/`: reports of each run (calibration, C-index by age and by fold, columns, library versions and margin) and the model of each registered version.

Open it with `uv run mlflow ui --backend-store-uri sqlite:///mlflow/mlflow.db` from the root, at http://localhost:5000.

NOTE: Written by `bioage-train` (runs and challengers) and `bioage-promote` (champions); never edit it by hand.
MLflow stores the absolute path of the artifacts: in another folder, the reports are not shown, though they are still here.
