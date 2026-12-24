# Module06a/zstd_race.py — run with:  uv run python Module06a/zstd_race.py
"""Dashboard query on the snappy and the zstd Parquet file: same result, which is faster?"""
import statistics
import time
from pathlib import Path

import duckdb

RUNS = 21
here = Path(__file__).parent
FILES = {"snappy": here / "report_history.parquet", "zstd": here / "report_zstd.parquet"}
SQL = """SELECT machine_id, site, technician, SUM(part_price) AS cost
FROM read_parquet('{f}') WHERE done_on >= '2026-01-01'
GROUP BY machine_id, site, technician ORDER BY ALL"""

con = duckdb.connect()
results = {n: con.execute(SQL.format(f=f)).fetchall() for n, f in FILES.items()}  # warm-up
print("same result:", results["snappy"] == results["zstd"], "| rows:", len(results["zstd"]))

times = {n: [] for n in FILES}
for i in range(RUNS):  # alternate which file goes first
    for n in (list(FILES) if i % 2 else list(FILES)[::-1]):
        t0 = time.perf_counter()
        con.execute(SQL.format(f=FILES[n])).fetchall()
        times[n].append((time.perf_counter() - t0) * 1000)

for n, t in times.items():
    print(f"{n:7s} {FILES[n].stat().st_size / 1e6:5.2f} MB  median {statistics.median(t):5.1f} ms"
          f"  [{min(t):.1f}-{max(t):.1f}]  runs {RUNS}")
