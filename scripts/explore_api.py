import os

import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("TWELVE_DATA_API_KEY")

response = requests.get(
    "https://api.twelvedata.com/time_series",
    params={"symbol": "AAPL", "interval": "1day", "outputsize": 5},
    headers={"Authorization": f"apikey {API_KEY}"},
    timeout=30,
)

print("Code HTTP :", response.status_code)

data = response.json()
print("Statut :", data.get("status"))
print("Clés de la réponse :", list(data.keys()))
print("Métadonnées :", data.get("meta"))
print()
for day in data.get("values", []):
    print(day)