# Module 3: LLM-Assisted SQL & Query Profiling

[← Back to Portfolio Overview](../README.md) | [Module 03 Reflection Log (`ref03.md`)](../Reflections/ref03.md)

## Overview

In this module I built a warehouse database, asked an LLM to write SQL, and then checked that SQL for correctness, performance and safety. The main evidence is `EXPLAIN QUERY PLAN` output, because a plan shows what the engine actually did, while a timing only shows how long it took. All commands are run from the repository root.


## Learning-goal evidence map

Goals from the [Module 3 workbook](https://github.com/iotempire/iotempire-teaching/blob/main/full-classes/hsbi-databases-10d/modules/03-llm-assisted-sql-and-query-profiling.md). The goals are quoted from the professor's workbook. The last column is my own check of what the evidence shows and where it stops; it is not an instructor assessment.

| Learning goal (workbook) | Task | Evidence | Status / limits |
|---|---|---|---|
| 1. Build complex DQL: joins, GROUP BY/HAVING, subqueries, window functions | [Task 1](#task-1-llm-query-and-plan), [Task 5](#task-5-stretcher-late-orders-per-customer) | [q1.sql](q1.sql), [q1-result.md](q1-result.md), [task5_bench.py](task5_bench.py), [task5-output.txt](task5-output.txt) | Done: GROUP BY, correlated subquery and window function compared |
| 2. Read EXPLAIN QUERY PLAN as primary evidence (SCAN vs SEARCH, covering index) | [Task 1](#task-1-llm-query-and-plan), [Task A](#task-a-plan-safari-on-legacydb) | [plan-output.txt](plan-output.txt), [taskA-before.txt](taskA-before.txt), [taskA-after.txt](taskA-after.txt) | Done; my prediction (SCAN customer) was wrong and is recorded |
| 3. Benchmark an index and explain when the planner ignores one | [Task 2](#task-2-index-benchmark) | [bench.py](bench.py), [bench-output.txt](bench-output.txt), [bench-output-run2.txt](bench-output-run2.txt) | Done: one index made the dashboard 7 to 15x slower, another made a lookup 90 to 150x faster |
| 4. Generate a query with an LLM, then verify correctness, performance and edge cases | [Task 1](#task-1-llm-query-and-plan), [Task B](#task-b-algebra-check) | [q1.sql](q1.sql), [sql-notes.md](sql-notes.md), [Reflection 3](../Reflections/ref03.md) | Done: Task 1 verified; LLM default for Task 5 and the Claude algebra comparison added on 23 December 2026 |
| 5. Prevent SQL injection with bound parameters | [Task 3](#task-3-injection-drill) | [injection_demo.py](injection_demo.py), [injection-output.txt](injection-output.txt) | Done: string-built query leaked all customers, bound query returned none |

## Files

| File | Purpose |
|---|---|
| `setup.sql` | Builds `warehouse.db` (2,000 customers, 500 products, 60,000 orders, 240,000 order lines) |
| `q1.sql`, `q1-result.md` | Task 1: the LLM query and its result |
| `plan.sql`, `plan-output.txt` | Task 1: `EXPLAIN QUERY PLAN` of the dashboard query |
| `taskA-before.sql`, `taskA-before.txt`, `taskA-after.txt` | Task A: queries and plans before and after `ix_job_tech` |
| `bench.py`, `bench-output.txt`, `bench-output-run2.txt` | Task 2: benchmark script and the output of two runs |
| `injection_demo.py`, `injection-output.txt` | Task 3: injection drill and its output |
| `task5_bench.py`, `task5-output.txt` | Task 5: three versions of one report, with plans and timings |
| `sql-notes.md` | Notes for Tasks A, B, 2 and 5, and curiosities with sources |

`warehouse.db` is generated and git-ignored, so it is not in the repository.

## Setup

`setup.sql` creates four tables (`customer`, `product`, `orders`, `order_line`) and fills them with generated data using recursive CTEs.

```powershell
sqlite3 Module03/warehouse.db ".read Module03/setup.sql"
sqlite3 Module03/warehouse.db "SELECT 'orders', COUNT(*) FROM orders UNION ALL SELECT 'lines', COUNT(*) FROM order_line;"
```

Expected: 60,000 orders and 240,000 lines. If the numbers are lower, the script stopped early: delete `warehouse.db` and run it again from the repository root. Scripts run with `uv run Module03/<script>.py`.

## Task 1: LLM query and plan

**Prompt:** I gave the LLM the schema and asked for the number of distinct customers and the total revenue per city for orders placed in 2025, sorted by revenue.

**Result:** the query (`q1.sql`) joins `customer`, `orders`, `order_line` and `product`, filters with a half-open date range, groups by city and uses `COUNT(DISTINCT customer_id)`. The result (`q1-result.md`) has four cities with 500 customers each. Bielefeld has the highest revenue (about 11.2 million).

**Correctness checks:**
- `COUNT(DISTINCT customer_id)` is needed. Without it the count would be the number of order lines per city (about 40,000), not the number of customers.
- The date range is `>= '2025-01-01' AND < '2026-01-01'`. The data runs into 2026, so an open upper bound would include extra orders.
- The `ordered_on` column is left bare, so an index can be used.
- I compared the date filter with the workbook's date range: both selected 40,575 orders and gave the same revenue per city.

**Plan (`plan-output.txt`):** `SCAN ol`, then `SEARCH` on `o`, `c` and `p`, each by `INTEGER PRIMARY KEY`, plus temp B-trees for `GROUP BY`, `count(DISTINCT)` and `ORDER BY`. `order_line` is the largest table and has no index on `order_id`, so SQLite reads it first and looks up the other tables by primary key.

**Prediction vs. reality:** I predicted a `SCAN customer`, but SQLite showed `SCAN ol`. I was wrong about which table is scanned: SQLite starts from the biggest table, `order_line`, and reaches `orders`, `customer` and `product` through their primary keys. The three temporary B-trees (for `GROUP BY`, `count(DISTINCT)` and `ORDER BY`) are what those three clauses need. The lesson is that a prediction made from the SQL text alone is a guess, and only the plan shows what the engine does.

## Task A: Plan safari on `legacy.db`

`legacy.db` has no primary keys, no unique columns and no indexes, so I predicted `SCAN` for all three queries. That was confirmed.

| Query | Before the index | After `ix_job_tech` |
|---|---|---|
| `maint_job WHERE technician = 'Beier'` | `SCAN maint_job` | `SEARCH maint_job USING INDEX ix_job_tech (technician=?)` |
| `machine WHERE machine_name = 'cnc-02'` | `SCAN machine` | `SCAN machine` |
| `maint_job WHERE technician LIKE '%ei%'` | `SCAN maint_job` | `SCAN maint_job` |

- I added `ix_job_tech` on `maint_job(technician)`. Only the first query changed.
- The `machine` query reads a different table, so this index cannot help it.
- A leading `%` in `LIKE` cannot use an index, because the index is sorted by the start of the value.
- **Break it on purpose:** `WHERE lower(technician) = 'beier'` went back to `SCAN`, because the function hides the stored values from the index.
- **Takeaway:** an index only helps when the query matches how the index is stored. Two of three queries got nothing from it, and those negatives taught me the most.

## Task B: Algebra check

**Query:** `SELECT * FROM maint_job WHERE technician = 'Beier'`

**Algebra:** σ_{technician = 'Beier'}(maint_job). The σ comes from `WHERE` and the relation from `FROM`. There is no π, because `SELECT *` keeps all columns.

**My version vs. the LLM's:** ChatGPT's translation of this query matched mine. I checked it against the SQL itself: `WHERE` filters rows (σ), and naming specific columns in `SELECT` would add a π that restricts the columns. Here there is no π because `SELECT *` keeps every column.

**Link to Task A:** σ is the step an index speeds up. Without one SQLite scans the whole table; with one it searches directly (`SCAN` to `SEARCH`).

## Task 2: Index benchmark

**Method:** `bench.py` (SQLite 3.53.4) tests three indexes, each alone and then cumulatively. For every setup it records the `EXPLAIN QUERY PLAN` and the median of 5 runs. Queries too fast to time once are amortised over 200 executions. I ran the benchmark twice.

Median ms, run 1 / run 2 ([`bench-output.txt`](bench-output.txt), [`bench-output-run2.txt`](bench-output-run2.txt)):

| Setup | dashboard | single_day | product_filter | function_wrapped |
|---|---|---|---|---|
| baseline | 163.1 / 220.0 | 6.24 / 6.23 | 21.6 / 13.5 | 14.2 / 10.0 |
| only `ordered_on` | 288.3 / 155.9 | 0.42 / 0.20 | 15.0 / 14.0 | 13.6 / 8.2 |
| only `orderline_order` | 298.9 / 159.1 | 4.78 / 3.95 | 20.8 / 15.7 | 9.0 / 14.0 |
| only `orderline_product` | 296.1 / 300.1 | 6.79 / 6.32 | 0.140 / 0.155 | 9.5 / 13.2 |
| + `ordered_on` | 161.6 / 327.0 | 0.29 / 0.62 | 18.0 / 18.7 | 14.6 / 13.9 |
| + `orderline_order` | 2496.0 / 1641.0 | 0.39 / 0.19 | 12.7 / 13.0 | 7.9 / 10.1 |
| + `orderline_product` | 1589.0 / 2502.5 | 0.22 / 0.35 | 0.098 / 0.142 | 8.9 / 13.8 |

**Plan evidence:**
- `single_day`: `SCAN o` became `SEARCH o USING INDEX ix_orders_ordered_on (ordered_on=?)`.
- `product_filter`: `SCAN order_line` became `SEARCH order_line USING COVERING INDEX ix_orderline_product (product_id=?)`.
- `function_wrapped` (`date(ordered_on) = …`): `SCAN o` with every index.
- `dashboard`: the plan is unchanged with `ix_orders_ordered_on`. With `ix_orderline_order` it becomes `SEARCH o USING INDEX ix_orders_ordered_on (…)` followed by `SEARCH ol USING INDEX ix_orderline_order (order_id=?)`.

**Findings:**
1. **Plan and time are different questions.** `ix_orders_ordered_on` leaves the dashboard plan unchanged but makes the single-day lookup about 15 to 30× faster. Dashboard times with an unchanged plan moved around between my two runs (288 ms against 163 ms in run 1, but 156 ms against 220 ms in run 2), so I treat them as noise.
2. **Negative result.** Adding `ix_orderline_order` changed the dashboard plan and made it much slower in both runs: about 15× slower than the baseline in run 1 and about 7× in run 2. The year filter keeps about two thirds of the orders, so the index-driven join did tens of thousands of lookups where one sequential scan was cheaper. An index changes the plan; it does not guarantee a speedup.
3. **Useless for one query, useful for another.** The dashboard never uses `ix_orderline_product`, because it reaches `product` through its primary key. The same index makes `WHERE product_id = 42` about 90 to 150× faster, using a covering index.
4. **A function around the column defeats the index.** `date(ordered_on) = …` stays a `SCAN`; `ordered_on = …` uses the index.

**Limits:** timings come from one laptop and vary between runs, so I trust plan changes and large effects more than small millisecond differences.

## Task 3: Injection drill

`injection_demo.py` runs the same lookup with string formatting (vulnerable) and with a bound parameter (safe).

| Input | Vulnerable | Safe (bound parameter) |
|---|---|---|
| `Customer 1` | `[(1, 'Customer 1')]` | n/a |
| `O'Brien` | crashed: `near "Brien": syntax error` | `[]` |
| `' OR '1'='1` | 2,000 rows leaked | `[]` |
| `x' UNION SELECT product_id, sku FROM product WHERE '1'='1` | rows from `product` | `[]` |

The apostrophe crash is the support agent's bug from the module story. The payload `' OR '1'='1` makes the condition true for every row, and the `UNION` payload reads a different table through the same hole.

**Why escaping or filtering `'` by hand is not a real fix:**
- **Context:** quotes only matter inside a string literal. In a numeric context (`WHERE id = 1 OR 1=1`) there is nothing to escape, and table or column names cannot be bound as values at all, so they need an allow-list.
- **Encodings:** escaping depends on how the database and driver decode bytes, and edge cases can turn escaped input back into a working quote.
- **Blacklists lose:** filtering `'`, `--` or `UNION` has to anticipate every trick, and an attacker needs only one miss.
- **Responsibility:** with escaping, every developer must remember it on every query. With bound parameters, the SQL and the values are sent separately: the statement is parsed and compiled before the values are bound, so the value is never parsed as SQL and `' OR '1'='1` stays an inert string.

## Task 4: Relational algebra of the dashboard query

I wrote the query as one nested expression, translating clause by clause:

τ_{revenue DESC}( π_{city, customers, revenue}( γ_{city; COUNT(DISTINCT customer_id) → customers, SUM(qty·price) → revenue}( σ_{ordered_on ≥ '2025-01-01' ∧ ordered_on < '2026-01-01'}( customer ⋈ orders ⋈ order_line ⋈ product ) ) ) )

Each ⋈ uses its `ON` condition. The mapping is `JOIN … ON` to ⋈, `WHERE` to σ, `GROUP BY` with the aggregates to γ, `SELECT` to π and `ORDER BY` to τ.

The LLM's version differs in form but not in meaning. It applies σ to `orders` before the joins (pushdown), leaves out π because γ already outputs exactly those three columns, and splits the expression into numbered steps. The two forms are equivalent because the filter uses only `ordered_on`, a column that exists only in `orders`.

The algebra describes what the result is, not how to compute it. SQLite's plan (`SCAN ol` first, then primary-key `SEARCH`) reaches the same rows by a different route. τ is an extension to classic relational algebra, because relations are unordered.

## Task 5 (stretcher): Late orders per customer

I rewrote the `GROUP BY` report as a correlated subquery and as a window function. `task5_bench.py` runs all three (median of 3 runs); all three return the same 400 rows.

| Version | No extra index | With `orders(customer_id, status)` |
|---|---|---|
| GROUP BY | 9.6 ms | 7.5 ms |
| Correlated subquery | 1248.1 ms | 1.6 ms |
| Window function | 20.0 ms | 18.3 ms |

- **Correlated subquery, no index:** the select-list subquery shows `SCAN o`, so `orders` is rescanned for each customer. It is about 130× slower than `GROUP BY`.
- **With the index:** both subquery lookups become `SEARCH o USING COVERING INDEX (customer_id=? AND status=?)`, and the time drops to 1.6 ms, about 780× faster.
- **Window function:** it produces one row per late order, so it needs `DISTINCT` to collapse the rows to one per customer, with extra co-routines and temporary B-trees in the plan. It is no faster than `GROUP BY` and harder to read for this report. The index changes its plan, but not its time beyond noise.
- **Readability:** `GROUP BY` is clearest here. A window function pays off when each row needs its own detail next to the aggregate, such as running totals, `LAG`/`LEAD` deltas or rankings.
- **What the LLM produced by default:** I asked afterwards (Claude, in Claude Code, 23 December 2026) with the plain request "count the late orders per customer". It wrote the `GROUP BY` version: `customer` joined to `orders`, `WHERE o.status = 'late'`, grouped by customer with `COUNT(*)`. It did not suggest the correlated subquery or the window function. That is the version my benchmark found clearest, and without the extra index also the fastest.

## Task C: Comparison with another pod

- **Who and what we swapped:** I compared my Plan Safari observations and learning outcomes with a neighbouring Task Pod, and our conclusions matched. I also read Roberto's Module 3 notes for a broader example of the index trade-offs, and kept his benchmark results separate from mine. Within my own pod (Smit, Chengpu Li and Sam Beza) we split four study workstreams: relational algebra, clause order, plan vocabulary, and index and injection edge cases. My own notes are in [`sql-notes.md`](./sql-notes.md).
- **SQLite versions:** my benchmark script reported SQLite 3.53.4, and my later checks ran on 3.53.1.
- **Did the plans match?** For the Plan Safari, yes: a scan stayed a scan until an index matched the query. For the dashboard query they did not. A pod mate's baseline plan showed `SCAN o` with automatic covering indexes on `c` and `p`, while mine showed `SCAN ol` followed by primary-key searches. I have not yet found the cause. Table definitions or SQLite version are the first things to check.
- **What surprised us most:** that adding `ix_orderline_order` changed the dashboard plan and made it about 10× slower.

## Status

- [x] Setup, Task 1
- [x] Task A, Task B
- [x] Tasks 2, 3, 4
- [x] Task 5 (stretcher)
- [x] Task C
- [x] Harvest: curiosities with sources ([`sql-notes.md`](sql-notes.md#harvest-curiosities-from-my-own-runs))
- [x] `Reflections/ref03.md`
