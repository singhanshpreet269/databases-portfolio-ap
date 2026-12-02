# Module 6b: Notes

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

See `decision-record.md`.