# Module06b/task1_concurrency.py  --  run: uv run python Module06b/task1_concurrency.py
"""Two writers, one SQLite file: the second writer is blocked even on a different row."""
import os
import sqlite3
import tempfile
import time

path = os.path.join(tempfile.mkdtemp(), "two_writers.db")

w1 = sqlite3.connect(path, isolation_level=None)   # autocommit; we control BEGIN/COMMIT
w1.execute("CREATE TABLE machine(machine_id INTEGER PRIMARY KEY, site TEXT, parts_produced INTEGER)")
w1.execute("INSERT INTO machine VALUES (1,'guetersloh',0),(2,'bielefeld',0)")

w1.execute("BEGIN IMMEDIATE")                       # writer 1 takes the write lock
w1.execute("UPDATE machine SET parts_produced = parts_produced + 1 WHERE machine_id = 1")

w2 = sqlite3.connect(path, timeout=0.2, isolation_level=None)   # wait at most 200 ms
t0 = time.perf_counter()
try:
    w2.execute("UPDATE machine SET parts_produced = parts_produced + 1 WHERE machine_id = 2")
    print("writer 2 succeeded")
except sqlite3.OperationalError as e:
    ms = (time.perf_counter() - t0) * 1000
    print(f"writer 2 blocked after {ms:.1f} ms -> OperationalError: {e}")

w1.execute("COMMIT")
print("parts_produced for machine 1 after writer 1 commit:",
      w1.execute("SELECT parts_produced FROM machine WHERE machine_id = 1").fetchone()[0])