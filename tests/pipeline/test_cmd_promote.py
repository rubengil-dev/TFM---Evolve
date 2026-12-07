"""Tests: Pipeline - The bioage-promote command.

On a registry of the test with a champion (version 1) and a challenger (version 2), whose metric is set by hand:
- Better by PROMOTION_GAIN or more → champion, and its bundle is the one the app loads
- Better by less → the champion stays, nothing exported
- --force → champion even if worse, with its reason
- Trained on different data → warns and marks it, but does not stop
- A promoted one stops being challenger: promoting again, or with none, says there is no challenger
"""

# Imports
import logging
from pathlib import Path

import joblib
import mlflow
import numpy as np
import pandas as pd
import pytest

from bioage.config.model_levels import LEVEL_COLUMNS
from bioage.config.tracking import CHALLENGER, CHAMPION, PROMOTION_GAIN, PROMOTION_METRIC
from bioage.modeling import s8_tracking
from bioage.modeling.s1_split import split_data
from bioage.modeling.s5_evaluation import cross_validate
from bioage.modeling.s8_tracking import registered_name, track_level
from bioage.pipeline import cmd_promote
from bioage.pipeline.cmd_promote import promote_level
from bioage.pipeline.s5_build_model import build_level

LEVEL = "routine"
CHAMPION_SCORE = 0.70
MARGIN = {"base": {"risk": [0.01, 0.2], "years": [4.0, 1.0]}, "routine_missing": [0.0, 1.0]}


@pytest.fixture
def models(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(s8_tracking, "MLFLOW_DB", tmp_path / "mlflow.db")
    monkeypatch.setattr(s8_tracking, "MLFLOW_ARTIFACTS", tmp_path / "artifacts")
    monkeypatch.setattr(cmd_promote, "TRAINED_MODELS", tmp_path / "models")
    return tmp_path / "models"


@pytest.fixture
def trained(made_up_gold: pd.DataFrame) -> tuple[dict, dict]:
    rng = np.random.default_rng(1)
    older_die_more = ((made_up_gold["age"] - 10) / 80).clip(0, 1)
    gold = made_up_gold.assign(death=rng.binomial(1, older_die_more))
    train, _, folds = split_data(gold)
    bundle = {**build_level(LEVEL, LEVEL_COLUMNS[LEVEL], gold, "cox"), "margin": MARGIN}
    return bundle, cross_validate("cox", LEVEL_COLUMNS[LEVEL], train, folds)


def register_pair(trained: tuple[dict, dict], gain: float, other_data: bool = False) -> None:
    """Champion (version 1) and challenger (version 2) of LEVEL, the challenger gain above the champion."""
    bundle, detail = trained
    track_level(bundle, detail, "baseline")
    if other_data:
        bundle = {**bundle, "trained_on": {**bundle["trained_on"], "data_fingerprint": "other"}}
    track_level(bundle, detail)
    client = mlflow.MlflowClient()
    for version, score in [("1", CHAMPION_SCORE), ("2", CHAMPION_SCORE + gain)]:
        run_id = client.get_model_version(registered_name(LEVEL), version).run_id
        client.log_metric(run_id, PROMOTION_METRIC, score)


def champion_version() -> str:
    return str(mlflow.MlflowClient().get_model_version_by_alias(registered_name(LEVEL), CHAMPION).version)


def version_tags(version: str) -> dict[str, str]:
    return mlflow.MlflowClient().get_model_version(registered_name(LEVEL), version).tags


def test_better_challenger_becomes_champion_and_the_app_model(models: Path, trained: tuple[dict, dict]) -> None:
    register_pair(trained, PROMOTION_GAIN)
    assert "is champion now" in promote_level(LEVEL)
    assert champion_version() == "2"
    assert version_tags("2")["promotion"] == "won"
    exported = joblib.load(models / f"{LEVEL}.joblib")
    assert exported["trained_on"] == trained[0]["trained_on"]
    assert "challenger" not in mlflow.MlflowClient().get_model_version(registered_name(LEVEL), "2").aliases


def test_slightly_better_challenger_keeps_the_champion(models: Path, trained: tuple[dict, dict]) -> None:
    register_pair(trained, PROMOTION_GAIN / 2)
    assert "stays challenger" in promote_level(LEVEL)
    assert champion_version() == "1"
    assert mlflow.MlflowClient().get_model_version(registered_name(LEVEL), "2").aliases == [CHALLENGER]
    assert version_tags("2")["promotion"] == "lost"
    assert not (models / f"{LEVEL}.joblib").exists()


def test_force_promotes_a_worse_challenger_with_its_reason(models: Path, trained: tuple[dict, dict]) -> None:
    register_pair(trained, -0.05)
    assert "forced" in promote_level(LEVEL, "Remove pregnant women")
    assert champion_version() == "2"
    assert version_tags("2")["promotion"] == "forced"
    assert version_tags("2")["reason"] == "Remove pregnant women"
    assert (models / f"{LEVEL}.joblib").exists()


def test_different_data_warns_and_does_not_stop(
    models: Path, trained: tuple[dict, dict], caplog: pytest.LogCaptureFixture
) -> None:
    register_pair(trained, PROMOTION_GAIN, other_data=True)
    with caplog.at_level(logging.WARNING):
        assert "is champion now" in promote_level(LEVEL)
    assert "different data" in caplog.text
    assert version_tags("2")["data_changed"] == "true"


def test_same_data_does_not_warn(models: Path, trained: tuple[dict, dict], caplog: pytest.LogCaptureFixture) -> None:
    register_pair(trained, PROMOTION_GAIN)
    with caplog.at_level(logging.WARNING):
        promote_level(LEVEL)
    assert "different data" not in caplog.text
    assert "data_changed" not in version_tags("2")


def test_promoting_twice_finds_no_challenger(models: Path, trained: tuple[dict, dict]) -> None:
    register_pair(trained, PROMOTION_GAIN)
    promote_level(LEVEL)
    assert "no challenger" in promote_level(LEVEL)


def test_no_challenger_says_train_first(models: Path) -> None:
    s8_tracking.use_project_store()
    assert "no challenger" in promote_level(LEVEL)
