# Module06a/plan_sqlite.py
import sqlite3
from pathlib import Path

con = sqlite3.connect(Path(__file__).parent / "history.db")
for row in con.execute("""EXPLAIN QUERY PLAN
    SELECT machine_id, site, technician, SUM(part_price) AS cost
    FROM report_history WHERE done_on >= '2026-01-01'
    GROUP BY machine_id, site, technician"""):
    print(row)