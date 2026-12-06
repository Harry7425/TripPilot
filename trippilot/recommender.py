def recommend(places, preferences, max_stops=7):
    """Rank places by transparent preference match, variety, and modest affordability."""
    wanted = set(preferences)
    ranked = []
    for row in places.itertuples(index=False):
        tags = set(row.preferences)
        overlap = wanted.intersection(tags)
        if not wanted:
            score = 50.0
        else:
            score = 65 * len(overlap) / len(wanted)
            if row.category in wanted:
                score += 20
        # Small cost preference bonus; cost is not allowed to outweigh relevance.
        score += max(0, 15 - min(float(row.activity_cost) / 40, 15))
        ranked.append({"name": row.name, "score": round(min(score, 100), 1),
                       "matched": sorted(overlap), "reason": _reason(row.name, overlap, row.activity_cost)})
    ranked.sort(key=lambda item: (-item["score"], item["name"]))
    names = {item["name"] for item in ranked[:max_stops]}
    return places[places.name.isin(names)].copy(), ranked


def _reason(name, overlap, cost):
    if overlap:
        return f"Matches {', '.join(sorted(overlap))}; estimated activity cost ₹{cost:.0f}."
    return f"Adds variety to the plan; estimated activity cost ₹{cost:.0f}."
