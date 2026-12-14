.PHONY: lint test data experiments smoke-train pipeline docs

lint:
	uv run ruff check src tests

test:
	uv run pytest -q

data:
	uv run python -m src.get_data
	uv run python -m src.prepare_data --remove-duplicates true

experiments: data
	uv run python -m src.experiments

smoke-train: data
	uv run python -m src.ci_smoke_train

pipeline:
	uv run dvc repro

docs:
	quarto render docs
