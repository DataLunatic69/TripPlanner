from typing import Any

from langchain_core.tools import tool
from tavily import TavilyClient

from ._http import env


@tool
def web_search(query: str, max_results: int = 5) -> list[dict[str, Any]]:
    """Search the web with Tavily for up-to-date travel information.

    Useful for local events, hidden gems, latest advisories, and recent reviews.
    Returns a list of {title, url, content} results.
    """
    client = TavilyClient(api_key=env("TAVILY_API_KEY"))
    data = client.search(query=query, max_results=max_results, search_depth="basic")
    results = []
    for r in data.get("results", [])[:max_results]:
        results.append(
            {
                "title": r.get("title"),
                "url": r.get("url"),
                "content": (r.get("content") or "")[:800],
            }
        )
    return results
