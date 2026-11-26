# Данные

## Источник

UCI Machine Learning Repository, Wine Quality (red wine):
<https://archive.ics.uci.edu/dataset/186/wine+quality>.
Загрузчик `uv run python -m src.get_data` получает официальный CSV напрямую из UCI;
токены не нужны. Исходный CSV и подготовленный CSV сохраняются как DVC outputs и не
коммитятся в Git.

Лицензия источника — CC BY 4.0. Набор содержит 1 599 наблюдений красного вина.

## Признаки и цель

В исходной таблице 11 числовых физико-химических признаков: fixed acidity, volatile
acidity, citric acid, residual sugar, chlorides, free sulfur dioxide, total sulfur dioxide,
density, pH, sulphates и alcohol. Целевая переменная — `quality`, экспертная оценка качества
по шкале 0–10.

Подготовленный файл сохраняет исходные столбцы. В версии `data-v1` дубликаты сохранены;
в `data-v2` точные повторяющиеся строки удалены параметром `prepare.remove_duplicates`.
