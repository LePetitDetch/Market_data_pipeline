"""Extract the daily prices of every tracked stock into the landing zone."""

import time

from market_pipeline.config import REQUESTS_PER_MINUTE, SYMBOLS
from market_pipeline.extract import fetch_time_series
from market_pipeline.landing import save_raw_response, today_utc


def extract_all(outputsize: int, symbols: list[str] | None = None) -> None:
    """Fetch and save every stock, then fail if any of them could not be extracted."""
    symbols = symbols or SYMBOLS
    ingestion_date = today_utc()
    failures = {}

    for position, symbol in enumerate(symbols):
        # Stay under the API limit: wait one minute after each batch of calls.
        if position > 0 and position % REQUESTS_PER_MINUTE == 0:
            time.sleep(60)

        # One failing stock must not prevent the others from being saved.
        try:
            data = fetch_time_series(symbol, outputsize)
            path = save_raw_response(symbol, data, ingestion_date)
            print(f"OK    {symbol}: {len(data['values'])} days -> {path.name}")
        except Exception as error:
            failures[symbol] = str(error)
            print(f"FAIL  {symbol}: {error}")

    if failures:
        raise RuntimeError(
            f"Extraction failed for {len(failures)} stock(s): {', '.join(failures)}"
        )  