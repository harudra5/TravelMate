
import os
import requests

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv()

mcp = FastMCP("HotelServer")

STAYINGAPI_KEY = os.getenv("STAYINGAPI_KEY")


@mcp.tool()
def search_hotels(location: str) -> dict:
    """Search hotels for a destination."""

    if not STAYINGAPI_KEY:
        return {"error": "StayingAPI key is missing"}

    url = "https://api.stayingapi.com/v1/search"

    headers = {
        "Authorization": f"Bearer {STAYINGAPI_KEY}"
    }

    params = {
        "location": location,
        "platforms": "booking",
        "limit": 5
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            params=params,
            timeout=60
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        return {"error": str(error)}


if __name__ == "__main__":
    mcp.run(transport="stdio")
