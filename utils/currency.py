
import requests

def convert_to_inr(amount: float, currency: str) -> float:
    if currency.upper() == "INR":
        return round(amount, 2)

    url = f"https://api.frankfurter.dev/v2/rate/{currency.lower()}/inr"

    response = requests.get(url, timeout=15)
    response.raise_for_status()

    rate = response.json()["rate"]

    return round(amount * rate, 2)
