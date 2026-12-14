# Инженерные практики в ML и анализе данных

Общий проект для домашних заданий курса. В каждом следующем задании мы расширяем этот
репозиторий и используем тот же датасет, если преподаватель не согласовал его замену.
Датасет для проекта — UCI Wine Quality (red).

## Сайт проекта

Документационный сайт собран с помощью Quarto и настроен для публикации через GitHub Pages:
[открыть сайт Wine Quality ML](https://platonp823.github.io/engineering-practices-ml/).
Сайт содержит описание задачи и данных, инструкции по запуску и сравнение экспериментов.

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

## Эксперименты (ДЗ 3)

Установите зависимости и подготовьте версию данных `data-v2`, затем запустите:

```bash
make experiments
uv run mlflow ui
```

Скрипт сравнивает Ridge baseline, Ridge с другим alpha и Random Forest на одном фиксированном
разбиении. MLflow хранит параметры, метрики, модель, тег версии данных и Git commit в локальной
базе `mlflow.db`. Таблица результатов сохраняется в `artifacts/hw3-runs.csv`.

## Воспроизводимый pipeline (ДЗ 4)

```bash
uv run dvc repro
uv run dvc dag
uv run dvc status
```

Настройки обучения находятся в `params.yaml`. Pipeline содержит загрузку и подготовку данных,
обучение в `artifacts/model.joblib` и оценку в `artifacts/metrics.json`. Повторный запуск без
изменений использует DVC cache; изменение `model.alpha` перезапускает обучение и оценку.

## GitLab CI и реестр модели (ДЗ 5)

GitLab pipeline выполняет те же команды, что и локально: `make lint`, `make test` и
`make smoke-train`. В Settings → CI/CD → Variables проекта задайте masked variable
`MLFLOW_TRACKING_TOKEN` с GitLab access token scope `api` и variable `MLFLOW_TRACKING_URI`
формата `https://gitlab.com/api/v4/projects/<project-id>/ml/mlflow`. Скрипт smoke-train
создает связанный с CI job run, сохраняет `metrics.json` как job artifact и при первом запуске
создает в GitLab Model registry модель `wine-quality-ridge` версии `0.1.0`.

Локальная проверка CI-команд:

```bash
make lint
make test
make smoke-train
```

## Документационный сайт (ДЗ 6)

Установите Quarto CLI с [официального сайта](https://quarto.org/docs/get-started/) и соберите
сайт из исходников в `docs/`:

```bash
quarto render docs
```

Перед рендером проект генерирует таблицу и график из версионируемого файла
`docs/data/experiments.csv`. Результат сборки появится в `docs/site/`.

Скриншот главной страницы нужно добавить в `reports/screenshots/hw6-homepage.png` после успешной публикации.

Загрузчик сохраняет проверенный CSV в `data/raw/`. Обучение делит данные на train/test
(80/20, `random_state=42`), обучает Ridge-регрессию с масштабированием признаков и
сохраняет `artifacts/model.pkl` и `artifacts/metrics.json`. Метрики: MAE, RMSE и R².

## Структура

- `src/` — код текущего состояния ML-проекта.
- `reports/hw-N.md` — короткие отчеты по отдельным домашним заданиям.
- `reports/screenshots/` — подтверждающие скриншоты из отчетов.

Данные и собранные артефакты исключены из Git. Каждое следующее ДЗ добавляет необходимые
инструменты и отдельный отчет в этот общий проект.
