[← Back to Portfolio Overview](../README.md) | [Module 3](README.md)

Task A: Plan safari on legacy.db

Legacy DB has no PKs, no unique columns, no indexes, so my prediction was SCAN for all three queries. Confirmed: technician, machine and LIKE '%ei%' all showed SCAN.
Added ix_job_tech on maint_job(technician). Only the technician = 'Beier' query changed, to SEARCH using ix_job_tech.
The machine query uses a different table, and a leading % in LIKE can’t use an index, so both stayed SCAN.
Tried to break it: WHERE lower(technician) = 'beier' went back to SCAN, because the function hides the stored values from the index.
Takeaway: an index only helps when the query matches how the index is stored. Two of three queries got nothing from it, and those negatives taught me the most.

Task B: Algebra check

Query: SELECT * FROM maint_job WHERE technician = 'Beier'
Algebra: σ_{technician = ‘Beier’}(maint_job). σ comes from WHERE, the relation from FROM, and there is no π because SELECT * keeps all columns.
My own version vs. Claude's: same. Asked on 23 December 2026, Claude also gave σ_{technician = 'Beier'}(maint_job): one selection on the whole relation and no projection, because SELECT * keeps every column.
Link to Task A: σ is the step an index speeds up. Without it SQLite scans the whole table, with it SQLite searches directly (SCAN → SEARCH).
using the table from my last message, plus the upper() plan. A an index helps only when the WHERE matches how the index is built. The wrong table, a function around the column, or a leading % all bring back SCAN.

When we type commands in sqlite3, enter them one at a time and press Enter after each. Pasting several lines at once is what caused the merged line.
## Task 2: Index benchmark (two runs, SQLite 3.53.4)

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
## Task 5 (stretcher): Late orders per customer

I rewrote the GROUP BY report as a correlated subquery and as a window function (`COUNT(*) OVER (PARTITION BY customer_id)`). `task5_bench.py` runs all three (median of 3 runs, SQLite 3.53.4); all three return identical rows (400 customers).

| Version | No extra index | With `orders(customer_id, status)` |
|---|---|---|
| GROUP BY | 9.6 ms | 7.5 ms |
| Correlated subquery | 1248.1 ms | 1.6 ms |
| Window function | 20.0 ms | 18.3 ms |

- **Correlated subquery, no index:** the select-list subquery shows `SCAN o` under `CORRELATED SCALAR SUBQUERY 1`, so `orders` is rescanned for each customer. It is about 130× slower than GROUP BY. SQLite built a temporary `AUTOMATIC PARTIAL COVERING INDEX` for the `EXISTS` part, but not for the scalar subquery.
- **With `ix_orders_cust_status`:** both subquery lookups become `SEARCH o USING COVERING INDEX (customer_id=? AND status=?)`, and the time drops to 1.6 ms. It becomes the fastest version, about 780× faster than before.
- **GROUP BY and window:** the index changes their plans to a covering scan, but the timing differences (9.6 to 7.5 ms, 20.0 to 18.3 ms) are within noise. These versions read all late orders either way.
- **Window function:** it produces one row per late order, so it needs `DISTINCT` to collapse the rows back to one per customer. It is no faster than GROUP BY and is harder to read for this report.
- **Readability:** GROUP BY is the clearest here. A window function pays off when each row needs its own detail next to the aggregate, for example every late order together with that customer's total.
- **What the LLM produced by default:** I asked afterwards (Claude, in Claude Code, 23 December 2026) with the plain request "count the late orders per customer". It wrote the `GROUP BY` version: `customer` joined to `orders`, `WHERE o.status = 'late'`, grouped by customer with `COUNT(*)`. It did not suggest the correlated subquery or the window function. That is the version my benchmark found clearest, and without the extra index also the fastest.
- **Takeaway:** the three queries mean the same thing, but only the plan shows that one of them is about 130× slower. The right index fixed the slow version without changing the SQL, and it did not change the other two in any way I can measure.

## Harvest: curiosities from my own runs

*List put together with Claude (Claude Code) on 23 December 2026 from my own output files; every entry points to where it can be found again.*

| # | Curiosity | What happened | Source |
|---|---|---|---|
| 1 | `WHERE lower(technician) = 'beier'` | Went back to `SCAN` although `ix_job_tech` exists: the function hides the stored values from the index. | Task A above, [`taskA-after.txt`](taskA-after.txt) |
| 2 | `LIKE '%ei%'` | A leading `%` cannot use an index, so it stays `SCAN`. | Task A above |
| 3 | `date(ordered_on) = …` | Stays `SCAN o` with every index; `ordered_on = …` uses the index. | [`bench-output.txt`](bench-output.txt), `function_wrapped` rows |
| 4 | Adding an index made a query slower | `ix_orderline_order` changed the dashboard plan and made it 7 to 15× slower. | [`bench-output.txt`](bench-output.txt), [`bench-output-run2.txt`](bench-output-run2.txt) |
| 5 | SQLite starts from the biggest table | I predicted `SCAN customer`; the plan was `SCAN ol` (order_line) with key lookups into the others. | [`plan-output.txt`](plan-output.txt), [Reflection 3](../Reflections/ref03.md) |
| 6 | The name `O'Brien` | With string formatting the query crashes (`near "Brien": syntax error`); with a bound parameter it simply finds nobody. | [`injection-output.txt`](injection-output.txt) |
| 7 | `UNION` injection | The same hole leaks a second table (product SKUs), not only customers. | [`injection-output.txt`](injection-output.txt) |
| 8 | One index, 780× | `orders(customer_id, status)` took the correlated subquery from 1248.1 ms to 1.6 ms and left the other two versions unchanged. | Task 5 above, [`task5-output.txt`](task5-output.txt) |
| 9 | `SEARCH o EXISTS USING AUTOMATIC PARTIAL COVERING INDEX` | SQLite builds a temporary index on its own for the `EXISTS` part, but not for the scalar subquery next to it. | [`task5-output.txt`](task5-output.txt) |
| 10 | `BLOOM FILTER ON o` | Appears only in the run without the extra index: a quick "maybe present" check on `orders` before the real lookup. | [`task5-output.txt`](task5-output.txt) |
