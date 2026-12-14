"""Evaluate the model artifact on the fixed held-out split."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import joblib

from src.modeling import DEFAULT_DATA_PATH, DEFAULT_METRICS_PATH, evaluate_estimator, load_dataset


def evaluate(
    data_path: Path = DEFAULT_DATA_PATH,
    model_path: Path = Path("artifacts/model.joblib"),
    metrics_path: Path = DEFAULT_METRICS_PATH,
) -> dict[str, Any]:
    """Load a trained artifact, evaluate it and write machine-readable metrics."""
    if not model_path.is_file():
        raise FileNotFoundError(f"Model not found at {model_path}; run src.train first")
    payload = joblib.load(model_path)
    if not isinstance(payload, dict) or "estimator" not in payload:
        raise ValueError(f"Model artifact at {model_path} has an unexpected format")
    frame = load_dataset(data_path)
    metrics = evaluate_estimator(
        payload["estimator"], frame, payload["test_size"], payload["random_state"]
    )
    result: dict[str, Any] = {
        "model": payload["model_name"],
        "model_params": payload["model_params"],
        "test_size": payload["test_size"],
        "random_state": payload["random_state"],
        **metrics,
    }
    metrics_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA_PATH)
    parser.add_argument("--model", type=Path, default=Path("artifacts/model.joblib"))
    parser.add_argument("--metrics", type=Path, default=DEFAULT_METRICS_PATH)
    args = parser.parse_args()
    evaluate(args.data, args.model, args.metrics)


if __name__ == "__main__":
    main()
