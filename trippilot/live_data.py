"""Small, on-demand adapters for free public travel data sources.

Live results are optional and may be unavailable. OSM data uses ODbL and must
retain attribution; weather forecasts are Open-Meteo data under CC BY 4.0.
"""
import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


USER_AGENT = "TripPilotStudentDemo/1.0"
OVERPASS_URL = os.environ.get("TRIPPILOT_OVERPASS_URL", "https://overpass-api.de/api/interpreter")


def _get_json(url, *, timeout=18, data=None):
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/x-www-form-urlencoded; charset=utf-8"
    request = Request(url, data=data, headers=headers)
    with urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def nearby_openstreetmap(latitude, longitude, radius_m=8000):
    """Fetch named attractions, stays, and food places around a user-selected trip."""
    lat, lon = float(latitude), float(longitude)
    radius = max(1000, min(int(radius_m), 15000))
    query = f"""[out:json][timeout:15];
(
  nwr(around:{radius},{lat},{lon})["tourism"~"attraction|museum|gallery"];
  nwr(around:{radius},{lat},{lon})["tourism"~"hotel|guest_house|hostel"];
  nwr(around:{radius},{lat},{lon})["amenity"~"restaurant|cafe|fast_food"];
);
out center tags;"""
    try:
        result = _get_json(OVERPASS_URL, timeout=22, data=urlencode({"data": query}).encode())
        points = []
        for element in result.get("elements", [])[:120]:
            tags = element.get("tags", {})
            if not tags.get("name"):
                continue
            center = element.get("center", {})
            point_lat = element.get("lat", center.get("lat"))
            point_lon = element.get("lon", center.get("lon"))
            if point_lat is None or point_lon is None:
                continue
            tourism, amenity = tags.get("tourism", ""), tags.get("amenity", "")
            kind = "stay" if tourism in {"hotel", "guest_house", "hostel"} else "food" if amenity in {"restaurant", "cafe", "fast_food"} else "attraction"
            points.append({
                "name": tags["name"], "kind": kind, "latitude": float(point_lat), "longitude": float(point_lon),
                "cuisine": tags.get("cuisine"), "stars": tags.get("stars"),
                "website": tags.get("website") or tags.get("contact:website"),
                "address": ", ".join(value for value in (tags.get("addr:street"), tags.get("addr:city")) if value),
                "osm_url": f"https://www.openstreetmap.org/{element['type']}/{element['id']}",
            })
        points.sort(key=lambda point: (point["kind"], point["name"].casefold()))
        return {"points": points, "error": None}
    except (HTTPError, URLError, TimeoutError, ValueError, OSError) as error:
        return {"points": [], "error": str(error)}


def weather_forecast(latitude, longitude, days=7):
    """Fetch a short Open-Meteo forecast for known catalogue coordinates."""
    query = urlencode({
        "latitude": round(float(latitude), 4), "longitude": round(float(longitude), 4),
        "current": "temperature_2m,apparent_temperature,precipitation,weather_code",
        "daily": "temperature_2m_max,precipitation_probability_max,weather_code",
        "forecast_days": max(1, min(int(days), 7)), "timezone": "auto",
    })
    try:
        result = _get_json("https://api.open-meteo.com/v1/forecast?" + query, timeout=12)
        return {"data": result, "error": None}
    except (HTTPError, URLError, TimeoutError, ValueError, OSError) as error:
        return {"data": None, "error": str(error)}
