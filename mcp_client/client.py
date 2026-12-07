import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


PROJECT_ROOT = Path(__file__).resolve().parent.parent


async def get_weather(destination: str):

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[
            str(PROJECT_ROOT / "mcp_servers" / "weather_server.py")
        ],
        cwd=str(PROJECT_ROOT)
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            result = await session.call_tool(
                "get_weather",
                arguments={"destination": destination}
            )

            return result

# =============== # Flight Server =================

async def search_flights(
    origin_airport: str,
    destination_airport: str,
    departure_date: str
):

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[
            str(PROJECT_ROOT / "mcp_servers" / "flight_server.py")
        ],
        cwd=str(PROJECT_ROOT)
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            result = await session.call_tool(
                "search_flights",
                arguments={
                    "origin_airport": origin_airport,
                    "destination_airport": destination_airport,
                    "departure_date": departure_date
                }
            )

            return result



async def search_hotels(location: str):
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(PROJECT_ROOT / "mcp_servers" / "hotel_server.py")],
        cwd=str(PROJECT_ROOT)
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.call_tool(
                "search_hotels",
                arguments={"location": location}
            )

            return result
