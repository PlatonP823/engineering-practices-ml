"""Create a deterministic prepared wine-quality dataset."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

INPUT_PATH = Path("data/raw/winequality-red.csv")
OUTPUT_PATH = Path("data/processed/winequality-red.csv")


def prepare_data(
    input_path: Path = INPUT_PATH,
    output_path: Path = OUTPUT_PATH,
    remove_duplicates: bool = False,
) -> tuple[int, int]:
    """Validate and save the prepared dataset, optionally removing exact duplicates."""
    if not input_path.is_file():
        raise FileNotFoundError(f"Raw dataset not found at {input_path}; run src.get_data first")

    frame = pd.read_csv(input_path, sep=";")
    if "quality" not in frame.columns or len(frame) == 0:
        raise ValueError("Dataset must contain rows and the quality target")
    rows_before = len(frame)
    if remove_duplicates:
        frame = frame.drop_duplicates(ignore_index=True)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output_path, sep=";", index=False, float_format="%.10g")
    rows_after = len(frame)
    print(
        f"Prepared {rows_after} rows from {rows_before}; "
        f"removed {rows_before - rows_after} duplicates -> {output_path}"
    )
    return rows_before, rows_after


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--remove-duplicates",
        type=lambda value: value.lower() == "true",
        choices=(True, False),
        default=False,
        help="remove exact duplicate observations in the prepared output",
    )
    args = parser.parse_args()
    prepare_data(remove_duplicates=args.remove_duplicates)


if __name__ == "__main__":
    main()
