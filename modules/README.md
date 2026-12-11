# ПЗ № 5: индивидуальные программные модули

Четыре исходных модуля ПЗ5 запускаются отдельно на Python 3.12 и читают демонстрационные данные в JSON. В README каждого модуля приведены требования, команды запуска и примеры ввода для проверки.

| Ответственный по распределению | Модуль и README | Сценарий | Индивидуальная ветка |
| --- | --- | --- | --- |
| Шейкин Д. М. | [Счётчик рыб](https://github.com/Fwor1d/FishPlanet/blob/sheykin/fish-counter/modules/fish-counter/README.md) | UC-01 / SD-01 | [sheykin/fish-counter](https://github.com/Fwor1d/FishPlanet/tree/sheykin/fish-counter) |
| Амелякин М. И. | [Временные интервалы](https://github.com/Fwor1d/FishPlanet/blob/amelyakin/time-intervals/modules/time-intervals/README.md) | UC-02 / SD-02 | [amelyakin/time-intervals](https://github.com/Fwor1d/FishPlanet/tree/amelyakin/time-intervals) |
| Гогичашвили Г. Л. | [Детали перемещения](https://github.com/Fwor1d/FishPlanet/blob/gogichashvili/movement-details/modules/movement-details/README.md) | UC-03 / SD-03 | [gogichashvili/movement-details](https://github.com/Fwor1d/FishPlanet/tree/gogichashvili/movement-details) |
| Качурский Е. А. | [Администрирование перемещений](https://github.com/Fwor1d/FishPlanet/blob/kachurskiy/admin-control/modules/admin-control/README.md) | UC-04 / SD-04 | [kachurskiy/admin-control](https://github.com/Fwor1d/FishPlanet/tree/kachurskiy/admin-control) |

Модуль UC-04 выполняет имитационный запрос управления. Команды оборудования требуют согласования с заказчиком.

## Интеграция ПЗ6

Все четыре модуля подключены к `python3 projects/src/app.py`; в ПЗ6 добавлен [калькулятор сметы UC-05](budget-estimator/README.md), ветка `kolotushkin/budget-estimator`. Общая версия проверена на Python 3.11.9 без внешних пакетов. [Командный отчёт ПЗ6](../docs/md/pz6-integration.md) содержит сведения об авторстве и оставшейся личной проверке.
