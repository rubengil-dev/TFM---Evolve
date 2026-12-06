"""MLflow tracking, registry and promotion.

- Experiment of the runs
- Registered model of each level and its aliases
- Promotion: metric and least gain
"""

# Experiment: one run per level each time the models are trained
EXPERIMENT = "bioage"

# Registry: one registered model per level, e.g. bioage-routine
REGISTERED_MODEL = "bioage-{level}"
CHAMPION = "champion"      # In production: its bundle is the one in src/bioage/models/
CHALLENGER = "challenger"  # Last one trained, trying to beat the champion; it loses the alias if it wins

# Promotion: the challenger becomes champion if it beats it by at least this much
PROMOTION_METRIC = "c_index_same_age"
PROMOTION_GAIN = 0.002     # Same bar as the Extras (MIN_GAIN in config/app.py)
