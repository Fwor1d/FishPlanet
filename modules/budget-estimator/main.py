"""Учебный калькулятор UC-05 по согласованному в документации формату."""

import argparse
import json
from pathlib import Path
import sys

DEMO_DATA = Path(__file__).with_name("demo.json")


def integer(value, field, minimum):
    if type(value) is not int or value < minimum:
        raise ValueError(f"{field}: ожидается целое число от {minimum}.")
    return value


def estimate_budget(data: dict) -> dict:
    if not isinstance(data, dict):
        raise ValueError("Смета должна быть объектом JSON.")
    budget = integer(data.get("budget_rub"), "budget_rub", 1)
    items = data.get("items")
    if not isinstance(items, list) or not items:
        raise ValueError("items: укажите хотя бы одну статью.")
    rows = []
    for index, item in enumerate(items):
        field = f"items[{index}]"
        if not isinstance(item, dict):
            raise ValueError(f"{field}: ожидается объект.")
        name = item.get("name")
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"{field}.name: укажите название статьи.")
        quantity = integer(item.get("quantity"), field + ".quantity", 1)
        price = integer(item.get("unit_cost_rub"), field + ".unit_cost_rub", 0)
        rows.append({"name": name.strip(), "quantity": quantity,
                     "unit_cost_rub": price, "total_rub": quantity * price})
    total = sum(row["total_rub"] for row in rows)
    return {"budget_rub": budget, "items": rows, "total_rub": total,
            "remaining_rub": max(budget - total, 0),
            "overrun_rub": max(total - budget, 0),
            "status": "over_budget" if total > budget else "at_budget" if total == budget else "within_budget"}


def main() -> int:
    parser = argparse.ArgumentParser(description="Расчёт учебной сметы FishPlanet.")
    parser.add_argument("--data", type=Path, default=DEMO_DATA)
    args = parser.parse_args()
    try:
        result = estimate_budget(json.loads(args.data.read_text(encoding="utf-8")))
    except (OSError, ValueError, RecursionError) as error:
        print(f"Ошибка. {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
