"""Finalizer — assembles a single human-readable travel plan from state."""

from __future__ import annotations

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from ..llm import fast_llm
from ..states import TripState

_SYSTEM = """You are a senior travel concierge. Given structured plan data, write
a polished markdown summary with sections:

# Your Trip to {destination}
- Overview (1 paragraph)
## Budget Snapshot
## Day-by-Day Itinerary
## Bookings & Logistics
## Local Experiences
## Tips & Notes

Keep it concise, concrete, and friendly. Preserve numbers exactly as given."""


def finalizer_node(state: TripState) -> dict:
    payload = {
        "user_request": state.get("user_request"),
        "constraints": state.get("constraints"),
        "chosen_destination": state.get("chosen_destination"),
        "destinations": state.get("destinations"),
        "budget": state.get("budget_breakdown"),
        "affordable": state.get("affordable"),
        "budget_notes": state.get("budget_notes"),
        "itinerary": state.get("itinerary"),
        "bookings": state.get("bookings"),
        "local_experiences": state.get("local_experiences"),
    }
    resp = fast_llm().invoke(
        [SystemMessage(content=_SYSTEM), HumanMessage(content=str(payload))]
    )
    content = resp.content if hasattr(resp, "content") else str(resp)
    final = content if isinstance(content, str) else str(content)

    return {
        "final_plan": final,
        "messages": [AIMessage(content="[Finalizer] plan ready")],
    }
