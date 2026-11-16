"""Download the UCI red wine quality dataset into data/raw."""

from __future__ import annotations

import csv
import io
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

DATA_URL = (
    "https://archive.ics.uci.edu/ml/machine-learning-databases/wine-quality/winequality-red.csv"
)
OUTPUT = Path("data/raw/winequality-red.csv")
EXPECTED_COLUMNS = {
    "fixed acidity",
    "volatile acidity",
    "citric acid",
    "residual sugar",
    "chlorides",
    "free sulfur dioxide",
    "total sulfur dioxide",
    "density",
    "pH",
    "sulphates",
    "alcohol",
    "quality",
}


def download_dataset(output: Path = OUTPUT) -> int:
    """Fetch and validate the source CSV; return its number of data rows."""
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        with urlopen(DATA_URL, timeout=30) as response:
            content = response.read().decode("utf-8")
    except (TimeoutError, URLError) as exc:
        raise RuntimeError(f"Could not download dataset from {DATA_URL}: {exc}") from exc

    reader = csv.DictReader(io.StringIO(content), delimiter=";")
    if not reader.fieldnames or set(reader.fieldnames) != EXPECTED_COLUMNS:
        raise ValueError("Downloaded CSV has an unexpected schema")
    rows = list(reader)
    if not rows or any(not row.get("quality") for row in rows):
        raise ValueError("Downloaded CSV is empty or contains incomplete target values")
    output.write_text(content, encoding="utf-8")
    print(f"Downloaded {len(rows)} rows to {output}")
    return len(rows)


if __name__ == "__main__":
    download_dataset()
