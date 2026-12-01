"""Internal project paths."""

# Imports
from pathlib import Path

# Root
ROOT = Path(__file__).resolve().parents[3]

# Data layers
DATA = ROOT / "data"
BRONZE = DATA / "01_bronze"
SILVER = DATA / "02_silver"
GOLD = DATA / "03_gold"

# Trained models
TRAINED_MODELS = ROOT / "models"

# Web interface built by npm (out of git)
FRONTEND_BUILD = ROOT / "frontend" / "dist"

# Real blood tests (out of git) and the values checked by hand in each one
REAL_PDFS = ROOT / "private"
REAL_PDF_VALUES = REAL_PDFS / "values"

# Outputs
BRONZE_MANIFEST = BRONZE / "manifest.csv"
SILVER_RAW = SILVER / "silver_raw.parquet"
SILVER_CLEAN = SILVER / "silver_clean.parquet"
GOLD_TABLE = GOLD / "gold.parquet"
