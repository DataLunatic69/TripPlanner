import os
from typing import Any

import httpx
from dotenv import load_dotenv

load_dotenv()

_TIMEOUT = httpx.Timeout(20.0, connect=10.0)


def env(key: str) -> str:
    value = os.getenv(key, "").strip()
    if not value:
        raise RuntimeError(f"Missing env var: {key}")
    return value


def get_json(url: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    with httpx.Client(timeout=_TIMEOUT) as client:
        resp = client.get(url, params=params)
        resp.raise_for_status()
        return resp.json()
