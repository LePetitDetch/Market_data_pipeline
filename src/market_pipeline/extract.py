"""Extract daily stock prices from the Twelve Data API.

This module only fetches the data and returns it untouched.
Saving it to files is handled elsewhere.
"""

import os

import requests
from dotenv import load_dotenv

from market_pipeline.config import API_BASE_URL, API_KEY_ENV_VAR, INTERVAL, ROOT

load_dotenv(ROOT / ".env")

REQUEST_TIMEOUT = 30  # seconds
class RateLimitError(RuntimeError):
    """Raised when the API refuses a call because the quota is used up."""

def get_api_key() -> str:
    """Return the Twelve Data API key stored in the .env file."""
    api_key = os.getenv(API_KEY_ENV_VAR)
    if not api_key:
        raise RuntimeError(
            f"No API key found. Add a line '{API_KEY_ENV_VAR}=your_key' "
            "to the .env file at the root of the project."
        )
    return api_key


def read_error_message(response: requests.Response) -> str:
    """Return the explanation given by the API, even if the body is not JSON."""
    try:
        return response.json().get("message", "no details given")
    except ValueError:
        return response.text[:200]


def fetch_time_series(symbol: str, outputsize: int) -> dict:
    """Return the latest daily prices of one stock, as sent by the API."""
    url = f"{API_BASE_URL}/time_series"
    query = {"symbol": symbol, "interval": INTERVAL, "outputsize": outputsize}

    # The key goes in the header so it never appears in URLs or logs.
    headers = {"Authorization": f"apikey {get_api_key()}"}

    response = requests.get(url, params=query, headers=headers, timeout=REQUEST_TIMEOUT)

    # Twelve Data reports errors either with an HTTP error code, or with
    # "status": "error" in a 200 response: both must stop the pipeline.
    if response.status_code == 429:
        raise RateLimitError(
            f"Rate limit reached for {symbol}: {read_error_message(response)}"
        )
    if not response.ok:
        raise RuntimeError(
            f"Twelve Data could not return prices for {symbol} "
            f"(HTTP {response.status_code}): {read_error_message(response)}"
        )

    data = response.json()
    if data.get("status") != "ok":
        raise RuntimeError(
            f"Twelve Data could not return prices for {symbol}: "
            f"{data.get('message', 'no details given')}"
        )

    return data