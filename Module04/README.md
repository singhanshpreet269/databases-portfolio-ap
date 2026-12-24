# Module04: Data Integrity, Constraints & Edge Triggers

[← Back to Portfolio Overview](../README.md) | [Module 04 Reflection (`ref04.md`)](../Reflections/ref04.md) | [Evidence (`evidence.md`)](evidence.md)

Part of my Databases portfolio (HSBI). This module makes an SQLite "edge" database enforce its own rules, so bad data is refused, alarms are raised and changes are audited without any server or application code.

**Scenario:** machine-shop telemetry from CNC machines is written by an edge gateway into a local SQLite file. There is no DBA and no backend to re-validate, so the database itself has to refuse garbage.

## Learning goals

1. Create tables with the full constraint toolkit: `NOT NULL`, `UNIQUE`, `CHECK`, `PRIMARY KEY`, `FOREIGN KEY` and `STRICT` typing.
2. Use generated columns to derive values in the engine instead of in application code.
3. Write triggers that enforce domain rules and maintain alarm and audit tables automatically.
4. Use DML correctly, including `UPSERT` (`ON CONFLICT`) for idempotent edge ingestion.
5. Reason about access control (DCL): how a server's `GRANT`s map to an embedded, local-first setup.

## Learning-goal evidence map

Goals from the [Module 4 workbook](https://github.com/iotempire/iotempire-teaching/blob/main/full-classes/hsbi-databases-10d/modules/04-integrity-constraints-and-triggers.md). The goals are quoted from the professor's workbook. The last column is my own check of what the evidence shows and where it stops; it is not an instructor assessment.

| Learning goal (workbook) | Task | Evidence | Status / limits |
|---|---|---|---|
| 1. Tables with NOT NULL, UNIQUE, CHECK, PRIMARY KEY, FOREIGN KEY and STRICT | Tasks A and 1 | [setup.sql](setup.sql), [taskA-output.txt](taskA-output.txt) (unconstrained table accepts junk), [task1-output.txt](task1-output.txt), [error-log.md](error-log.md) | Done: each layer rejects bad data with its own error |
| 2. Generated columns derive values in the engine | Setup | [setup.sql](setup.sql) (`energy_j` generated column) | Done |
| 3. Triggers enforce domain rules and maintain audit tables | Task 3, Task 5 (stretcher) | [triggers.sql](triggers.sql), [task3-output.txt](task3-output.txt), [task5-output.txt](task5-output.txt), [bench-repeat-output.txt](bench-repeat-output.txt) | Done: alarm and audit triggers; about 95% cost on 10,000 alarming inserts (1.3 µs each); BEFORE vs AFTER compared |
| 4. DML including UPSERT for idempotent ingestion | Task 2 | [task2.sql](task2.sql), [task2-output.txt](task2-output.txt), [ingest.py](ingest.py), [readings.csv](readings.csv) | Done: two runs, row count unchanged |
| 5. Access control (DCL) from server GRANTs to a local-first setup | Task 4 | [Access control without a server](#access-control-without-a-server), [task4-output.txt](task4-output.txt) | Done: view, read-only connection and read-only file instead of GRANT |

## What I built

| Topic | What I did |
|---|---|
| Constraints | `STRICT` tables with `PRIMARY KEY`, `NOT NULL`, `UNIQUE`, `CHECK` and `FOREIGN KEY` ([`setup.sql`](setup.sql)) |
| Generated column | `energy_j = value * interval_s`, computed by the database |
| UPSERT | Replay-safe ingestion with `ON CONFLICT ... DO UPDATE`, plus a Python ingest script ([`ingest.py`](ingest.py), [`readings.csv`](readings.csv)) |
| Triggers | An alarm trigger for vibration above 2.0 mm/s and an audit trigger for value changes ([`triggers.sql`](triggers.sql)) |
| Access control | A view, a read-only connection and a read-only file instead of `GRANT` |
| Stretcher | `BEFORE` vs `AFTER` trigger comparison |

## Key findings

- An unconstrained table accepted every junk row, including text in a REAL column and `'1e999'` stored as infinity.
- Each integrity layer rejected bad data with its own error: entity (`UNIQUE`), referential (`FOREIGN KEY`) and semantic (`CHECK`, `STRICT`). Errors are collected in [`error-log.md`](error-log.md).
- `CHECK` lets NULL through, and a plausible but wrong value (400 degC on an 80 degC machine) passes every constraint. A `CHECK` passes when its condition is true **or** unknown (NULL), so it needs `NOT NULL` next to it.
- The UPSERT kept the row count at 3 after running the ingest script twice on the same file, so a network retry cannot create duplicate readings.
- The alarm trigger nearly doubles the insert time in the worst case, where every row raises an alarm: 26 ms against 13 ms for 10,000 rows, about 95% or 1.3 µs per insert ([`bench_repeat.py`](bench_repeat.py), [`bench-repeat-output.txt`](bench-repeat-output.txt)). My first benchmark said about 25%, but it had only 3 runs and one outlier ([`bench-output.txt`](bench-output.txt)).
- With a `BEFORE INSERT` alarm trigger, a replayed reading created a duplicate alarm; with `AFTER INSERT` it did not. `AFTER INSERT` is the safer default, because it only runs once the row has passed every constraint.

## Access control without a server

A server database such as PostgreSQL has users and roles, and `GRANT` / `REVOKE` control who can read or write each table. SQLite is a library inside the application with no user accounts, so the boundary comes from other places: operating-system file permissions, a read-only connection (`?mode=ro`) and a view that exposes only a summary. That is enough for an edge gateway where one process writes and local readers look at the data, but it cannot separate different users' data in a multi-user web application.

## Pod study

I worked through the integrity layers with my pod, Smit, Chengpu Li and Sam Beza. We compared an unconstrained table with a constrained `STRICT` schema and discussed how `CHECK` treats NULL. The notes are in [`integrity-notes.md`](integrity-notes.md).

## Files

| File | Purpose |
|---|---|
| [`evidence.md`](evidence.md) | Full portfolio evidence for Tasks A to 5 |
| [`setup.sql`](setup.sql) | Creates `sensor` and `reading` |
| [`task1.sql`](task1.sql), [`task2.sql`](task2.sql), [`task3.sql`](task3.sql), [`task5.sql`](task5.sql) | Statements for each task |
| [`triggers.sql`](triggers.sql) | Trigger definitions |
| [`ingest.py`](ingest.py), [`readings.csv`](readings.csv) | UPSERT-based ingestion script and test data |
| [`bench.py`](bench.py), [`bench_repeat.py`](bench_repeat.py) | Trigger cost benchmark: first version (3 runs) and repeated version (30 runs) |
| [`taskA-output.txt`](taskA-output.txt), [`task1-output.txt`](task1-output.txt), [`task2-output.txt`](task2-output.txt), [`task3-output.txt`](task3-output.txt), [`task4-output.txt`](task4-output.txt), [`task5-output.txt`](task5-output.txt), [`bench-output.txt`](bench-output.txt), [`bench-repeat-output.txt`](bench-repeat-output.txt), [`triggers.txt`](triggers.txt) | Raw terminal output for each task |
| [`error-log.md`](error-log.md) | Log of errors hit and how I fixed them |
| [`integrity-notes.md`](integrity-notes.md) | Pod study notes |
| [`../Reflections/ref04.md`](../Reflections/ref04.md) | Reflection for this module |

The `.db` files are not committed. They are rebuilt from the scripts.

## How to reproduce (Windows PowerShell, from the repo root)

```powershell
Get-Content Module04/setup.sql | sqlite3 Module04/edge.db
sqlite3 Module04/edge.db ".read Module04/task1.sql"
sqlite3 Module04/edge.db ".read Module04/task2.sql"
python Module04/ingest.py Module04/edge.db Module04/readings.csv
sqlite3 Module04/edge.db ".read Module04/task3.sql"
python Module04/bench.py
python Module04/bench_repeat.py
```

Foreign keys are off by default in SQLite, so every session must run `PRAGMA foreign_keys = ON;` first (the scripts do this).

## Requirements

- SQLite 3.37 or newer (`STRICT` tables); I used 3.53.4
- Python 3.14

---

[Return to portfolio](../README.md)
