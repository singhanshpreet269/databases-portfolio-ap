# Reflection 06b: Module 6b — Polyglot Persistence and the Decision

[← Back to Portfolio Overview](../README.md) | [Module 6b Notes](../Module06b/notes.md) | [Decision Record](../Module06b/decision-record.md)

## What I did

I tested three storage shapes against the engine Kortmann already runs. For the boundary between local and remote I ran a two-writer test on one SQLite file. For the shape of the data I stored vendor metadata as a JSON column with an expression index, and I compared Python's `shelve` with a SQLite key-value table for dashboard sessions. I then wrote a decision record that puts each Kortmann workload in one engine, with the evidence for it.

## What I measured

- **Two writers on one file** ([`task1-results.txt`](../Module06b/task1-results.txt)): writer 1 held `BEGIN IMMEDIATE` on machine 1; writer 2, with a 0.2 s timeout, tried to update machine 2 and failed after 279.7 ms with `database is locked`. Writer 1's change was committed correctly.
- **JSON column** ([`json_bench_output.txt`](../Module06b/json_bench_output.txt)): `json_extract(meta, '$.vendor')` gives `SEARCH device USING INDEX ix_device_vendor`, while `meta ->> 'vendor'` gives `SCAN device`.
- **Key-value, 20,000 keys:** shelve set 9.25 s and get 0.098 s; SQLite set 0.026 s and get 0.537 s.

## What I learned

SQLite locks the whole file for writing, not a row. Writer 2 touched a different machine and was still refused, so with SQLite the application has to wait or retry, and `busy_timeout` decides how long it waits. A server database locks rows instead, but it brings a service, accounts and a network that can fail for every client at once.

An expression index is only used when the query contains exactly the same expression. `->>` and `json_extract` return the same value, but to the planner they are different expressions, so the index is silently ignored.

Comparing two engines only means something when the method is the same. shelve wrote one key at a time and SQLite wrote everything in one transaction, so most of the 9.25 s against 0.026 s is a method difference, not an engine difference.

## What surprised me

That an operator which looks like shorthand (`->>`) turns a `SEARCH` into a `SCAN` with no warning. The plan was the only place where I could see it.

## What is still unclear or unfinished

- I did not capture the shared PostgreSQL session in class, so the server side of Task 1 is from the course material, not my own measurement.
- I did not test a real crash, so "a commit survives a crash" rests on SQLite's ACID guarantee and not on my own test.
- The pod swap and defence of the decision record are done: I defended it with the questions and answers in the [decision record](../Module06b/decision-record.md).

## Link to the final project

The two-writer test became the team's question in ShelfWise: several programs (sensors, receiving, picking) write to one SQLite file. Roberto's T-34 test answered it with the same idea at a larger scale: with WAL, `busy_timeout` 5000 ms and `BEGIN IMMEDIATE`, 0 of 3,906 writes were refused, so the team kept SQLite instead of moving to PostgreSQL. My own triggers in ShelfWise (T-30, T-36) also rely on one writer at a time.

## What I would do differently

I would set a realistic `busy_timeout` in the first test, so that it shows how long a writer waits in practice and not only that it can be refused.

---

[← Back to Portfolio Overview](../README.md) | [Module 6b Notes](../Module06b/notes.md)
