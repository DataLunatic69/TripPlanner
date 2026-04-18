from typing import Any

from langchain_core.tools import tool

from ._http import env, get_json


@tool
def convert_currency(amount: float, from_currency: str, to_currency: str) -> dict[str, Any]:
    """Convert an amount from one currency to another using live exchange rates.

    Currency codes are 3-letter ISO codes (e.g. USD, INR, EUR).
    """
    from_cur = from_currency.upper()
    to_cur = to_currency.upper()
    key = env("EXCHANGE_RATE_API_KEY")
    url = f"https://v6.exchangerate-api.com/v6/{key}/pair/{from_cur}/{to_cur}/{amount}"
    data = get_json(url)
    if data.get("result") != "success":
        return {"error": data.get("error-type", "unknown"), "from": from_cur, "to": to_cur}
    return {
        "from": from_cur,
        "to": to_cur,
        "rate": data.get("conversion_rate"),
        "amount": amount,
        "converted": data.get("conversion_result"),
    }
