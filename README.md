# TripPilot — Intelligent Travel Planning Agent

TripPilot is a local Python/Streamlit demonstration of an explainable, goal-based travel planning agent. It filters a sample catalogue, ranks activities by interest fit, estimates a group budget, schedules selected places, optimizes visit order, offers a local intent assistant, optionally displays live OpenStreetMap places and Open-Meteo weather, tracks expenses for the current browser session, and saves plans to SQLite.

## Important data note

The bundled attractions, activity prices, durations, coordinates, and transport, hotel, meal, and local travel costs are **illustrative sample data/estimates only**. They are not verified live travel information. The catalogue covers 16 Indian regions. Destination/attraction photos are queried from Wikimedia Commons. Optional nearby places come from OpenStreetMap via Overpass; the optional forecast comes from Open-Meteo. These services can be incomplete or unavailable. TripPilot does not provide live hotel or restaurant prices, booking availability, traffic, or navigation directions. The origin is stored but not geocoded. Sample route distances use straight-line coordinates with an illustrative road factor and exclude travel from the typed origin.

## Run in VS Code

1. Open this folder in VS Code and open **Terminal → New Terminal**.
2. Create and activate a virtual environment:
   - Windows PowerShell: `python -m venv .venv` then `.venv\Scripts\Activate.ps1`
   - macOS/Linux: `python -m venv .venv` then `source .venv/bin/activate`
3. Install packages: `python -m pip install -r requirements.txt`
4. Run the module checks: `python -m unittest discover -s tests -v`
5. Start the app: `streamlit run app.py`

The app runs locally in your browser. SQLite creates `database/trippilot.db` on first launch; it is intentionally excluded from Git.

## Architecture

```mermaid
flowchart LR
  U[Trip preferences and limits] --> A[Agent perception]
  D[(CSV sample catalogue)] --> A
  A --> C[Region and constraint filtering]
  C --> S[Utility scoring]
  S --> R[NetworkX route ordering]
  R --> I[Itinerary and budget estimate]
  I --> X[Explanations and warnings]
  X --> UI[Streamlit dashboard]
  UI -->|Save| DB[(SQLite trip history)]
  UI -->|Assistant intent / changed settings| A
  UI -->|On demand, cached| OSM[Overpass / OpenStreetMap]
  UI -->|On demand, cached| W[Open-Meteo forecast]
```

## Agent decision model

- **Perception:** reads origin, destination, group budget, days, traveller count, interests, travel style, and pace.
- **Goal and constraints:** seek relevant variety while staying within the user-selected daily sightseeing limit, selected region, and activity allocation after illustrative essentials/reserve.
- **Utility:** ranks candidates using preference overlap, category match, and a small affordability bonus. The scoring is intentionally transparent rather than learned from a large dataset.
- **Search/action:** constructs a weighted graph and checks visit permutations for the small selected-stop set. It assigns visits to days/dayparts and estimates travel minutes between stops.
- **Local assistant:** recognizes a small set of transparent intents such as cheaper, luxury, adventure, food, and less tiring. It changes planner inputs and invokes the same planner; it is not a generative model.
- **Feedback/replanning:** changing settings or applying an assistant request reruns the agent. Saving persists the plan and trip inputs in SQLite.

## Cost assumptions

The planner uses style-based estimates for transportation, accommodation, food, local transport, activities, shopping, and an emergency reserve. Its values live in `trippilot/budget.py` and are not quotes. It limits optional categories to fit the total when essentials fit; if essentials exceed the entered amount it reports the shortfall explicitly. OSM places can include only names, coordinates, and tags; no live price or rating is promised. Actual expense entries are kept in the current Streamlit session only.

## Optional live sources

- **OpenStreetMap / Overpass:** user-triggered named attractions, stays, and food places; cached in memory for six hours and attributed to OpenStreetMap contributors.
- **Open-Meteo:** current conditions and forecast up to seven days for the selected catalogue coordinates; cached for 30 minutes and attributed under CC BY 4.0.
- If a service or connection is unavailable, TripPilot shows an unavailable state and retains the sample itinerary. No key or paid API is required.

## Project structure

```text
app.py                 Streamlit dashboard, map, forecast, and exports
config.py              Project paths and preference labels
data/                  Illustrative travel catalogue
database/db.py         SQLite persistence
database/schema.sql    Trip history table
trippilot/agent.py     Agent orchestration and budget integration
trippilot/assistant.py Local intent handler for trip changes
trippilot/budget.py    Style-based illustrative budget estimates
trippilot/live_data.py Optional OpenStreetMap and weather adapters
trippilot/data_loader.py  Dataset validation and parsing
trippilot/recommender.py Utility scoring
trippilot/route_optimizer.py NetworkX graph and route search
trippilot/itinerary.py Budget/time checks and daypart schedule
tests/                 Automated module checks
report/                Assignment report and diagram
```

## Viva preparation

See [`report/project_report.md`](report/project_report.md) for the project overview, architecture, limitations, and likely viva questions with concise answers.
