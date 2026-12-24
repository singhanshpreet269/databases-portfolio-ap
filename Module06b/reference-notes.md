# Reference notes: Modules 6a and 6b

[← Back to Portfolio Overview](../README.md) | [Module 6a](../Module06a/README.md) | [Module 6b](README.md) | [Reflection 6a](../Reflections/ref06a.md) | [Reflection 6b](../Reflections/ref06b.md)

*Written with Claude (Claude Code) on 24 December 2026 from my notes and measurements, as a short page to study from.*

## In one sentence each

- **6a:** use DuckDB and Parquet to read and summarise millions of rows, and SQLite for everything that writes one row at a time.
- **6b:** choose the engine by how the data is used, and prove the choice with a measurement.

## Key terms

| Term | Meaning | Where I saw it |
|---|---|---|
| Row store | Keeps whole rows together, good for reading or writing one row | SQLite: 1,000 inserts in 1.0 ms |
| Column store | Keeps each column together, good for totals over many rows | DuckDB read 4 of 7 columns |
| Parquet | A compressed file format that stores data by column | 2.39 MB against 112.51 MB in SQLite |
| Median of interleaved runs | Alternate the engines and take the middle value, so one slow run does not decide | One SQLite run took 2505 ms, the median was 1378 ms |
| Expression index | An index on a calculation instead of a plain column | `json_extract(meta, '$.vendor')` |
| `SEARCH` and `SCAN` | Jump to the matching rows, or read all rows | `json_extract` gives `SEARCH`, `->>` gives `SCAN` |
| `BEGIN IMMEDIATE` | Takes the write lock at the start of a transaction | My two-writer test |
| `busy_timeout` | How long a blocked writer waits before it gives up | 0.2 s in my test |
| ACID | A transaction is complete, valid, isolated and permanent | SQLite |
| Eventually consistent | A copy may be out of date until it is refreshed | My Parquet copy |

## Numbers to remember

| Measurement | First run | Rerun |
|---|---|---|
| Dashboard query, DuckDB against SQLite | 78× faster | 69× faster |
| Monthly query, DuckDB against SQLite | 61× faster | 40× faster |
| 1,000 single inserts, SQLite against DuckDB | about 2,500× faster | about 2,000× faster |
| Second writer refused | after 279.7 ms | after 293.6 ms |
| `shelve` single reads against SQLite | about 5× faster | about 13× faster |

Sources: [Module 6a notes](../Module06a/duckdb-notes.md), [6a rerun](../Module06a/rerun-output.txt), [Module 6b notes](notes.md), [6b rerun](rerun-output.txt).

## Likely questions

1. **Why is DuckDB faster on the report?** It reads only the columns the query needs and works on many values at once. SQLite reads every full row.
2. **Why is DuckDB slower on single inserts?** Each statement has a fixed cost. That cost is small for one query over millions of rows, but large when it is paid 1,000 times.
3. **Why does `->>` not use my index?** SQLite uses an expression index only when the query contains the same expression as the index. `->>` returns the same value but is written differently.
4. **Why was the second writer refused although it changed another row?** SQLite locks the whole file for writing, not a single row.
5. **When would you choose PostgreSQL?** When several users must write at the same time over a network. I did not measure that myself; it is from the course material.
6. **How do you know the Parquet copy is correct?** `refresh.py --check` compares row count and total. When one price was changed in a test copy, it reported `MISMATCH`.
7. **What does that check not find?** Two errors that cancel each other out, or a refresh that never ran.

## References

- SQLite: [Indexes on expressions](https://sqlite.org/expridx.html), [JSON functions](https://sqlite.org/json1.html), [Transactions](https://sqlite.org/lang_transaction.html), [Pragmas (`busy_timeout`)](https://sqlite.org/pragma.html), [EXPLAIN QUERY PLAN](https://sqlite.org/eqp.html), [When to use SQLite](https://sqlite.org/whentouse.html)
- DuckDB: [Why DuckDB](https://duckdb.org/why_duckdb), [Parquet files](https://duckdb.org/docs/stable/data/parquet/overview), [EXPLAIN ANALYZE](https://duckdb.org/docs/stable/guides/meta/explain_analyze)
- Python: [`shelve`](https://docs.python.org/3/library/shelve.html)
- Course workbooks: [Module 6a](https://github.com/iotempire/iotempire-teaching/blob/main/full-classes/hsbi-databases-10d/modules/06a-duckdb-analytical-engine.md), [Module 6b](https://github.com/iotempire/iotempire-teaching/blob/main/full-classes/hsbi-databases-10d/modules/06b-polyglot-persistence.md)
