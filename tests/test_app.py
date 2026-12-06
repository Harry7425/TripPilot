import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest


class AppTests(unittest.TestCase):
    def test_trip_planner_renders_and_replans_after_budget_change(self):
        app_path = Path(__file__).resolve().parents[1] / "app.py"
        app = AppTest.from_file(str(app_path), default_timeout=20).run()
        self.assertFalse(app.exception)
        app.radio[0].set_value("Trip planner").run()
        self.assertFalse(app.exception)
        self.assertGreater(len(app.session_state["current_plan"]["itinerary"]), 0)

        app.number_input[0].set_value(1000).run()
        plan = app.session_state["current_plan"]
        self.assertFalse(app.exception)
        self.assertEqual(plan["budget"], 1000)
        self.assertTrue(plan["warnings"])


if __name__ == "__main__":
    unittest.main()
