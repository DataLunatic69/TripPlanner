"""LangGraph workflow wiring the six specialised agents per the problem statement:

User → Planner → Destination → Budget → Itinerary → Booking → LocalExperience → Final
"""

from __future__ import annotations

from functools import lru_cache

from langgraph.graph import END, START, StateGraph

from .agents import (
    booking_node,
    budget_node,
    destination_node,
    finalizer_node,
    itinerary_node,
    local_experience_node,
    planner_node,
)
from .states import TripState


def _build_graph() -> StateGraph:
    g = StateGraph(TripState)

    g.add_node("planner", planner_node)
    g.add_node("destination", destination_node)
    g.add_node("budget", budget_node)
    g.add_node("itinerary", itinerary_node)
    g.add_node("booking", booking_node)
    g.add_node("local_experience", local_experience_node)
    g.add_node("finalizer", finalizer_node)

    g.add_edge(START, "planner")
    g.add_edge("planner", "destination")
    g.add_edge("destination", "budget")
    g.add_edge("budget", "itinerary")
    g.add_edge("itinerary", "booking")
    g.add_edge("booking", "local_experience")
    g.add_edge("local_experience", "finalizer")
    g.add_edge("finalizer", END)

    return g


@lru_cache(maxsize=1)
def get_workflow():
    """Return a compiled graph (cached for the lifetime of the process)."""
    return _build_graph().compile()


def run_trip(user_request: str) -> dict:
    """Blocking convenience wrapper used by FastAPI."""
    workflow = get_workflow()
    return workflow.invoke({"user_request": user_request, "messages": [], "errors": []})
