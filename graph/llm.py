"""Shared LLM factory.

The problem statement calls for a reasoning model (planning / coordination) and a
fast model (response generation). We pick Groq by default because it is free and
fast; if no GROQ_API_KEY is set we fall back to OpenAI.
"""

from __future__ import annotations

import os
from functools import lru_cache

from dotenv import load_dotenv
from langchain_core.language_models.chat_models import BaseChatModel

load_dotenv()


def _provider() -> str:
    if os.getenv("GROQ_API_KEY"):
        return "groq"
    if os.getenv("OPENAI_API_KEY"):
        return "openai"
    raise RuntimeError(
        "No LLM key found. Set GROQ_API_KEY (recommended) or OPENAI_API_KEY in .env"
    )


def _build(model: str, temperature: float) -> BaseChatModel:
    provider = _provider()
    if provider == "groq":
        from langchain_groq import ChatGroq

        return ChatGroq(model=model, temperature=temperature)
    from langchain_openai import ChatOpenAI

    return ChatOpenAI(model=model, temperature=temperature)


@lru_cache(maxsize=2)
def reasoning_llm() -> BaseChatModel:
    """Higher-capability model used by the Planner and Budget agents."""
    default = "openai/gpt-oss-120b" if _provider() == "groq" else "gpt-4o-mini"
    return _build(os.getenv("REASONING_MODEL", default), temperature=0.2)


@lru_cache(maxsize=2)
def fast_llm() -> BaseChatModel:
    """Low-latency model used for narrative / summarization nodes."""
    default = "llama-3.1-8b-instant" if _provider() == "groq" else "gpt-4o-mini"
    return _build(os.getenv("FAST_MODEL", default), temperature=0.4)
