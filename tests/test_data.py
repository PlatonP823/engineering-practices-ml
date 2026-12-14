"""Tests for the deterministic dataset preparation contract."""

import pandas as pd
import pytest

from src.modeling import load_dataset
from src.prepare_data import prepare_data


def test_prepare_data_removes_exact_duplicates(tmp_path):
    raw_path = tmp_path / "raw.csv"
    output_path = tmp_path / "prepared.csv"
    pd.DataFrame(
        {
            "alcohol": [10.0, 10.0, 11.0],
            "volatile acidity": [0.5, 0.5, 0.4],
            "quality": [5, 5, 6],
        }
    ).to_csv(raw_path, sep=";", index=False)

    before, after = prepare_data(raw_path, output_path, remove_duplicates=True)

    assert (before, after) == (3, 2)
    assert len(pd.read_csv(output_path, sep=";")) == 2


def test_load_dataset_rejects_missing_target(tmp_path):
    path = tmp_path / "missing-target.csv"
    pd.DataFrame({"alcohol": [10.0, 11.0]}).to_csv(path, sep=";", index=False)

    with pytest.raises(ValueError, match="quality"):
        load_dataset(path)
