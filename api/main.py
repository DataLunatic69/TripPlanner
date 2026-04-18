"""FastAPI backend for the multi-agent travel assistant."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Allow `uvicorn api.main:app` from project root.
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

load_dotenv(ROOT / ".env")

from graph import run_trip  # noqa: E402

app = FastAPI(title="Agentic AI Travel Assistant", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class TripRequest(BaseModel):
    user_request: str = Field(..., description="Free-form travel request")


class TripResponse(BaseModel):
    chosen_destination: str | None = None
    constraints: dict[str, Any] | None = None
    destinations: list[dict[str, Any]] | None = None
    budget_breakdown: dict[str, Any] | None = None
    affordable: bool | None = None
    budget_notes: str | None = None
    itinerary: list[dict[str, Any]] | None = None
    bookings: dict[str, Any] | None = None
    local_experiences: dict[str, Any] | None = None
    final_plan: str | None = None


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/plan", response_model=TripResponse)
def plan(req: TripRequest) -> TripResponse:
    if not req.user_request.strip():
        raise HTTPException(status_code=400, detail="user_request is empty")
    try:
        result = run_trip(req.user_request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"workflow failed: {e}") from e

    # Drop LangChain message objects / extras not in the response schema
    safe = {k: v for k, v in result.items() if k in TripResponse.model_fields}
    return TripResponse(**safe)
