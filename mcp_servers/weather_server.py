from mcp.server.fastmcp import FastMCP
import requests

mcp = FastMCP("WeatherServer")


@mcp.tool()
def get_weather(destination: str) -> dict:
    """Get current weather for any destination worldwide."""

    geo_url = "https://geocoding-api.open-meteo.com/v1/search"

    geo_response = requests.get(
        geo_url,
        params={
            "name": destination,
            "count": 10,
            "language": "en",
            "format": "json"
        },
        timeout=15
    )

    geo_response.raise_for_status()
    geo_data = geo_response.json()

    if not geo_data.get("results"):
        return {"error": f"Location not found: {destination}"}

    location = geo_data["results"][0]

    latitude = location["latitude"]
    longitude = location["longitude"]

    weather_url = "https://api.open-meteo.com/v1/forecast"

    weather_response = requests.get(
        weather_url,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m"
        },
        timeout=15
    )

    weather_response.raise_for_status()
    weather_data = weather_response.json()

    return {
        "destination": location["name"],
        "country": location.get("country", ""),
        "temperature": weather_data["current"]["temperature_2m"],
        "humidity": weather_data["current"]["relative_humidity_2m"],
        "precipitation": weather_data["current"]["precipitation"],
        "wind_speed": weather_data["current"]["wind_speed_10m"]
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")