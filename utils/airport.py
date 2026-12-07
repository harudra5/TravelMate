
import requests
import csv
import io
from functools import lru_cache
from math import radians, sin, cos, sqrt, atan2

AIRPORTS_URL = "https://davidmegginson.github.io/ourairports-data/airports.csv"


@lru_cache(maxsize=1)
def load_airports():
    response = requests.get(AIRPORTS_URL, timeout=30)
    response.raise_for_status()

    airports = []

    for airport in csv.DictReader(io.StringIO(response.text)):
        if (
            airport["scheduled_service"] == "yes"
            and airport["type"] in ("large_airport", "medium_airport")
            and airport["iata_code"]
            and airport["iso_country"]
        ):
            airports.append(airport)

    return airports


def calculate_distance(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(
        radians, [lat1, lon1, lat2, lon2]
    )

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        sin(dlat / 2) ** 2
        + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    )

    return 6371 * 2 * atan2(sqrt(a), sqrt(1 - a))


def get_airport_code(destination: str):
    response = requests.get(
        "https://nominatim.openstreetmap.org/search",
        params={
            "q": destination,
            "format": "jsonv2",
            "limit": 5,
            "addressdetails": 1
        },
        headers={"User-Agent": "TravelMate/1.0"},
        timeout=20
    )
    response.raise_for_status()

    results = response.json()

    if not results:
        raise ValueError(f"Destination not found: {destination}")

    # Prefer an exact destination-name match.
    destination_lower = destination.split(",")[0].strip().lower()

    exact_matches = [
        place for place in results
        if place["name"].lower() == destination_lower
    ]

    location = exact_matches[0] if exact_matches else results[0]

    lat = float(location["lat"])
    lon = float(location["lon"])

    country_code = location.get("address", {}).get(
        "country_code", ""
    ).upper()

    if not country_code:
        raise ValueError("Could not identify destination country.")

    # Only consider airports in the destination country.
    airports = [
        airport for airport in load_airports()
        if airport["iso_country"] == country_code
    ]

    if not airports:
        raise ValueError(
            f"No suitable commercial airport found in {country_code}"
        )

    candidates = []

    for airport in airports:
        distance = calculate_distance(
            lat,
            lon,
            float(airport["latitude_deg"]),
            float(airport["longitude_deg"])
        )

        candidates.append((airport, distance))

    is_country = location.get("addresstype") == "country"

    if is_country:
        # For country destinations, prefer major international gateways.
        candidates.sort(
            key=lambda item: (
                item[0]["type"] != "large_airport",
                "international" not in item[0]["name"].lower(),
                item[1]
            )
        )
    else:
        # For cities/regions, prefer a nearby large airport.
        large = [
            item for item in candidates
            if item[0]["type"] == "large_airport"
            and item[1] <= 300
        ]

        if large:
            candidates = large
        else:
            candidates = [
                item for item in candidates
                if item[0]["type"] == "medium_airport"
            ]

        if not candidates:
            raise ValueError(
                f"No suitable airport found near {destination}"
            )

        candidates.sort(key=lambda item: item[1])

    airport, distance = candidates[0]

    print(f"Destination: {location['display_name']}")
    print(f"Airport: {airport['name']}")
    print(f"IATA Code: {airport['iata_code']}")
    print(f"Distance: {distance:.2f} km")

    return airport["iata_code"]
