"""Only for the `bioage-promote` command: the challenger of each level becomes champion if it beats it.

Run it with `uv run bioage-promote` after `uv run bioage-train`, or `uv run bioage-promote --force "reason"` for a
correction that must go in even if it is worse (e.g. people that should never have been in the data).

- `promote`       : Promote the challenger of every level, or say why not
- `promote_level` : One level: compare and promote (it stops being challenger), or keep the champion
- `alias_version` : Version an alias points to, if any
- `run_value`     : Promotion metric and data fingerprint of a version
- `export_bundle` : Bundle of a version → src/bioage/models/<level>.joblib, the one the app loads

NOTE: Each version is tagged with what happened to it (promotion: won, lost, forced; reason; data_changed).
Comparing versions trained on different data warns but does not stop: the gain may come from the data.
"""

# Imports
import argparse
import logging
import shutil
import tempfile
from pathlib import Path

import mlflow
from mlflow.entities.model_registry import ModelVersion
from mlflow.exceptions import MlflowException

from bioage.config.model_levels import LEVEL_COLUMNS
from bioage.config.paths import TRAINED_MODELS
from bioage.config.tracking import CHALLENGER, CHAMPION, PROMOTION_GAIN, PROMOTION_METRIC
from bioage.modeling.s8_tracking import registered_name, use_project_store

logger = logging.getLogger(__name__)


def promote() -> None:
    """Promote the challenger of every level if it beats the champion, or always with --force."""
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s: %(message)s")
    parser = argparse.ArgumentParser(description="Challenger → champion of each level, if it is better.")
    parser.add_argument("--force", metavar="REASON", help="promote even if worse, for a correction; why")
    reason = parser.parse_args().force
    use_project_store()
    for level in LEVEL_COLUMNS:
        print(promote_level(level, reason))


def promote_level(level: str, reason: str | None = None) -> str:
    """Compare the challenger of a level with its champion and promote it if it wins by PROMOTION_GAIN or more.

    Args:
        level: Name of the level.
        reason: Given, the challenger is promoted anyway (a correction), with this reason.

    Returns:
        What happened, to print.
    """
    client = mlflow.MlflowClient()
    name = registered_name(level)
    challenger, champion = alias_version(name, CHALLENGER), alias_version(name, CHAMPION)
    if challenger is None:
        return f"{level}: no challenger (train first; a promoted one stops being challenger)"
    new, new_data = run_value(challenger)
    old, old_data = run_value(champion) if champion is not None else (None, None)
    if old_data is not None and new_data != old_data:
        logger.warning(
            "%s: champion and challenger were trained on different data; the gain may come from the data, "
            "not the model. If it is a correction, use --force",
            level,
        )
        client.set_model_version_tag(name, challenger.version, "data_changed", "true")
    scores = f"{PROMOTION_METRIC} {new:.4f}" + ("" if old is None else f" vs {old:.4f}")
    if reason is None and old is not None and new - old < PROMOTION_GAIN:
        client.set_model_version_tag(name, challenger.version, "promotion", "lost")
        return f"{level}: version {challenger.version} stays challenger, champion {champion.version} kept ({scores})"
    client.set_model_version_tag(name, challenger.version, "promotion", "won" if reason is None else "forced")
    if reason is not None:
        client.set_model_version_tag(name, challenger.version, "reason", reason)
    client.set_registered_model_alias(name, CHAMPION, challenger.version)
    client.delete_registered_model_alias(name, CHALLENGER)
    export_bundle(name, challenger.version, TRAINED_MODELS / f"{level}.joblib")
    return f"{level}: version {challenger.version} is champion now ({scores}{', forced' if reason else ''})"


def alias_version(name: str, alias: str) -> ModelVersion | None:
    """Version an alias of a registered model points to.

    Args:
        name: Registered model.
        alias: champion or challenger.

    Returns:
        The version, or None if the alias is not set.
    """
    try:
        return mlflow.MlflowClient().get_model_version_by_alias(name, alias)
    except MlflowException:
        return None


def run_value(model_version: ModelVersion) -> tuple[float, str]:
    """Promotion metric and data fingerprint of the run that trained a version.

    Args:
        model_version: Registered version.

    Returns:
        (metric, fingerprint of the data).
    """
    run = mlflow.get_run(model_version.run_id)
    return run.data.metrics[PROMOTION_METRIC], run.data.params["data_fingerprint"]


def export_bundle(name: str, version: str, path: Path) -> None:
    """Bundle of a registered version → path, the file the app loads.

    Args:
        name: Registered model.
        version: Its version.
        path: Where the app reads it.
    """
    with tempfile.TemporaryDirectory() as folder:
        model = Path(mlflow.artifacts.download_artifacts(artifact_uri=f"models:/{name}/{version}", dst_path=folder))
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(next(model.rglob("bundle.joblib")), path)
