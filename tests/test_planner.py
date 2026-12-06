import unittest
from pathlib import Path

from config import DATA_PATH
from trippilot.agent import plan_trip
from trippilot.assistant import interpret_request
from trippilot.budget import estimate_budget
from trippilot.data_loader import load_places
from trippilot.route_optimizer import optimize_order


class PlannerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.places = load_places(DATA_PATH)

    def test_dataset_has_numeric_coordinates_and_preferences(self):
        self.assertGreaterEqual(len(self.places), 10)
        self.assertGreaterEqual(self.places.region.nunique(), 12)
        self.assertTrue(self.places.latitude.between(-90, 90).all())
        self.assertTrue(self.places.longitude.between(-180, 180).all())
        self.assertTrue(all(isinstance(tags, list) for tags in self.places.preferences))

    def test_recommendation_and_plan_respect_region(self):
        plan = plan_trip(self.places, "Bengaluru", ["Nature"], 6000, 2, "Home")
        known = set(self.places[self.places.region == "Bengaluru"].name)
        self.assertTrue(set(plan["route_order"]).issubset(known))
        self.assertTrue(plan["itinerary"])
        self.assertLessEqual(plan["total_cost"], 6000)
        totals = {}
        for stop in plan["itinerary"]:
            totals[stop["day"]] = totals.get(stop["day"], 0) + stop["hours"]
        self.assertTrue(all(hours <= 7 for hours in totals.values()))

    def test_tight_budget_keeps_estimate_within_budget(self):
        plan = plan_trip(self.places, "Bengaluru", ["Adventure"], 1000, 1, "Home")
        self.assertLessEqual(plan["total_cost"], 1000)
        self.assertGreaterEqual(plan["remaining"], 0)
        self.assertIn("Emergency reserve", plan["budget_breakdown"]["categories"])

    def test_essential_cost_shortfall_is_reported(self):
        estimate = estimate_budget(1000, 2, 2, "Luxury")
        self.assertTrue(estimate["mandatory_exceeds_budget"])
        self.assertGreater(estimate["estimated_total"], 1000)

    def test_intent_assistant_changes_pace_and_preferences(self):
        intent = interpret_request("make it less tiring with more adventure", budget=12000, days=2,
                                  travel_style="Standard", preferences=["Nature"])
        self.assertEqual(intent["max_hours_per_day"], 4.5)
        self.assertIn("Adventure", intent["preferences"])

    def test_agent_respects_relaxed_daily_pace(self):
        plan = plan_trip(self.places, "Bengaluru", ["Nature", "Sightseeing"], 15000, 2, "Home",
                         max_hours_per_day=4.5)
        totals = {}
        for stop in plan["itinerary"]:
            totals[stop["day"]] = totals.get(stop["day"], 0) + stop["hours"]
        self.assertTrue(all(hours <= 4.5 for hours in totals.values()))

    def test_route_orders_selected_stops(self):
        subset = self.places[self.places.region == "Bengaluru"].head(3)
        order, distance = optimize_order(subset)
        self.assertEqual(set(order), set(subset.name))
        self.assertGreater(distance, 0)


if __name__ == "__main__":
    unittest.main()
