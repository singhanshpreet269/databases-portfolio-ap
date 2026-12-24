# Reflection 06a: Module 6a — The Analytical Engine (DuckDB)

[← Back to Portfolio Overview](../README.md) | [Module 6a Notes](../Module06a/duckdb-notes.md)

## What I did

I moved the month-end report off the operational SQLite database. I stretched Module 5's report table into a 2,000,000-row history, converted it to a Parquet file, and compared SQLite and DuckDB on the same queries. I then measured where DuckDB loses, wrote a memo to Lea and Yasmin, and built a `refresh.py` script with a `--check` option.

## What I measured

- **Same data on both sides:** 2,000,000 rows and a total of 21,000,000.0 in both. The Parquet file is 2.39 MB against 112.51 MB for `history.db`, about 47× smaller.
- **The race:** the dashboard query took 1378 ms in SQLite and 17.7 ms in DuckDB (78×). The monthly query took 1054 ms and 17.3 ms (61×).
- **The plan:** DuckDB read 4 of 7 columns and moved 2,000,000 rows into 350 groups. SQLite scanned every full row.
- **The boundary:** 1,000 single-row inserts took 1 ms in SQLite and about 2.5 s in DuckDB. Lookups were 0.9 ms against 738 ms.
- **Refresh and compression:** a rebuild takes about 3.7 s and `--check` about 165 ms. The zstd copy is 1.44 MB against 2.46 MB with snappy.

## What I learned

The most useful lesson was that "faster" depends on the workload. The same engine that was about 78× faster on a full-table aggregate was about 2,500× slower on single-row inserts. So the right question is which engine fits which workload, and the answer for Kortmann is both: DuckDB and Parquet for the report, SQLite for everything that writes.

I also learned why the checks matter. Before timing anything I compared row counts and totals, because otherwise I would be comparing two datasets and not two engines. Using the median of interleaved runs showed why: one SQLite run took 2505 ms against a 1378 ms median.

## What surprised me

My machine was slower than the reference numbers in the module, and the `executemany` fix for DuckDB helped only about 1.3×, not the roughly 3× the module described. The ratios still matched the pattern, which is why I report ratios and orders of magnitude instead of exact milliseconds.

## What is still unclear or unfinished

- `--check` only compares the Parquet with SQLite as they are now. It cannot detect that the refresh stopped running, because the old file still matches the old data. In my memo I handle this with a refresh timestamp in the report header and a person (the shift lead) who checks it. I have not built that timestamp yet, so it is a plan and not evidence.
- I did not time the dashboard query on the zstd file at first. Added on 24 December 2026 with Claude: it is as fast as snappy (about 14.5 ms for both), so zstd only saves space here ([output](../Module06a/zstd_race_output.txt)).
- I want to know which workload in my final project sits closest to the single-row boundary. I have not decided yet.

## How I verified AI suggestions

I used Claude to help draft notes and code in this portfolio. On 24 December 2026 I had Claude run the scripts again and compare the results with my notes ([output](../Module06a/rerun-output.txt)).

| Claim in my notes | My first run | Rerun | Holds? |
|---|---|---|---|
| Same data in SQLite and Parquet | 2,000,000 rows, 21,000,000.0 | the same | Yes |
| DuckDB is faster on the dashboard query | 78× | 69× | Yes |
| DuckDB is faster on the monthly query | 61× | 40× | Yes, but the factor moves a lot |
| SQLite is faster on single-row inserts | about 2,500× | about 2,000× | Yes |
| `executemany` helps DuckDB a little | 1.3× | no real gain (4,547 ms against 4,588 ms) | Only the conclusion: it does not close the gap |
| `refresh.py --check` finds a wrong value | not tested | one price raised by 1 gives `MISMATCH`, exit status 1 | Yes, now tested |

**What was wrong:** a review on 23 December found that the saved query plan was an empty file, although the notes already described the plan. It was run again and the notes now match the [output](../Module06a/plan_output.txt).

**Lesson:** the direction of each result is stable, the exact factor is not. So I should say "roughly 40 to 80× faster" and not rely on one number.

## Helping a school student

A younger school student came to the database lecture, and I helped them find and fix the errors in their work. Explaining an error to someone else made me say out loud what a message actually means, instead of just fixing it. It also showed me that I debug the same way each time: read the exact error message first, then check the data or the command, and only then change code. That is what I did with my own problems in this module, for example when the terminal stayed stuck at the `>>` prompt after a broken quote, and when I checked that SQLite and Parquet matched before timing anything.

For example, they had a syntax error in a statement that used `UPDATE`, and they also needed help with the logic of the statement. For the syntax error, we read the error message together and checked the statement piece by piece, in the order `UPDATE table SET column = value WHERE condition`. For the logic, I had them say in plain words which rows should change and to what value, and then build the `WHERE` clause from that sentence. This matters because an `UPDATE` without the right `WHERE` changes every row, and the same lesson applies to my own `refresh.py` check: a statement can run without an error and still be wrong, so I verify the result and not only that it ran.

## What I would do differently

I would run `check.py` after every rebuild, and I would use `refresh.py --check` from the start instead of checking by hand.

## Link to Module 6b

The decision record starts from these numbers: report row ~600 ms to ~6 ms in the reference run, and 1378 ms to 18 ms on my machine, with a Parquet file of about 2.4 MB.

---

[← Back to Portfolio Overview](../README.md) | [Module 6a Notes](../Module06a/duckdb-notes.md)