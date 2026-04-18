from typing import Any

from langchain_core.tools import tool

from ._http import env, get_json


@tool
def get_weather_forecast(city: str, country_code: str | None = None) -> dict[str, Any]:
    """Get a 5-day / 3-hour weather forecast summary for a city.

    Returns current conditions and a per-day summary (min/max temp, description).
    """
    q = city if not country_code else f"{city},{country_code}"
    key = env("OPENWEATHER_API_KEY")
    forecast = get_json(
        "https://api.openweathermap.org/data/2.5/forecast",
        params={"q": q, "appid": key, "units": "metric"},
    )
    if str(forecast.get("cod")) != "200":
        return {"error": forecast.get("message", "forecast failed"), "city": q}

    buckets: dict[str, dict[str, Any]] = {}
    for item in forecast.get("list", []):
        day = item["dt_txt"].split(" ")[0]
        temp = item["main"]["temp"]
        desc = item["weather"][0]["description"]
        b = buckets.setdefault(day, {"min": temp, "max": temp, "descs": []})
        b["min"] = min(b["min"], temp)
        b["max"] = max(b["max"], temp)
        b["descs"].append(desc)

    days = []
    for day, b in list(buckets.items())[:5]:
        descs = b["descs"]
        top = max(set(descs), key=descs.count) if descs else ""
        days.append(
            {"date": day, "min_c": round(b["min"], 1), "max_c": round(b["max"], 1), "summary": top}
        )
    return {"city": forecast.get("city", {}).get("name", q), "days": days}
