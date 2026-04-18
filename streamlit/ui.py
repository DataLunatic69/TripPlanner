"""UI helpers: hero banner, global CSS, animated section wrappers."""

from __future__ import annotations

import base64
from pathlib import Path

import streamlit as st

ASSETS = Path(__file__).parent / "assets"
HERO_IMAGES = ["hero1.jpg", "hero2.jpg", "hero3.jpg"]


@st.cache_data(show_spinner=False)
def _b64(path: str) -> str:
    return base64.b64encode(Path(path).read_bytes()).decode("ascii")


def _hero_data_uris() -> list[str]:
    return [f"data:image/jpeg;base64,{_b64(str(ASSETS / f))}" for f in HERO_IMAGES]


def inject_global_css() -> None:
    st.markdown(
        """
        <style>
        /* ---------- global animations ---------- */
        @keyframes fadeUp {
            from { opacity: 0; transform: translateY(18px); }
            to   { opacity: 1; transform: translateY(0); }
        }
        @keyframes fadeIn {
            from { opacity: 0; }
            to   { opacity: 1; }
        }
        @keyframes kenBurns {
            0%   { transform: scale(1.00) translate(0, 0); }
            50%  { transform: scale(1.10) translate(-1%, -1%); }
            100% { transform: scale(1.00) translate(0, 0); }
        }
        @keyframes shimmer {
            0%, 100% { background-position: 0% 50%; }
            50%      { background-position: 100% 50%; }
        }

        /* top-level content fades up */
        section.main > div.block-container {
            animation: fadeUp 0.6s ease-out both;
        }

        /* staggered fade-up for headings and widgets */
        section.main h1, section.main h2, section.main h3 {
            animation: fadeUp 0.55s ease-out both;
        }
        section.main h2 { animation-delay: 0.05s; }
        section.main h3 { animation-delay: 0.10s; }

        div[data-testid="stMetric"],
        div[data-testid="stExpander"],
        div[data-testid="stDataFrame"],
        div[data-testid="stAlert"] {
            animation: fadeUp 0.5s ease-out both;
        }

        /* primary button pulse on hover */
        button[kind="primary"] {
            transition: transform 0.15s ease, box-shadow 0.15s ease, filter 0.2s ease;
            background-image: linear-gradient(120deg, #3b82f6, #6366f1, #8b5cf6, #3b82f6);
            background-size: 200% 200%;
            animation: shimmer 6s ease-in-out infinite;
            border: 0;
        }
        button[kind="primary"]:hover {
            transform: translateY(-1px);
            box-shadow: 0 10px 24px -12px rgba(99, 102, 241, 0.55);
            filter: brightness(1.05);
        }

        /* spinner mood */
        div[data-testid="stSpinner"] > div { color: #6366f1; }

        /* ---------- hero ---------- */
        .hero-wrap {
            position: relative;
            width: 100%;
            height: 280px;
            border-radius: 18px;
            overflow: hidden;
            margin-bottom: 1.2rem;
            box-shadow: 0 18px 36px -18px rgba(15, 23, 42, 0.45);
        }
        .hero-slide {
            position: absolute;
            inset: 0;
            background-size: cover;
            background-position: center;
            opacity: 0;
            animation: heroCycle 18s infinite, kenBurns 18s ease-in-out infinite;
        }
        .hero-slide.s2 { animation-delay: -12s, -12s; }
        .hero-slide.s3 { animation-delay: -6s,  -6s;  }
        .hero-slide.s1 { animation-delay: 0s,    0s;  }
        @keyframes heroCycle {
            0%, 28%   { opacity: 1; }
            33%, 94%  { opacity: 0; }
            100%      { opacity: 1; }
        }
        .hero-overlay {
            position: absolute;
            inset: 0;
            background: linear-gradient(
                135deg,
                rgba(15, 23, 42, 0.72) 0%,
                rgba(15, 23, 42, 0.35) 45%,
                rgba(15, 23, 42, 0.60) 100%
            );
        }
        .hero-content {
            position: absolute;
            left: 6%;
            bottom: 8%;
            right: 6%;
            color: #f8fafc;
            animation: fadeUp 0.8s ease-out both;
        }
        .hero-eyebrow {
            display: inline-block;
            font-size: 0.78rem;
            letter-spacing: 0.18em;
            text-transform: uppercase;
            padding: 4px 10px;
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.12);
            backdrop-filter: blur(6px);
            border: 1px solid rgba(255, 255, 255, 0.18);
            margin-bottom: 0.6rem;
        }
        .hero-title {
            font-size: clamp(1.6rem, 3.4vw, 2.6rem);
            font-weight: 700;
            margin: 0 0 0.3rem 0;
            line-height: 1.15;
            text-shadow: 0 2px 18px rgba(0, 0, 0, 0.35);
        }
        .hero-sub {
            font-size: clamp(0.9rem, 1.3vw, 1.05rem);
            opacity: 0.92;
            max-width: 780px;
        }
        .hero-dots {
            position: absolute;
            right: 18px;
            top: 18px;
            display: flex;
            gap: 6px;
        }
        .hero-dots span {
            width: 8px; height: 8px; border-radius: 50%;
            background: rgba(255, 255, 255, 0.35);
            animation: dotPulse 18s infinite;
        }
        .hero-dots span:nth-child(1) { animation-delay: 0s; }
        .hero-dots span:nth-child(2) { animation-delay: -12s; }
        .hero-dots span:nth-child(3) { animation-delay: -6s; }
        @keyframes dotPulse {
            0%, 28%  { background: #f8fafc; transform: scale(1.2); }
            33%, 94% { background: rgba(255, 255, 255, 0.35); transform: scale(1); }
            100%     { background: #f8fafc; transform: scale(1.2); }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero(
    title: str = "Plan your next trip with a team of AI agents",
    subtitle: str = "Six specialised agents research, budget, schedule, book and personalise — in seconds.",
    eyebrow: str = "Agentic AI · Travel Assistant",
) -> None:
    uris = _hero_data_uris()
    html = f"""
    <div class="hero-wrap">
        <div class="hero-slide s1" style="background-image:url('{uris[0]}');"></div>
        <div class="hero-slide s2" style="background-image:url('{uris[1]}');"></div>
        <div class="hero-slide s3" style="background-image:url('{uris[2]}');"></div>
        <div class="hero-overlay"></div>
        <div class="hero-dots"><span></span><span></span><span></span></div>
        <div class="hero-content">
            <div class="hero-eyebrow">{eyebrow}</div>
            <h1 class="hero-title">{title}</h1>
            <p class="hero-sub">{subtitle}</p>
        </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)
