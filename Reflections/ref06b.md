# Module 6b: Notes

[← Back to Portfolio Overview](../README.md) | [Reflection 6b](../Reflections/ref06b.md) | [Decision Record](decision-record.md)

## Task 1: The boundary (local vs. remote)

Evidence for this task is added after I run it: the shared PostgreSQL session in class, or the SQLite two-writer script `two_writers.py` (see below).

**Three observations** (fill in from my own run):
- Easier: TODO
- Harder: TODO
- A failure mode an embedded database does not have: TODO

## Task 2: The shape (JSON column)

`json_bench.py` stores vendor metadata as JSON in SQLite, with `CHECK (json_valid(meta))` and an expression index on `$.vendor`. Output: `json_bench_output.txt`.

| Query | Plan |
|---|---|
| `WHERE json_extract(meta, '$.vendor') = 'Fanuc'` | `SEARCH device USING INDEX ix_device_vendor` |
| `WHERE meta ->> 'vendor' = 'Fanuc'` | `SCAN device` |

**Why `->>` loses the index:** SQLite only uses an expression index when the query contains exactly the same expression as the index, and `meta ->> 'vendor'` is a different expression from `json_extract(meta, '$.vendor')`, so the planner falls back to scanning every row.

**What the JSON column gives and costs:** New vendor fields need no table migration, and the document stays next to the relational row. But there is no column-level typing, no cheap join on JSON values, and the index only matches the exact expression it was built on.

## Task 2: Key-value benchmark (`kv_compare.py`, 20,000 keys)

| | shelve | SQLite |
|---|---|---|
| set | 9.25 s | 0.026 s |
| get | 0.098 s | 0.537 s |

- shelve wrote one key at a time, and its Windows backend is slow at writes. SQLite wrote everything in a single transaction, so the write gap is partly a method difference and not only an engine difference.
- shelve reads about 5x faster (about 5 µs vs 27 µs per lookup), which is a small absolute gap for a dashboard.

**I would ship SQLite for dashboard sessions.** Both lookups take microseconds, so the read gap does not matter for a dashboard. SQLite is already in the stack, gives ACID writes, and is safe when more than one process writes. The backend of shelve differs between platforms.

**One thing SQLite can do that shelve cannot:** query across sessions, for example "how many users filtered by city last week?" with a `GROUP BY`. With shelve I would have to load every key and count in Python.

## Task 3: The decision

The full record is in [`decision-record.md`](decision-record.md). The question it answers: **which workload lives in which engine, and what is the evidence?**

| Workload | Engine | Key evidence |
|---|---|---|
| Month-end report over two years | Parquet + DuckDB | Module 6a: dashboard 1378 ms to 18 ms (78×), monthly 1054 ms to 17 ms (61×); Parquet 2.39 MB vs 112.51 MB; row count and sum match |
| Sensor/job ingest every 30 s, a crash must not lose rows | SQLite (`STRICT`, constraints, `UPSERT`) | 1,000 single-row inserts take 1 ms in SQLite vs about 2,500 ms in DuckDB. Module 4: running `ingest.py` twice left 3 rows both times, `CHECK` rejected a 9000 degC reading, and the alarm trigger cost about 25% on 10,000 inserts |
| Vendor metadata that gains fields | SQLite `JSON` column with `CHECK (json_valid(meta))` and an expression index on `$.vendor` | `json_extract(...)` gives `SEARCH`, `meta ->> 'vendor'` gives `SCAN` |
| Dashboard session state | SQLite table `session(k PRIMARY KEY, v)` | 20,000 keys: shelve set 9.25 s and get 0.098 s, SQLite set 0.026 s and get 0.537 s |
| *(optional)* Concurrent users on the network | TODO after my Task 1 run | |

**Costs I accept:**
- The report can be up to a day old, and a scripted refresh (`refresh.py`) keeps it current.
- SQLite allows one writer at a time, so the report must not block it.
- The JSON column has no column-level typing, and its index only matches the exact expression.
- SQLite session reads are about 5× slower per lookup than shelve (27 µs vs 5 µs), which a dashboard won't notice.

**If Kortmann could run only one engine, it would be SQLite.** It handles ingest, session lookups and the JSON metadata well. The month-end report would break first: a full scan of the two-year history took about 1.4 s in my 6a test and competes with the single writer, which is why 6a moved the report to Parquet and DuckDB.

### Defence notes

1. **Which row has no measurement behind it?** The concurrent-users row, until I finish Task 1. The ingest row has Module 4 evidence, but I did not test a real crash, so "a commit survives a crash" rests on SQLite's ACID guarantee and not on my own test.
2. **Where does your choice duplicate data, and who updates it?** The Parquet file duplicates `report_history`. `refresh.py` rebuilds it, and `--check` compares row count and total against SQLite.
3. **What breaks if two people write at the same time?** In SQLite only one writer holds the database at a time, so a second writer waits or fails with `database is locked`. A server database locks at row level instead. TODO: add my own Task 1 result.
4. **Why is this a database and not three spreadsheets?** A database enforces rules on every write (types, `UNIQUE`, `CHECK`, foreign keys), makes retries safe with `UPSERT`, keeps changes atomic when a crash happens halfway, and finds rows quickly with indexes. A spreadsheet checks none of this.

**The one row I changed after the defence:** TODO (what changed and why).

---

[Return to portfolio](../README.md)