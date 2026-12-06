from .itinerary import build_plan
from .recommender import recommend
from .budget import estimate_budget


def plan_trip(places, region, preferences, budget, days, origin, travellers=1, travel_style="Budget",
              max_hours_per_day=7.0):
    """Agent cycle: perceive trip settings, decide, act by generating a plan."""
    perceived = {"region": region, "preferences": list(preferences), "budget": float(budget),
                 "days": int(days), "origin": origin.strip(), "travellers": int(travellers),
                 "travel_style": travel_style, "max_hours_per_day": float(max_hours_per_day)}
    budget_plan = estimate_budget(budget, days, travellers, travel_style)
    environment = places[places.region == region].copy()
    # Longer trips can consider more candidate stops; the itinerary still
    # applies its daily-hours and whole-trip budget constraints afterward.
    candidates, ranked = recommend(environment, preferences, max_stops=max(3, int(days) * 3))
    plan = build_plan(candidates, preferences, float(budget), int(days), origin,
                      activity_budget=budget_plan["activity_limit"], max_hours_per_day=max_hours_per_day)
    budget_plan = estimate_budget(budget, days, travellers, travel_style, plan["activity_cost"])
    plan["budget_breakdown"] = budget_plan
    plan["transport_cost"] = budget_plan["categories"]["Transportation"]
    plan["accommodation_cost"] = budget_plan["categories"]["Hotel accommodation"]
    plan["food_cost"] = budget_plan["categories"]["Food and restaurants"]
    plan["local_transport_cost"] = budget_plan["categories"]["Local transportation"]
    plan["activity_cost"] = budget_plan["categories"]["Tourist attractions and activities"]
    plan["shopping_cost"] = budget_plan["categories"]["Shopping"]
    plan["emergency_reserve"] = budget_plan["categories"]["Emergency reserve"]
    plan["total_cost"] = budget_plan["estimated_total"]
    plan["remaining"] = budget_plan["remaining"]
    plan["budget_warning"] = budget_plan["mandatory_exceeds_budget"]
    if plan["budget_warning"]:
        plan["warnings"].insert(0, "Essential transport, accommodation, meals, and local transportation exceed the entered budget; reduce the travel style or add funds.")
    plan["perceived_state"] = perceived
    plan["agent_summary"] = (
        f"I evaluated {len(environment)} sample places in {region}, ranked them against "
        f"{', '.join(preferences) if preferences else 'a balanced mix'}, checked time and budget, "
        f"for {travellers} traveller(s) on a {travel_style.lower()} estimate, then ordered "
        f"{len(plan['itinerary'])} feasible stops."
    )
    plan["ranked_candidates"] = ranked
    return plan
