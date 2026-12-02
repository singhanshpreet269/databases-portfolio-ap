# Decision Record: Kortmann Storage Shapes

**Question:** Which workload lives in which engine, and what is the evidence?

| Workload | Engine | Why | Evidence | Cost accepted | What breaks if stale/missing? |
|---|---|---|---|---|---|
| Month-end report over two years | Parquet + DuckDB | A 2M-row aggregate is far faster than in the operational SQLite, and the single writer stays free | 6a: dashboard 1378 ms to 18 ms (78×), monthly 1054 ms to 17 ms (61×); Parquet 2.39 MB vs 112.51 MB; row count and sum match | A scripted refresh (`refresh.py`); the report can be up to a day old | Rerun `refresh.py`; the report shows the last complete day |
| Sensor/job ingest, every 30 s, crash must not lose rows | SQLite (`STRICT` tables, constraints, `UPSERT`) | Single-row writes are what SQLite does best, and a commit survives a crash. The database itself rejects bad data and makes replays safe | 6a boundary: 1,000 single-row inserts 1 ms in SQLite vs about 2,500 ms in DuckDB. Module 4: `ingest.py` run twice on the same file left `rows in reading: 3` both times (idempotent `UPSERT` on unique `(sensor_id, ts)`); `CHECK` rejected a 9000 degC reading (`CHECK constraint failed`); alarm trigger cost about 25% on 10,000 inserts (0.140 s vs 0.113 s average) | One writer at a time; the report must not block it; the alarm trigger adds about 25% per insert, which I accept for guaranteed alarms | A replayed batch after an outage would create duplicate readings without the `UPSERT`; without the constraints, impossible values would be stored |
| Vendor metadata that gains fields | SQLite JSON column (`meta`, with `CHECK (json_valid(meta))`) and an expression index on `$.vendor` | New vendor fields need no migration, and the document stays next to the relational row so joins to `machine` stay cheap | 6b: `SEARCH ... USING INDEX ix_device_vendor` with `json_extract(meta, '$.vendor')`, `SCAN device` with `meta ->> 'vendor'` | No column-level typing; no cheap joins on JSON values; the index only matches the exact expression | Without the index, every vendor filter scans all rows; the app must keep using the indexed expression |
| Dashboard session state | SQLite table `session(k PRIMARY KEY, v)` | Lookup by one key, in the engine already in the stack, with ACID writes and a safe multi-process story | 6b `kv_compare.py` (20,000 keys): shelve set 9.25 s / get 0.098 s; SQLite set 0.026 s / get 0.537 s | Reads are about 5× slower per lookup than shelve (27 µs vs 5 µs), which is not noticeable for a dashboard | Stale or lost sessions mean users log in again and refilter, which is annoying but not data loss |
| *(optional)* Concurrent users on the network | **TODO (Task 1, in class)** | | | | |

## If Kortmann could run only one engine, which would it be and what would break first?

**SQLite.** It handles ingest, session lookups and the JSON metadata well, and it is already the operational database. **The month-end report would break first**: a full scan of the two-year history took about 1.4 s in my 6a test (40 minutes in Lea's real case) and competes with the single writer, which is exactly why 6a moved the report to Parquet and DuckDB.

## Defence notes (fill in during the pod swap)

Questions the other pod will ask, with my answer:

1. **Which row has no measurement behind it?** The concurrent-users row until I do Task 1. The ingest row has Module 4 evidence, but I did not test a real crash, so "a commit survives a crash" rests on SQLite's ACID guarantee and not on my own crash test.
2. **Where does your choice duplicate data, and who updates it?** The Parquet file duplicates `report_history`. `refresh.py` rebuilds it and `--check` compares row count and total.
3. **What breaks if two people write at the same time?** **TODO:** my Task 1 result (two writers on one row, or the SQLite fallback with `database is locked`).
4. **Why is this a database and not three spreadsheets?** **TODO:** my own answer.

**The one row I changed after the defence:** **TODO** (what changed and why).