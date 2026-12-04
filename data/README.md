# data/

Data layers, rebuilt by the pipeline (`uv run bioage-train`). Not in git, except this file and the Bronze manifest.

- `01_bronze/`: NHANES and mortality files as downloaded from the CDC. One folder per cycle. Never edited.
  Its `manifest.csv` (in git) lists every file with its URL and SHA-256: the version of the data, which the tests check against the files.
- `02_silver/`: `silver_raw.parquet` (every cycle joined, one row per person) and `silver_clean.parquet` (study population, clean variables).
- `03_gold/`: `gold.parquet`, the only table the model and the app read.
