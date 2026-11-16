# ДЗ 1 — Воспроизводимый ML-проект

## Что сделано

- Выбран открытый датасет UCI Wine Quality (red), лицензия CC BY 4.0.
- Скрипт `src.get_data` скачивает CSV в `data/raw/` и проверяет колонки и наличие данных.
- Скрипт `src.train` готовит числовые признаки, обучает Ridge baseline на фиксированном разбиении и сохраняет модель и `metrics.json`.
- Зависимости зафиксированы в `uv.lock`; настроены Ruff и pre-commit.

## Запуск и результат

```bash
uv sync --locked --all-groups
uv run python -m src.get_data
uv run pre-commit install
uv run pre-commit run --all-files
uv run python -m src.train
```

Загрузчик получил 1 599 строк из UCI. Обучение завершилось и сохранило модель. Holdout метрики: MAE = 0.504, RMSE = 0.625, R² = 0.403 (разбиение 80/20, `random_state=42`). На скриншотах ниже видны загрузка данных, успешные проверки Ruff/pre-commit, обучение и отправка тега `hw-1`.

## Скриншоты

### Установка, загрузка данных и проверки кода

![Установка проекта, загрузка датасета и успешный pre-commit](screenshots/setup-and-precommit.png)

### Метрики обучения и отправка тега hw-1

![Метрики модели и отправка тега hw-1 в GitHub](screenshots/training-and-tag.png)
