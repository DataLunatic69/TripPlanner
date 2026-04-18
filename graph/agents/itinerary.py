"""Itinerary Agent — builds a day-by-day plan optimized for routes and timing."""

from __future__ import annotations

from langchain_core.messages import AIMessage

from ..llm import reasoning_llm
from ..states import TripState
from ..tools import get_weather_forecast
from ._utils import run_json, safe_tool

_SYSTEM = """You are the Itinerary Agent.
Build a realistic day-by-day schedule that respects:
  - duration_days and pace
  - top attractions provided
  - grouping by geography to minimize travel
  - weather (cluster outdoor activities on dry days where possible)

Return STRICT JSON:
{
  "itinerary": [
    {
      "day": integer,                    // 1-indexed
      "date": string | null,
      "theme": string,                   // short label
      "morning": string,
      "afternoon": string,
      "evening": string,
      "travel_notes": string             // routing / transport hints
    }
  ]
}
JSON only."""


def itinerary_node(state: TripState) -> dict:
    constraints = state.get("constraints", {}) or {}
    chosen = state.get("chosen_destination") or ""
    destinations = state.get("destinations") or []
    duration = constraints.get("duration_days") or 3

    weather = safe_tool(get_weather_forecast, city=chosen) if chosen else {}

    user_ctx = (
        f"Constraints: {constraints}\n"
        f"Destination: {chosen}\n"
        f"Top attractions: {[d.get('top_attractions') for d in destinations]}\n"
        f"Weather forecast: {weather}"
    )

    fallback = {
        "itinerary": [
            {
                "day": i + 1,
                "date": None,
                "theme": "Explore" if i > 0 else "Arrival",
                "morning": "Arrival + check-in" if i == 0 else "Sightseeing",
                "afternoon": "Local sightseeing",
                "evening": "Dinner + walk",
                "travel_notes": "Group nearby attractions together.",
            }
            for i in range(duration)
        ]
    }
    parsed = run_json(reasoning_llm(), _SYSTEM, user_ctx, fallback=fallback)
    itinerary = parsed.get("itinerary") or fallback["itinerary"]

    return {
        "itinerary": itinerary,
        "messages": [AIMessage(content=f"[Itinerary] built {len(itinerary)}-day plan")],
    }
