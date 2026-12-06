from itertools import permutations
from math import asin, cos, radians, sin, sqrt

import networkx as nx


def haversine_km(a, b):
    """Great-circle distance, inflated to an illustrative road-distance estimate."""
    lat1, lon1 = radians(float(a.latitude)), radians(float(a.longitude))
    lat2, lon2 = radians(float(b.latitude)), radians(float(b.longitude))
    dlat, dlon = lat2 - lat1, lon2 - lon1
    value = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 6371 * 2 * asin(sqrt(value)) * 1.25


def optimize_order(places):
    """Find the shortest open route through a small set of selected places."""
    rows = list(places.itertuples(index=False))
    if len(rows) < 2:
        return [row.name for row in rows], 0.0
    graph = nx.Graph()
    for row in rows:
        graph.add_node(row.name)
    for i, first in enumerate(rows):
        for second in rows[i + 1:]:
            graph.add_edge(first.name, second.name, weight=haversine_km(first, second))
    # Exact search is practical for the app's small stop limit (at most 7).
    best_order, best_distance = None, float("inf")
    for candidate in permutations(row.name for row in rows):
        distance = sum(graph[a][b]["weight"] for a, b in zip(candidate, candidate[1:]))
        if distance < best_distance:
            best_order, best_distance = candidate, distance
    return list(best_order), round(best_distance, 1)
