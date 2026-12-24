# Run from the repo root:  uv run python Module04/bench_repeat.py
"""Repeat the trigger benchmark of bench.py often enough for a stable median.

bench.py had 3 runs and one outlier. This version builds its own database from
setup.sql and triggers.sql, times 10,000 inserts in one transaction with and
without the alarm trigger, and alternates which variant goes first.
"""
import sqlite3
import statistics
import tempfile
import time
from pathlib import Path

RUNS = 30
here = Path(__file__).parent
ROWS = [(2, f"2027-01-01 {i//3600:02d}:{i//60%60:02d}:{i%60:02d}", 2.5, 1)
        for i in range(10_000)]  # worst case: every row raises an alarm


def run(folder, name, with_trigger):
    db = Path(folder) / f"{name}.db"
    con = sqlite3.connect(db)
    con.executescript((here / "setup.sql").read_text(encoding="utf-8-sig"))
    con.executescript("""
        CREATE TABLE alarm(alarm_id INTEGER PRIMARY KEY,
            sensor_id INTEGER NOT NULL REFERENCES sensor(sensor_id),
            ts TEXT NOT NULL, value REAL NOT NULL, reason TEXT NOT NULL) STRICT;
        CREATE TABLE audit(audit_id INTEGER PRIMARY KEY, reading_id INTEGER NOT NULL,
            old_value REAL, new_value REAL,
            changed_at TEXT NOT NULL DEFAULT (datetime('now'))) STRICT;
        CREATE UNIQUE INDEX ux_reading_sensor_ts ON reading(sensor_id, ts);
        INSERT INTO sensor VALUES (1,'cnc-01','temp_c','degC'), (2,'cnc-01','vib_rms','mm/s');
    """)
    con.executescript((here / "triggers.sql").read_text(encoding="utf-8-sig"))
    if not with_trigger:
        con.execute("DROP TRIGGER trg_vib_alarm")
    con.execute("PRAGMA foreign_keys = ON")
    t0 = time.perf_counter()
    with con:
        con.executemany(
            "INSERT INTO reading(sensor_id, ts, value, interval_s) VALUES (?,?,?,?)", ROWS)
    ms = (time.perf_counter() - t0) * 1000
    alarms = con.execute("SELECT COUNT(*) FROM alarm").fetchone()[0]
    con.close()
    assert alarms == (len(ROWS) if with_trigger else 0)
    return ms


times = {True: [], False: []}
with tempfile.TemporaryDirectory() as folder:
    for warm in (True, False):
        run(folder, f"warm{warm}", warm)  # discarded
    for i in range(RUNS):
        for variant in ((True, False) if i % 2 else (False, True)):
            times[variant].append(run(folder, f"{i}{variant}", variant))

a, b = statistics.median(times[True]), statistics.median(times[False])
print(f"SQLite {sqlite3.sqlite_version}, {len(ROWS)} inserts, {RUNS} runs each")
for label, t in (("with trigger", times[True]), ("without trigger", times[False])):
    print(f"{label:16s} median {statistics.median(t):6.1f} ms  [{min(t):.1f}-{max(t):.1f}]")
print(f"trigger cost     {a - b:6.1f} ms per 10,000 rows = {(a / b - 1) * 100:.0f}%"
      f" = {(a - b) * 1000 / len(ROWS):.1f} us per insert")
