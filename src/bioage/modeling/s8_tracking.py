"""ML Pipeline: Step 8 - Tracking and registry of each trained level in MLflow.

- `track_level`        : One run per level, with its model registered: baseline (champion) or challenger.
- `use_project_store`  : MLflow pointed at the project's database, with the experiment created once.
- `is_registered`      : Whether a level already has its registered model.
- `registered_name`    : Name of the registered model of a level.
- `run_params`         : What the level was trained with.
- `run_metrics`        : Cross-validated metrics of train and the margin, comparable between runs.
- `log_reports`        : Tables, JSON and the calibration plot of the run.
- `calibration_figure` : Predicted against observed risk of each risk group.
- `register_model`     : The bundle as an MLflow model, with its signature, registered with its alias.
- `model_signature`    : Columns of the level → biological age.
- `BioAgeModel`        : A bundle as an MLflow model: people → biological age.

NOTE: The metrics come from cross-validation on train (out-of-fold), not from the saved model, which is fitted on
all of Gold: its own C-index (c_index_fit) only says how well it fits what it has already seen.
"""

# Imports
import os
import tempfile
from importlib.metadata import version
from pathlib import Path
from typing import Literal

import joblib
import mlflow
import pandas as pd
from matplotlib.figure import Figure
from mlflow.models import ModelSignature
from mlflow.types import ColSpec, Schema

from bioage.config.paths import MLFLOW_ARTIFACTS, MLFLOW_DB
from bioage.config.study import CATEGORICAL_LEVELS
from bioage.config.tracking import CHALLENGER, CHAMPION, EXPERIMENT, REGISTERED_MODEL
from bioage.modeling.s4_biological_age import biological_age, risk_at_horizon
from bioage.modeling.s5_evaluation import metrics_row

Role = Literal["baseline", "challenger"]


def track_level(bundle: dict, detail: dict, role: Role = "challenger") -> str:
    """Record one level in MLflow and register its model: what it was trained on, metrics, reports and model.

    Args:
        bundle: Bundle of the level (the baseline has no margin).
        detail: Cross-validation of the level on train, from cross_validate.
        role: baseline (first version, champion until a better one) or challenger (waiting for the promotion).

    Returns:
        Registered version.
    """
    experiment_id = use_project_store()
    with mlflow.start_run(experiment_id=experiment_id, run_name=f"{bundle['level']}-{role}"):
        mlflow.set_tags({"level": bundle["level"], "role": role, "code": bundle["trained_on"]["code"]})
        mlflow.log_params(run_params(bundle))
        mlflow.log_metrics(run_metrics(bundle, detail))
        log_reports(bundle, detail)
        return register_model(bundle, role)


def use_project_store() -> str:
    """Point MLflow at the project's database; the experiment is created the first time.

    - Without a copy of uv.lock and pyproject.toml in each model: the requirements already pin every version

    Returns:
        Id of the experiment.
    """
    os.environ["MLFLOW_LOG_UV_FILES"] = "false"
    MLFLOW_DB.parent.mkdir(parents=True, exist_ok=True)
    mlflow.set_tracking_uri(f"sqlite:///{MLFLOW_DB.as_posix()}")
    experiment = mlflow.get_experiment_by_name(EXPERIMENT)
    if experiment is not None:
        return experiment.experiment_id
    return mlflow.create_experiment(EXPERIMENT, artifact_location=MLFLOW_ARTIFACTS.as_uri())


def is_registered(level: str) -> bool:
    """Whether the level already has its registered model, and so its baseline.

    Args:
        level: Name of the level.

    Returns:
        True if it exists.
    """
    use_project_store()
    return bool(mlflow.MlflowClient().search_registered_models(f"name = '{registered_name(level)}'"))


def registered_name(level: str) -> str:
    """Name of the registered model of a level.

    Args:
        level: Name of the level.

    Returns:
        E.g. bioage-routine.
    """
    return REGISTERED_MODEL.format(level=level)


def run_params(bundle: dict) -> dict[str, str | int]:
    """What the level was trained with: algorithm, variables, people and data.

    Args:
        bundle: Bundle of the level.

    Returns:
        Name → value.
    """
    trained_on = bundle["trained_on"]
    # fmt: off
    return {
        "level":            bundle["level"],
        "algorithm":        bundle["algorithm"],
        "variables":        len(bundle["columns"]),
        "people":           trained_on["people"],
        "deaths":           trained_on["deaths"],
        "data_fingerprint": trained_on["data_fingerprint"],
        "python":           bundle["versions"]["python"],
    }
    # fmt: on


def run_metrics(bundle: dict, detail: dict) -> dict[str, float]:
    """Cross-validated metrics of train and, if it has one, the margin of the level.

    - Of the margin: the base error at the lowest and highest risk, and how many values may be missing

    Args:
        bundle: Bundle of the level.
        detail: Cross-validation of the level on train.

    Returns:
        Name → value.
    """
    metrics = {name: float(value) for name, value in metrics_row(detail).items()}
    metrics["c_index_all_data"] = bundle["c_index_fit"]
    margin = bundle.get("margin")
    if margin is None:
        return metrics
    metrics["margin_base_low_risk"] = margin["base"]["years"][0]
    metrics["margin_base_high_risk"] = margin["base"]["years"][-1]
    metrics["routine_missing_allowed"] = len(margin["routine_missing"]) - 1
    if "min_extras" in margin:
        metrics["extras_needed"] = margin["min_extras"]
    return metrics


def log_reports(bundle: dict, detail: dict) -> None:
    """Tables, JSON and calibration plot of the level, as artifacts of the active run.

    Args:
        bundle: Bundle of the level.
        detail: Cross-validation of the level on train.
    """
    mlflow.log_dict({"columns": bundle["columns"]}, "columns.json")
    mlflow.log_dict(bundle["versions"], "versions.json")
    if "margin" in bundle:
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


def register_model(bundle: dict, role: Role) -> str:
    """The bundle as an MLflow model of the active run, registered with its signature and alias.

    - Alias: champion for the baseline (until a better one is promoted), challenger otherwise
    - Requirements: the exact library versions the bundle was saved with, and the project

    Args:
        bundle: Bundle of the level.
        role: baseline or challenger.

    Returns:
        Registered version.
    """
    name = registered_name(bundle["level"])
    libraries = [f"{library}=={number}" for library, number in bundle["versions"].items() if library != "python"]
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "bundle.joblib"
        joblib.dump(bundle, path)
        info = mlflow.pyfunc.log_model(
            name="model",
            python_model=BioAgeModel(),
            artifacts={"bundle": str(path)},
            signature=model_signature(bundle["columns"]),
            pip_requirements=[f"bioage-es=={version('bioage-es')}", *libraries],
            registered_model_name=name,
        )
    registered = str(info.registered_model_version)
    client = mlflow.MlflowClient()
    client.set_model_version_tag(name, registered, "role", role)
    client.set_registered_model_alias(name, CHAMPION if role == "baseline" else CHALLENGER, registered)
    return registered


def model_signature(columns: list[str]) -> ModelSignature:
    """Columns of the level (answers as text, the rest as numbers, gaps allowed) → biological age.

    Args:
        columns: Columns of the level.

    Returns:
        The signature.
    """
    inputs = [ColSpec("string" if column in CATEGORICAL_LEVELS else "double", column) for column in columns]
    return ModelSignature(inputs=Schema(inputs), outputs=Schema([ColSpec("double", "biological_age")]))


class BioAgeModel(mlflow.pyfunc.PythonModel):
    """A bundle as an MLflow model: people → biological age, as the app calculates it."""

    def load_context(self, context: mlflow.pyfunc.PythonModelContext) -> None:
        """Load the bundle saved with the model.

        Args:
            context: Paths of the model's artifacts.
        """
        self.bundle = joblib.load(context.artifacts["bundle"])

    def predict(
        self, context: mlflow.pyfunc.PythonModelContext, model_input: pd.DataFrame, params: dict | None = None
    ) -> pd.DataFrame:
        """People → biological age.

        Args:
            context: Paths of the model's artifacts (not used).
            model_input: People with the columns of the level.
            params: Not used.

        Returns:
            Biological age of each person.
        """
        risk = risk_at_horizon(self.bundle["pipeline"], model_input)
        age = biological_age(risk, model_input["sex"], self.bundle["reference"])
        return pd.DataFrame({"biological_age": age}, index=model_input.index)
