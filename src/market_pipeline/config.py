"""Central configuration for the market data pipeline."""

from pathlib import Path

# Project paths
ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
LANDING_DIR = DATA_DIR / "landing" / "time_series"
WAREHOUSE_PATH = ROOT / "warehouse" / "market.duckdb"

# Twelve Data API
API_BASE_URL = "https://api.twelvedata.com"
API_KEY_ENV_VAR = "TWELVE_DATA_API_KEY"
INTERVAL = "1day"
REQUESTS_PER_MINUTE = 8

# Symbols to track (GAFAM)
SYMBOLS = ["GOOGL", "AAPL", "META", "AMZN", "MSFT"]

# Number of trading days requested per call
BACKFILL_OUTPUTSIZE = 1300  # about 5 years (~252 trading days per year)
DAILY_OUTPUTSIZE = 10       # about 2 weeks