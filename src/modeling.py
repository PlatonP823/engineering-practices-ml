"""Shared, deterministic model building and evaluation utilities."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

TARGET = "quality"
DEFAULT_DATA_PATH = Path("data/processed/winequality-red.csv")
DEFAULT_MODEL_PATH = Path("artifacts/model.joblib")
DEFAULT_METRICS_PATH = Path("artifacts/metrics.json")


def load_dataset(path: Path = DEFAULT_DATA_PATH) -> pd.DataFrame:
    """Load a semicolon separated dataset and validate its target and schema."""
    if not path.is_file():
        raise FileNotFoundError(f"Dataset not found at {path}; run the data pipeline first")
    frame = pd.read_csv(path, sep=";")
    if frame.empty or TARGET not in frame.columns:
        raise ValueError(f"Dataset must be non-empty and contain target {TARGET!r}")
    features = frame.drop(columns=TARGET)
    if features.empty or not all(pd.api.types.is_numeric_dtype(col) for _, col in features.items()):
        raise ValueError("All model features must be numeric")
    if frame[TARGET].isna().any():
        raise ValueError("Target values must not be missing")
    return frame


def split_dataset(
    frame: pd.DataFrame, test_size: float = 0.2, random_state: int = 42
) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    """Apply the shared deterministic train/test split."""
    if not 0 < test_size < 1:
        raise ValueError("test_size must be between 0 and 1")
    if len(frame) < 20:
        raise ValueError("Dataset must contain at least 20 rows")
    X, y = frame.drop(columns=TARGET), frame[TARGET]
    return train_test_split(X, y, test_size=test_size, random_state=random_state)


def build_estimator(model_name: str, model_params: dict[str, Any] | None = None) -> Pipeline:
    """Create the configured estimator with preprocessing learned on training data."""
    params = model_params or {}
    if model_name == "ridge":
        regressor = Ridge(alpha=float(params.get("alpha", 1.0)))
    elif model_name == "random_forest":
        regressor = RandomForestRegressor(
            n_estimators=int(params.get("n_estimators", 300)),
            max_depth=params.get("max_depth", 8),
            min_samples_leaf=int(params.get("min_samples_leaf", 2)),
            random_state=int(params.get("random_state", 42)),
            n_jobs=1,
        )
    else:
        raise ValueError(f"Unsupported model {model_name!r}; use ridge or random_forest")

    preprocessing = Pipeline(
        [
            ("impute", SimpleImputer(strategy="median")),
            ("scale", StandardScaler()),
        ]
    )
    return Pipeline([("prepare", preprocessing), ("regressor", regressor)])


def fit_on_training_split(
    frame: pd.DataFrame,
    model_name: str,
    model_params: dict[str, Any] | None = None,
    test_size: float = 0.2,
    random_state: int = 42,
) -> Pipeline:
    """Fit the estimator using only the deterministic training partition."""
    X_train, _, y_train, _ = split_dataset(frame, test_size, random_state)
    estimator = build_estimator(model_name, model_params)
    estimator.fit(X_train, y_train)
    return estimator


def evaluate_estimator(
    estimator: Pipeline,
    frame: pd.DataFrame,
    test_size: float = 0.2,
    random_state: int = 42,
) -> dict[str, float | int]:
    """Evaluate on the shared held-out split and return standard regression metrics."""
    _, X_test, _, y_test = split_dataset(frame, test_size, random_state)
    predictions = estimator.predict(X_test)
    return {
        "rows": int(len(frame)),
        "features": int(frame.shape[1] - 1),
        "test_rows": int(len(y_test)),
        "mae": float(mean_absolute_error(y_test, predictions)),
        "rmse": float(mean_squared_error(y_test, predictions) ** 0.5),
        "r2": float(r2_score(y_test, predictions)),
    }
