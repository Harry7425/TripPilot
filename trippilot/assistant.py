"""Transparent local intent handler for changing an existing TripPilot plan."""
import re


def interpret_request(text, *, budget, days, travel_style, preferences):
    """Convert a short request into safe planner settings; no paid model/API."""
    message = (text or "").strip().lower()
    result = {"budget": int(budget), "days": int(days), "travel_style": travel_style,
              "preferences": list(preferences), "max_hours_per_day": 7.0, "message": ""}
    match = re.search(r"(?:₹|rs\.?|inr\s*)\s?([\d,]+)|\b([\d,]+)\s?(?:rupees|rs)\b", message)
    amount = next((group for group in match.groups() if group), None) if match else None
    if amount:
        result["budget"] = max(1000, min(200000, int(amount.replace(",", ""))))
    if any(word in message for word in ("cheap", "cheaper", "save", "low budget", "affordable")):
        result["travel_style"] = "Budget"
    if any(word in message for word in ("luxury", "premium", "comfortable stay")):
        result["travel_style"] = "Luxury"
    if any(word in message for word in ("adventure", "trek", "hike", "thrill")) and "Adventure" not in result["preferences"]:
        result["preferences"].append("Adventure")
    if any(word in message for word in ("food", "eat", "restaurant")) and "Food" not in result["preferences"]:
        result["preferences"].append("Food")
    if any(word in message for word in ("less tiring", "relaxed", "relaxing", "slow pace", "easy pace")):
        result["max_hours_per_day"] = 4.5
    changes = []
    if amount:
        changes.append(f"budget ₹{result['budget']:,}")
    if result["travel_style"] != travel_style:
        changes.append(f"{result['travel_style'].lower()} travel style")
    if result["preferences"] != list(preferences):
        changes.append("updated interests")
    if result["max_hours_per_day"] < 7:
        changes.append("a lighter daily pace")
    result["message"] = "Applied local planning intent: " + ", ".join(changes) if changes else (
        "I didn't recognise a supported trip change. Try ‘make it cheaper’, ‘more adventure’, ‘less tiring’, or include a rupee budget.")
    return result
