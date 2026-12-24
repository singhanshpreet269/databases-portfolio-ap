# Reflection 04: Module 04 — Data Integrity, Constraints & Edge Triggers

[← Back to Portfolio Overview](../README.md) | [Module 04 Overview](../Module04/README.md)

**Topic:** Module 4 — making the database refuse bad data (`STRICT` tables, `CHECK`, foreign key and `UNIQUE` constraints, a generated column, `UPSERT` ingestion, triggers, and access control without a server)

---

## 1. Key Take-Aways & Advice
- **Integrity has three layers, and I saw each one reject bad data.** Entity (`UNIQUE constraint failed`), referential (`FOREIGN KEY constraint failed`) and semantic (`CHECK constraint failed`, and `cannot store TEXT value in REAL column` from `STRICT`), each with its own error message.
- **Constraints block the impossible, not the unlikely.** `CHECK` lets NULL through, so `NOT NULL` is a separate job. And 400 degC on an 80 degC machine passes every constraint, so catching it needs per-sensor limits or a trigger.
- **Foreign keys are off by default in SQLite.** They only worked because `PRAGMA foreign_keys = ON` was set in that connection, so it has to be set on every new connection.
- **Design for replay from day one.** A unique index on `(sensor_id, ts)` plus `INSERT ... ON CONFLICT DO UPDATE` made `ingest.py` idempotent: running it twice on the same file left `rows in reading: 3` both times, and a replayed reading updated its value (41.5 to 41.7) without creating a duplicate.
- **Advice:** Always try to break a constraint with a bad insert before you trust it, and choose trigger timing deliberately (see below).

## 2. What Was Good?
- **Seeing the database say no.** Out-of-range temperatures (9000), text in a `REAL` column (`'hot'`), a missing sensor (99) and a duplicate sensor each produced an exact error, which made abstract schema rules concrete.
- **The generated column.** `energy_j = value * interval_s` is computed by the database, so no application can compute it wrongly (41.5 × 1 s = 41.5).
- **Triggers without application code.** A vibration reading of 2.7 created an alarm row, and updating it to 1.4 created an audit row with the old value (2.7), the new value (1.4) and a timestamp, with no application code involved.
- **Measuring the cost.** The alarm trigger added about 25% on average to 10,000 inserts (0.140 s with the trigger vs 0.113 s without), though one run was an outlier, so I treat the number as indicative. *Correction, 24 December 2026: a repeated benchmark with 30 runs, made with Claude, gives about 95% (1.3 µs per insert) when every row raises an alarm. The outlier had hidden most of the cost; see the [evidence](../Module04/evidence.md#task-3-triggers-for-alarms-and-audit).*

## 3. What Was Difficult & Where I Struggled
- **Bash commands in Windows PowerShell.** The module's commands are written for bash (heredocs, `chmod`), so I had to translate them. For example, I used the `IsReadOnly` attribute (`Set-ItemProperty ... -Name IsReadOnly -Value $true`) instead of `chmod 444`, and I unlocked the file again afterwards.
- **Telling a constraint from a trigger.** It took me a while to see that constraints reject impossible values while triggers react to valid ones (alarms, audit), and that each belongs in the database for a different reason.

## 4. Good / Fun Struggling & Exploration
- **Breaking my own trigger (stretcher).** In my experiment a `BEFORE INSERT` alarm trigger created a duplicate alarm when a reading was replayed through the `UPSERT`, while `AFTER INSERT` did not. That showed me why `AFTER` is the right timing: alarm and audit rows should only describe changes that actually landed in the table.
- **What does an unconstrained table accept?** In Task A the plain table accepted all five junk rows (including an infinite value from `'1e999'`), and the constrained twin rejected most of them, which is the clearest way I found to see what a schema buys.

## 5. How I Verified AI Suggestions
I treated any LLM-written SQL as a draft. I checked constraints by actively trying to break them, and I checked the `UPSERT` by running the ingest twice and comparing the row counts. One point I did not take on trust was how `CHECK` treats `NULL`: a general description says `CHECK` rejects bad values, but my Task A run showed that a `NULL` in the `value` column is accepted, because `NULL` makes the condition unknown, not false. Only `NOT NULL` blocks it.

## 6. Interaction with Peers & Instructors
My pod (Smit, Chengpu and I) ran Task A on our own machines and compared the results, then discussed the constraints for Task B; the notes are in [`integrity-notes.md`](../Module04/integrity-notes.md). We agreed that `CHECK` with `NULL` values was the most counterintuitive constraint to get right.

## 7. Help & Extra Work
- **Who helped me / whom I helped:** I worked with Smit and Chengpu from my pod, and we helped each other with the tasks and the notes.
- **Extra implementation:** I kept scripts and raw outputs for every task in `Module04/` (`setup.sql`, `ingest.py`, `bench.py`, the `task*-output.txt` files and [`integrity-notes.md`](../Module04/integrity-notes.md)), so the whole database can be rebuilt from the scripts alone.

## 8. What I Would Do Differently / Next Steps
- Run the trigger benchmark more times to smooth out the outlier (done on 24 December 2026, see the correction above).
- Add per-sensor limits, so plausible but wrong values (like 400 degC on an 80 degC machine) are caught too.

---

[← Back to Portfolio Overview](../README.md) | [Module 4](../Module04/README.md)