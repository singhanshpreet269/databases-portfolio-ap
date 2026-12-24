# Reflection 03: Module 03 — LLM-Assisted SQL & Query Profiling

[← Back to Portfolio Overview](../README.md) | [Module 03 Overview](../Module03/README.md)

## Key Take-Away & Advice
- **Take-Away:** A query that runs and returns a plausible number is not evidence. On `warehouse.db` (60,000 orders and 240,000 order lines, built by [`setup.sql`](../Module03/setup.sql)), the plan, the edge cases and my own relational algebra check were what told me whether a query was right.
- **Advice:** Read `EXPLAIN QUERY PLAN` first and treat the clock as a symptom. A changed plan is stronger evidence than a few milliseconds, and never build SQL by pasting user input into a string: use bound parameters.

## What Was Good
- **Using an LLM without blind trust.** I had an LLM write the revenue-per-city query and then checked three things: `COUNT(DISTINCT customer_id)` is needed (otherwise the count would be about 40,000 order lines per city instead of 500 customers), the date filter must be a half-open range, and `ordered_on` must stay bare so an index can be used. I also read the plan (`SCAN ol`, then primary-key `SEARCH` on `o`, `c`, `p`).
- **Plans that changed.** `ix_orders_ordered_on` left the dashboard plan unchanged but made the single-day lookup about 20× faster (`SCAN` to `SEARCH`). The same `ix_orderline_product` index that the dashboard never used made `product_id = 42` about 150× faster.
- **The correlated subquery.** In Task 5 it took about 1.2 seconds without an index and 1.6 ms with `orders(customer_id, status)`. The three versions return the same rows, and only the plan shows why one is far slower.

## What Was Difficult & Where I Struggled
- **An index is not a guaranteed speedup.** Adding `ix_orderline_order` changed the dashboard plan and made it about 7 to 15× slower (two runs). The year filter keeps about two thirds of the orders, so the index-driven join did tens of thousands of lookups where one scan was cheaper.
- **What defeats an index.** A function around the column (`lower(technician)`, `date(ordered_on)`), a leading `%` in `LIKE`, or an index on the wrong table.
- **The database file problem.** `warehouse.db` is generated data, so it is git-ignored and exists only on the machine that built it. I rebuild it from the script (`sqlite3 Module03/warehouse.db ".read Module03/setup.sql"`, run from the repository root) and check for 60,000 orders and 240,000 lines. The script is the source of truth and the `.db` is a build artifact. On a machine that has not run the script, `sqlite3 Module03/warehouse.db` silently creates an empty file, and every query then fails with `no such table`, so the check of 60,000 orders comes first.

## Fun Struggling & Exploration
- **Breaking things on purpose.** In the Plan Safari I predicted plans on `legacy.db`, added `ix_job_tech`, compared before and after, and then broke the index on purpose with a function and a leading wildcard. I also ran the SQL injection demo ([`injection_demo.py`](../Module03/injection_demo.py)) and saw the payload leak all 2,000 customers, and then fixed it with bound parameters.
- **Benchmark noise.** In [`bench.py`](../Module03/bench.py) (median of 5 runs, run twice) the first run showed slow dashboard rows with unchanged plans. I did not accept those as real. I reran it, the slow rows moved, so I treated them as noise and trusted the plan changes.
- **Mistakes that taught me something.** I pasted several commands into `sqlite3` at once and they merged into one line, so I now type them one at a time. I accidentally pasted a `uv run …` command into the end of `injection_demo.py`, and VS Code's Problems tab showed the errors. `CREATE INDEX ix_job_tech` said "already exists" because of an earlier attempt, so I dropped it and recorded a clean "before". A before/after only counts if the "before" really is before.
- **Where my prediction was wrong.** For the Task 1 query I predicted `SCAN customer`, but SQLite showed `SCAN ol`: it started from the biggest table, `order_line`, and reached the others by key. What surprised me most was that adding `ix_orderline_order` made the dashboard about 10× slower instead of faster.

## How I Verified AI Suggestions
I used an LLM to write the Task 1 query and to help with scripts and write-ups, and I did not accept any of it without testing. I ran every script myself and compared the output with the explanation I was given, and I wrote the relational algebra of the dashboard query myself (Task 4) as a check.

## Interaction with Peers & Instructors
I worked on the pod study (relational algebra, clause order, plan vocabulary, and SQL injection) with my pod, and my own notes are in [`sql-notes.md`](../Module03/sql-notes.md). My pod members were Smit Vekariya, Chengpu Li and Sam Beza. For Task C I compared my Plan Safari results with a neighbouring pod: the scans matched, but the dashboard plans differed, which showed me that plans depend on the data and statistics, not only on the query.

## Help and Extra Work
- **Help received and given:** I worked through the pod study with Smit and Chengpu, and we helped each other; I also read Roberto's Module 3 notes for a broader comparison.
- **Still open:** nothing; Tasks A, B and C are done.
- **Contributions:** the Module 03 scripts and notes, with generated `.db` files kept out of Git through `.gitignore`.

---

[← Back to Portfolio Overview](../README.md) | [Module 3](../Module03/README.md)