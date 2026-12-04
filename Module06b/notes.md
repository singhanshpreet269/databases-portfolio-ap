# Module 6b: Notes

[← Back to Portfolio Overview](../README.md) | [Reflection (`ref06b.md`)](../Reflections/ref06b.md)

## Task 1: The boundary (local vs. remote)

I did not capture the shared PostgreSQL session in class, so my own evidence for this task is the SQLite two-writer fallback: [`task1_concurrency.py`](task1_concurrency.py), output in [`task1-results.txt`](task1-results.txt).

**What the script does:** writer 1 starts `BEGIN IMMEDIATE` and updates machine 1 without committing. Writer 2, on a second connection with a 0.2 s timeout, tries to update a **different row** (machine 2).

**Result (saved run):**

```text
writer 2 blocked after 279.7 ms -> OperationalError: database is locked
parts_produced for machine 1 after writer 1 commit: 1
```

An earlier run gave 291.3 ms. The time is about the 0.2 s timeout I set plus overhead, so it shows *that* writer 2 was refused, not how long a lock normally lasts. SQLite locks the whole database file for writing, so writer 2 failed even though it touched another row. Writer 1's change was committed correctly.

**Three observations** (from my SQLite run; the PostgreSQL comparison is from the course material, not from my own run):
- **Easier:** no server, login or network setup. One file and a Python script were enough to run the test.
- **Harder:** only one writer at a time. A second writer cannot write at all while the first holds the lock, even on a different row, so the application has to retry or wait.
- **A failure mode an embedded database does not have:** a client-server database adds a service and network dependency, so all clients can fail at once when the server is down while the front end is still reachable. I did not observe this myself; it follows from the architecture described in class.

## Task 2: The shape (JSON column)

[`json_bench.py`](json_bench.py) stores vendor metadata as JSON in SQLite, with `CHECK (json_valid(meta))` and an expression index on `$.vendor`. Output: [`json_bench_output.txt`](json_bench_output.txt).

| Query | Plan |
|---|---|
| `WHERE json_extract(meta, '$.vendor') = 'Fanuc'` | `SEARCH device USING INDEX ix_device_vendor` |
| `WHERE meta ->> 'vendor' = 'Fanuc'` | `SCAN device` |

**Why `->>` loses the index:** SQLite only uses an expression index when the query contains exactly the same expression as the index, and `meta ->> 'vendor'` is a different expression from `json_extract(meta, '$.vendor')`, so the planner falls back to scanning every row.

**What the JSON column gives and costs:** New vendor fields need no table migration, and the document stays next to the relational row. But there is no column-level typing, no cheap join on JSON values, and the index only matches the exact expression it was built on.

## Task 2: Key-value benchmark ([`kv_compare.py`](kv_compare.py), 20,000 keys)

| | shelve | SQLite |
|---|---|---|
| set | 9.25 s | 0.026 s |
| get | 0.098 s | 0.537 s |

- shelve wrote one key at a time, and its Windows backend is slow at writes. SQLite wrote everything in a single transaction, so the write gap is partly a method difference and not only an engine difference.
- shelve reads about 5x faster (about 5 µs vs 27 µs per lookup), which is a small absolute gap for a dashboard.

**I would ship SQLite for dashboard sessions.** Both lookups take microseconds, so the read gap does not matter for a dashboard. SQLite is already in the stack, gives ACID writes, and is safe when more than one process writes. The backend of shelve differs between platforms.

**One thing SQLite can do that shelve cannot:** query across sessions, for example "how many users filtered by city last week?" with a `GROUP BY`. With shelve I would have to load every key and count in Python.

## Task 3: The decision

See [`decision-record.md`](decision-record.md).