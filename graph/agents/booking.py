"""Booking Assistant Agent — suggests flights, hotels, and transport."""

from __future__ import annotations

from langchain_core.messages import AIMessage

from ..llm import fast_llm
from ..states import TripState
from ..tools import search_flights, search_places, web_search
from ._utils import run_json, safe_tool

_SYSTEM = """You are the Booking Assistant Agent.
Using live data, suggest concrete options for:
  - flights (if origin + destination airports are known)
  - hotels / stays (mix of budget and mid-range)
  - local transport (airport transfer, intra-city)

Return STRICT JSON:
{
  "flights": [
    {"airline": string, "flight_number": string,
     "from": string, "to": string,
     "departure": string, "arrival": string,
     "status": string, "notes": string}
  ],
  "hotels": [
    {"name": string, "area": string, "rating": number | null, "why": string}
  ],
  "local_transport": [
    {"option": string, "use_case": string, "estimated_cost": string}
  ],
  "booking_links": [
    {"label": string, "url": string}
  ]
}
JSON only. Keep each list to 3-5 items."""

_IATA_HINT_SYSTEM = """Return ONLY a JSON object like {"origin": "DEL", "destination": "GOI"}.
Map the given origin/destination city names to the nearest major IATA airport code.
If unknown, use null."""


def _resolve_iata(origin: str | None, dest: str | None) -> tuple[str | None, str | None]:
    if not origin and not dest:
        return None, None
    parsed = run_json(
        fast_llm(),
        _IATA_HINT_SYSTEM,
        f"origin={origin}, destination={dest}",
        fallback={"origin": None, "destination": None},
    )
    return parsed.get("origin"), parsed.get("destination")


def booking_node(state: TripState) -> dict:
    constraints = state.get("constraints", {}) or {}
    chosen = state.get("chosen_destination") or ""
    origin = constraints.get("origin")

    dep_iata, arr_iata = _resolve_iata(origin, chosen)
    flights_raw = (
        safe_tool(search_flights, dep_iata=dep_iata, arr_iata=arr_iata)
        if dep_iata and arr_iata
        else []
    )
    hotels_raw = safe_tool(search_places, query=f"best hotels in {chosen}") if chosen else []
    booking_web = safe_tool(
        web_search, query=f"best booking sites and deals for trip to {chosen}", max_results=4
    )

    user_ctx = (
        f"Constraints: {constraints}\n"
        f"Destination: {chosen}\n"
        f"Live flights: {flights_raw}\n"
        f"Hotel places: {hotels_raw}\n"
        f"Booking-site search: {booking_web}"
    )

    fallback = {
        "flights": flights_raw if isinstance(flights_raw, list) else [],
        "hotels": [
            {
                "name": h.get("name"),
                "area": h.get("address"),
                "rating": h.get("rating"),
                "why": "Well-rated on Google Maps.",
            }
            for h in (hotels_raw or [])
            if isinstance(h, dict)
        ][:5],
        "local_transport": [
            {"option": "Airport taxi / cab app", "use_case": "Arrival & departure", "estimated_cost": "moderate"},
            {"option": "Local bus / metro", "use_case": "Daily sightseeing", "estimated_cost": "low"},
        ],
        "booking_links": [
            {"label": "Booking.com", "url": f"https://www.booking.com/searchresults.html?ss={chosen}"},
            {"label": "Skyscanner", "url": "https://www.skyscanner.net/"},
            {"label": "MakeMyTrip", "url": "https://www.makemytrip.com/"},
        ],
    }
    parsed = run_json(fast_llm(), _SYSTEM, user_ctx, fallback=fallback)

    return {
        "bookings": parsed,
        "messages": [
            AIMessage(
                content=f"[Booking] flights:{len(parsed.get('flights', []))} "
                f"hotels:{len(parsed.get('hotels', []))}"
            )
        ],
    }
