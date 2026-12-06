# TripPilot: Intelligent Travel Planning Agent

## Abstract

TripPilot is a Python application prototype that creates a personalized sample trip plan. Given an origin label, destination, group budget, duration, traveller count, travel style, pace, and activity preferences, it ranks places, checks constraints, itemizes estimated costs, computes a low-distance visiting order, and produces a daypart itinerary. Optional panels fetch nearby OpenStreetMap places and an Open-Meteo forecast. The application demonstrates perception, goal-directed decision-making, action, explanation, and replanning.

## Problem statement and objectives

Planning a short trip requires balancing interests, time, and spending. A static list of attractions does not make that trade-off. TripPilot combines user goals with a local sample dataset to recommend and arrange feasible stops and explains the main reasons behind its choices.

Objectives:

1. Collect trip goals through a user interface.
2. Select and rank candidate places using transparent utility scoring.
3. Enforce a daily sightseeing-time limit and an activity budget.
4. Optimize the order of a small set of locations with a graph-search approach.
5. Generate cost estimates, explanations, warnings, and saved trip history.
6. Recalculate the plan when the user changes trip inputs.

## System architecture

```mermaid
flowchart TD
    UI[Streamlit inputs] --> P[Perception and validation]
    CSV[(Illustrative CSV dataset)] --> P
    P --> F[Filter destination region]
    F --> U[Utility scoring and candidate choice]
    U --> G[NetworkX weighted location graph]
    G --> O[Shortest open visiting order]
    O --> T[Day-wise schedule and expense estimate]
    T --> E[Explanation, warnings, and dashboard]
    E --> DB[(SQLite trip history)]
    UI -->|Changed input triggers planning on submit| P
    UI -->|On demand| OSM[Overpass / OpenStreetMap]
    UI -->|On demand| WX[Open-Meteo forecast]
    UI --> EX[CSV and JSON export]
```

## Agent model

**Environment:** a local catalogue of places and a planning state containing the user's current trip settings.

**Perception:** the agent reads starting location text, destination, available days, group budget, traveller count, travel style, daily pace, and selected interests. It reads tags and numeric values from the CSV. The origin is retained but not geocoded.

**Goals:** maximize preference fit and useful variety while respecting the selected daily sightseeing limit and activity allocation. When essential estimates alone exceed the budget, the app reports the shortfall explicitly.

**Decision-making:** candidates receive a transparent utility score from matching interests, category match, and a modest cost bonus. The planner checks each candidate against remaining hours and activity spending. Style-based estimates cover transportation, accommodation, food, local travel, activities, shopping, and emergency reserve. Two travellers share one illustrative room estimate.

**Search:** selected stops are represented by nodes in a complete NetworkX graph. Great-circle distance, inflated by a fixed illustrative road factor, supplies edge weights. The optimizer checks visit permutations for a small candidate set. The estimate excludes origin travel and is not a navigation route.

**Action:** the software creates ranked suggestions, a daypart schedule, cost breakdown, map points/route, and route order; the user can save or export the result. A session-only tracker records expenses.

**Feedback:** updated preferences, budget, or trip length cause a fresh plan. The local assistant recognizes a limited set of supported changes (cheaper, luxury, more adventure/food, less tiring) and sends those settings through the same planner; it is not a generative model. Saved plans are recorded in SQLite.

## Technology

- Python for application logic.
- Streamlit for dashboard and interaction.
- Pandas for reading and filtering the sample dataset.
- NetworkX for weighted graph representation.
- SQLite for local trip history.
- Plotly for budget and route visualizations.
- Python standard library HTTP client for optional OpenStreetMap/Overpass and Open-Meteo requests.
- `unittest` for checks of data parsing, route behavior, and constraints.

No paid APIs are used. Nearby places use OpenStreetMap via Overpass and forecasts use Open-Meteo. Prices, bookings, transit schedules, traffic, and directions are not fetched.

## Data and assumptions

The bundled CSV contains illustrative destinations across 16 Indian regions with sample categories, preference tags, visit lengths, activity costs, descriptions, and coordinates. These values are not verified/current. Destination images are searched through Wikimedia Commons. The route estimate uses coordinate distance multiplied by 1.25, excludes travel from the entered origin, and does not model traffic or transit. Cost values in `trippilot/budget.py` are illustrative, not quotes. OSM coverage/tags may omit places or ratings. Open-Meteo provides a short forecast, not seasonal climate advice.

## Expected interface

The dashboard includes a home overview, trip configuration, destination photos, ranked recommendations, daypart itinerary, budget chart, local assistant, interactive map, optional forecast, expense tracker, CSV/JSON export, explanations, and saved trip history. The map needs no key.

## Evaluation plan

Automated checks cover dataset parsing, regional scope, route order, budget constraints and shortfall reporting, local assistant intent, relaxed daily pace, and Streamlit re-planning after a budget change. Run `python -m unittest discover -s tests -v`.

## Limitations and future scope

TripPilot is a decision-support prototype, not a booking or safety tool. Attractions, distances, and costs are illustrative; origins are not geocoded; there are no live schedules, closures, prices, directions, or seasonal climate advice. The assistant handles a limited phrase set rather than open-ended language. Expense tracking lasts only for the active session. Future work could add verified lodging data, trip dates, persistent expenses, and scalable route search.

## Viva questions and answers

**1. Why is TripPilot an intelligent agent?**  
It perceives a trip state, chooses actions toward user goals under constraints, produces an itinerary, and replans when the state changes.

**2. What is the environment?**  
The sample destination catalogue plus the current trip settings and resulting plan.

**3. Is the agent goal-based or utility-based?**  
Both ideas appear: budget/time limits define feasibility, while a utility score ranks feasible places by preference fit and affordability.

**4. Why is this not machine learning?**  
An agent does not require a trained ML model. This prototype uses explicit utility scoring and search, which are appropriate AI methods and are easier to explain with a small sample dataset.

**5. How is route order chosen?**  
The selected places form a weighted graph. For up to seven stops, the program checks visit permutations and chooses the shortest open route according to the sample distance weights.

**6. What is the route-search limitation?**  
Permutation search grows factorially. The small stop limit makes it practical here; a larger project should use a heuristic or dedicated routing solver.

**7. How does replanning work?**  
The agent runs perception, scoring, constraint checks, and route planning again with the new inputs.

**8. Are the prices and distances live?**  
No. Costs and route distances are illustrative. Only optional weather and OSM place listings use live public data.

**9. What happens when the budget is too low?**  
The agent prioritizes a feasible subset, reports that fixed allowances may exceed the budget, or warns when no activities fit.

**10. Is the assistant generative AI?**  
No. It is a local intent parser for supported trip changes and modifies planner inputs; the agent then runs its normal decision process.

**11. How would you improve this system?**  
Use verified lodging data, geocode origins, incorporate transit schedules, evaluate utility weights with users, persist expenses, and use scalable route search.
