from langgraph.graph import START,END,StateGraph
from graph.state import TravelState

from graph.nodes import (
    destination_node,
    weather_node,
    flight_node,
    hotel_node,
    budget_node,
    itinerary_node,
    check_budget,
    alternatives_node
)

builder = StateGraph(TravelState)

# Register all nodes in the workflow

builder.add_node('destination', destination_node)
builder.add_node('weather', weather_node)
builder.add_node('flight', flight_node)
builder.add_node('hotel', hotel_node)
builder.add_node('budget', budget_node)
builder.add_node('itinerary', itinerary_node)
builder.add_node('alternatives', alternatives_node)

# Connect nodes in execution order

builder.add_edge(START, 'destination')
builder.add_edge('destination', 'weather')
builder.add_edge('weather', 'flight')
builder.add_edge("flight", "hotel")
builder.add_edge("hotel", "budget")

builder.add_conditional_edges(
    "budget",
    check_budget,
    {
        "itinerary": "itinerary",
        "alternatives": "alternatives"
    }
)

builder.add_edge("alternatives", "itinerary")
builder.add_edge("itinerary", END)

# Compile the workflow
travel_graph = builder.compile()