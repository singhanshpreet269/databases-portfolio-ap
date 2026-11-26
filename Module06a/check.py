# Module06a/check.py -- run with:  uv run --with duckdb python Module06a/check.py
"""Same data on both sides? Row count and SUM(part_price) must be identical."""
import sqlite3
from pathlib import Path

import duckdb

here = Path(__file__).parent
sq = sqlite3.connect(here / "history.db")
pq = str(here / "report_history.parquet")

s_rows, s_sum = sq.execute("SELECT COUNT(*), ROUND(SUM(part_price), 2) FROM report_history").fetchone()
d_rows, d_sum = duckdb.connect().execute(
    f"SELECT COUNT(*), ROUND(SUM(part_price), 2) FROM read_parquet('{pq}')").fetchone()

print("sqlite :", s_rows, s_sum)
print("parquet:", d_rows, d_sum)
print("MATCH" if (s_rows, s_sum) == (d_rows, d_sum) else "MISMATCH - you are comparing two datasets!")
print("sqlite file MB :", round((here / "history.db").stat().st_size / 1e6, 2))
print("parquet file MB:", round((here / "report_history.parquet").stat().st_size / 1e6, 2))