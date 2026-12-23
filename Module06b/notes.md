# Module 6b: Notes

[← Back to Portfolio Overview](../README.md) | [Reflection (`ref06b.md`)](../Reflections/ref06b.md)

## Learning-goal evidence map

Goals from the [Module 6b workbook](https://github.com/iotempire/iotempire-teaching/blob/main/full-classes/hsbi-databases-10d/modules/06b-polyglot-persistence.md). The goals are quoted from the professor's workbook. The last column is my own check of what the evidence shows and where it stops; it is not an instructor assessment.

| Learning goal (workbook) | Task | Evidence | Status / limits |
|---|---|---|---|
| 1. JSON in SQLite with json_extract/json_each and an expression index | [Task 2: the shape](#task-2-the-shape-json-column) | [json_bench.py](json_bench.py), [json_bench_output.txt](json_bench_output.txt) | Done: `json_extract` uses the index (SEARCH), `->>` does not (SCAN) |
| 2. Implement and evaluate a key-value access pattern against SQLite | [Task 2: key-value](#task-2-key-value-benchmark-kv_comparepy-20000-keys) | [kv_compare.py](kv_compare.py), timings in this file | Done: 20,000 keys; the two methods used different transaction scopes |
| 3. Explain ACID vs. BASE and CAP for the systems actually run | [ACID, BASE and CAP](#acid-base-and-cap-in-terms-of-the-systems-i-ran-learning-goal-3) | [task1-results.txt](task1-results.txt), [decision-record.md](decision-record.md) | Explained against my own runs; no distributed or replicated system was tested |
| 4. Choose an engine per workload and defend it with a measurement | [Task 3](#task-3-the-decision) | [decision-record.md](decision-record.md), [project_ticket.md](project_ticket.md) | Done: decision record with measurements, defended in the pod swap |
| 5. What changes and gets harder when the data lives on a server | [Task 1: the boundary](#task-1-the-boundary-local-vs-remote) | [task1_concurrency.py](task1_concurrency.py), [task1-results.txt](task1-results.txt) | SQLite two-writer test measured (refused after 279.7 ms); the PostgreSQL session was not captured |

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

## ACID, BASE and CAP, in terms of the systems I ran (learning goal 3)

*Drafted with Claude (Claude Code) on 23 December 2026 from my own measurements; checked against my evidence files.*

**ACID (atomicity, consistency, isolation, durability).** SQLite and PostgreSQL are both ACID databases. My evidence:
- **Atomicity:** in ShelfWise, my atomic-picking trigger (T-30) writes all pick movements of an order or none: an order with one held line stays `allocated` with no movement (23/23 checks).
- **Consistency:** constraints and triggers refuse invalid data on every write, for example `CHECK`, `UNIQUE` and foreign keys in Module 4.
- **Isolation:** in my two-writer test ([`task1-results.txt`](task1-results.txt)) writer 1 held `BEGIN IMMEDIATE`; writer 2 was refused after 279.7 ms with `database is locked`, even on a different row, so it never saw or overwrote half-finished work. SQLite isolates by locking the whole file.
- **Durability:** a committed transaction survives a crash. I did not test a real crash, so this rests on SQLite's guarantee, not on my own measurement.

**BASE (basically available, soft state, eventually consistent).** BASE systems keep accepting reads and writes, for example on several replicas, and let copies disagree for a while until they converge. None of the engines I ran is a BASE database. The closest thing I built is the Parquet copy in [Module 6a](../Module06a/duckdb-notes.md): it is a soft-state, eventually consistent copy of SQLite, stale until `refresh.py` runs, and `refresh.py --check` is how I detect the difference. The Module 5 staleness demo ([`staleness.md`](../Module05/staleness.md)) shows the same: the denormalized report disagrees with the source after an update until it is rebuilt.

**CAP (consistency, availability, partition tolerance).** When the network between copies of the data breaks (a partition), a distributed system must choose: refuse requests to stay consistent, or answer with possibly stale data to stay available.
- **SQLite** is one file on one machine, so there is no network and no partition; CAP does not really apply.
- **A single PostgreSQL server** (the shared server in class) is one copy too: a client that cannot reach it gets no answer at all, so it keeps consistency and gives up availability. I did not capture that session myself; this is from the course material.
- **The same choice on a small scale:** SQLite refused my second writer rather than letting two versions exist, choosing consistency over availability.

**Limits:** I did not run a replicated or distributed database, so no partition was tested. These are explanations grounded in the single-node systems I used.
