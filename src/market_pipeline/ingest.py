"""Extract the daily prices of every tracked stock into the landing zone."""

import time

from market_pipeline.config import REQUESTS_PER_MINUTE, SYMBOLS
from market_pipeline.extract import RateLimitError, fetch_time_series
from market_pipeline.landing import save_raw_response, today_utc

SECONDS_BETWEEN_CALLS = 60 / REQUESTS_PER_MINUTE
RATE_LIMIT_WAIT = 60  # seconds


def fetch_with_retry(symbol: str, outputsize: int) -> dict:
    """Fetch one stock, waiting and retrying once if the quota is used up."""
    try:
        return fetch_time_series(symbol, outputsize)
    except RateLimitError:
        print(f"WAIT  {symbol}: rate limit reached, retrying in {RATE_LIMIT_WAIT} s")
        time.sleep(RATE_LIMIT_WAIT)
        return fetch_time_series(symbol, outputsize)


def extract_all(outputsize: int, symbols: list[str] | None = None) -> None:
    """Fetch and save every stock, then fail if any of them could not be extracted."""
    symbols = symbols or SYMBOLS
    ingestion_date = today_utc()
    failures = {}

    for position, symbol in enumerate(symbols):
        # Space the calls evenly so we never exceed the per-minute limit,
        # even if other runs used part of the quota just before.
        if position > 0:
            time.sleep(SECONDS_BETWEEN_CALLS)

        # One failing stock must not prevent the others from being saved.
        try:
            data = fetch_with_retry(symbol, outputsize)
            path = save_raw_response(symbol, data, ingestion_date)
            print(f"OK    {symbol}: {len(data['values'])} days -> {path.name}")
        except Exception as error:
            failures[symbol] = str(error)
            print(f"FAIL  {symbol}: {error}")

    if failures:
        raise RuntimeError(
            f"Extraction failed for {len(failures)} stock(s): {', '.join(failures)}"
        )