"""Train the DVC-selected model and save a reproducible estimator artifact."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import joblib

from src.modeling import (
    DEFAULT_DATA_PATH,
    DEFAULT_MODEL_PATH,
    fit_on_training_split,
    load_dataset,
)


def train(
    data_path: Path = DEFAULT_DATA_PATH,
    model_name: str = "ridge",
    model_params: dict[str, Any] | None = None,
    test_size: float = 0.2,
    random_state: int = 42,
    output_path: Path = DEFAULT_MODEL_PATH,
) -> dict[str, Any]:
    """Fit the configured model and persist the model plus its lineage metadata."""
    frame = load_dataset(data_path)
    estimator = fit_on_training_split(frame, model_name, model_params, test_size, random_state)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "estimator": estimator,
        "model_name": model_name,
        "model_params": model_params or {},
        "test_size": test_size,
        "random_state": random_state,
        "rows": len(frame),
        "features": frame.shape[1] - 1,
    }
    joblib.dump(payload, output_path)
    print(f"Saved {model_name} model fitted on {len(frame)} rows to {output_path}")
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA_PATH)
    parser.add_argument("--model", choices=("ridge", "random_forest"), default="ridge")
    parser.add_argument("--alpha", type=float, default=1.0)
    parser.add_argument("--n-estimators", type=int, default=300)
    parser.add_argument("--max-depth", type=int, default=8)
    parser.add_argument("--min-samples-leaf", type=int, default=2)
    parser.add_argument("--test-size", type=float, default=0.2)
    parser.add_argument("--random-state", type=int, default=42)
    parser.add_argument("--output", type=Path, default=DEFAULT_MODEL_PATH)
    args = parser.parse_args()
    params = {
        "alpha": args.alpha,
        "n_estimators": args.n_estimators,
        "max_depth": args.max_depth,
        "min_samples_leaf": args.min_samples_leaf,
        "random_state": args.random_state,
    }
    train(args.data, args.model, params, args.test_size, args.random_state, args.output)


if __name__ == "__main__":
    main()
