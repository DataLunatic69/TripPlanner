"""Shared helpers: robust JSON extraction and safe tool invocation."""

from __future__ import annotations

import json
import re
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

_JSON_FENCE = re.compile(r"```(?:json)?\s*(\{.*?\}|\[.*?\])\s*```", re.DOTALL)
_FIRST_JSON = re.compile(r"(\{.*\}|\[.*\])", re.DOTALL)


def parse_json(text: str) -> Any:
    """Extract JSON from a model response, tolerating fences and surrounding prose."""
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    m = _JSON_FENCE.search(text)
    if m:
        try:
            return json.loads(m.group(1))
        except json.JSONDecodeError:
            pass

    m = _FIRST_JSON.search(text)
    if m:
        try:
            return json.loads(m.group(1))
        except json.JSONDecodeError:
            pass
    return None


def run_json(
    llm: BaseChatModel, system: str, user: str, fallback: Any | None = None
) -> Any:
    """Call the LLM and parse JSON; return `fallback` on any failure."""
    resp = llm.invoke([SystemMessage(content=system), HumanMessage(content=user)])
    content = resp.content if isinstance(resp, AIMessage) else str(resp)
    parsed = parse_json(content if isinstance(content, str) else str(content))
    return parsed if parsed is not None else fallback


def safe_tool(tool_fn, *args, **kwargs) -> Any:
    """Invoke a LangChain @tool, swallowing exceptions into a structured error dict."""
    try:
        return tool_fn.invoke(kwargs if not args else {**dict(enumerate(args)), **kwargs})
    except Exception as e:
        return {"error": str(e), "tool": getattr(tool_fn, "name", "unknown")}
