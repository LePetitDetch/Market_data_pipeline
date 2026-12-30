"""Load landing zone files into the raw layer of the DuckDB warehouse."""

import duckdb

from market_pipeline.config import LANDING_DIR, WAREHOUSE_PATH
from market_pipeline.landing import today_utc

# The raw layer keeps every field as text, exactly as sent by the API.
# Declaring the expected structure prevents DuckDB from guessing it
# differently from one file to the next.
JSON_COLUMNS = """{
    'status': 'VARCHAR',
    'meta': 'STRUCT(symbol VARCHAR, interval VARCHAR, currency VARCHAR,
                    exchange_timezone VARCHAR, exchange VARCHAR,
                    mic_code VARCHAR, type VARCHAR)',
    'values': 'STRUCT(datetime VARCHAR, open VARCHAR, high VARCHAR, low VARCHAR,
                      close VARCHAR, volume VARCHAR)[]'
}"""

CREATE_RAW_TABLE = """
    CREATE SCHEMA IF NOT EXISTS raw;
    CREATE TABLE IF NOT EXISTS raw.time_series (
        ingestion_date DATE,
        symbol         VARCHAR,
        currency       VARCHAR,
        exchange       VARCHAR,
        datetime       VARCHAR,
        open           VARCHAR,
        high           VARCHAR,
        low            VARCHAR,
        close          VARCHAR,
        volume         VARCHAR,
        source_file    VARCHAR,
        loaded_at      TIMESTAMP
    );
"""


def load_ingestion_date(ingestion_date: str | None = None) -> int:
    """Replace one extraction date in raw.time_series and return its row count."""
    ingestion_date = ingestion_date or today_utc()
    folder = LANDING_DIR / f"ingestion_date={ingestion_date}"
    if not folder.exists():
        raise FileNotFoundError(f"Nothing to load: {folder} does not exist")

    files = (folder / "*.json").as_posix()
    WAREHOUSE_PATH.parent.mkdir(parents=True, exist_ok=True)

    with duckdb.connect(str(WAREHOUSE_PATH)) as con:
        con.execute(CREATE_RAW_TABLE)

        # Delete then insert in one transaction: reloading the same date
        # never creates duplicates, and a failure leaves the table unchanged.
        con.begin()
        con.execute(
            "DELETE FROM raw.time_series WHERE ingestion_date = ?", [ingestion_date]
        )
        con.execute(
            f"""
            INSERT INTO raw.time_series
            SELECT
                CAST(? AS DATE),
                meta.symbol,
                meta.currency,
                meta.exchange,
                day.datetime,
                day.open,
                day.high,
                day.low,
                day.close,
                day.volume,
                filename,
                current_timestamp
            FROM (
                SELECT meta, unnest("values") AS day, filename
                FROM read_json('{files}', columns = {JSON_COLUMNS}, filename = true)
            )
            """,
            [ingestion_date],
        )
        con.commit()

        return con.execute(
            "SELECT count(*) FROM raw.time_series WHERE ingestion_date = ?",
            [ingestion_date],
        ).fetchall()[0][0]