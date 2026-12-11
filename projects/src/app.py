"""Единая точка входа FishPlanet для консольных модулей ПЗ5 и ПЗ6."""

import argparse
from functools import lru_cache
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
DEMO_DATA = ROOT / "projects" / "data" / "demo.json"
MENU_TITLE = "FishPlanet — учёт перемещений и смета"


@lru_cache(maxsize=None)
def load_module(name):
    """Дефисы в именах каталогов ПЗ5 исключают обычный import."""
    path = ROOT / "modules" / name / "main.py"
    spec = importlib.util.spec_from_file_location("fishplanet_" + name.replace("-", "_"), path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Не удалось подключить модуль {name}.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_data(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Ожидается объект JSON.")
    return data


def required_id(params, field):
    value = params.get(field)
    if type(value) is not int or value < 1:
        raise ValueError(f"{field}: укажите положительный целый ID.")
    return value


def counter(data, params):
    module = load_module("fish-counter")
    pool_id = params.get("pool_id")
    if pool_id is None:
        return {"pools": [{"id": key, "name": name} for key, name in module.list_pools(data).items()]}
    interval_id = params.get("interval_id")
    if interval_id is not None:
        interval = load_module("time-intervals").get_interval_movements(data, interval_id)
        if interval is None:
            raise LookupError(f"Интервал {interval_id} не найден.")
        start, end = interval["interval"]["start"], interval["interval"]["end"]
    else:
        start, end = params.get("start"), params.get("end")
    return module.count_fish(data, pool_id, start, end)


def intervals(data, params):
    module = load_module("time-intervals")
    if params.get("interval_id") is None:
        return {"intervals": module.list_intervals(data)}
    result = module.get_interval_movements(data, required_id(params, "interval_id"))
    if result is None:
        raise LookupError("Интервал не найден.")
    movement_id = params.get("movement_id")
    if movement_id is not None:
        if not any(item["id"] == movement_id for item in result["movements"]):
            raise LookupError("В выбранном интервале нет такого перемещения.")
        details = load_module("movement-details").get_movement_details(data, movement_id)
        if details is None:
            raise LookupError("Перемещение недоступно.")
        result["details"] = details
    return result


def movement_details(data, params):
    result = load_module("movement-details").get_movement_details(data, required_id(params, "movement_id"))
    if result is None:
        raise LookupError("Перемещение недоступно.")
    return result


def control(data, params):
    module = load_module("admin-control")
    user_id = required_id(params, "user_id")
    if params.get("pool_id") is None:
        return module.get_control_options(data, user_id)
    return module.process_request(data, user_id, required_id(params, "pool_id"),
                                  module.ACTION, params.get("confirm", False),
                                  params.get("simulate_error", False))


def budget(data, params):
    return load_module("budget-estimator").estimate_budget(data.get("budget"))


# Значение: подпись, обработчик, поля интерактивного ввода.
COMMANDS = {
    "count": ("Счётчик рыб", counter, (("pool_id", "ID бассейна", "int"), ("interval_id", "ID интервала", "int"))),

    "interval": ("Временные интервалы", intervals, (("interval_id", "ID интервала", "int"), ("movement_id", "ID перемещения", "int"))),

    "details": ("Детали перемещения", movement_details, (("movement_id", "ID перемещения", "int"),)),

    "control": ("Управление перемещениями", control, (("user_id", "ID пользователя", "int"), ("pool_id", "ID бассейна", "int"), ("confirm", "Подтвердить имитацию да/нет", "bool"))),

    "budget": ("Смета проекта", budget, ()),
}


def dispatch(command, data, **params):
    if command not in COMMANDS:
        raise ValueError(f"Неизвестная команда {command!r}.")
    return COMMANDS[command][1](data, params)


def output(result):
    print(json.dumps(result, ensure_ascii=False, indent=2))


def menu(data):
    while True:
        print("\n" + MENU_TITLE)
        for key, (label, _, _) in COMMANDS.items():
            print(f"{key} — {label}")
        print("0 — Выход")
        try:
            command = input("Команда: ").strip()
            if command in {"0", "выход"}:
                return 0
            if command not in COMMANDS:
                raise ValueError("Выберите команду из меню.")
            params = {}
            for field, label, kind in COMMANDS[command][2]:
                raw = input(label + ": ").strip()
                if raw.casefold() == "отмена":
                    break
                if kind == "int":
                    params[field] = int(raw)
                elif kind == "bool":
                    if raw.casefold() not in {"да", "нет"}:
                        raise ValueError("Для подтверждения введите «да» или «нет».")
                    params[field] = raw.casefold() == "да"
                else:
                    params[field] = raw
            else:
                output(dispatch(command, data, **params))
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        except (OSError, ValueError, LookupError, ImportError, RecursionError) as error:
            print(f"Ошибка. {error}", file=sys.stderr)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Единое приложение FishPlanet.")
    parser.add_argument("command", nargs="?", help="команда меню; без неё — интерактивный режим")
    parser.add_argument("--data", type=Path, default=DEMO_DATA)
    for name in ("pool-id", "interval-id", "movement-id", "user-id"):
        parser.add_argument("--" + name, type=int)
    parser.add_argument("--start")
    parser.add_argument("--end")
    decision = parser.add_mutually_exclusive_group()
    decision.add_argument("--confirm", action="store_true")
    decision.add_argument("--cancel", action="store_true")
    parser.add_argument("--simulate-error", action="store_true")
    args = parser.parse_args(argv)
    try:
        data = read_data(args.data)
        if args.command is None:
            return menu(data)
        params = vars(args).copy()
        params.pop("command")
        params.pop("data")
        result = dispatch(args.command, data, **params)
        output(result)
        return 1 if isinstance(result, dict) and result.get("status") == "failed" else 0
    except PermissionError as error:
        print(f"Ошибка. {error}", file=sys.stderr)
        return 2 if error.errno is not None else 1
    except (OSError, ValueError, LookupError, ImportError, RecursionError) as error:
        print(f"Ошибка. {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
