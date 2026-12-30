"""Run the extraction from the command line.

Examples:
    python scripts/run_extraction.py              # daily mode: last 2 weeks
    python scripts/run_extraction.py --backfill   # initial load: about 5 years
"""

import argparse

from market_pipeline.config import BACKFILL_OUTPUTSIZE, DAILY_OUTPUTSIZE
from market_pipeline.ingest import extract_all


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extract daily stock prices into the landing zone."
    )
    parser.add_argument(
        "--backfill",
        action="store_true",
        help="load about 5 years of history instead of the last 2 weeks",
    )
    args = parser.parse_args()

    if args.backfill:
        mode, outputsize = "backfill", BACKFILL_OUTPUTSIZE
    else:
        mode, outputsize = "daily", DAILY_OUTPUTSIZE

    print(f"Mode: {mode} ({outputsize} trading days per stock)")
    extract_all(outputsize)


if __name__ == "__main__":
    main()