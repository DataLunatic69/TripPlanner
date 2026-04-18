"""Streamlit front end for the Agentic AI Travel Assistant."""

from __future__ import annotations

import os
from pathlib import Path

import httpx
import streamlit as st
from dotenv import load_dotenv

from ui import inject_global_css, render_hero

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(
    page_title="Agentic AI Travel Assistant",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_css()
render_hero()

with st.sidebar:
    st.subheader("Settings")
    backend = st.text_input("Backend URL", value=BACKEND_URL)
    st.markdown("**Agents involved**")
    st.markdown(
        "- Planner\n- Destination Research\n- Budget Optimization\n"
        "- Itinerary\n- Booking Assistant\n- Local Experience"
    )

default_prompt = (
    "Plan a 3-day budget trip to Goa for 2 people from Delhi, "
    "interested in beaches and seafood. Budget ₹30000."
)
user_request = st.text_area("Describe your trip", value=default_prompt, height=120)

go = st.button("Plan my trip", type="primary")

if go and user_request.strip():
    with st.spinner("Agents collaborating on your plan…"):
        try:
            resp = httpx.post(
                f"{backend.rstrip('/')}/plan",
                json={"user_request": user_request},
                timeout=180.0,
            )
            resp.raise_for_status()
            data = resp.json()
        except Exception as e:
            st.error(f"Request failed: {e}")
            st.stop()

    left, right = st.columns([2, 1])

    with left:
        st.subheader(f"🗺️ {data.get('chosen_destination') or 'Your Plan'}")
        if data.get("final_plan"):
            st.markdown(data["final_plan"])

    with right:
        st.subheader("Constraints")
        st.json(data.get("constraints") or {})

        st.subheader("Budget")
        b = data.get("budget_breakdown") or {}
        if b:
            st.metric(
                "Total estimate",
                f"{b.get('total_estimate', 'N/A')} {b.get('currency', '')}",
            )
            st.metric("Per day", f"{b.get('per_day_estimate', 'N/A')} {b.get('currency', '')}")
            if b.get("breakdown"):
                st.bar_chart(b["breakdown"])
        affordable = data.get("affordable")
        if affordable is True:
            st.success("Within budget ✅")
        elif affordable is False:
            st.warning("Over budget ⚠️")
        if data.get("budget_notes"):
            st.caption(data["budget_notes"])

    tab_itin, tab_book, tab_local, tab_dest = st.tabs(
        ["📅 Itinerary", "✈️ Bookings", "🎉 Local Experiences", "🌍 Destination Options"]
    )

    with tab_itin:
        for day in data.get("itinerary") or []:
            with st.expander(f"Day {day.get('day')} — {day.get('theme', '')}"):
                st.write(f"**Morning:** {day.get('morning', '')}")
                st.write(f"**Afternoon:** {day.get('afternoon', '')}")
                st.write(f"**Evening:** {day.get('evening', '')}")
                if day.get("travel_notes"):
                    st.caption(f"🚗 {day['travel_notes']}")

    with tab_book:
        bookings = data.get("bookings") or {}
        if bookings.get("flights"):
            st.markdown("**Flights**")
            st.dataframe(bookings["flights"])
        if bookings.get("hotels"):
            st.markdown("**Hotels**")
            st.dataframe(bookings["hotels"])
        if bookings.get("local_transport"):
            st.markdown("**Local transport**")
            st.dataframe(bookings["local_transport"])
        if bookings.get("booking_links"):
            st.markdown("**Booking links**")
            for link in bookings["booking_links"]:
                st.markdown(f"- [{link.get('label')}]({link.get('url')})")

    with tab_local:
        local = data.get("local_experiences") or {}
        for section in ("food", "events", "hidden_gems"):
            items = local.get(section) or []
            if items:
                st.markdown(f"**{section.replace('_', ' ').title()}**")
                st.dataframe(items)
        if local.get("personal_tips"):
            st.markdown("**Personal tips**")
            for tip in local["personal_tips"]:
                st.markdown(f"- {tip}")

    with tab_dest:
        for d in data.get("destinations") or []:
            with st.expander(f"{d.get('name')} ({d.get('country', '')})"):
                st.write(d.get("why", ""))
                for a in d.get("top_attractions") or []:
                    st.markdown(f"- {a}")
