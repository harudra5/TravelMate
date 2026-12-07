
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from graph.workflow import travel_graph

app = FastAPI(title="TravelMate API")

# Allow frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TravelRequest(BaseModel):
    destination: str
    budget: int
    days: int
    origin_airport: str
    departure_date: str


@app.get("/")
def home():
    return {"message": "TravelMate API is running!"}


@app.post("/plan")
async def generate_plan(request: TravelRequest):

    initial_state = {
        "destination": request.destination,
        "budget": request.budget,
        "days": request.days,
        "origin_airport": request.origin_airport,
        "departure_date": request.departure_date,
        "alternative_attempts": 0
    }

    try:
        result = await travel_graph.ainvoke(initial_state)

        return {
            "flight_cost": result["flight_cost"],
            "hotel_cost": result["hotel_cost"],
            "total_cost": result["total_cost"],
            "weather_info": result["weather_info"],
            "hotel_info": result["hotel_info"],
            "budget_status": result["budget_status"],
            "itinerary": result["itinerary"]
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
