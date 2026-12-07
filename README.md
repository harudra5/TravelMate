# TravelMate
AI-Powered Travel Planner using LangGraph, MCP, Groq and Streamlit

TravelMate is an AI-powered travel planning application built using **LangGraph, MCP, and Generative AI**. It helps users plan trips by providing flight information, hotel details, weather updates, budget estimates, and personalized day-wise itineraries.

## Features

- **AI Travel Assistant:** Interact with a chatbot to describe your travel requirements.
- **Flight Information:** Retrieve flight details and estimated prices.
- **Hotel Information:** Explore hotel options and estimated accommodation costs.
- **Weather Updates:** Get destination weather information.
- **Smart Itinerary:** Generate personalized day-wise travel plans.
- **Budget Estimation:** View estimated travel expenses and budget status.
- **Dynamic Destinations:** Plan trips to destinations around the world.

## Technologies Used

- Python
- LangGraph
- Model Context Protocol (MCP)
- Groq LLM (GPT-OSS-20B)
- Streamlit
- Open-Meteo API
- RapidAPI
- StayingAPI

## Architecture

TravelMate uses a LangGraph-based agentic workflow to coordinate travel-planning tasks. The workflow communicates with MCP clients and servers to access external services such as weather and travel information APIs. The LLM helps understand user requirements and generate personalized itineraries.

## How to Run

1. Clone the repository:

   ```bash
   git clone YOUR_GITHUB_REPOSITORY_URL
   ```

2. Navigate to the project directory:

   ```bash
   cd TravelMate
   ```

3. Create and activate a virtual environment:

   ```bash
   python -m venv myvenv
   ```

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Configure your API credentials in a local `.env` file. Never upload API keys to GitHub.

6. Run the Streamlit application:

   ```bash
   python -m streamlit run ui.py
   ```

## Project Status

Developed as an Agentic AI project to explore LangGraph workflows, MCP integration, LLM-powered interactions, and real-world API connectivity.

## Author

Harish Alakuntla
