from typing import Annotated, Any, TypedDict

from langgraph.graph.message import add_messages


class TripState(TypedDict, total=False):
    """Shared state flowing through every LangGraph node.

    Only `messages` uses a reducer — everything else is last-write-wins, which matches
    the sequential pipeline we build in workflow.py.
    """

    user_request: str

    constraints: dict[str, Any]
    task_plan: list[str]

    destinations: list[dict[str, Any]]
    chosen_destination: str

    budget_breakdown: dict[str, Any]
    affordable: bool
    budget_notes: str

    itinerary: list[dict[str, Any]]

    bookings: dict[str, Any]

    local_experiences: dict[str, Any]

    final_plan: str

    messages: Annotated[list, add_messages]
    errors: list[str]
