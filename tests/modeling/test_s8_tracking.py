"""Tests: Models - Step 8, tracking and registry in MLflow.

- On a made-up Gold, in a database of the test (never the project's): one run per level with what it was
  trained on, the cross-validated metrics of train and its reports
- The experiment is created once: a second training adds runs and versions to it
- Registry: the baseline gets champion, a trained level challenger; each version has its signature, and loaded
  from the registry it gives the same biological age as the bundle
- Signature: answers as text, the rest as numbers
"""

# Imports
from pathlib import Path

import mlflow
import numpy as np
import pandas as pd
import pytest

from bioage.config.model_levels import BASELINE, LEVEL_COLUMNS
from bioage.config.tracking import CHALLENGER, CHAMPION, EXPERIMENT
from bioage.modeling import s8_tracking
from bioage.modeling.s1_split import split_data
from bioage.modeling.s4_biological_age import biological_age, risk_at_horizon
from bioage.modeling.s5_evaluation import cross_validate, metrics_row
from bioage.modeling.s8_tracking import is_registered, model_signature, registered_name, track_level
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
def gold(made_up_gold: pd.DataFrame) -> pd.DataFrame:
    rng = np.random.default_rng(1)
    older_die_more = ((made_up_gold["age"] - 10) / 80).clip(0, 1)
    return made_up_gold.assign(death=rng.binomial(1, older_die_more))


@pytest.fixture
def trained(gold: pd.DataFrame) -> tuple[dict, dict]:
    train, _, folds = split_data(gold)
    bundle = {**build_level(LEVEL, LEVEL_COLUMNS[LEVEL], gold, "cox"), "margin": MARGIN}
    return bundle, cross_validate("cox", LEVEL_COLUMNS[LEVEL], train, folds)


def test_track_level_records_params_metrics_and_reports(store: Path, trained: tuple[dict, dict]) -> None:
    bundle, detail = trained
    version = track_level(bundle, detail)
    run = mlflow.get_run(mlflow.MlflowClient().get_model_version(registered_name(LEVEL), version).run_id)
    assert run.data.tags["level"] == LEVEL
    assert run.data.params["data_fingerprint"] == bundle["trained_on"]["data_fingerprint"]
    assert run.data.params["algorithm"] == "cox"
    assert run.data.metrics["c_index_same_age"] == pytest.approx(metrics_row(detail)["c_index_same_age"])
    assert run.data.metrics["c_index_all_data"] == pytest.approx(bundle["c_index_fit"])
    assert run.data.metrics["routine_missing_allowed"] == len(MARGIN["routine_missing"]) - 1
    assert run.data.metrics["extras_needed"] == MARGIN["min_extras"]
    reports = {artifact.path for artifact in mlflow.artifacts.list_artifacts(run_id=run.info.run_id)}
    assert reports == REPORTS
    assert (store / "mlflow.db").exists()


def test_second_training_adds_runs_and_versions(store: Path, trained: tuple[dict, dict]) -> None:
    assert not is_registered(LEVEL)
    first, second = track_level(*trained), track_level(*trained)
    assert is_registered(LEVEL)
    assert (first, second) == ("1", "2")
    runs = mlflow.search_runs(experiment_names=[EXPERIMENT])
    assert len(runs) == 2


def test_baseline_is_champion_and_trained_level_challenger(
    store: Path, gold: pd.DataFrame, trained: tuple[dict, dict]
) -> None:
    train, _, folds = split_data(gold)
    baseline = build_level(LEVEL, BASELINE, gold, "cox")
    track_level(baseline, cross_validate("cox", BASELINE, train, folds), "baseline")
    track_level(*trained)
    client = mlflow.MlflowClient()
    champion = client.get_model_version_by_alias(registered_name(LEVEL), CHAMPION)
    challenger = client.get_model_version_by_alias(registered_name(LEVEL), CHALLENGER)
    assert (str(champion.version), champion.tags["role"]) == ("1", "baseline")
    assert (str(challenger.version), challenger.tags["role"]) == ("2", "challenger")


def test_registered_model_has_signature_and_gives_the_bundle_age(
    store: Path, gold: pd.DataFrame, trained: tuple[dict, dict]
) -> None:
    bundle = trained[0]
    version = track_level(*trained)
    model = mlflow.pyfunc.load_model(f"models:/{registered_name(LEVEL)}/{version}")
    assert model.metadata.get_input_schema().input_names() == bundle["columns"]
    people = gold[bundle["columns"]].head(20)
    people = people.astype({column: float for column in people.select_dtypes("number")})  # as in the real Gold
    expected = biological_age(risk_at_horizon(bundle["pipeline"], people), people["sex"], bundle["reference"])
    assert model.predict(people)["biological_age"].to_numpy() == pytest.approx(expected)


def test_signature_answers_as_text_and_the_rest_as_numbers() -> None:
    types = {column.name: column.type.name for column in model_signature(["age", "sex", "smoking"]).inputs.inputs}
    assert types == {"age": "double", "sex": "string", "smoking": "string"}
