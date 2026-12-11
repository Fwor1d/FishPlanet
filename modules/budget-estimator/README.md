# Смета реализации FishPlanet

Учебный прототип UC-05 / SD-05 по [описанию формата](../../docs/md/budget-estimation-proposal.md). Зона ответственности — Колотушкин Н. П. Код подготовлен централизованно с Codex; личное выполнение и согласование новых требований этим не подтверждаются.

Запуск из корня, Python 3.11 или новее, внешних зависимостей нет:

```sh
python3 modules/budget-estimator/main.py
python3 modules/budget-estimator/main.py --data modules/budget-estimator/demo.json
```

Вход: объект с `budget_rub` и непустым массивом `items`. Статья содержит непустое `name`, положительное целое `quantity`, неотрицательное целое `unit_cost_rub`. Бюджет — положительное целое. Все суммы в целых рублях; дробные значения и логические значения отклоняются.

Выход: статьи с `total_rub`, общий `total_rub`, `remaining_rub`, `overrun_rub`, `status` (`within_budget`, `at_budget`, `over_budget`). Пример: 900000 ₽, остаток 100000 ₽. Ошибка ввода — код 2, сообщение с именем поля. Превышение бюджета — корректный расчёт с кодом 0.

Ветка `kolotushkin/budget-estimator`. После включения в ПЗ6: `python3 projects/src/app.py budget`. Смета независима от записей перемещений и не меняет их. Цены демонстрационные.
