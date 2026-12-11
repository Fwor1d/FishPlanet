"""Проверки связей модулей и устойчивости общей точки входа."""

from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "projects" / "src" / "app.py"
spec = importlib.util.spec_from_file_location("fishplanet_app", APP)
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.data = app.read_data(app.DEMO_DATA)

    def cli(self, *args, text=None, cwd=ROOT):
        return subprocess.run([sys.executable, str(APP), *args], input=text,
                              capture_output=True, text=True, cwd=cwd, timeout=10)

    def test_interval_drives_counter_including_timezone_and_boundaries(self):
        result = app.dispatch("count", self.data, pool_id=2, interval_id=2)
        self.assertEqual(result["counts_by_species"], {"Карп": 15, "Форель": 4})
        self.assertEqual(result["total"], 19)
        self.assertEqual(app.dispatch("count", self.data, pool_id=1, interval_id=1)["total"], 1)

    def test_interval_opens_details_of_selected_movement(self):
        result = app.dispatch("interval", self.data, interval_id=2, movement_id=101)
        self.assertEqual([m["id"] for m in result["movements"]], [101, 102, 103])
        self.assertEqual(result["details"]["duration_seconds"], 45)
        self.assertEqual(result["details"]["destination_pool_name"], "Бассейн 2")

    def test_movement_outside_interval_is_rejected(self):
        with self.assertRaises(LookupError):
            app.dispatch("interval", self.data, interval_id=1, movement_id=101)

    def test_missing_records_and_empty_interval(self):
        self.assertEqual(app.dispatch("interval", self.data, interval_id=3)["movements"], [])
        self.assertEqual(app.dispatch("count", self.data, pool_id=2, interval_id=3)["total"], 0)
        for command, params in [("details", {"movement_id": 999}),
                                ("interval", {"interval_id": 999}),
                                ("count", {"pool_id": 2, "interval_id": 999})]:
            with self.subTest(command=command), self.assertRaises(LookupError):
                app.dispatch(command, self.data, **params)

    def test_control_confirmation_cancellation_and_failure(self):
        for params, expected in [({}, "cancelled"), ({"confirm": True}, "simulated"),
                                 ({"confirm": True, "simulate_error": True}, "failed")]:
            with self.subTest(expected=expected):
                result = app.dispatch("control", self.data, user_id=1, pool_id=2, **params)
                self.assertEqual(result["status"], expected)

    def test_employee_cannot_control(self):
        result = self.cli("control", "--user-id", "2", "--pool-id", "2", "--confirm")
        self.assertEqual(result.returncode, 1)
        self.assertIn("техническому администратору", result.stderr)

    def test_budget_under_equal_and_over_limit(self):
        for price, total, remaining, overrun, status in [
            (100000, 900000, 100000, 0, "within_budget"),
            (200000, 1000000, 0, 0, "at_budget"),
            (250000, 1050000, 0, 50000, "over_budget"),
        ]:
            with self.subTest(price=price):
                self.data["budget"]["items"][2]["unit_cost_rub"] = price
                result = app.dispatch("budget", self.data)
                self.assertEqual((result["total_rub"], result["remaining_rub"],
                                  result["overrun_rub"], result["status"]),
                                 (total, remaining, overrun, status))

    def test_budget_rejects_bad_types_and_identifies_field(self):
        estimate = app.load_module("budget-estimator").estimate_budget
        for field, value in [("quantity", 0), ("quantity", True),
                             ("unit_cost_rub", -1), ("unit_cost_rub", 1.5), ("name", "")]:
            data = deepcopy(self.data["budget"])
            data["items"][0][field] = value
            with self.subTest(field=field, value=value), self.assertRaisesRegex(ValueError, field):
                estimate(data)

    def test_original_data_is_not_changed(self):
        before = deepcopy(self.data)
        app.dispatch("count", self.data, pool_id=2, interval_id=2)
        app.dispatch("interval", self.data, interval_id=2, movement_id=101)
        app.dispatch("control", self.data, user_id=1, pool_id=2, confirm=True)
        app.dispatch("budget", self.data)
        self.assertEqual(self.data, before)

    def test_menu_recovers_after_invalid_input_and_permission_denial(self):
        result = self.cli(text="unknown\ndetails\nabc\ncontrol\n2\n2\nда\nbudget\n0\n")
        self.assertEqual(result.returncode, 0)
        self.assertGreaterEqual(result.stderr.count("Ошибка."), 3)
        self.assertIn('"total_rub": 900000', result.stdout)
        self.assertGreaterEqual(result.stdout.count(app.MENU_TITLE), 5)

    def test_menu_cancellation_and_end_of_input(self):
        result = self.cli(text="count\nотмена\nbudget\n")
        self.assertEqual(result.returncode, 0)
        self.assertIn('"total_rub": 900000', result.stdout)

    def test_cli_bad_json_missing_file_and_invalid_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            for content in ["{", "[]", '{"movements": []}']:
                path.write_text(content)
                self.assertEqual(self.cli("details", "--movement-id", "101", "--data", str(path)).returncode, 2)
            self.assertEqual(self.cli("budget", "--data", str(path.with_name("absent.json"))).returncode, 2)
        self.assertEqual(self.cli("details", "--movement-id", "0").returncode, 2)
        self.assertEqual(self.cli("details", "--movement-id", "abc").returncode, 2)
        self.assertEqual(self.cli("unknown").returncode, 2)

    def test_launch_outside_repository_and_failure_exit_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.cli("details", "--movement-id", "101", cwd=tmp)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["count"], 12)
        result = self.cli("control", "--user-id", "1", "--pool-id", "2", "--confirm", "--simulate-error")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["status"], "failed")


if __name__ == "__main__":
    unittest.main()
