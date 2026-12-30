"""Write raw API responses to the landing zone, untouched."""

import json
from datetime import datetime, timezone
from pathlib import Path

from market_pipeline.config import LANDING_DIR


def today_utc() -> str:
    """Return today's date in UTC, formatted as YYYY-MM-DD."""
    return datetime.now(timezone.utc).date().isoformat()


def landing_path(symbol: str, ingestion_date: str) -> Path:
    """Return where the raw response of one stock is stored for a given day."""
    return LANDING_DIR / f"ingestion_date={ingestion_date}" / f"{symbol}.json"


def save_raw_response(symbol: str, data: dict, ingestion_date: str | None = None) -> Path:
    """Save one API response in the landing zone and return its path."""
    ingestion_date = ingestion_date or today_utc()
    path = landing_path(symbol, ingestion_date)
    path.parent.mkdir(parents=True, exist_ok=True)

    # Write to a temporary file first, then rename it: if the program stops
    # halfway, we never end up with a half-written file in the landing zone.
    temp_path = path.with_suffix(".json.tmp")
    temp_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    temp_path.replace(path)

    return path