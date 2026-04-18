from typing import Any

from langchain_core.tools import tool

from ._http import env, get_json


@tool
def search_flights(
    dep_iata: str | None = None,
    arr_iata: str | None = None,
    airline_iata: str | None = None,
    flight_status: str | None = None,
) -> list[dict[str, Any]]:
    """Search live and scheduled flights via AviationStack.

    Provide IATA airport codes (e.g. DEL, GOI). Returns up to 10 flight summaries.
    """
    params: dict[str, Any] = {"access_key": env("AVIATIONSTACK_API_KEY"), "limit": 10}
    if dep_iata:
        params["dep_iata"] = dep_iata.upper()
    if arr_iata:
        params["arr_iata"] = arr_iata.upper()
    if airline_iata:
        params["airline_iata"] = airline_iata.upper()
    if flight_status:
        params["flight_status"] = flight_status

    data = get_json("https://api.aviationstack.com/v1/flights", params=params)
    if "error" in data:
        return [{"error": data["error"].get("message", "flight search failed")}]

    flights = []
    for f in (data.get("data") or [])[:10]:
        flights.append(
            {
                "airline": f.get("airline", {}).get("name"),
                "flight_number": f.get("flight", {}).get("iata"),
                "departure_airport": f.get("departure", {}).get("airport"),
                "departure_iata": f.get("departure", {}).get("iata"),
                "departure_scheduled": f.get("departure", {}).get("scheduled"),
                "arrival_airport": f.get("arrival", {}).get("airport"),
                "arrival_iata": f.get("arrival", {}).get("iata"),
                "arrival_scheduled": f.get("arrival", {}).get("scheduled"),
                "status": f.get("flight_status"),
            }
        )
    return flights
