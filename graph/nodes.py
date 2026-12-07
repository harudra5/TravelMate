import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from graph.state import TravelState
from mcp_client.client import search_hotels
from utils.currency import convert_to_inr
import json
from mcp_client.client import get_weather, search_flights
from utils.airport import get_airport_code

load_dotenv()

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.3,
    max_tokens=3000
)

# Node 1: Get destination and trip details
def destination_node(state: TravelState):
    destination = state["destination"]
    budget = state["budget"]
    days = state["days"]

    print(f"planning trip to {destination}")
    print(f"Budget Rs:{budget}")
    print(f"Duration {days} days")

    return{}

# Node 2: Check weather at the destination
async def weather_node(state: TravelState):

    destination = state["destination"]

    result = await get_weather(destination)

    if result.isError:
        raise RuntimeError("Weather MCP tool failed")

    weather_data = result.structuredContent

    if not weather_data:
        weather_data = json.loads(result.content[0].text)

    return {
        "weather_info": str(weather_data)
    }

# Node 3: Search available flights

async def flight_node(state: TravelState):

    destination_airport = get_airport_code(state["destination"])

    if not destination_airport:
        raise ValueError(
            f"Airport code not configured for {state['destination']}"
        )

    try:
        result = await search_flights(
            origin_airport=state["origin_airport"],
            destination_airport=destination_airport,
            departure_date=state["departure_date"]
        )

        if result.isError:
            raise RuntimeError("Flight MCP tool failed")

        flight_data = json.loads(result.content[0].text)

        if "error" in flight_data:
            raise RuntimeError(flight_data["error"])

        flights = flight_data["flight_results"]

        if not flights:
            raise RuntimeError("No flights found")

        cheapest_flight = min(
            flights,
            key=lambda flight: flight["price_as_number"]
        )

        return {
            "flight_cost": cheapest_flight["price_as_number"],
            "flight_source": "Live API"
        }

    except Exception as e:
        print(f"Flight API unavailable: {e}")
        
        # Synthetic demo data (not live prices)
        synthetic_flights = [
            {"airline": "IndiGo", "price_as_number": 8500},
            {"airline": "Air India", "price_as_number": 10500},
            {"airline": "Akasa Air", "price_as_number": 9200}
        ]

        cheapest_flight = min(
            synthetic_flights,
            key=lambda flight: flight["price_as_number"]
        )

        return {
            "flight_cost": cheapest_flight["price_as_number"],
            "flight_source": "Synthetic Demo Data"
        }


# Node 4: Search available hotels
async def hotel_node(state: TravelState):
    result = await search_hotels(
        location=state["destination"]
    )

    if result.isError:
        raise RuntimeError("Hotel MCP tool failed")

    hotel_data = json.loads(result.content[0].text)

    if "error" in hotel_data:
        raise RuntimeError(hotel_data["error"])

    hotels = hotel_data.get("data", [])

    if not hotels:
        raise RuntimeError("No hotels found")

    cheapest_hotel = min(
        hotels,
        key=lambda hotel: hotel["price"]["totalPrice"]
    )

    price = cheapest_hotel["price"]["totalPrice"]
    currency = cheapest_hotel["price"]["currency"]

    hotel_cost_inr = convert_to_inr(price, currency)

    return {
        "hotel_cost": hotel_cost_inr,
        "hotel_info": cheapest_hotel["name"]
    }



# Node 5: Calculate and verify travel budget
def budget_node(state: TravelState):

    flight_cost = state['flight_cost']
    hotel_cost = state['hotel_cost']
    budget = state['budget']

    total_cost = flight_cost + hotel_cost

    budget_status = (
        "within_budget"
        if total_cost <= budget
        else "over_budget"
    )

    return {
        'total_cost': total_cost,
        "budget_status": budget_status
    }

# Node 6: Generate final travel itinerary

async def itinerary_node(state: TravelState):

    prompt = f"""
    You are an expert travel planner who creates detailed, practical and exciting travel itineraries.

    Create a detailed {state['days']}-day itinerary for {state['destination']}.

    Travel details:
    - Budget: ₹{state['budget']}
    - Flight cost: ₹{state['flight_cost']}
    - Hotel cost: ₹{state['hotel_cost']}
    - Total estimated cost: ₹{state['total_cost']}
    - Weather: {state['weather_info']}

    For EACH day, include:

    1. Morning:
    - Specific tourist attractions.
    - What to see and do there.
    - Approximate entry fees wherever applicable.

    2. Afternoon:
    - Nearby attractions and activities.
    - Recommend famous local restaurants or foods.
    - Approximate meal costs.

    3. Evening:
    - Interesting places to visit.
    - Local experiences, shopping or entertainment.
    - Dinner recommendations and approximate costs.

    IMPORTANT:
    - Recommend real, destination-specific attractions, restaurants and local dishes.
    - Include approximate prices in Indian Rupees (₹).
    - Mention transport options and approximate travel costs where useful.
    - Suggest practical alternatives for bad weather.
    - Avoid repeating the same activities.
    - Do not invent exact prices. Clearly label estimates and mention when prices vary.
    - Do not claim that anything is booked or confirmed.

    At the end include:
    - Top 5 must-try local foods.
    - Approximate daily expense breakdown.
    - Best travel tips.
    - Important things to carry.

    Make the itinerary informative, engaging and useful for an actual traveller.
    Use clear day headings and Morning, Afternoon and Evening sections with bullet points.
    """

    response = await llm.ainvoke(prompt)

    itinerary = f"""
    ✈️ TRAVELMATE - YOUR TRAVEL PLAN

    📍 DESTINATION
    {state['destination']}

    🗓️ DURATION
    {state['days']} Days

    🌤️ WEATHER
    {state['weather_info']}

    💰 COST SUMMARY
    Flight: ₹{state['flight_cost']:,.2f}
    Flight Data Source: {state['flight_source']}
    Hotel: ₹{state['hotel_cost']:,.2f}
    Total: ₹{state['total_cost']:,.2f}
    Your Budget: ₹{state['budget']:,.2f}

    BUDGET STATUS
    {state['budget_status'].replace('_', ' ').upper()}

    🗺️ DAY-WISE ITINERARY

    {response.content}
    """

    return {"itinerary": itinerary}




# Condition: Decide the next node based on budget
def check_budget(state: TravelState):
    if state["total_cost"] <= state["budget"]:
        return "itinerary"

    return "alternatives"

# Node 7: Find cheaper travel alternatives
def alternatives_node(state: TravelState):
    return {
        "alternative_attempts": state["alternative_attempts"] + 1
    }