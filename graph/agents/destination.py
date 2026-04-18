"""Destination Research Agent — suggests destinations and attractions."""

from __future__ import annotations

from langchain_core.messages import AIMessage

from ..llm import fast_llm
from ..states import TripState
from ..tools import search_places, web_search
from ._utils import run_json, safe_tool

_SYSTEM = """You are the Destination Research Agent.
Given user constraints and live research snippets, either:
  (a) confirm the user's stated destination and list its top attractions, OR
  (b) if the user did NOT name a destination, suggest 3 matching the interests/budget.

Return STRICT JSON:
{
  "chosen_destination": string,          // final pick
  "destinations": [                       // 1-3 entries; first is chosen
    {
      "name": string,
      "country": string,
      "why": string,                      // why it matches
      "top_attractions": [string]         // 3-6 items
    }
  ]
}
JSON only."""


def destination_node(state: TripState) -> dict:
    constraints = state.get("constraints", {})
    hint = constraints.get("destination_hint")
    interests = ", ".join(constraints.get("interests", []) or []) or "general tourism"

    # Live research — broaden query when no destination is named
    search_q = (
        f"top things to do in {hint}" if hint else f"best travel destinations for {interests}"
    )
    places = safe_tool(search_places, query=search_q)
    web = safe_tool(web_search, query=search_q, max_results=4)

    user_ctx = (
        f"Constraints: {constraints}\n"
        f"Google Maps places: {places}\n"
        f"Web search snippets: {web}"
    )

    fallback = {
        "chosen_destination": hint or "To be determined",
        "destinations": [
            {
                "name": hint or "Suggested destination",
                "country": "",
                "why": "Matches user interests.",
                "top_attractions": [p.get("name") for p in (places or []) if isinstance(p, dict)][:5],
            }
        ],
    }
    parsed = run_json(fast_llm(), _SYSTEM, user_ctx, fallback=fallback)
    chosen = parsed.get("chosen_destination") or fallback["chosen_destination"]
    destinations = parsed.get("destinations") or fallback["destinations"]

    return {
        "chosen_destination": chosen,
        "destinations": destinations,
        "messages": [AIMessage(content=f"[Destination] chose: {chosen}")],
    }
