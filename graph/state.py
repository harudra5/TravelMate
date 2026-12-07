from typing import TypedDict

class TravelState(TypedDict):
    destination: str
    budget: int
    days: int

    origin_airport: str
    departure_date: str

    weather_info: str
    flight_cost: float
    flight_source: str
    hotel_cost: float
    hotel_info: str
    total_cost: float
    budget_status: str
    alternative_attempts: int
    itinerary: str