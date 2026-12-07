"""Building model from gold data layer.

- Fitted on all of Gold.
- 4 model levels, based on what the app needs.
- Biological age reference and average of each group, fitted on the model's own risk
- Margin ± and data needed, from the blocks of train (modeling/s7_margin.py)
- Bundle: the model with its columns, references, margin, what it was trained on and library versions
- Tracked and registered in MLflow as challenger, with its cross-validated metrics on train and its reports
  (modeling/s8_tracking.py); the first time, the baseline (age and sex) is registered first, as champion
- The app's models (src/bioage/models/) are only replaced by the promotion (`bioage-promote`)
"""

# Imports
import logging

import pandas as pd

from bioage.config.model_levels import BASELINE, BASELINE_MODEL, LEVEL_COLUMNS, LEVEL_MODELS
from bioage.config.paths import GOLD_TABLE
from bioage.modeling.s1_split import split_data
from bioage.modeling.s3_algorithms import build_pipeline, survival_target
from bioage.modeling.s4_biological_age import fit_reference, risk_at_horizon
from bioage.modeling.s5_evaluation import c_index, cross_validate
from bioage.modeling.s6_group_years import fit_group_reference
from bioage.modeling.s7_margin import fit_margins
from bioage.modeling.s8_tracking import is_registered, track_level
from bioage.utils.provenance import code_version, data_fingerprint, library_versions
from bioage.utils.step_info import print_model_summary

logger = logging.getLogger(__name__)


def run() -> None:
    """Model step, called from main."""
    gold = pd.read_parquet(GOLD_TABLE)
    train, _, folds = split_data(gold)
    logger.info("Margin: measuring on the blocks of train...")
    margins = fit_margins(gold)
    for level, columns in LEVEL_COLUMNS.items():
        if not is_registered(level):
            logger.info("%s: first time, registering the baseline (age and sex)...", level)
            baseline = build_level(level, BASELINE, gold, BASELINE_MODEL)
            track_level(baseline, cross_validate(BASELINE_MODEL, BASELINE, train, folds), "baseline")
        logger.info("%s: training, cross-validating on train and registering...", level)
        bundle = {**build_level(level, columns, gold), "margin": margins[level]}
        registered = track_level(bundle, cross_validate(LEVEL_MODELS[level], columns, train, folds))
        print_model_summary(bundle, f"version {registered}, challenger")


def build_level(level: str, columns: list[str], data: pd.DataFrame, algorithm: str | None = None) -> dict:
    """Fitted pipeline, its references and what is needed to use and trace them, all from data.

    Args:
        level: Name of the level.
        columns: Gold columns of the model.
        data: People to fit on.
        algorithm: Key in MODELS; the one of the level if not given.

    Returns:
        Bundle of the level.
    """
    algorithm = algorithm or LEVEL_MODELS[level]
    pipeline = build_pipeline(algorithm, columns).fit(data, survival_target(data))
    risk = risk_at_horizon(pipeline, data)
    return {
        "level": level,
        "algorithm": algorithm,
        "columns": columns,
        "pipeline": pipeline,
        "reference": fit_reference(risk, data),
        "group_reference": fit_group_reference(pipeline, data, columns),
        "c_index_fit": c_index(risk, data, data),
        "trained_on": {
            "people": len(data),
            "deaths": int(data["death"].sum()),
            "data_fingerprint": data_fingerprint(data),
            "code": code_version(),
        },
        "versions": library_versions(),
    }
