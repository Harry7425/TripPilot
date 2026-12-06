"""Transparent sample budget estimates for the TripPilot planning agent."""
from math import ceil

STYLE_RATES = {
    "Budget": {"transit_per_person": 500, "room_per_night": 1200, "food_per_person_day": 300, "local_per_person_day": 100},
    "Standard": {"transit_per_person": 2500, "room_per_night": 3200, "food_per_person_day": 700, "local_per_person_day": 400},
    "Luxury": {"transit_per_person": 7500, "room_per_night": 9000, "food_per_person_day": 1800, "local_per_person_day": 1200},
}


def estimate_budget(total_budget, days, travellers, travel_style, activity_estimate=0):
    """Return an itemized, illustrative estimate and keep optional spend within budget."""
    budget = max(0.0, float(total_budget))
    days = max(1, int(days))
    travellers = max(1, int(travellers))
    style = travel_style if travel_style in STYLE_RATES else "Standard"
    rates = STYLE_RATES[style]
    nights = max(days - 1, 0)
    rooms = ceil(travellers / 2)
    categories = {
        "Transportation": rates["transit_per_person"] * travellers,
        "Hotel accommodation": rates["room_per_night"] * rooms * nights,
        "Food and restaurants": rates["food_per_person_day"] * travellers * days,
        "Local transportation": rates["local_per_person_day"] * travellers * days,
        "Tourist attractions and activities": max(0.0, float(activity_estimate)),
        "Shopping": budget * 0.05,
        "Emergency reserve": budget * 0.10,
    }
    fixed = sum(categories[name] for name in ("Transportation", "Hotel accommodation", "Food and restaurants", "Local transportation"))
    remaining = max(0.0, budget - fixed)
    categories["Emergency reserve"] = min(categories["Emergency reserve"], remaining)
    remaining -= categories["Emergency reserve"]
    categories["Tourist attractions and activities"] = min(categories["Tourist attractions and activities"], remaining)
    remaining -= categories["Tourist attractions and activities"]
    categories["Shopping"] = min(categories["Shopping"], remaining)
    remaining -= categories["Shopping"]
    total = sum(categories.values())
    return {
        "travel_style": style,
        "travellers": travellers,
        "rooms": rooms,
        "nights": nights,
        "categories": {name: round(value, 2) for name, value in categories.items()},
        "estimated_total": round(total, 2),
        "remaining": round(max(0.0, budget - total), 2),
        "daily_limit": round(budget / days, 2),
        "per_person": round(total / travellers, 2),
        "mandatory_exceeds_budget": fixed > budget,
        "activity_limit": round(max(0.0, budget - fixed - min(budget * 0.10, max(0.0, budget - fixed))), 2),
        "notes": (["Essential transport, stay, meals, and local travel exceed the entered budget."] if fixed > budget else []),
    }
