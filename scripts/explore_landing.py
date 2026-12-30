import duckdb

from market_pipeline.config import LANDING_DIR

files = (LANDING_DIR / "*" / "*.json").as_posix()

days = duckdb.sql(f"""
    SELECT
        ingestion_date,
        meta.symbol AS symbol,
        unnest(values, recursive := true)
    FROM read_json('{files}', hive_partitioning = true)
""")

print("Nombre de lignes :", days.count("*").fetchall()[0][0])
print()
days.limit(5).show()
print()
days.describe().show()