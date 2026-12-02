# Module06a/refresh.py
# Rebuild:  uv run python Module06a/refresh.py
# Verify:   uv run python Module06a/refresh.py --check
"""Rebuild report_history.parquet from history.db and verify it matches."""
import argparse
import csv
import os
import sqlite3
import sys
import time
from pathlib import Path

import duckdb

here = Path(__file__).parent
DB = here / "history.db"
PQ = here / "report_history.parquet"


def sqlite_stats():
    con = sqlite3.connect(DB)
    try:
        return con.execute(
            "SELECT COUNT(*), ROUND(SUM(part_price), 2) FROM report_history"
        ).fetchone()
    finally:
        con.close()


def parquet_stats():
    return duckdb.connect().execute(
        f"SELECT COUNT(*), ROUND(SUM(part_price), 2) FROM read_parquet('{PQ}')"
    ).fetchone()


def rebuild():
    """history.db -> temp CSV -> temp Parquet -> atomic replace."""
    tmp_csv = here / "_refresh.csv"
    tmp_pq = here / "_refresh.parquet.tmp"
    try:
        con = sqlite3.connect(DB)
        with tmp_csv.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["job_id", "machine_id", "site", "technician",
                        "part_no", "part_price", "done_on"])
            w.writerows(con.execute("SELECT * FROM report_history"))
        con.close()

        duckdb.connect().execute(f"""
            COPY (
              SELECT job_id, machine_id, site, technician, part_no,
                     part_price, CAST(done_on AS DATE) AS done_on
              FROM read_csv('{tmp_csv}', header = true, encoding = 'utf-8')
            ) TO '{tmp_pq}' (FORMAT parquet)
        """)
        os.replace(tmp_pq, PQ)   # a failed run never leaves a half-written file
    finally:
        tmp_csv.unlink(missing_ok=True)
        tmp_pq.unlink(missing_ok=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="only compare SQLite and Parquet; do not rebuild")
    args = ap.parse_args()

    t0 = time.perf_counter()
    if not args.check:
        rebuild()

    s_rows, s_sum = sqlite_stats()
    p_rows, p_sum = parquet_stats()
    ms = (time.perf_counter() - t0) * 1000

    print(f"sqlite : rows={s_rows} sum={s_sum}")
    print(f"parquet: rows={p_rows} sum={p_sum}")
    ok = (s_rows, s_sum) == (p_rows, p_sum)
    print(f"{'OK' if ok else 'MISMATCH'} | rows={p_rows} checksum={p_sum} "
          f"parquet={PQ.stat().st_size / 1e6:.2f} MB elapsed={ms:.0f} ms")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()