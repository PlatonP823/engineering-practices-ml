"""Tests for model training and evaluation quality gates."""

import numpy as np
import pandas as pd

from src.modeling import evaluate_estimator, fit_on_training_split


def _sample_frame() -> pd.DataFrame:
    alcohol = np.linspace(8.5, 14.0, 60)
    acidity = np.linspace(0.9, 0.1, 60)
    return pd.DataFrame(
        {
            "alcohol": alcohol,
            "volatile acidity": acidity,
            "quality": np.clip(np.round(3 + alcohol * 0.25 - acidity, 0), 3, 8),
        }
    )


def test_training_and_evaluation_return_finite_holdout_metrics():
    frame = _sample_frame()
    estimator = fit_on_training_split(frame, "ridge", {"alpha": 1.0}, 0.2, 42)

    metrics = evaluate_estimator(estimator, frame, 0.2, 42)

    assert metrics["rows"] == 60
    assert metrics["test_rows"] == 12
    assert all(np.isfinite(metrics[key]) for key in ("mae", "rmse", "r2"))
    assert metrics["mae"] >= 0
    assert metrics["rmse"] >= 0


def test_fixed_split_is_reproducible():
    frame = _sample_frame()
    first = fit_on_training_split(frame, "ridge", {"alpha": 0.1}, 0.2, 42)
    second = fit_on_training_split(frame, "ridge", {"alpha": 0.1}, 0.2, 42)

    features = frame.drop(columns="quality")
    np.testing.assert_allclose(first.predict(features), second.predict(features))
