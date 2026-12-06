"""Tests: Models - Step 8, tracking in MLflow.

- On a made-up Gold, in a database of the test (never the project's): one run per level with what it was
  trained on, the cross-validated metrics of train and its reports
- The experiment is created once: a second training adds runs to it
"""

# Imports
from pathlib import Path

import mlflow
import numpy as np
import pandas as pd
import pytest

from bioage.config.model_levels import LEVEL_COLUMNS
from bioage.config.tracking import EXPERIMENT
from bioage.modeling import s8_tracking
from bioage.modeling.s1_split import split_data
from bioage.modeling.s5_evaluation import cross_validate, metrics_row
from bioage.modeling.s8_tracking import track_level
from bioage.pipeline.s5_build_model import build_level

LEVEL = "extras"
REPORTS = {
    "calibration.csv",
    "calibration.png",
    "c_index_by_age.csv",
    "c_index_by_fold.csv",
    "columns.json",
    "margin.json",
    "versions.json",
}
MARGIN = {"base": {"risk": [0.01, 0.2], "years": [4.0, 1.0]}, "routine_missing": [0.0, 1.0, 2.0], "min_extras": 3}


@pytest.fixture
def store(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(s8_tracking, "MLFLOW_DB", tmp_path / "mlflow.db")
    monkeypatch.setattr(s8_tracking, "MLFLOW_ARTIFACTS", tmp_path / "artifacts")
    return tmp_path


@pytest.fixture
def trained(made_up_gold: pd.DataFrame) -> tuple[dict, dict]:
    rng = np.random.default_rng(1)
    older_die_more = ((made_up_gold["age"] - 10) / 80).clip(0, 1)
    gold = made_up_gold.assign(death=rng.binomial(1, older_die_more))
    train, _, folds = split_data(gold)
    bundle = {**build_level(LEVEL, LEVEL_COLUMNS[LEVEL], gold), "margin": MARGIN}
    return bundle, cross_validate("cox", LEVEL_COLUMNS[LEVEL], train, folds)


def test_track_level_records_params_metrics_and_reports(store: Path, trained: tuple[dict, dict]) -> None:
    bundle, detail = trained
    run = mlflow.get_run(track_level(bundle, detail))
    assert run.data.tags["level"] == LEVEL
    assert run.data.params["data_fingerprint"] == bundle["trained_on"]["data_fingerprint"]
    assert run.data.params["algorithm"] == "cox"
    assert run.data.metrics["c_index_same_age"] == pytest.approx(metrics_row(detail)["c_index_same_age"])
    assert run.data.metrics["c_index_all_data"] == pytest.approx(bundle["c_index_fit"])
    assert run.data.metrics["routine_missing_allowed"] == len(MARGIN["routine_missing"]) - 1
    assert run.data.metrics["extras_needed"] == MARGIN["min_extras"]
    assert {artifact.path for artifact in mlflow.artifacts.list_artifacts(run_id=run.info.run_id)} == REPORTS
    assert (store / "mlflow.db").exists()


def test_second_training_adds_runs_to_the_same_experiment(store: Path, trained: tuple[dict, dict]) -> None:
    first, second = track_level(*trained), track_level(*trained)
    experiment = mlflow.get_experiment_by_name(EXPERIMENT)
    runs = mlflow.search_runs([experiment.experiment_id])
    assert set(runs["run_id"]) == {first, second}
