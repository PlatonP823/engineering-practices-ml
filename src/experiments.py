"""Compare three deterministic models and log every run to MLflow."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from typing import Any

import mlflow
import mlflow.sklearn
import pandas as pd

from src.modeling import DEFAULT_DATA_PATH, evaluate_estimator, fit_on_training_split, load_dataset

EXPERIMENT_NAME = "wine-quality-homework-3"
RUNS_PATH = Path("artifacts/hw3-runs.csv")
DOCS_RUNS_PATH = Path("docs/data/experiments.csv")
RUN_SPECS: list[dict[str, Any]] = [
    {"name": "baseline_ridge_alpha_1", "model": "ridge", "params": {"alpha": 1.0}},
    {"name": "ridge_alpha_0_1", "model": "ridge", "params": {"alpha": 0.1}},
    {
        "name": "random_forest_depth_8",
        "model": "random_forest",
        "params": {"n_estimators": 300, "max_depth": 8, "min_samples_leaf": 2, "random_state": 42},
    },
]


def current_commit() -> str:
    """Return the checked-out Git commit, or an explicit fallback outside Git."""
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return os.getenv("GIT_COMMIT", "unknown")


def run_experiments(data_path: Path = DEFAULT_DATA_PATH) -> pd.DataFrame:
    """Run baseline and two changes on one prepared dataset and one split."""
    frame = load_dataset(data_path)
    mlflow.set_experiment(EXPERIMENT_NAME)
    data_version = os.getenv("DATA_VERSION", "data-v2")
    git_commit = current_commit()
    rows: list[dict[str, Any]] = []

    for spec in RUN_SPECS:
        estimator = fit_on_training_split(
            frame, spec["model"], spec["params"], test_size=0.2, random_state=42
        )
        metrics = evaluate_estimator(estimator, frame, test_size=0.2, random_state=42)
        with mlflow.start_run(run_name=spec["name"]) as run:
            mlflow.log_params(
                {
                    "model": spec["model"],
                    "test_size": 0.2,
                    "random_state": 42,
                    "data_version": data_version,
                    **spec["params"],
                }
            )
            mlflow.log_metrics({key: metrics[key] for key in ("mae", "rmse", "r2")})
            mlflow.set_tags(
                {
                    "data_version": data_version,
                    "git_commit": git_commit,
                    "dataset": "UCI Wine Quality (red)",
                    "model_change": spec["name"],
                }
            )
            mlflow.sklearn.log_model(
                estimator,
                name="model",
                # The tree object is created by this run; never deserialize external models here.
                skops_trusted_types=["numpy.dtype", "sklearn.tree._tree.Tree"],
            )
            rows.append(
                {
                    "run_name": spec["name"],
                    "run_id": run.info.run_id,
                    "model": spec["model"],
                    "params": json.dumps(spec["params"], sort_keys=True),
                    **metrics,
                    "data_version": data_version,
                    "git_commit": git_commit,
                }
            )

    result = pd.DataFrame(rows).sort_values("rmse", ignore_index=True)
    RUNS_PATH.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(RUNS_PATH, index=False)
    DOCS_RUNS_PATH.parent.mkdir(parents=True, exist_ok=True)
    result[["run_name", "model", "params", "mae", "rmse", "r2"]].to_csv(
        DOCS_RUNS_PATH, index=False, float_format="%.6f"
    )
    print(result.to_string(index=False))
    print(f"Saved comparison table to {RUNS_PATH}")
    print(f"Saved documentation data to {DOCS_RUNS_PATH}")
    return result


if __name__ == "__main__":
    run_experiments()
