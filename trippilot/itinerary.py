from .route_optimizer import haversine_km, optimize_order


def build_plan(places, preferences, budget, days, origin, travel_budget_per_day=700, food_budget_per_day=500,
               activity_budget=None, max_hours_per_day=7.0):
    """Select feasible activities, order them, schedule day by day, and explain constraints."""
    warnings, excluded = [], []
    fixed_travel = max(0, days) * travel_budget_per_day if activity_budget is None else 0
    fixed_food = max(0, days) * food_budget_per_day if activity_budget is None else 0
    activity_limit = budget - fixed_travel - fixed_food if activity_budget is None else float(activity_budget)
    if activity_limit < 0:
        warnings.append("Estimated daily travel and food alone exceed the entered budget; no activity spending is feasible.")
        activity_limit = 0

    ranked = []
    wanted = set(preferences)
    for row in places.itertuples(index=False):
        matching = wanted.intersection(row.preferences)
        relevance = (len(matching) / max(len(wanted), 1)) if wanted else 0.5
        score = (relevance * 70) + (20 if row.category in wanted else 0) + max(0, 10 - row.activity_cost / 50)
        ranked.append((score, row))
    ranked.sort(key=lambda pair: (-pair[0], pair[1].name))

    days = max(1, int(days))
    chosen_by_day = [[] for _ in range(days)]
    daily_hours = [0.0 for _ in range(days)]
    spent = 0.0
    for score, row in ranked:
        if spent + row.activity_cost > activity_limit:
            excluded.append((row.name, "would exceed the activity budget")); continue
        available_days = [index for index, hours in enumerate(daily_hours)
                          if hours + row.visit_hours <= max_hours_per_day]
        if not available_days:
            excluded.append((row.name, f"would exceed {max_hours_per_day:g} sightseeing hours on every available day")); continue
        # Spread good recommendations across the user's trip instead of
        # filling Day 1 first and leaving later days empty.
        available_day = min(available_days, key=lambda index: (
            daily_hours[index], len(chosen_by_day[index]), index
        ))
        chosen_by_day[available_day].append(row)
        daily_hours[available_day] += float(row.visit_hours)
        spent += float(row.activity_cost)

    route_by_day, distance = [], 0.0
    for day_rows in chosen_by_day:
        import pandas as pd
        selected = pd.DataFrame([row._asdict() for row in day_rows])
        if selected.empty:
            continue
        day_order, day_distance = optimize_order(selected)
        route_by_day.append(day_order)
        distance += day_distance
    if not route_by_day:
        order = []
        warnings.append("No activities fit the current time and activity budget. Increase the budget or duration.")
    else:
        order = [name for day_order in route_by_day for name in day_order]
    by_name = {row.name: row for day_rows in chosen_by_day for row in day_rows}
    itinerary = []
    for day, day_order in enumerate(route_by_day, start=1):
        clock_minutes = 9 * 60
        previous = None
        for name in day_order:
            row = by_name[name]
            travel_minutes = 0
            if previous is not None:
                travel_minutes = round(haversine_km(previous, row) / 25 * 60)
                clock_minutes += travel_minutes
            start_minutes = clock_minutes
            daypart = "Morning" if start_minutes < 12 * 60 else "Afternoon" if start_minutes < 17 * 60 else "Evening"
            matched = wanted.intersection(row.preferences)
            itinerary.append({"day": day, "name": name, "category": row.category,
                              "hours": float(row.visit_hours), "cost": float(row.activity_cost),
                              "daypart": daypart, "travel_minutes": travel_minutes,
                              "reason": f"Preference match: {', '.join(sorted(matched))}" if matched else "Selected to add variety."})
            clock_minutes += round(float(row.visit_hours) * 60) + 45
            previous = row

    total = fixed_travel + fixed_food + spent
    return {"origin": origin, "days": days, "budget": budget, "itinerary": itinerary,
            "activity_cost": round(spent, 2), "travel_cost": round(fixed_travel, 2),
            "food_cost": round(fixed_food, 2), "total_cost": round(total, 2),
            "remaining": round(budget - total, 2), "route_km": round(distance, 1),
            "route_order": order, "warnings": warnings,
            "excluded": [{"name": name, "reason": reason} for name, reason in excluded],
            "selected_names": order}
