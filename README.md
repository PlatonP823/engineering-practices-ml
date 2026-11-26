# Инженерные практики в ML и анализе данных

Общий проект для домашних заданий курса. В каждом следующем задании мы расширяем этот
репозиторий и используем тот же датасет, если преподаватель не согласовал его замену.
Датасет для проекта — UCI Wine Quality (red).

## Датасет

1 599 наблюдений и 11 числовых признаков; целевая переменная `quality` — оценка качества.
Источник: [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/186/wine+quality).
Лицензия: CC BY 4.0. Исходная публикация: Cortez et al., *Modeling wine preferences by
data mining from physicochemical properties*, Decision Support Systems 47 (2009).

## Установка и запуск

Требуются Python 3.11+ и [uv](https://docs.astral.sh/uv/).

```bash
uv sync --locked --all-groups
uv run python -m src.get_data
uv run pre-commit install
uv run pre-commit run --all-files
uv run python -m src.train
```

## Версионирование данных (ДЗ 2)

```bash
uv run dvc pull
uv run dvc repro
uv run dvc dag
uv run dvc status
```

DVC remote `localstorage` настроен в `.dvc/config` как локальный соседний каталог. Для
нового клона сначала выполните `uv run dvc pull`, затем при необходимости `uv run dvc repro`.

Загрузчик сохраняет проверенный CSV в `data/raw/`. Обучение делит данные на train/test
(80/20, `random_state=42`), обучает Ridge-регрессию с масштабированием признаков и
сохраняет `artifacts/model.pkl` и `artifacts/metrics.json`. Метрики: MAE, RMSE и R².

## Структура

- `src/` — код текущего состояния ML-проекта.
- `reports/hw-N.md` — короткие отчеты по отдельным домашним заданиям.
- `reports/screenshots/` — подтверждающие скриншоты из отчетов.

Данные и собранные артефакты исключены из Git. Каждое следующее ДЗ добавляет необходимые
инструменты и отдельный отчет в этот общий проект.
