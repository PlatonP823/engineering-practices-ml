"""Run a short model fit, log it to MLflow, and register GitLab model v0.1.0."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

import joblib
import mlflow
import mlflow.sklearn
from mlflow import MlflowClient
from mlflow.exceptions import MlflowException

from src.modeling import DEFAULT_DATA_PATH, evaluate_estimator, fit_on_training_split, load_dataset

MODEL_NAME = "wine-quality-ridge"
MODEL_VERSION = "0.1.0"


def _register_model(
    client: MlflowClient,
    estimator: Any,
    model_params: dict[str, Any],
    metrics: dict[str, Any],
    git_commit: str,
) -> str:
    """Create the semantic model version once and attach model, metrics, and CI job."""
    try:
        client.get_registered_model(MODEL_NAME)
    except MlflowException:
        client.create_registered_model(
            MODEL_NAME,
            description="Ridge regression for the UCI red wine quality dataset.",
        )

    try:
        version = client.get_model_version(MODEL_NAME, MODEL_VERSION)
    except MlflowException:
        version = client.create_model_version(
            MODEL_NAME,
            MODEL_VERSION,
            description="Initial smoke-train model evaluated on the fixed 20% holdout.",
            tags={
                "gitlab.version": MODEL_VERSION,
                "data_version": os.getenv("DATA_VERSION", "data-v2"),
                "git_commit": git_commit,
                "dataset": "UCI Wine Quality (red)",
            },
        )

    version_params = {
        "model": "ridge",
        "alpha": model_params["alpha"],
        "test_size": 0.2,
        "random_state": 42,
        "data_version": os.getenv("DATA_VERSION", "data-v2"),
        "git_commit": git_commit,
    }
    client.log_params(version.run_id, version_params)
    client.log_metrics(version.run_id, {key: metrics[key] for key in ("mae", "rmse", "r2")})
    ci_job_id = os.getenv("CI_JOB_ID")
    if ci_job_id:
        client.set_tag(version.run_id, "gitlab.CI_JOB_ID", ci_job_id)

    with tempfile.TemporaryDirectory(prefix="wine-quality-model-") as temp_dir:
        model_file = Path(temp_dir) / "model.joblib"
        joblib.dump(estimator, model_file)
        client.log_artifact(version.run_id, str(model_file))
        metrics_file = Path(temp_dir) / "metrics.json"
        metrics_file.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
        client.log_artifact(version.run_id, str(metrics_file))
    return str(version.version)


def smoke_train(data_path: Path = DEFAULT_DATA_PATH) -> dict[str, Any]:
    """Fit the CI-selected model and track its data and code lineage."""
    if os.getenv("GITLAB_CI") and not (
        os.getenv("MLFLOW_TRACKING_URI") and os.getenv("MLFLOW_TRACKING_TOKEN")
    ):
        raise RuntimeError(
            "Set MLFLOW_TRACKING_URI and MLFLOW_TRACKING_TOKEN as GitLab CI variables"
        )

    frame = load_dataset(data_path)
    model_params: dict[str, Any] = {"alpha": 1.0}
    estimator = fit_on_training_split(frame, "ridge", model_params, test_size=0.2, random_state=42)
    metrics = evaluate_estimator(estimator, frame, test_size=0.2, random_state=42)
    git_commit = os.getenv("CI_COMMIT_SHA", os.getenv("GIT_COMMIT", "unknown"))

    mlflow.set_experiment("wine-quality-ci-smoke-train")
    with mlflow.start_run(run_name="gitlab-ci-smoke-train") as run:
        mlflow.log_params(
            {
                "model": "ridge",
                **model_params,
                "test_size": 0.2,
                "random_state": 42,
                "data_version": os.getenv("DATA_VERSION", "data-v2"),
                "git_commit": git_commit,
            }
        )
        mlflow.log_metrics({key: metrics[key] for key in ("mae", "rmse", "r2")})
        tags = {
            "data_version": os.getenv("DATA_VERSION", "data-v2"),
            "git_commit": git_commit,
            "dataset": "UCI Wine Quality (red)",
        }
        if os.getenv("GITLAB_CI") and os.getenv("CI_JOB_ID"):
            tags["gitlab.CI_JOB_ID"] = os.environ["CI_JOB_ID"]
        mlflow.set_tags(tags)
        mlflow.sklearn.log_model(
            estimator,
            name="model",
            skops_trusted_types=["numpy.dtype"],
        )
        run_id = run.info.run_id

    result: dict[str, Any] = {
        "run_id": run_id,
        "model": "ridge",
        "model_params": model_params,
        **metrics,
        "data_version": os.getenv("DATA_VERSION", "data-v2"),
        "git_commit": git_commit,
    }
    Path("artifacts").mkdir(parents=True, exist_ok=True)
    ci_metrics_path = Path("artifacts/ci/metrics.json")
    ci_metrics_path.parent.mkdir(parents=True, exist_ok=True)
    ci_metrics_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    if os.getenv("GITLAB_CI"):
        registered_version = _register_model(
            MlflowClient(), estimator, model_params, metrics, git_commit
        )
        result["registered_model"] = MODEL_NAME
        result["registered_version"] = registered_version

    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    smoke_train()
