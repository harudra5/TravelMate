import os
import requests

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv()

mcp = FastMCP("FlightServer")

RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")
RAPIDAPI_HOST = os.getenv("RAPIDAPI_HOST")


@mcp.tool()
def search_flights(
    origin_airport: str,
    destination_airport: str,
    departure_date: str
) -> dict:

    if not RAPIDAPI_KEY or not RAPIDAPI_HOST:
        return {"error": "RapidAPI credentials are missing"}

    url = f"https://{RAPIDAPI_HOST}/api/google_flights/oneway/v1"

    headers = {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": RAPIDAPI_HOST,
        "Content-Type": "application/json"
    }

    payload = {
        "from_airport": origin_airport,
        "to_airport": destination_airport,
        "departure_date": departure_date,
        "currency": "INR",
        "limit": 5
    }

    try:
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=75
        )

        response.raise_for_status()
        flights = response.json()

        return {
            "flight_results": flights,
            "result_count": len(flights) if isinstance(flights, list) else 0
        }

    except requests.RequestException as error:
        return {"error": str(error)}


if __name__ == "__main__":
    mcp.run(transport="stdio")