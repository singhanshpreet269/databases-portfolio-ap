# Module 6a: The Analytical Engine (DuckDB)

[← Back to Portfolio Overview](../README.md) | [Reflection](../Reflections/ref06a.md)

I moved the month-end report from SQLite to a Parquet file read by DuckDB, and measured where DuckDB wins and where it loses.

**Start here:** [duckdb-notes.md](duckdb-notes.md)

## Key findings

- Dashboard query 78× faster and monthly query 61× faster on 2,000,000 rows.
- Parquet 2.39 MB against 112.51 MB for SQLite, with the same row count and total.
- SQLite is about 2,500× faster on 1,000 single-row inserts, so all writes stay there.
- The zstd copy is about 41% smaller than snappy and just as fast.

## Files

| File | Purpose |
|---|---|
| [duckdb-notes.md](duckdb-notes.md) | All tasks, learning-goal map and memo |
| [prepare.py](prepare.py), [to_parquet.py](to_parquet.py), [check.py](check.py) | Build the history, convert it, compare both sides |
| [race.py](race.py) | SQLite against DuckDB |
| [plan.py](plan.py), [plan_output.txt](plan_output.txt), [plan_sqlite.py](plan_sqlite.py), [plan_sqlite_output.txt](plan_sqlite_output.txt) | Query plans of both engines |
| [boundary.py](boundary.py) | Single-row inserts and lookups |
| [zstd_copy.py](zstd_copy.py), [zstd_race.py](zstd_race.py), [zstd_race_output.txt](zstd_race_output.txt) | zstd copy and its timing |
| [refresh.py](refresh.py) | Rebuild the Parquet file, or compare only with `--check` |
| [rerun-output.txt](rerun-output.txt) | Check, race, boundary, SQLite plan and refresh check run again on 24 December 2026 |
| [../Module06b/reference-notes.md](../Module06b/reference-notes.md) | Study page for Modules 6a and 6b: terms, numbers, questions, sources |
