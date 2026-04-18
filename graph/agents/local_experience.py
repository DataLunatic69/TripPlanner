"""Local Experience Agent — food, events, hidden gems, personalization."""

from __future__ import annotations

from langchain_core.messages import AIMessage

from ..llm import fast_llm
from ..states import TripState
from ..tools import search_places, web_search
from ._utils import run_json, safe_tool

_SYSTEM = """You are the Local Experience Agent.
Recommend highly local, personalized experiences for the traveler, tailored to their
stated interests. Think like a local friend, not a travel brochure.

Return STRICT JSON:
{
  "food": [
    {"name": string, "dish_or_style": string, "why": string}
  ],
  "events": [
    {"name": string, "when": string, "why": string}
  ],
  "hidden_gems": [
    {"name": string, "why": string}
  ],
  "personal_tips": [string]
}
JSON only. 3-5 items per list."""


def local_experience_node(state: TripState) -> dict:
    constraints = state.get("constraints", {}) or {}
    chosen = state.get("chosen_destination") or ""
    interests = ", ".join(constraints.get("interests", []) or []) or "culture, food"

    food = safe_tool(search_places, query=f"best local food and restaurants in {chosen}")
    hidden = safe_tool(web_search, query=f"hidden gems and offbeat places in {chosen}", max_results=5)
    events = safe_tool(
        web_search, query=f"upcoming events and festivals in {chosen} for travelers", max_results=4
    )

    user_ctx = (
        f"Destination: {chosen}\n"
        f"Interests: {interests}\n"
        f"Food places: {food}\n"
        f"Hidden gems research: {hidden}\n"
        f"Events research: {events}"
    )

    fallback = {
        "food": [
            {"name": f.get("name"), "dish_or_style": "", "why": "Popular with locals."}
            for f in (food or [])
            if isinstance(f, dict)
        ][:5],
        "events": [],
        "hidden_gems": [],
        "personal_tips": [
            "Eat where locals queue, not where tourists photograph.",
            "Walk the oldest street in town for free context.",
        ],
    }
    parsed = run_json(fast_llm(), _SYSTEM, user_ctx, fallback=fallback)

    return {
        "local_experiences": parsed,
        "messages": [
            AIMessage(
                content=f"[LocalExperience] food:{len(parsed.get('food', []))} "
                f"gems:{len(parsed.get('hidden_gems', []))}"
            )
        ],
    }
