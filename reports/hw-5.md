# ДЗ 5 — CI для ML-проекта

## Что подготовлено

- `.gitlab-ci.yml` содержит jobs `lint`, `test` и `smoke-train`. Smoke job зависит от успешного
  завершения lint и тестов.
- `Makefile` задает общие локальные команды, которые вызывают GitLab jobs.
- Добавлены тесты контракта данных, удаления дубликатов, holdout-оценки и воспроизводимости.
- Smoke-train логирует параметры, метрики, модель, версию данных, commit и `gitlab.CI_JOB_ID`.
- В GitLab Model registry скрипт создает модель `wine-quality-ridge` версии `0.1.0` и
  добавляет модельный файл и `metrics.json`.
- CI сохраняет `artifacts/ci/metrics.json` как job artifact, отдельно от DVC-метрик ДЗ 4.

Локальные команды:

```bash
make lint
make test
make smoke-train
```

## Проверка в этом окружении

Локально Ruff прошел без замечаний, все 4 pytest теста прошли, а smoke-train записал локальный
MLflow run. GitLab CI, GitLab experiment/run и Model registry еще не подтверждены удаленным
запуском: репозиторий курса находится на GitHub, а pipeline и registry из задания доступны в
проекте GitLab.

Для подключения GitLab-проекта нужно задать в CI/CD variables:

- `MLFLOW_TRACKING_URI` — `https://gitlab.com/api/v4/projects/<project-id>/ml/mlflow`;
- `MLFLOW_TRACKING_TOKEN` — masked variable с access token scope `api`, не коммитить его в Git.

После импорта/зеркалирования репозитория в GitLab необходимо запустить pipeline и добавить в
этот отчет ссылку на успешный pipeline и скриншоты pipeline, CI experiment/run и model version
`0.1.0`. Эти артефакты не подменены текстовыми примерами.
