"""Train a deterministic baseline and save its model and metrics."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

DATA_PATH = Path("data/raw/winequality-red.csv")
MODEL_PATH = Path("artifacts/model.pkl")
METRICS_PATH = Path("artifacts/metrics.json")
TARGET = "quality"


def train(data_path: Path = DATA_PATH) -> dict[str, float | int | str]:
    """Train Ridge regression on a fixed holdout split and persist outputs."""
    if not data_path.is_file():
        raise FileNotFoundError(f"Dataset not found at {data_path}; run src.get_data first")
    frame = pd.read_csv(data_path, sep=";")
    if TARGET not in frame or len(frame) < 20:
        raise ValueError("Dataset must contain a quality target and at least 20 rows")
    X, y = frame.drop(columns=TARGET), frame[TARGET]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    numeric = X.select_dtypes(include="number").columns.tolist()
    prep = ColumnTransformer(
        [
            (
                "numeric",
                Pipeline(
                    [("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]
                ),
                numeric,
            )
        ],
        remainder="drop",
    )
    model = Pipeline([("prepare", prep), ("regressor", Ridge(alpha=1.0))])
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    metrics: dict[str, float | int | str] = {
        "dataset": "UCI Wine Quality (red)",
        "target": TARGET,
        "rows": int(len(frame)),
        "features": int(X.shape[1]),
        "test_size": 0.2,
        "random_state": 42,
        "model": "Ridge(alpha=1.0)",
        "mae": float(mean_absolute_error(y_test, predictions)),
        "rmse": float(mean_squared_error(y_test, predictions) ** 0.5),
        "r2": float(r2_score(y_test, predictions)),
    }
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    METRICS_PATH.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metrics, indent=2))
    print(f"Saved model to {MODEL_PATH} and metrics to {METRICS_PATH}")
    return metrics


if __name__ == "__main__":
    train()
