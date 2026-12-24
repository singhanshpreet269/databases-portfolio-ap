# Module 4: Data Integrity, Constraints & Edge Triggers

[← Back to Module 04 README](README.md) | [Back to Portfolio Overview](../README.md) | [Reflection (`ref04.md`)](../Reflections/ref04.md)

**Database:** SQLite 3.53.4 (`edge.db`), Windows PowerShell, Python 3.14
**Scenario:** machine-shop telemetry at the edge. The database itself has to refuse bad data, raise alarms and keep an audit trail, because there is no server or DBA to fix it afterwards.

## Learning goals and where they are evidenced

| Learning goal | Evidence |
|---|---|
| 1. Constraint toolkit (`NOT NULL`, `UNIQUE`, `CHECK`, keys, `STRICT`) | [Task A](#task-a-what-does-an-unconstrained-table-accept), [Task 1](#task-1-prove-the-constraints-reject) |
| 2. Generated columns | [Task 1](#task-1-prove-the-constraints-reject) (`energy_j`) |
| 3. Triggers for domain rules and audit | [Task 3](#task-3-triggers-for-alarms-and-audit), [Task 5](#task-5-before-vs-after-triggers) |
| 4. DML with UPSERT for idempotent ingestion | [Task 2](#task-2-idempotent-ingestion-with-upsert) |
| 5. Access control (DCL) in an embedded world | [Task 4](#task-4-access-control-without-a-server) |

## Files in `Module04/`

| File | Purpose |
|---|---|
| [`setup.sql`](setup.sql) | Creates `sensor` and `reading` (STRICT, constraints, generated column) |
| [`task1.sql`](task1.sql), [`task2.sql`](task2.sql), [`task3.sql`](task3.sql), [`task5.sql`](task5.sql) | Statements for each task |
| [`triggers.sql`](triggers.sql) | Trigger definitions |
| [`ingest.py`](ingest.py), [`readings.csv`](readings.csv) | UPSERT-based ingestion script and test data |
| [`bench.py`](bench.py), [`bench_repeat.py`](bench_repeat.py) | Trigger cost benchmark: first version (3 runs) and repeated version (30 runs) |
| [`taskA-output.txt`](taskA-output.txt), [`task1-output.txt`](task1-output.txt), [`task2-output.txt`](task2-output.txt), [`task3-output.txt`](task3-output.txt), [`task4-output.txt`](task4-output.txt), [`task5-output.txt`](task5-output.txt), [`bench-output.txt`](bench-output.txt), [`bench-repeat-output.txt`](bench-repeat-output.txt), [`triggers.txt`](triggers.txt) | Raw outputs |
| [`error-log.md`](error-log.md) | Errors hit and how they were fixed |
| [`integrity-notes.md`](integrity-notes.md) | Pod study notes |

---

## Task A: What does an unconstrained table accept?

**Goal:** see which junk an unconstrained table lets through, then repeat the same inserts against a constrained twin. Raw output: [`taskA-output.txt`](taskA-output.txt).

**Unconstrained table `t`** (no constraints): all 5 inserts were accepted.

| Row stored | Why it is wrong |
|---|---|
| `1, temp_c, 9000.0` | Physically impossible temperature |
| `1, temp_c, hot` | Text stored in a REAL column (SQLite is dynamically typed) |
| `2, bogus, -500.0` | Unknown metric, and below absolute zero |
| `NULL, '', -1.0` | Missing id and empty metric |
| `-5, x, Inf` | Negative id; the text `'1e999'` became infinity |

**Constrained table `t2`** (`STRICT`, `PRIMARY KEY`, `NOT NULL` on metric, two `CHECK`s):

```sql
CREATE TABLE t2(
  sensor_id INTEGER PRIMARY KEY,
  metric TEXT NOT NULL CHECK (metric IN ('temp_c','vib_rms','spindle_load')),
  value REAL CHECK (value BETWEEN -273.15 AND 5000)
) STRICT;
```

| Insert | Result | Layer |
|---|---|---|
| value 9000 | `CHECK constraint failed: value BETWEEN -273.15 AND 5000` | Semantic (domain) |
| value `'hot'` | `cannot store TEXT value in REAL column t2.value` | Semantic (STRICT typing) |
| metric `'bogus'` | `CHECK constraint failed: metric IN ('temp_c','vib_rms','spindle_load')` | Semantic (domain) |
| `sensor_id` 4 a second time | `UNIQUE constraint failed: t2.sensor_id` | Entity |
| value NULL | **Accepted** | none |
| value 400 | **Accepted** | none |

**Follow-up questions**
- **What does `CHECK` do with NULL?** It lets it through. `CHECK` only rejects when the condition is false, and NULL makes it "unknown". Only `NOT NULL` blocks it, so the two constraints do different jobs.
- **Which wrong value still gets in?** 400 degC passes every constraint, even if the machine tops out at 80 degC. Constraints enforce what is *impossible*, not what is *unlikely*. Catching it needs per-sensor limits or a trigger.

---

## Task 1: Prove the constraints reject

Statements: [`task1.sql`](task1.sql). Raw output: [`task1-output.txt`](task1-output.txt). Each statement was run against `edge.db` with `PRAGMA foreign_keys = ON`.

| Statement | Exact error | Layer |
|---|---|---|
| Temperature 9000 | `CHECK constraint failed: value >= -273.15 AND value <= 5000` | Semantic (domain) |
| Value `'hot'` | `cannot store TEXT value in REAL column reading.value` | Semantic (STRICT) |
| Sensor 99 (does not exist) | `FOREIGN KEY constraint failed` | Referential |
| Second `cnc-01` + `temp_c` sensor | `UNIQUE constraint failed: sensor.machine_id, sensor.metric` | Entity |

**Generated column:** the valid row (value 41.5, interval 1 s) returned:

```
reading_id | value | interval_s | energy_j
1          | 41.5  | 1          | 41.5
```

`energy_j = value * interval_s` is computed by the database, so no application can compute it wrongly.

**What this proves:** all three integrity layers (entity, referential, semantic) were seen rejecting bad data. Foreign keys only work because the pragma was switched on in that connection; SQLite leaves it off by default.

---

## Task 2: Idempotent ingestion with UPSERT

Statements: [`task2.sql`](task2.sql). Script: [`ingest.py`](ingest.py) with [`readings.csv`](readings.csv). Raw output: [`task2-output.txt`](task2-output.txt).

**Problem:** after a network outage the gateway replays readings. Replays must not create duplicates.

**Solution:** a unique index makes `(sensor_id, ts)` a natural key, so a replayed reading collides with the existing row. `ON CONFLICT ... DO UPDATE` then updates the value instead of failing or inserting a copy.

```sql
CREATE UNIQUE INDEX ux_reading_sensor_ts ON reading(sensor_id, ts);

INSERT INTO reading(sensor_id, ts, value, interval_s)
VALUES (1,'2026-03-01 08:00:00', 41.7, 1)
ON CONFLICT(sensor_id, ts) DO UPDATE SET value = excluded.value;
```

**Result:**

```
1|2026-03-01 08:00:00|41.7
1|2026-03-01 08:00:01|42.0
```

The reading at 08:00:00 had value 41.5 and now has 41.7. It appears **once**, so the conflict was resolved as an update, not a duplicate.

**Python ingest (`ingest.py`):** reads the CSV and runs the same UPSERT with `executemany` in one transaction. It was run twice on the same file:

```
rows in reading: 3
rows in reading: 3
```

**What this proves:** the row count is identical after the second run, so the ingest is idempotent and a network retry cannot create duplicate readings.

---

## Task 3: Triggers for alarms and audit

Statements: [`task3.sql`](task3.sql), [`triggers.sql`](triggers.sql). Raw output: [`task3-output.txt`](task3-output.txt), [`triggers.txt`](triggers.txt).

**Goal:** enforce a rule and keep an audit trail inside the database, so no application can forget either.

| Trigger | Timing | Fires when | Action |
|---|---|---|---|
| `trg_vib_alarm` | AFTER INSERT on `reading` | a `vib_rms` value is above 2.0 mm/s | inserts a row into `alarm` |
| `trg_reading_audit` | AFTER UPDATE OF `value` on `reading` | a reading's value changes | inserts old and new value into `audit` |

```sql
CREATE TRIGGER trg_vib_alarm
AFTER INSERT ON reading
FOR EACH ROW
WHEN NEW.value > 2.0 AND (SELECT metric FROM sensor WHERE sensor_id = NEW.sensor_id) = 'vib_rms'
BEGIN
    INSERT INTO alarm(sensor_id, ts, value, reason)
    VALUES (NEW.sensor_id, NEW.ts, NEW.value, 'vibration over 2.0 mm/s');
END;

CREATE TRIGGER trg_reading_audit
AFTER UPDATE OF value ON reading
FOR EACH ROW
BEGIN
    INSERT INTO audit(reading_id, old_value, new_value)
    VALUES (NEW.reading_id, OLD.value, NEW.value);
END;
```

`AFTER` is the right timing: alarm and audit rows should only describe changes that actually landed in the table.

**Test and result**

| Statement | Effect | Row produced |
|---|---|---|
| Insert vibration reading 2.7 on sensor 2 | alarm trigger fired | `1\|2\|2026-03-01 09:00:00\|2.7\|vibration over 2.0 mm/s` |
| Update that reading to 1.4 | audit trigger fired | `1\|4\|2.7\|1.4\|2026-10-31 14:24:05` |

**What this proves:** both rows appeared without any application code. The audit row keeps the old value (2.7) and the new value (1.4), and the timestamp was filled in by the database.

**Trigger cost** ([`bench.py`](bench.py), [`bench-output.txt`](bench-output.txt)): 10,000 inserts of value 2.5 (worst case: every row fires the alarm), 3 runs each.

| Run | With trigger (s) | Without trigger (s) |
|---|---|---|
| 1 | 0.1323 | 0.0700 |
| 2 | 0.1313 | 0.0929 |
| 3 | 0.1557 | 0.1746 |
| Average | 0.140 | 0.113 |

**First interpretation (superseded):** about 25% on average. Run 3 is an outlier (the run without the trigger was slower), so three runs were not enough.

**Repeated benchmark** ([`bench_repeat.py`](bench_repeat.py), [`bench-repeat-output.txt`](bench-repeat-output.txt); written and run with Claude on 24 December 2026, SQLite 3.53.1): the same 10,000 inserts, 30 runs per variant in alternating order, the whole benchmark repeated three times.

| Benchmark | With trigger (median) | Without trigger (median) | Cost |
|---|---|---|---|
| 1 | 26.3 ms | 13.4 ms | 97% |
| 2 | 25.7 ms | 13.2 ms | 95% |
| 3 | 25.9 ms | 13.3 ms | 94% |

**Interpretation:** when every row raises an alarm, the trigger costs about 95%, or 1.3 µs per insert, because each insert also looks up the sensor's metric and writes a second row. The outlier in the first benchmark hid most of this. The absolute times also differ from the first benchmark, so only the comparison within one benchmark counts. Readings that raise no alarm skip the second row; I did not measure that case.

**Takeaway:** a trigger on a hot ingest path is a design decision. Doubling the insert time sounds bad, but 1.3 µs per reading is nothing for a sensor that sends one reading per second. The cost is acceptable and the guarantee (no missed alarms, no unaudited changes) is worth it.

---

## Task 4: Access control without a server

Raw output: [`task4-output.txt`](task4-output.txt).

**Goal:** SQLite has no `GRANT`, so show the embedded substitutes: a view that exposes a safe subset, a read-only file, and a read-only connection.

```sql
CREATE VIEW machine_health AS
SELECT s.machine_id, s.metric, MAX(r.value) AS peak, COUNT(*) AS n
FROM sensor s JOIN reading r USING(sensor_id)
GROUP BY s.machine_id, s.metric;
```

| Test | Command | Result |
|---|---|---|
| Read via view | `sqlite3 -readonly Module04/edge.db "SELECT * FROM machine_health;"` | `cnc-01, temp_c, 42.0, 2` and `cnc-01, vib_rms, 1.4, 2` |
| Write, read-only connection | `sqlite3 -readonly Module04/edge.db "DELETE FROM reading;"` | `attempt to write a readonly database` |
| Write, read-only file | `Set-ItemProperty Module04/edge.db -Name IsReadOnly -Value $true`, then `sqlite3 Module04/edge.db "DELETE FROM reading;"` | `attempt to write a readonly database` |
| Data intact | `SELECT COUNT(*) FROM reading;` | 4 |

On Windows the file-level lock is the read-only attribute (`IsReadOnly`), the equivalent of `chmod 444` on Linux. The file was unlocked afterwards with `-Value $false`.

**What this proves:** both writes were blocked and no data was lost. The view lets a report reader see peaks and counts without access to individual readings.

**How this differs from PostgreSQL**

A PostgreSQL server has its own users and roles, so `GRANT` and `REVOKE` can give each person different rights on each table or column, even though everyone connects to the same database. SQLite has no users: whoever can open the file can read everything, so access control moves to the file system permissions, to views that expose only a safe subset, and to read-only connections. That is acceptable on an edge gateway, where the plant owns the machine and only a few trusted programs touch the file. It is not acceptable for a multi-tenant web app, because all tenants' requests would run through one process with the same file rights, so per-user permissions cannot be enforced.

---

## Task 5: BEFORE vs AFTER triggers

Statements: [`task5.sql`](task5.sql). Raw output: [`task5-output.txt`](task5-output.txt).

**Goal:** compare the original `AFTER INSERT` alarm trigger with a `BEFORE INSERT` version when the gateway replays a reading through the UPSERT. Each variant ran the same three steps and the alarm count was read after each one:

- **A:** insert a reading that violates the `CHECK` (value 9999).
- **B1:** insert a new alarming reading (3.0).
- **B2:** replay the same reading via UPSERT.

**Alarm counts**

| Step | `AFTER INSERT` | `BEFORE INSERT` |
|---|---|---|
| Start | 1 | 2 |
| A: reading rejected by `CHECK` (9999) | 1 | 2 |
| B1: new alarming reading 3.0 | 2 | 3 |
| B2: replay of the same reading via UPSERT | **2** | **4** |

The `CHECK` error was the same in both runs:

```
CHECK constraint failed: value >= -273.15 AND value <= 5000
```

(The `NativeCommandError` block in the raw file is only PowerShell wrapping SQLite's error message when stderr is redirected with `2>&1`; it is not a separate failure.)

**What this shows**
- **A:** the rejected row left no alarm behind in either variant. SQLite rolls back the whole failed statement, including anything the trigger inserted, so a rejected row cannot leave a stray alarm.
- **B1:** both variants raise one alarm for a genuinely new reading.
- **B2:** this is the difference. With `AFTER INSERT` the count stayed at 2. With `BEFORE INSERT` it rose from 3 to 4, so the replay created a **duplicate alarm**.

**Why:** a `BEFORE INSERT` trigger fires before SQLite has checked whether the row conflicts with an existing one, so it runs on the replayed reading even though the UPSERT then turns that insert into an update. An `AFTER INSERT` trigger only runs when a new row was actually inserted, and the `DO UPDATE` path counts as an update, so the replay raises no second alarm.

**Takeaway:** for alarms on an idempotent ingest path, `AFTER INSERT` is the safer default, because a replay must not raise the same alarm twice.

**Triggers present in `edge.db` after the experiment** (the original `AFTER INSERT` alarm trigger is still in place):

| Name | Timing | On table |
|---|---|---|
| `trg_vib_alarm` | AFTER INSERT | `reading` |
| `trg_reading_audit` | AFTER UPDATE OF `value` | `reading` |
