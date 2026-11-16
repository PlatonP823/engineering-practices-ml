# Wine Quality: воспроизводимый ML-проект

Учебный baseline для предсказания оценки качества красного вина по физико-химическим
характеристикам. Исходные данные загружаются скриптом и не хранятся в Git.

## Датасет

UCI Wine Quality (red), 1 599 наблюдений и 11 числовых признаков; целевая переменная
`quality` — оценка качества. Источник: [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/186/wine+quality).
Лицензия: CC BY 4.0. Исходная публикация: Cortez et al., *Modeling wine preferences by
data mining from physicochemical properties*, Decision Support Systems 47 (2009).

## Установка и запуск

Требуются Python 3.11+ и [uv](https://docs.astral.sh/uv/).

```bash
uv sync --all-groups
uv run python -m src.get_data
uv run pre-commit install
uv run pre-commit run --all-files
uv run python -m src.train
```

Загрузчик сохраняет проверенный CSV в `data/raw/`. Обучение делит данные на train/test
(80/20, `random_state=42`), обучает Ridge-регрессию с масштабированием признаков и
сохраняет `artifacts/model.pkl` и `artifacts/metrics.json`. Метрики: MAE, RMSE и R².

## Структура

- `src/get_data.py` — загрузка и проверка схемы исходных данных.
- `src/train.py` — обучение модели и сохранение метрик.
- `reports/hw-1.md` — отчет по первому домашнему заданию.

Данные и собранные артефакты исключены из Git. Для повторного запуска достаточно выполнить
команды выше из корня проекта. Перед сдачей выполните `uv lock` и сохраните созданный
`uv.lock` в репозитории, чтобы зафиксировать разрешенные версии зависимостей.
