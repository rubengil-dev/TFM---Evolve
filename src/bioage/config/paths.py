"""Internal project paths."""

# Imports
from pathlib import Path

# Root of the repo, and of the package (what travels when it is installed)
ROOT = Path(__file__).resolve().parents[3]
PACKAGE = Path(__file__).resolve().parents[1]

# Data layers
DATA = ROOT / "data"
BRONZE = DATA / "01_bronze"
SILVER = DATA / "02_silver"
GOLD = DATA / "03_gold"

# Trained models, inside the package so that they travel with it (pip install, Docker)
TRAINED_MODELS = PACKAGE / "models"

# MLflow: database of the runs and their reports (in git, as evidence)
MLFLOW = ROOT / "mlflow"
MLFLOW_DB = MLFLOW / "mlflow.db"
MLFLOW_ARTIFACTS = MLFLOW / "artifacts"

# Web interface built by npm (out of git)
FRONTEND_BUILD = ROOT / "frontend" / "dist"

# Real blood tests (out of git) and the values checked by hand in each one
REAL_PDFS = ROOT / "private"
REAL_PDF_VALUES = REAL_PDFS / "values"

# Monitoring: baseline of the drift (counts only) and logs exported from the hosting
MONITORING = ROOT / "monitoring"
MONITORING_BASELINE = MONITORING / "baseline.json"

# Outputs
BRONZE_MANIFEST = BRONZE / "manifest.csv"
SILVER_RAW = SILVER / "silver_raw.parquet"
SILVER_CLEAN = SILVER / "silver_clean.parquet"
GOLD_TABLE = GOLD / "gold.parquet"
