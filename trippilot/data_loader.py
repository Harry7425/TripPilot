import pandas as pd


def load_places(path):
    """Load the local illustrative place catalogue and normalize its columns."""
    places = pd.read_csv(path)
    required = {"name", "region", "preferences", "visit_hours", "activity_cost", "latitude", "longitude"}
    missing = required.difference(places.columns)
    if missing:
        raise ValueError(f"Dataset is missing columns: {', '.join(sorted(missing))}")
    places["preferences"] = places["preferences"].fillna("").map(
        lambda value: [part.strip() for part in value.split(",") if part.strip()]
    )
    for column in ("visit_hours", "activity_cost", "latitude", "longitude"):
        places[column] = pd.to_numeric(places[column], errors="raise")
    return places
