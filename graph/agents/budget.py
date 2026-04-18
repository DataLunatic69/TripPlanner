"""Budget Optimization Agent — estimates costs and validates affordability."""

from __future__ import annotations

from langchain_core.messages import AIMessage

from ..llm import reasoning_llm
from ..states import TripState
from ..tools import convert_currency
from ._utils import run_json, safe_tool

_SYSTEM = """You are the Budget Optimization Agent.
Given trip constraints and a chosen destination, estimate a realistic per-category
budget. Be honest about whether the user's stated budget is sufficient.

Return STRICT JSON:
{
  "currency": string,                    // same as user's budget_currency
  "total_estimate": number,              // sum of categories
  "breakdown": {
    "flights": number,
    "accommodation": number,
    "food": number,
    "local_transport": number,
    "activities": number,
    "misc": number
  },
  "per_day_estimate": number,
  "affordable": boolean,                 // true if total_estimate <= user budget OR user had no budget
  "cost_saving_tips": [string],          // 3-5 concrete tips
  "notes": string
}
JSON only. Be numerically concrete; no ranges like '50-100'."""


def budget_node(state: TripState) -> dict:
    constraints = state.get("constraints", {}) or {}
    chosen = state.get("chosen_destination")
    currency = (constraints.get("budget_currency") or "INR").upper()

    # Quick FX sanity check so the LLM knows USD->local ratios (optional context).
    fx_sample = safe_tool(convert_currency, amount=100.0, from_currency="USD", to_currency=currency)

    user_ctx = (
        f"Constraints: {constraints}\n"
        f"Chosen destination: {chosen}\n"
        f"USD→{currency} sample: {fx_sample}"
    )

    duration = constraints.get("duration_days") or 3
    travelers = constraints.get("travelers") or 1
    fallback_total = 15000 * duration * travelers if currency == "INR" else 200 * duration * travelers
    fallback = {
        "currency": currency,
        "total_estimate": fallback_total,
        "breakdown": {
            "flights": fallback_total * 0.3,
            "accommodation": fallback_total * 0.3,
            "food": fallback_total * 0.15,
            "local_transport": fallback_total * 0.1,
            "activities": fallback_total * 0.1,
            "misc": fallback_total * 0.05,
        },
        "per_day_estimate": fallback_total / max(duration, 1),
        "affordable": constraints.get("budget_amount") is None
        or fallback_total <= (constraints.get("budget_amount") or 0),
        "cost_saving_tips": [
            "Book flights 4-6 weeks in advance",
            "Prefer homestays over hotels for local experience + lower cost",
            "Use public transport or shared rides for intra-city travel",
        ],
        "notes": "Rough estimate — refine once bookings are pulled.",
    }
    parsed = run_json(reasoning_llm(), _SYSTEM, user_ctx, fallback=fallback)

    return {
        "budget_breakdown": {
            "currency": parsed.get("currency", currency),
            "total_estimate": parsed.get("total_estimate"),
            "breakdown": parsed.get("breakdown"),
            "per_day_estimate": parsed.get("per_day_estimate"),
            "cost_saving_tips": parsed.get("cost_saving_tips", []),
        },
        "affordable": bool(parsed.get("affordable", True)),
        "budget_notes": parsed.get("notes", ""),
        "messages": [
            AIMessage(
                content=f"[Budget] total ~{parsed.get('total_estimate')} {currency}, "
                f"affordable={parsed.get('affordable')}"
            )
        ],
    }
