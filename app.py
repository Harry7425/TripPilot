import html
import json

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from config import DATA_PATH, DB_PATH, DB_DIR, PREFERENCES, ROOT
from database.db import initialize_db, load_trips, save_trip
from trippilot.agent import plan_trip
from trippilot.assistant import interpret_request
from trippilot.budget import STYLE_RATES
from trippilot.data_loader import load_places
from trippilot.destinations import POPULAR_DESTINATIONS, profile_for
from trippilot.live_data import nearby_openstreetmap, weather_forecast
from trippilot.photo_gallery import destination_cards, render_photo_gallery
from trippilot.recommender import recommend
from trippilot.theme import (
    agent_panel,
    boarding_pass,
    budget_summary,
    chat_bubble,
    inject_theme,
    route_note,
    section as ui_section,
    stat_row,
    style_plotly,
)


st.set_page_config(page_title="TripPilot | Intelligent Travel Planner", page_icon="✈️", layout="wide")
inject_theme()

DB_DIR.mkdir(exist_ok=True)
initialize_db(DB_PATH, ROOT / "database" / "schema.sql")
places = load_places(DATA_PATH)
regions = sorted(places.region.unique())


@st.cache_data(ttl=21600, show_spinner=False)
def cached_live_places(latitude, longitude):
    return nearby_openstreetmap(latitude, longitude)


@st.cache_data(ttl=1800, show_spinner=False)
def cached_weather(latitude, longitude, days):
    return weather_forecast(latitude, longitude, days)


pending = st.session_state.pop("pending_trip_settings", None)
if pending:
    pending.pop("_notice", None)
    for key, value in pending.items():
        st.session_state[key] = value

if st.session_state.get("workspace") == "Home dashboard":
    st.session_state["workspace"] = "Home"

with st.container(key="trip-nav"):
    brand, navigation, status = st.columns([1.25, 4.3, 1.25], vertical_alignment="center")
    brand.markdown('<div class="nav-brand">TripPilot</div>', unsafe_allow_html=True)
    page = navigation.radio(
        "Workspace",
        ["Home", "Trip planner", "Trip history"],
        horizontal=True,
        label_visibility="collapsed",
        key="workspace",
    )
    status.markdown('<div class="nav-status">SAMPLE ESTIMATES</div>', unsafe_allow_html=True)


def go_to_planner():
    st.session_state["trip_region"] = st.session_state.get("home_region", "Goa")
    st.session_state["workspace"] = "Trip planner"


if page == "Home":
    trips = load_trips(DB_PATH)
    home_region = st.session_state.get("home_region", "Goa")
    home_profile = profile_for(home_region)
    render_photo_gallery(
        [{
            "query": home_profile["cover_query"],
            "region": home_region,
            "title": "Less planning. More discovering.",
            "description": "Turn your budget, available days and travel style into a thoughtful trip plan you can actually use.",
            "eyebrow": "TRIPPILOT · YOUR PERSONAL TRAVEL PLANNER",
            "hero": True,
        }],
        columns=1,
        height=440,
        gallery_id="homehero",
    )
    destination_col, action_col = st.columns([2, 1], vertical_alignment="bottom")
    home_region = destination_col.selectbox(
        "Where would you like to go?",
        regions,
        index=regions.index(home_region) if home_region in regions else 0,
        key="home_region",
    )
    action_col.button("Build my trip →", type="primary", on_click=go_to_planner, use_container_width=True)

    ui_section("Popular destinations", "Photo-led inspiration from the local sample catalogue.")
    popular_cards = []
    for region in [name for name in POPULAR_DESTINATIONS if name in regions]:
        profile = profile_for(region)
        _, ranked = recommend(
            places[places.region == region],
            ["Nature", "Sightseeing"],
            max_stops=1,
        )
        popular_cards.append({
            "query": profile["cover_query"],
            "region": region,
            "title": region,
            "description": profile["description"],
            "score": f"top utility {ranked[0]['score']:.0f}" if ranked else "",
            "meta": [profile["days"], f"{profile['budget']} · sample estimate"],
        })
    if popular_cards:
        render_photo_gallery(popular_cards, columns=3, gallery_id="popular")

    ui_section("Recommended experiences", "Sample attractions selected from destination profiles.")
    experience_cards = []
    for region in [home_region, "Coorg", "Manali"]:
        if region not in regions:
            continue
        profile = profile_for(region)
        known_names = set(places.loc[places.region == region, "name"])
        attractions = [name for name in profile["featured"] if name in known_names]
        experience_cards.extend(destination_cards(region, places, attractions[:2]))
    if experience_cards:
        render_photo_gallery(experience_cards, columns=3, gallery_id="experiences")

    stat_row([
        (str(len(places)), "Sample places"),
        (str(places.region.nunique()), "Regions"),
        (str(len(trips)), "Saved trips"),
    ])
    ui_section("A planning agent, not a booking site")
    st.write(
        "TripPilot reads your trip goals, ranks suitable sample activities, checks budget and available time, "
        "orders visits on a distance graph, and replans whenever you change an input."
    )
    st.markdown(
        '<div class="sample-note">All destination, cost, travel and duration values are sample estimates. '
        "Confirm current details independently before travelling.</div>",
        unsafe_allow_html=True,
    )
    left, right = st.columns([1.1, .9])
    with left:
        st.markdown("#### How the agent works")
        st.markdown(
            "1. **Perceive** your origin, region, budget, days, and interests.\n"
            "2. **Decide** by filtering constraints and scoring preference fit.\n"
            "3. **Plan** by scheduling a day-wise itinerary and route order.\n"
            "4. **Replan** immediately when trip inputs change."
        )
    with right:
        st.markdown("#### Included sample regions")
        st.dataframe(
            places.groupby("region").agg(Places=("name", "count"), Categories=("category", "nunique"))
            .reset_index(),
            hide_index=True,
            width="stretch",
        )

elif page == "Trip planner":
    ui_section("Trip planner", "Configure a trip, then review the agent's current plan.")
    st.session_state.setdefault("trip_origin", "Bengaluru city centre")
    st.session_state.setdefault("trip_days", 2)
    st.session_state.setdefault("trip_budget", 12000)
    st.session_state.setdefault("trip_travellers", 1)
    st.session_state.setdefault("trip_style", "Budget")
    st.session_state.setdefault("trip_preferences", ["Nature", "Sightseeing"])
    with st.expander("Trip settings", expanded=True):
        col1, col2, col3 = st.columns(3)
        origin = col1.text_input("Starting location", key="trip_origin")
        default_region = st.session_state.get("trip_region", "Goa")
        region = col2.selectbox(
            "Destination region",
            regions,
            index=regions.index(default_region) if default_region in regions else 0,
            key="trip_region",
        )
        days = col3.slider("Trip duration (days)", 1, 7, key="trip_days")
        col4, col5 = st.columns([1, 2])
        budget = col4.number_input(
            "Total group budget (₹)",
            min_value=1000,
            max_value=200000,
            step=500,
            key="trip_budget",
        )
        travel_style = col5.selectbox(
            "Travel style",
            ["Budget", "Standard", "Luxury"],
            key="trip_style",
        )
        travellers_col, preference_col = st.columns([1, 2])
        travellers = travellers_col.number_input(
            "Number of travellers",
            min_value=1,
            max_value=20,
            step=1,
            key="trip_travellers",
        )
        preferences = preference_col.multiselect(
            "What do you enjoy?",
            PREFERENCES,
            key="trip_preferences",
        )
        st.caption(
            "Recommendations, budget and itinerary update when settings change. Transit, stay, meals, "
            "activities and route distances are sample estimates, not live quotes."
        )
        transport_tips = {
            "Budget": "Prefer city buses, metro where available, and shared autos; fares are sample estimates.",
            "Standard": "Mix public transport with point-to-point taxis where useful; check local availability.",
            "Luxury": "Consider private transfers; TripPilot does not verify operators or current prices.",
        }
        st.caption(f"Local transport idea · {transport_tips[travel_style]}")

    profile = profile_for(region)
    destination_places = places[places.region == region].copy()
    interests = set(preferences)
    destination_places["_fit"] = destination_places["preferences"].map(lambda tags: len(interests.intersection(tags)))
    destination_places = destination_places.sort_values(
        ["_fit", "activity_cost", "name"], ascending=[False, True, True]
    )
    discovery_limit = min(len(destination_places), max(2, days * 2))
    discovery_names = destination_places.head(discovery_limit)["name"].tolist()
    overview_cards = destination_cards(region, places, discovery_names)
    with st.expander(f"Discover {region}", expanded=False):
        st.write(profile["description"])
        if overview_cards:
            render_photo_gallery(
                overview_cards,
                columns=min(3, len(overview_cards)),
                gallery_id="discovery" + region,
            )
        else:
            render_photo_gallery(
                [{
                    "query": profile["cover_query"],
                    "region": region,
                    "title": region,
                    "description": profile["description"],
                    "meta": [profile["days"], f"{profile['budget']} · sample estimate"],
                }],
                columns=1,
                height=440,
                gallery_id="discovery" + region,
            )
        st.caption(
            f"Showing {len(overview_cards)} discovery ideas · suggested duration {profile['days']} · "
            f"typical budget {profile['budget']} (sample estimate). Wikimedia Commons photos use "
            "attribution and show a fallback when unavailable."
        )

    st.session_state.current_inputs = {
        "origin": origin,
        "region": region,
        "days": days,
        "budget": budget,
        "preferences": preferences,
        "travellers": travellers,
        "travel_style": travel_style,
    }
    plan = plan_trip(
        places,
        region,
        preferences,
        budget,
        days,
        origin,
        travellers=travellers,
        travel_style=travel_style,
        max_hours_per_day=st.session_state.get("trip_pace_hours", 7.0),
    )
    st.session_state.current_plan = plan

    itinerary_df = pd.DataFrame(plan["itinerary"])
    recs = pd.DataFrame(plan["ranked_candidates"])
    ui_section("Agent console")
    console = st.container(key="planner-console")
    agent_col, itinerary_col, assistant_col = console.columns([.72, 1.5, 1], gap="medium")

    with agent_col:
        with st.container(border=True):
            top_candidate = plan["ranked_candidates"][0] if plan["ranked_candidates"] else None
            top_detail = (
                f"{top_candidate['name']} · utility {top_candidate['score']:.1f}"
                if top_candidate else "No ranked destinations"
            )
            total_stops = len(plan["itinerary"])
            used_days = len({item["day"] for item in plan["itinerary"]})
            agent_panel([
                ("Perceived", f"{origin} → {region} · {days} days · ₹{budget:,.0f}", "done"),
                ("Decided", top_detail, "done" if top_candidate else "pending"),
                ("Planned", f"{total_stops} stops across {used_days} days", "done" if total_stops else "pending"),
                ("Replanning", "Auto-updates from current trip settings", "active"),
            ])

    with itinerary_col:
        day_counts = {
            int(day): int((itinerary_df.day == day).sum())
            for day in itinerary_df.day.unique()
        } if not itinerary_df.empty else {}
        available_days = list(range(1, days + 1))
        if st.session_state.get("selected_day") not in available_days:
            st.session_state["selected_day"] = 1
        with st.container(key="day-tabs"):
            selected_day = st.radio(
                "Itinerary day",
                available_days,
                horizontal=True,
                index=available_days.index(st.session_state.get("selected_day", 1)),
                format_func=lambda value: f"Day {value} · {day_counts.get(value, 0)} stops",
                key="selected_day",
                label_visibility="collapsed",
            )
        day_rows = itinerary_df[itinerary_df.day == selected_day] if not itinerary_df.empty else itinerary_df
        if not day_rows.empty:
            total_minutes = int(round(float(day_rows.hours.sum()) * 60))
            travel_minutes = int(day_rows.travel_minutes.sum())
            duration_text = f"{total_minutes // 60}h {total_minutes % 60:02d}m"
            st.markdown(
                f'<div class="day-heading"><h2>Day {selected_day}</h2><span>'
                f'{len(day_rows)} stops, {duration_text}, {travel_minutes} min travel · sample estimate</span></div>',
                unsafe_allow_html=True,
            )
            itinerary_cards = []
            for position, row in enumerate(day_rows.itertuples(index=False), start=1):
                record = places[(places.region == region) & (places.name == row.name)].iloc[0]
                itinerary_cards.append({
                    "itinerary": True,
                    "order": position,
                    "query": row.name,
                    "region": region,
                    "title": row.name,
                    "description": f"{record.description} · {row.reason}",
                    "meta": [
                        row.daypart,
                        f"{row.hours:g}h duration",
                        f"₹{row.cost:,.0f} entry · sample estimate",
                        f"{row.travel_minutes} min travel · sample estimate",
                    ],
                })
            render_photo_gallery(
                itinerary_cards,
                columns=1,
                height=max(360, 320 * len(itinerary_cards) + 40),
                gallery_id=f"itinerary{region}{selected_day}",
            )
        else:
            st.markdown(
                f'<div class="day-heading"><h2>Day {selected_day}</h2><span>0 stops</span></div>',
                unsafe_allow_html=True,
            )
            st.info("No stops fit this day's current time and budget constraints.")

        excluded = plan["excluded"]
        excluded_summary = (
            " · ".join(f"{item['name']} ({item['reason']})" for item in excluded)
            if excluded else "No additional candidates were excluded by the current time or activity budget."
        )
        route_note(excluded_summary)

    with assistant_col:
        with st.container(border=True):
            st.markdown('<div class="tp-panel-title">Trip assistant</div>', unsafe_allow_html=True)
            st.caption("Local intent handler · supported requests update settings and replan; no generative chatbot.")
            if "assistant_messages" not in st.session_state:
                st.session_state["assistant_messages"] = [{
                    "role": "agent",
                    "text": "I can apply supported changes such as a lower budget, more adventure, or a lighter pace.",
                }]
            thread = "".join(
                chat_bubble(message["role"], message["text"])
                for message in st.session_state["assistant_messages"]
            )
            st.markdown(f'<div class="chat-thread">{thread}</div>', unsafe_allow_html=True)
            with st.form("trip_assistant_form", clear_on_submit=True):
                assistant_request = st.text_input(
                    "Ask for a change",
                    placeholder="Ask for a change...",
                    label_visibility="collapsed",
                )
                assistant_submit = st.form_submit_button("Update my plan", type="primary")
            if assistant_submit:
                intent = interpret_request(
                    assistant_request,
                    budget=budget,
                    days=days,
                    travel_style=travel_style,
                    preferences=preferences,
                )
                st.session_state["assistant_messages"].extend([
                    {"role": "user", "text": assistant_request or "Update my plan"},
                    {"role": "agent", "text": intent["message"]},
                ])
                st.session_state["pending_trip_settings"] = {
                    "trip_budget": intent["budget"],
                    "trip_days": intent["days"],
                    "trip_style": intent["travel_style"],
                    "trip_preferences": intent["preferences"],
                    "trip_pace_hours": intent["max_hours_per_day"],
                    "_notice": intent["message"],
                }
                st.rerun()

    ui_section(
        "Ranked recommendations",
        "Utility scores, matched interests and selection rationale; any listed costs are sample estimates.",
    )
    if not recs.empty:
        st.dataframe(
            recs.rename(columns={
                "name": "Place",
                "score": "Utility score",
                "matched": "Matched interests",
                "reason": "Why it fits",
            }),
            hide_index=True,
            width="stretch",
        )

    with st.expander("Daily itinerary tables", expanded=False):
        if not itinerary_df.empty:
            for day_number in sorted(itinerary_df.day.unique()):
                st.markdown(f"**Day {int(day_number)}**")
                st.dataframe(
                    itinerary_df.loc[itinerary_df.day == day_number, [
                        "name", "daypart", "hours", "travel_minutes", "cost", "reason",
                    ]].rename(columns={
                        "name": "Stop",
                        "daypart": "Visit time",
                        "hours": "Duration (hours)",
                        "travel_minutes": "Travel from prior (minutes)",
                        "cost": "Entry (₹, sample estimate)",
                        "reason": "Selection reason",
                    }),
                    hide_index=True,
                    width="stretch",
                )
        else:
            st.info("No itinerary rows are available for the current constraints.")

    ui_section("Trip expense tracker")
    st.caption("Session-only expenses; entries remain in this browser session and are not sent to a payment service.")
    expense_trip_key = (origin, region)
    if st.session_state.get("expense_trip_key") != expense_trip_key:
        st.session_state["expense_trip_key"] = expense_trip_key
        st.session_state["actual_trip_expenses"] = []
    if "actual_trip_expenses" not in st.session_state:
        st.session_state["actual_trip_expenses"] = []
    with st.form("expense_tracker_form"):
        expense_col1, expense_col2, expense_col3 = st.columns([1, 1, 2])
        expense_category = expense_col1.selectbox(
            "Expense category",
            list(plan["budget_breakdown"]["categories"]),
            key="expense_category",
        )
        expense_amount = expense_col2.number_input(
            "Amount paid (₹)",
            min_value=0,
            max_value=200000,
            value=0,
            step=100,
            key="expense_amount",
        )
        expense_note = expense_col3.text_input(
            "Note",
            placeholder="e.g. lunch near the fort",
            key="expense_note",
        )
        add_expense = st.form_submit_button("Add expense")
    if add_expense and expense_amount > 0:
        st.session_state["actual_trip_expenses"].append({
            "Category": expense_category,
            "Amount (₹)": expense_amount,
            "Note": expense_note,
        })
    expenses = st.session_state["actual_trip_expenses"]
    if expenses:
        expense_df = pd.DataFrame(expenses)
        actual_total = float(expense_df["Amount (₹)"].sum())
        e1, e2, e3 = st.columns(3)
        e1.metric("Tracked spending", f"₹{actual_total:,.0f}")
        e2.metric("Budget remaining", f"₹{budget - actual_total:,.0f}")
        e3.metric("Planned estimate", f"₹{plan['total_cost']:,.0f}")
        st.dataframe(expense_df, hide_index=True, width="stretch")
        remove_cols = st.columns(min(len(expenses), 4))
        for expense_index in range(len(expenses)):
            if remove_cols[expense_index % len(remove_cols)].button(
                f"Remove #{expense_index + 1}",
                key=f"remove_expense_{expense_index}",
            ):
                st.session_state["actual_trip_expenses"].pop(expense_index)
                st.rerun()
    else:
        st.info("No actual expenses logged yet.")

    ui_section("Budget breakdown", "Illustrative allocations for the current trip.")
    budget_df = pd.DataFrame([
        {"Category": category, "Estimated allocation (₹)": amount}
        for category, amount in plan["budget_breakdown"]["categories"].items()
    ])
    budget_col, budget_chart_col = st.columns([.9, 1.1])
    with budget_col:
        with st.container(border=True):
            budget_summary(
                plan["remaining"],
                budget,
                plan["budget_breakdown"]["categories"],
            )
            st.dataframe(budget_df, hide_index=True, width="stretch")
        st.metric("Estimated total · sample estimate", f"₹{plan['total_cost']:,.0f}")
        m1, m2 = st.columns(2)
        m1.metric("Daily group limit", f"₹{plan['budget_breakdown']['daily_limit']:,.0f}")
        m2.metric("Per traveller", f"₹{plan['budget_breakdown']['per_person']:,.0f}")
    with budget_chart_col:
        pie_data = budget_df[budget_df["Estimated allocation (₹)"] > 0]
        budget_fig = px.pie(
            pie_data,
            names="Category",
            values="Estimated allocation (₹)",
            hole=.55,
            color_discrete_sequence=["#E0243F", "#9AA3B2", "#F2F4F7", "#8E1A2B", "#5B6472"],
        )
        budget_fig = style_plotly(budget_fig)
        budget_fig.update_layout(font_family="JetBrains Mono, monospace", legend_title_text="")
        st.plotly_chart(budget_fig, width="stretch")
    if plan["budget_warning"]:
        st.warning(
            "Your fixed trip essentials exceed this budget. Choose a lower-cost travel style, reduce "
            "travellers or trip length, or increase the budget. This is a sample estimate, not a quote."
        )

    ui_section("Route optimisation", "Suggested stop order and illustrative distances.")
    st.caption(
        f"Approximately {plan['route_km']:.1f} km between stops (sample estimate using straight-line "
        "distance × road factor); origin-to-first-stop travel is not included."
    )
    if plan["route_order"]:
        route_df = itinerary_df.merge(
            places[["name", "latitude", "longitude"]],
            on="name",
            how="left",
        )
        map_col, list_col = st.columns([2, 1])
        with map_col:
            route_map = go.Figure()
            for day_number in sorted(route_df.day.unique()):
                day_route = route_df[route_df.day == day_number]
                dashed_latitudes, dashed_longitudes = [], []
                coordinates = list(zip(day_route.latitude, day_route.longitude))
                for (start_lat, start_lon), (end_lat, end_lon) in zip(coordinates, coordinates[1:]):
                    for dash_start in range(0, 8, 2):
                        start_fraction = dash_start / 8
                        end_fraction = (dash_start + 1) / 8
                        dashed_latitudes.extend([
                            start_lat + (end_lat - start_lat) * start_fraction,
                            start_lat + (end_lat - start_lat) * end_fraction,
                            None,
                        ])
                        dashed_longitudes.extend([
                            start_lon + (end_lon - start_lon) * start_fraction,
                            start_lon + (end_lon - start_lon) * end_fraction,
                            None,
                        ])
                route_map.add_trace(go.Scattermap(
                    lat=day_route.latitude,
                    lon=day_route.longitude,
                    mode="lines",
                    name=f"Day {int(day_number)} route glow",
                    line={"width": 10, "color": "rgba(224,36,63,0.55)"},
                    hoverinfo="skip",
                    showlegend=False,
                ))
                route_map.add_trace(go.Scattermap(
                    lat=dashed_latitudes,
                    lon=dashed_longitudes,
                    mode="lines",
                    name=f"Day {int(day_number)} dashed route",
                    line={"width": 3, "color": "#E0243F"},
                    hoverinfo="skip",
                    showlegend=False,
                ))
            route_map.add_trace(go.Scattermap(
                lat=route_df.latitude,
                lon=route_df.longitude,
                mode="markers+text",
                text=[str(index) for index in range(1, len(route_df) + 1)],
                textposition="middle center",
                textfont={"color": "#FFFFFF", "size": 12, "family": "JetBrains Mono"},
                marker={"size": 29, "color": "#E0243F"},
                hovertext=route_df.name,
                hoverinfo="text",
                name="Suggested stop order",
            ))
            center = {
                "lat": float(route_df.latitude.mean()),
                "lon": float(route_df.longitude.mean()),
            }
            route_map.update_layout(
                map={"style": "carto-darkmatter", "center": center, "zoom": 10},
                height=440,
                margin={"l": 0, "r": 0, "t": 0, "b": 0},
                paper_bgcolor="rgba(0,0,0,0)",
                font={"color": "#F2F4F7", "family": "Inter"},
                showlegend=False,
            )
            st.plotly_chart(route_map, width="stretch")
            st.caption("Dark map tiles require an internet connection. The route chart below is the offline fallback.")
        with list_col:
            stops_html = "".join(
                f"<li><b>{index}. {html.escape(str(row.name))}</b> · Day {int(row.day)} · "
                f"{int(row.travel_minutes)} min from prior</li>"
                for index, row in enumerate(route_df.itertuples(index=False), start=1)
            )
            st.markdown(
                f'<div class="sample-note"><b>Suggested stop order</b><ol>{stops_html}</ol></div>',
                unsafe_allow_html=True,
            )
            st.markdown("**Route chart fallback**")
            route_fig = px.line(
                route_df,
                x="longitude",
                y="latitude",
                text="name",
                markers=True,
                height=300,
                title="Approximate route order",
            )
            route_fig.update_traces(
                textposition="top center",
                line_color="#E0243F",
                marker_color="#E0243F",
            )
            route_fig = style_plotly(route_fig)
            route_fig.update_layout(xaxis_title="Longitude", yaxis_title="Latitude")
            st.plotly_chart(route_fig, width="stretch")
    else:
        st.info("No route is available until at least one stop fits the current constraints.")

    ui_section("Live places and weather", "Optional public data; results can be incomplete or unavailable.")
    st.caption("OpenStreetMap places and Open-Meteo forecasts are fetched on demand. Costs and route times remain sample estimates.")
    place_coords = destination_places[["latitude", "longitude"]].mean()
    map_col, weather_col = st.columns([1.35, .65])
    current_coordinates = (round(float(place_coords.latitude), 4), round(float(place_coords.longitude), 4))
    with map_col:
        load_live = st.button("Load nearby live places", key="load_live_places")
        if load_live:
            st.session_state["live_places_result"] = {
                "coordinates": current_coordinates,
                "data": cached_live_places(*current_coordinates),
            }
        stored_live = st.session_state.get("live_places_result", {})
        live_result = stored_live.get("data") if stored_live.get("coordinates") == current_coordinates else None
        live_points = live_result.get("points", []) if live_result else []
        if live_points:
            live_df = pd.DataFrame([{
                "name": point["name"],
                "kind": point["kind"].title(),
                "latitude": point["latitude"],
                "longitude": point["longitude"],
            } for point in live_points])
            live_map = px.scatter_map(
                live_df,
                lat="latitude",
                lon="longitude",
                color="kind",
                hover_name="name",
                zoom=11,
                center={"lat": current_coordinates[0], "lon": current_coordinates[1]},
                height=420,
                map_style="carto-darkmatter",
            )
            live_map = style_plotly(live_map)
            st.plotly_chart(live_map, width="stretch")
            st.caption(f"{len(live_points)} named places loaded · © OpenStreetMap contributors")
            stays = [item for item in live_points if item["kind"] == "stay"]
            food = [item for item in live_points if item["kind"] == "food"]
            nightly_sample = STYLE_RATES[travel_style]["room_per_night"]
            meal_sample = STYLE_RATES[travel_style]["food_per_person_day"] / 3
            for title, records in (("Nearby stays", stays[:5]), ("Nearby food", food[:5])):
                with st.expander(f"{title} · {len(records)} shown"):
                    if records:
                        for place_index, item in enumerate(records):
                            if item["kind"] == "stay":
                                detail = (
                                    f"Room sample estimate: ₹{nightly_sample:,}/night; not a live quote"
                                )
                            else:
                                detail = (
                                    f"Meal sample estimate: ₹{meal_sample:,.0f}/person; "
                                    "actual menu prices unavailable"
                                )
                            rating = f" · OSM stars: {item['stars']}" if item.get("stars") else ""
                            st.markdown(
                                f"**{item['name']}**{rating}  \n"
                                f"{item['address'] or 'Address not listed'}  \n{detail}"
                            )
                            if item.get("cuisine"):
                                st.caption(f"Cuisine tag: {item['cuisine']}")
                            if (item.get("website") or "").startswith(("https://", "http://")):
                                st.link_button(
                                    "Open listed website",
                                    item["website"],
                                    key=f"osm_{item['kind']}_{place_index}_{region}",
                                )
                    else:
                        st.write("No named places of this type were returned by the live data source.")
        elif live_result and live_result.get("error"):
            st.warning("OpenStreetMap lookup is unavailable right now. Your sample itinerary remains available.")
        else:
            st.info("Load nearby places to view public OpenStreetMap results.")

    with weather_col:
        if st.button("Check 7-day forecast", key="load_weather"):
            st.session_state["weather_result"] = {
                "coordinates": current_coordinates,
                "data": cached_weather(*current_coordinates, days),
            }
        stored_weather = st.session_state.get("weather_result", {})
        weather_result = (
            stored_weather.get("data")
            if stored_weather.get("coordinates") == current_coordinates
            else None
        )
        if weather_result:
            if weather_result.get("error"):
                st.warning("Forecast unavailable. Check your connection and try again.")
            else:
                weather_data = weather_result["data"]
                current = weather_data.get("current", {})
                st.metric(
                    "Current temperature",
                    f"{current.get('temperature_2m', '—')} °C",
                    delta=f"Feels like {current.get('apparent_temperature', '—')} °C",
                )
                daily = weather_data.get("daily", {})
                weather_df = pd.DataFrame({
                    "Date": daily.get("time", []),
                    "High °C": daily.get("temperature_2m_max", []),
                    "Rain chance %": daily.get("precipitation_probability_max", []),
                })
                if not weather_df.empty:
                    st.dataframe(weather_df, hide_index=True, width="stretch")
                st.caption("Forecast: Open-Meteo · CC BY 4.0")
        else:
            st.write("On-demand forecast for the selected destination.")

    ui_section("Agent decision centre")
    st.info(plan["agent_summary"])
    with st.expander("Constraints, warnings and excluded candidates"):
        st.write(f"Perceived input state: {plan['perceived_state']}")
        st.write(
            f"Hard checks: selected destination region, sightseeing hours "
            f"({st.session_state.get('trip_pace_hours', 7)}/day), and the activity budget "
            "after daily travel/food allowances."
        )
        if plan["warnings"]:
            for warning in plan["warnings"]:
                st.warning(warning)
        if plan["excluded"]:
            st.write("Candidates omitted by time or budget constraints:")
            st.dataframe(pd.DataFrame(plan["excluded"]), hide_index=True, width="stretch")

    if st.button("Save this plan to trip history", type="primary"):
        inputs = st.session_state.current_inputs
        trip_id = save_trip(
            DB_PATH,
            inputs["origin"],
            inputs["region"],
            inputs["budget"],
            inputs["days"],
            inputs["preferences"],
            plan,
            inputs["travellers"],
            inputs["travel_style"],
        )
        st.success(f"Saved trip #{trip_id}.")

    export_data = {
        "trip": st.session_state.current_inputs,
        "agent_summary": plan["agent_summary"],
        "budget_breakdown": plan["budget_breakdown"],
        "itinerary": plan["itinerary"],
        "route_order": plan["route_order"],
        "sample_data_note": "Costs, durations and route distances are sample estimates.",
    }
    download_csv = itinerary_df.to_csv(index=False).encode("utf-8")
    export_col1, export_col2 = st.columns(2)
    export_col1.download_button(
        "Download itinerary CSV",
        data=download_csv,
        file_name=f"trippilot_{region.lower()}_plan.csv",
        mime="text/csv",
    )
    export_col2.download_button(
        "Share trip plan JSON",
        data=json.dumps(export_data, indent=2),
        file_name=f"trippilot_{region.lower()}_plan.json",
        mime="application/json",
    )

else:
    ui_section("Trip history", "Saved sample itineraries from the local SQLite database.")
    trips = load_trips(DB_PATH)
    if not trips:
        st.info("No saved trips yet. Generate and save a plan in Trip planner.")
    else:
        records = []
        for trip in trips:
            saved_plan = json.loads(trip["plan_json"])
            records.append({
                "Trip": f"#{trip['id']}",
                "Created": trip["created_at"],
                "Origin": trip["origin"],
                "Destination": trip["region"],
                "Days": trip["days"],
                "Travellers": trip.get("travellers", 1),
                "Style": trip.get("travel_style", "Budget"),
                "Budget (₹)": trip["budget"],
                "Estimated total (₹)": saved_plan["total_cost"],
            })
            boarding_pass(
                trip["origin"],
                trip["region"],
                trip.get("travellers", 1),
                trip["days"],
                trip.get("travel_style", "Budget"),
                trip["budget"],
                saved_plan.get("itinerary", []),
            )
        st.markdown("**Saved trips table**")
        st.dataframe(pd.DataFrame(records), hide_index=True, width="stretch")
        selection = st.selectbox(
            "Inspect a saved plan",
            [trip["id"] for trip in trips],
            format_func=lambda value: f"Trip #{value}",
        )
        chosen = next(trip for trip in trips if trip["id"] == selection)
        saved = json.loads(chosen["plan_json"])
        ui_section("Saved agent summary")
        st.write(saved["agent_summary"])
        ui_section("Saved itinerary")
        saved_itinerary = pd.DataFrame(saved.get("itinerary", []))
        if not saved_itinerary.empty:
            st.dataframe(saved_itinerary, hide_index=True, width="stretch")
        else:
            st.info("This saved plan has no scheduled stops.")
