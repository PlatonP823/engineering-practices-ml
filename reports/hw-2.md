# ДЗ 2 — Версионирование данных

## Что сделано

- Добавлен DVC pipeline `get_data → prepare`; загрузчик получает UCI Wine Quality (red), а этап подготовки пишет отдельный DVC output.
- Настроен локальный DVC remote `localstorage`. Его путь относительный и не содержит секретов.
- В `data-v1` сохраняется исходный набор из 1 599 строк. В `data-v2` включена настройка `prepare.remove_duplicates: true`, поэтому подготовленный набор содержит только уникальные строки.
- Источник, 11 признаков и целевая переменная `quality` описаны в `data/README.md`.

## Повторный запуск

```bash
uv sync --locked --all-groups
uv run dvc pull
uv run dvc repro
uv run dvc dag
uv run dvc status
```

`dvc.yaml` содержит загрузку исходного CSV и его подготовку. Данные и результаты подготовки исключены из Git; в Git хранятся DVC-метаданные.

## DVC remote

Remote называется `localstorage` и указывает на соседний каталог `../engineering-practices-ml-dvc-remote`. Настройка находится в `.dvc/config`; учетные данные не используются.

Проверенный вывод `dvc remote list`:

```text
localstorage    (default)
```

## DAG и состояние pipeline

```text
+----------+
| get_data |
+----------+
     *
     *
     *
+---------+
| prepare |
+---------+
```

После выполнения `dvc repro` команда `dvc status` сообщает:

```text
Data and pipelines are up to date.
```

## Проверка двух версий

| Git-тег | Настройка подготовки | Исходные строки | Подготовленные строки |
|---|---|---:|---:|
| `data-v1` | дубликаты сохранены | 1 599 | 1 599 |
| `data-v2` | точные дубликаты удалены | 1 599 | 1 359 |

Воспроизвести версии:

```bash
git switch --detach data-v1
uv run dvc pull --force
uv run dvc status

git switch --detach data-v2
uv run dvc pull --force
uv run dvc status
```

После проверки вернуться на актуальную ветку можно командой `git switch main`.

## Проверка восстановления из remote

Проверка выполнена с новым пустым локальным DVC cache. После переключения на каждый тег `dvc pull --force` скачал недостающий подготовленный файл из `localstorage`, а `dvc status` подтвердил актуальность pipeline.

| Тег | Результат `dvc pull` | Строк в raw | Строк в prepared | `dvc status` |
|---|---|---:|---:|---|
| `data-v1` | 1 file modified | 1 599 | 1 599 | up to date |
| `data-v2` | 1 file fetched and 1 file modified | 1 599 | 1 359 | up to date |

Команды для повторения этой проверки:

```bash
uv run dvc cache dir --local /tmp/dvc-hw2-empty-cache
git switch --detach data-v1
uv run dvc pull --force
uv run dvc status

git switch --detach data-v2
uv run dvc pull --force
uv run dvc status

git switch main
uv run dvc cache dir --local --unset
```

## Скриншоты

Текстовые выводы `dvc dag`, `dvc remote list`, `dvc status` и результаты восстановления обеих версий приведены выше. При необходимости визуального подтверждения эти команды можно выполнить в терминале и сохранить скриншоты в `reports/screenshots/`.
