"""ML Pipeline: Step 8 - Tracking of each trained level in MLflow.

- `track_level`        : One run per level: what it was trained on, its metrics and its reports.
- `use_project_store`  : MLflow pointed at the project's database, with the experiment created once.
- `run_params`         : What the level was trained with.
- `run_metrics`        : Cross-validated metrics of train and the margin, comparable between runs.
- `log_reports`        : Tables, JSON and the calibration plot of the run.
- `calibration_figure` : Predicted against observed risk of each risk group.

NOTE: The metrics come from cross-validation on train (out-of-fold), not from the saved model, which is fitted on
all of Gold: its own C-index (c_index_fit) only says how well it fits what it has already seen.
"""

# Imports
import mlflow
import pandas as pd
from matplotlib.figure import Figure

from bioage.config.model_levels import LEVEL_MODELS
from bioage.config.paths import MLFLOW_ARTIFACTS, MLFLOW_DB
from bioage.config.tracking import EXPERIMENT
from bioage.modeling.s5_evaluation import metrics_row


def track_level(bundle: dict, detail: dict) -> str:
    """Record one level in MLflow: what it was trained on, its metrics and its reports.

    Args:
        bundle: Saved bundle of the level, with its margin.
        detail: Cross-validation of the level on train, from cross_validate.

    Returns:
        Id of the run.
    """
    experiment_id = use_project_store()
    with mlflow.start_run(experiment_id=experiment_id, run_name=bundle["level"]) as run:
        mlflow.set_tags({"level": bundle["level"], "code": bundle["trained_on"]["code"]})
        mlflow.log_params(run_params(bundle))
        mlflow.log_metrics(run_metrics(bundle, detail))
        log_reports(bundle, detail)
    return run.info.run_id


def use_project_store() -> str:
    """Point MLflow at the project's database; the experiment is created the first time.

    Returns:
        Id of the experiment.
    """
    MLFLOW_DB.parent.mkdir(parents=True, exist_ok=True)
    mlflow.set_tracking_uri(f"sqlite:///{MLFLOW_DB.as_posix()}")
    experiment = mlflow.get_experiment_by_name(EXPERIMENT)
    if experiment is not None:
        return experiment.experiment_id
    return mlflow.create_experiment(EXPERIMENT, artifact_location=MLFLOW_ARTIFACTS.as_uri())


def run_params(bundle: dict) -> dict[str, str | int]:
    """What the level was trained with: algorithm, variables, people and data.

    Args:
        bundle: Saved bundle of the level.

    Returns:
        Name → value.
    """
    trained_on = bundle["trained_on"]
    # fmt: off
    return {
        "level":            bundle["level"],
        "algorithm":        LEVEL_MODELS[bundle["level"]],
        "variables":        len(bundle["columns"]),
        "people":           trained_on["people"],
        "deaths":           trained_on["deaths"],
        "data_fingerprint": trained_on["data_fingerprint"],
        "python":           bundle["versions"]["python"],
    }
    # fmt: on


def run_metrics(bundle: dict, detail: dict) -> dict[str, float]:
    """Cross-validated metrics of train and the margin of the level.

    - Of the margin: the base error at the lowest and highest risk, and how many values may be missing

    Args:
        bundle: Saved bundle of the level, with its margin.
        detail: Cross-validation of the level on train.

    Returns:
        Name → value.
    """
    margin = bundle["margin"]
    metrics = {name: float(value) for name, value in metrics_row(detail).items()}
    metrics["c_index_all_data"] = bundle["c_index_fit"]
    metrics["margin_base_low_risk"] = margin["base"]["years"][0]
    metrics["margin_base_high_risk"] = margin["base"]["years"][-1]
    metrics["routine_missing_allowed"] = len(margin["routine_missing"]) - 1
    if "min_extras" in margin:
        metrics["extras_needed"] = margin["min_extras"]
    return metrics


def log_reports(bundle: dict, detail: dict) -> None:
    """Tables, JSON and calibration plot of the level, as artifacts of the active run.

    Args:
        bundle: Saved bundle of the level, with its margin.
        detail: Cross-validation of the level on train.
    """
    mlflow.log_dict({"columns": bundle["columns"]}, "columns.json")
    mlflow.log_dict(bundle["versions"], "versions.json")
    mlflow.log_dict(bundle["margin"], "margin.json")
    mlflow.log_text(detail["folds"].to_csv(index=False), "c_index_by_fold.csv")
    mlflow.log_text(detail["by_age"].to_csv(index_label="age_group"), "c_index_by_age.csv")
    mlflow.log_text(detail["calibration"].to_csv(index_label="risk_group"), "calibration.csv")
    mlflow.log_figure(calibration_figure(detail["calibration"], bundle["level"]), "calibration.png")


def calibration_figure(calibration: pd.DataFrame, level: str) -> Figure:
    """Predicted against observed 10-year risk of each risk group; on the diagonal = well calibrated.

    Args:
        calibration: Calibration table, from calibration_table.
        level: Name of the level, for the title.

    Returns:
        The figure.
    """
    figure = Figure(figsize=(5, 5))
    axes = figure.subplots()
    top = max(calibration["predicted"].max(), calibration["observed"].max())
    axes.plot([0, top], [0, top], linestyle="--", color="grey", label="Perfect calibration")
    axes.plot(calibration["predicted"], calibration["observed"], marker="o", color="seagreen", label=level)
    axes.set(
        xlabel="Predicted 10-year risk",
        ylabel="Observed 10-year risk",
        title=f"Calibration, cross-validated on train ({level})",
    )
    axes.legend()
    return figure
