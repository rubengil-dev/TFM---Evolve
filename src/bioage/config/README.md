# config/
Files within this folder contain internal configuration.

- `app.py`              : Limits, error codes, result groups and margin of the app.
- `paths.py`            : Internal project paths.
- `sources.py`          : Data download paths and config.
- `study.py`            : Project design parameters.
- `model_levels.py`     : Variables for each model and discarded ones.
- `nhanes_codes.py`     : NHANES answering codes.
- `gold_columns.py`     : Role of each Gold column.
- `renames.py`          : Clear and standard name definition.
- `corrections.py`      : Corrections for NHANES measurement method changes.
- `validation_rules.py` : Gold data validation thresholds.
- `plausible_ranges.py` : Removes data artifacts (not illness data).
- `phenoage.py`         : PhenoAge published constants and units.
- `tracking.py`         : MLflow experiment, registered models, aliases and promotion.
- `monitoring.py`       : Alerts and drift of the app, from its logs.

PDF reader (`app/pdf_reader/`):

- `pdf_settings.py`     : Files it accepts and how it rebuilds their tables.
- `biomarker_names.py`  : Names a lab gives to each biomarker.
- `biomarker_units.py`  : Units of each biomarker and their factors.

NOTE: To keep hand-aligned tables, ruff does not format this folder.
