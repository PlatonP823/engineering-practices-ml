"""Generate the Quarto results table and SVG chart from the tracked experiment CSV."""

from __future__ import annotations

import csv
import html
import json
from pathlib import Path

ROOT = Path(__file__).parent
DATA_PATH = ROOT / "data" / "experiments.csv"
TABLE_PATH = ROOT / "_generated" / "experiments-table.qmd"
CHART_PATH = ROOT / "assets" / "experiment-rmse.svg"

MODEL_LABELS = {
    "baseline_ridge_alpha_1": "Ridge baseline (alpha=1.0)",
    "ridge_alpha_0_1": "Ridge (alpha=0.1)",
    "random_forest_depth_8": "Random Forest (depth=8)",
}
PARAM_LABELS = {
    "baseline_ridge_alpha_1": "alpha=1.0",
    "ridge_alpha_0_1": "alpha=0.1",
    "random_forest_depth_8": "n_estimators=300, max_depth=8, min_samples_leaf=2",
}


def load_runs() -> list[dict[str, str]]:
    with DATA_PATH.open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))
    required = {"run_name", "model", "params", "mae", "rmse", "r2"}
    if not rows or not required.issubset(rows[0]):
        raise ValueError(f"{DATA_PATH} must contain columns: {', '.join(sorted(required))}")
    for row in rows:
        for metric in ("mae", "rmse", "r2"):
            value = float(row[metric])
            if not (-1e6 < value < 1e6):
                raise ValueError(f"Invalid {metric} for {row['run_name']}: {row[metric]}")
    return sorted(rows, key=lambda row: float(row["rmse"]))


def write_table(rows: list[dict[str, str]]) -> None:
    lines = [
        "| Run | Модель и параметры | MAE | RMSE | R² |",
        "|---|---|---:|---:|---:|",
    ]
    for row in rows:
        label = MODEL_LABELS.get(row["run_name"], row["run_name"])
        params = PARAM_LABELS.get(
            row["run_name"],
            ", ".join(f"{key}={value}" for key, value in json.loads(row["params"]).items()),
        )
        lines.append(
            f"| `{row['run_name']}` | {label}; `{params}` "
            f"| {float(row['mae']):.4f} | {float(row['rmse']):.4f} | {float(row['r2']):.4f} |"
        )
    TABLE_PATH.parent.mkdir(parents=True, exist_ok=True)
    TABLE_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_chart(rows: list[dict[str, str]]) -> None:
    width, height = 900, 360
    left, right, top, row_gap = 260, 100, 46, 92
    plot_width = width - left - right
    max_rmse = max(float(row["rmse"]) for row in rows) * 1.08
    colors = {"random_forest": "#177e89", "ridge": "#68768a"}
    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc" viewBox="0 0 {width} {height}">',
        "<title id=\"title\">RMSE по моделям</title>",
        "<desc id=\"desc\">Меньший RMSE означает меньшую ошибку прогноза. Random Forest показывает 0.6157.</desc>",
        '<rect width="100%" height="100%" rx="20" fill="#f5f8fb"/>',
        '<text x="44" y="32" font-family="Arial,sans-serif" font-size="17" font-weight="700" fill="#233044">RMSE на отложенной выборке</text>',
    ]
    for index, row in enumerate(rows):
        y = top + index * row_gap + 28
        value = float(row["rmse"])
        bar_width = plot_width * value / max_rmse
        label = MODEL_LABELS.get(row["run_name"], row["run_name"])
        color = colors.get(row["model"], "#68768a")
        elements.extend(
            [
                f'<text x="{left - 16}" y="{y + 6}" text-anchor="end" font-family="Arial,sans-serif" font-size="15" fill="#233044">{html.escape(label)}</text>',
                f'<rect x="{left}" y="{y - 16}" width="{bar_width:.1f}" height="30" rx="7" fill="{color}"/>',
                f'<text x="{left + bar_width + 10:.1f}" y="{y + 6}" font-family="Arial,sans-serif" font-size="15" font-weight="700" fill="#233044">{value:.4f}</text>',
            ]
        )
    elements.append('<text x="44" y="336" font-family="Arial,sans-serif" font-size="12" fill="#58677d">Одинаковый holdout: 272 наблюдения · меньше — лучше</text>')
    elements.append("</svg>")
    CHART_PATH.parent.mkdir(parents=True, exist_ok=True)
    CHART_PATH.write_text("\n".join(elements) + "\n", encoding="utf-8")


def main() -> None:
    rows = load_runs()
    write_table(rows)
    write_chart(rows)
    print(f"Generated table and chart from {DATA_PATH}")


if __name__ == "__main__":
    main()
