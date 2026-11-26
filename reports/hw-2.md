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

Remote называется `localstorage` и указывает на соседний каталог `../engineering-practices-ml-dvc-remote`. Настройка находится в `.dvc/config`; учетные данные не используются. После `dvc push` отсутствующие DVC outputs восстанавливаются через `dvc pull`.

## Проверка двух версий

| Git-тег | Настройка подготовки | Исходные строки | Подготовленные строки |
|---|---|---:|---:|
| `data-v1` | дубликаты сохранены | 1 599 | 1 599 |
| `data-v2` | точные дубликаты удалены | 1 599 | 1 359 |

Воспроизвести версии:

```bash
git switch --detach data-v1
uv run dvc pull
uv run dvc status

git switch --detach data-v2
uv run dvc pull
uv run dvc status
```

После проверки вернуться на актуальную ветку можно командой `git switch main`.

## Проверка восстановления из remote

Для проверки без уже заполненного DVC cache используется временный пустой cache:

```bash
uv run dvc cache dir --local /tmp/dvc-hw2-empty-cache
uv run dvc pull
uv run dvc status
uv run dvc cache dir --local --unset
```

## Скриншоты

Приложите 2–4 скриншота терминала, показывающие `dvc dag`, список remote и `dvc status`, а также восстановление обеих версий. Текстовые выводы команд сохранены выше в отчете; скриншоты добавляются после выполнения этих шагов в пользовательском терминале.
