from typing import Any

from langchain_core.tools import tool

from ._http import env, get_json

_PLACES_TEXT_URL = "https://maps.googleapis.com/maps/api/place/textsearch/json"
_DIRECTIONS_URL = "https://maps.googleapis.com/maps/api/directions/json"


@tool
def search_places(query: str, location: str | None = None) -> list[dict[str, Any]]:
    """Search Google Maps for places matching a query (e.g. 'top things to do in Goa').

    Returns a list of up to 8 places with name, address, rating and user_ratings_total.
    """
    params: dict[str, Any] = {"query": query, "key": env("GOOGLE_MAPS_API_KEY")}
    if location:
        params["region"] = location
    data = get_json(_PLACES_TEXT_URL, params=params)
    results = []
    for item in (data.get("results") or [])[:8]:
        results.append(
            {
                "name": item.get("name"),
                "address": item.get("formatted_address"),
                "rating": item.get("rating"),
                "user_ratings_total": item.get("user_ratings_total"),
                "types": item.get("types", [])[:3],
            }
        )
    return results


@tool
def get_directions(origin: str, destination: str, mode: str = "driving") -> dict[str, Any]:
    """Get directions between two places (mode: driving, walking, transit, bicycling).

    Returns distance, duration, and a short summary of the primary route.
    """
    params = {
        "origin": origin,
        "destination": destination,
        "mode": mode,
        "key": env("GOOGLE_MAPS_API_KEY"),
    }
    data = get_json(_DIRECTIONS_URL, params=params)
    routes = data.get("routes") or []
    if not routes:
        return {"error": "no route found", "status": data.get("status")}
    leg = routes[0]["legs"][0]
    return {
        "summary": routes[0].get("summary"),
        "distance": leg["distance"]["text"],
        "duration": leg["duration"]["text"],
        "start_address": leg.get("start_address"),
        "end_address": leg.get("end_address"),
        "mode": mode,
    }
