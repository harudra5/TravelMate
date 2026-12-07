import asyncio
from graph.workflow import travel_graph


async def main():

    initial_state = {
        "destination": "Goa",
        "budget": 300000,
        "days": 5,
        "origin_airport": "HYD",
        "departure_date": "2026-12-20",
        "alternative_attempts": 0
    }

    result = await travel_graph.ainvoke(initial_state)

    print("\n")
    print(result["itinerary"])


if __name__ == "__main__":
    asyncio.run(main())