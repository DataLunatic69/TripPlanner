# Agentic AI Travel Assistant

Multi-agent trip planner built with **LangGraph**, **FastAPI**, and **Streamlit**, as
specified in `docs/`. Six specialized agents collaborate to turn a free-form travel
request into a complete, budget-aware plan.

## Agents & workflow

```
User → Planner → Destination → Budget → Itinerary → Booking → LocalExperience → Final
```

| Agent | Role |
| --- | --- |
| Planner | Parses request into structured constraints + task plan |
| Destination | Researches destinations (Google Maps + Tavily) |
| Budget | Estimates costs & validates affordability (ExchangeRate) |
| Itinerary | Day-by-day schedule optimised for routes & weather (OpenWeather) |
| Booking | Flights (AviationStack), hotels, transport, links |
| Local Experience | Food, events, hidden gems |
| Finalizer | Assembles a polished markdown plan |

## Tech stack

- **LangGraph** – multi-agent orchestration (`graph/workflow.py`)
- **LangChain** – LLM + tool abstractions
- **FastAPI** – backend (`api/main.py`)
- **Streamlit** – frontend (`streamlit/app.py`)
- **LLM**: Groq (`openai/gpt-oss-120b` reasoning, `llama-3.1-8b-instant` fast) by
  default; falls back to OpenAI if `OPENAI_API_KEY` is set.

## Setup

```bash
uv sync                         # installs all dependencies
cp .env.example .env            # already created with your API keys
# Set GROQ_API_KEY in .env (free at https://console.groq.com/keys)
```

## Run

Two processes — backend first, then UI:

```bash
# terminal 1: FastAPI on :8000
.venv/bin/uvicorn api.main:app --reload --port 8000

# terminal 2: Streamlit on :8501
.venv/bin/streamlit run streamlit/app.py
```

Open http://localhost:8501 and try:

> *Plan a 3-day budget trip to Goa from Delhi for 2 people, interested in beaches and seafood. Budget ₹30000.*

## API

```
POST /plan   {"user_request": "..."}
GET  /health
```

Swagger UI at http://localhost:8000/docs.

## Project layout

```
api/              FastAPI backend
graph/            LangGraph workflow
  agents/           six specialised agents + finalizer
  tools/            Google Maps, ExchangeRate, OpenWeather, AviationStack, Tavily
  llm.py            reasoning + fast LLM factory
  states.py         shared TripState TypedDict
  workflow.py       graph wiring
streamlit/        Streamlit UI
docs/             problem statement (images)
```
