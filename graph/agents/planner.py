"""Planner Agent — understands user preferences, decomposes the request, coordinates."""

from __future__ import annotations

from langchain_core.messages import AIMessage

from ..llm import reasoning_llm
from ..states import TripState
from ._utils import run_json

_SYSTEM = """You are the Planner Agent in a multi-agent travel assistant.
Your job:
  1. Parse the user's free-form travel request into structured constraints.
  2. Produce an ordered task list for downstream agents.

Return STRICT JSON with this shape:
{
  "constraints": {
    "origin": string | null,
    "destination_hint": string | null,   // user-named destination or region
    "duration_days": integer | null,
    "start_date": string | null,          // ISO YYYY-MM-DD if stated
    "budget_amount": number | null,
    "budget_currency": string | null,     // 3-letter code, default INR if Indian context, else USD
    "travelers": integer | null,
    "interests": [string],                // e.g. beaches, food, adventure, culture
    "pace": "relaxed" | "balanced" | "packed" | null,
    "notes": string                        // anything else worth remembering
  },
  "task_plan": [string]                    // ordered list of sub-tasks
}
No commentary, no markdown fences — JSON only."""


def planner_node(state: TripState) -> dict:
    user_req = state.get("user_request", "")
    default = {
        "constraints": {
            "origin": None,
            "destination_hint": None,
            "duration_days": None,
            "start_date": None,
            "budget_amount": None,
            "budget_currency": "INR",
            "travelers": 1,
            "interests": [],
            "pace": "balanced",
            "notes": "",
        },
        "task_plan": [
            "Research destination options",
            "Validate budget",
            "Build itinerary",
            "Suggest bookings",
            "Recommend local experiences",
        ],
    }
    parsed = run_json(reasoning_llm(), _SYSTEM, user_req, fallback=default)
    constraints = parsed.get("constraints") or default["constraints"]
    task_plan = parsed.get("task_plan") or default["task_plan"]

    return {
        "constraints": constraints,
        "task_plan": task_plan,
        "messages": [AIMessage(content=f"[Planner] parsed constraints: {constraints}")],
    }
