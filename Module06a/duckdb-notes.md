
# Module 6a: The Analytical Engine (DuckDB)

[← Back to Portfolio Overview](../README.md) | [Reflection (`ref06a.md`)](../Reflections/ref06a.md)

**Goal:** move the month-end report out of the operational SQLite database and prove the move with numbers.
**Setup:** Python scripts in `Module06a/`, run with the project's `.venv`. Data comes from [Module 5](../Module05/normalization-notes.md)'s `report_jobpart` table, stretched to 10 quarters.

---

## Learning-goal evidence map

Goals from the [Module 6a workbook](https://github.com/iotempire/iotempire-teaching/blob/main/full-classes/hsbi-databases-10d/modules/06a-duckdb-analytical-engine.md). The goals are quoted from the professor's workbook. The last column is my own check of what the evidence shows and where it stops; it is not an instructor assessment.

| Learning goal (workbook) | Task | Evidence | Status / limits |
|---|---|---|---|
| 1. Move a SQLite table into Parquet reproducibly, from a script | [Tasks 1 and 2](#task-2-convert-to-parquet) | [prepare.py](prepare.py), [to_parquet.py](to_parquet.py), [check.py](check.py) | Done: row count and sum match |
| 2. Same aggregate in SQLite and DuckDB, interleaved runs, median | [Task 3](#task-3-the-race) | [race.py](race.py), timings in Task 3 | Done: 78x faster on the dashboard query; the raw timing output is in this file, not a separate log |
| 3. Read EXPLAIN ANALYZE and name the dominant operator and row count | [Task 4](#task-4-the-plan) | [plan.py](plan.py), [plan_output.txt](plan_output.txt), [plan_sqlite_output.txt](plan_sqlite_output.txt) | Done: Parquet scan, HASH_GROUP_BY to 350 groups |
| 4. State with a number where DuckDB is the wrong engine | [Task 5](#task-5-the-boundary) | [boundary.py](boundary.py) | Done: SQLite about 2,500x faster on single-row inserts |
| 5. Recommend what moves to the analytical copy and how it stays fresh | [Task 6](#task-6-memo), [refresh homework](#homework-intense-track-refreshpy) | [refresh.py](refresh.py), [zstd_copy.py](zstd_copy.py) | Done: `refresh.py --check` verified by hand; scheduled refresh is a proposal, not a running service |

---

## Task 1: Build the history

- [`prepare.py`](prepare.py) copies Module 5's 200,000-row `report_jobpart` ten times, each copy shifted by 91 days (one quarter).
- Result: `history.db` with **2,000,000 rows** (10 × 200,000).
- Why 91 days: 13 weeks per quarter, so ten copies cover about two and a half years, a little more than the two years Lea asked for.
- Windows note: the CSV is written with `encoding="utf-8"`, because the default cp1252 breaks characters like `ü` in DuckDB.

## Task 2: Convert to Parquet

[`to_parquet.py`](to_parquet.py) expands the CSV into `report_history.parquet` with DuckDB, with no server involved. Both sides were checked with [`check.py`](check.py) before any timing:

| | Rows | SUM(part_price) | File size |
|---|---|---|---|
| SQLite (`history.db`) | 2,000,000 | 21000000.0 | 112.51 MB |
| Parquet | 2,000,000 | 21000000.0 | 2.39 MB |

**MATCH.** The Parquet is about 47× smaller because columns repeat and compress well. Anyone can rebuild it from the scripts alone.

## Task 3: The race

Script: [`race.py`](race.py)

Setup: same data in both engines, 1 warm-up run, then 5 interleaved runs, median reported with the min-max spread in brackets.

| Query | SQLite | DuckDB | Speedup |
|---|---|---|---|
| Dashboard | 1378 ms [1285-2505] | 17.7 ms [16.2-27.2] | **78×** |
| Monthly | 1054 ms [1041-1159] | 17.3 ms [15.2-18.5] | **61×** |

- DuckDB is roughly 60-80× faster on full-table aggregates. My machine is slower than the reference in absolute terms, so the ratio is the number that carries over.
- The monthly speedup is lower because `strftime()` runs per row, which is a bigger share of DuckDB's shorter runtime.
- SQLite's dashboard spread reaches 2505 ms, one slow outlier run. That is why I use the median.

## Task 4: The plan

Scripts: [`plan.py`](plan.py) (DuckDB), [`plan_sqlite.py`](plan_sqlite.py) (SQLite)

**DuckDB (`EXPLAIN ANALYZE`, measured).** Raw output: [`plan_output.txt`](plan_output.txt).

| Operator | Rows | Time |
|---|---|---|
| TABLE_SCAN (read_parquet) | 2,000,000 | 0.02 s |
| PROJECTION | 2,000,000 | 0.00 s |
| HASH_GROUP_BY | 350 | 0.11 s |

Total wall time: 0.018 s (re-run on 23 December 2026, because the first saved output file was empty). Operator times are summed across threads, so they can exceed the wall-clock total.

**SQLite (`EXPLAIN QUERY PLAN`, predicted).** Raw output: [`plan_sqlite_output.txt`](plan_sqlite_output.txt).
- `SCAN report_history`
- `USE TEMP B-TREE FOR GROUP BY`

**Findings**
- The scan's `Projections:` lists 4 columns (`machine_id`, `site`, `technician`, `part_price`), not 7. The column store never read the other three, which is the proof it read less data.
- 2,000,000 rows go in and 350 groups come out, so the work is moving rows, not producing output.
- `HASH_GROUP_BY` shows the largest operator time (0.11 s).
- `EXPLAIN ANALYZE` is a measurement that runs the query; `EXPLAIN QUERY PLAN` is a prediction. I would show a manager the measurement.

## Task 5: The boundary

Script: [`boundary.py`](boundary.py)

1,000 single-row statements, in-memory databases.

| Workload | SQLite | DuckDB |
|---|---|---|
| Inserts | 1.0 ms | 2483 ms |
| Inserts via `executemany` | n/a | 1872 ms |
| Lookups by id | 0.9 ms | 738 ms |

- The result reverses Task 3: SQLite is about 2,500× faster on inserts and about 800× faster on lookups.
- DuckDB pays a fixed cost per statement. It is built to move millions of rows per query, not to serve one row at a time.
- `executemany` helped only about 1.3× and does not close the gap. Closing it would mean changing the application (one bulk insert, an appender) or keeping the single-row workload in SQLite.
- My numbers differ from the module's reference run, which expects `executemany` to help about 3× and DuckDB's 1,000 inserts to take a fraction of a second. I measured 1.3× and about 2.5 s. The conclusion is the same: DuckDB is far slower per statement, and batching does not close the gap.

**For Kortmann, DuckDB is the wrong engine when** the workload is request-per-row: the 30-second sensor ingest and the dashboard's key lookups. DuckDB belongs only on the read-heavy month-end report.

## Task 6: Memo

**To:** Lea Winter, Yasmin Kaya
**Re:** Moving the month-end report to Parquet

Lea, the month-end report can move out of the operational database without the numbers changing. I copied two years of `job_part` history (2,000,000 rows) into a Parquet file, and the row count and total (21,000,000.0) match SQLite exactly. The dashboard query dropped from 1,378 ms to 18 ms (about 78×) and the monthly report from 1,054 ms to 17 ms (about 61×), and the file is 2.39 MB against 112.51 MB for the SQLite database. Because the report now reads the Parquet file, it no longer blocks the single writer, so nobody has to start it at 02:00. Everything that writes stays in SQLite, including ingest and the dashboard's key lookups, because DuckDB needed about 2.5 seconds for 1,000 single-row inserts where SQLite needed 1 ms. A day-old report is an acceptable cost for month-end figures, but it would not be acceptable for live operations.

**Refresh.** [`refresh.py`](refresh.py) rebuilds the Parquet from `history.db` after the night shift, writing to a temp file and replacing the old one only on success. Running it with `--check` compares row count and total against SQLite and exits with status 1 on a mismatch. That protects against a partial or corrupted rebuild, but not against a refresh that silently stops running, because the old file still matches the old data. To catch that, the report header should show the time of the last refresh, and the shift lead (owner of the refresh) checks that it is less than 24 hours old. If it goes stale, the report shows the last complete day and the fix is to rerun the script. The zstd copy shrinks the file from 2.46 MB to 1.44 MB (about 41% smaller), which also reduces storage and copy time.

## Homework (core): zstd copy

[`zstd_copy.py`](zstd_copy.py) writes `report_zstd.parquet` with `COMPRESSION zstd`.

- snappy: 2.46 MB
- zstd: 1.44 MB (about 41% smaller)
- Same speed: [`zstd_race.py`](zstd_race.py) (21 alternating runs, done twice, added with Claude on 24 December 2026) gave medians of 14.1 and 14.8 ms for snappy and 14.5 and 14.7 ms for zstd, with identical results ([`zstd_race_output.txt`](zstd_race_output.txt)). This matches the module's reference run. The smaller file wins once the data no longer fits in memory.

## Homework (intense track): `refresh.py`

[`refresh.py`](refresh.py) rebuilds `report_history.parquet` from `history.db` and supports `--check`, which exits with status 1 on a mismatch.

```text
Run 1:   OK | rows=2000000 checksum=21000000.0 parquet=2.46 MB elapsed=3701 ms
Run 2:   OK | rows=2000000 checksum=21000000.0 parquet=2.46 MB elapsed=3800 ms
--check: OK | rows=2000000 checksum=21000000.0 parquet=2.46 MB elapsed=165 ms
Exit code after --check: 0
```

Row count and checksum match across runs, so the refresh is idempotent. The bytes of the file can differ between runs even when the data is identical (both runs here happened to give 2.46 MB), so I only claim that the rows and the checksum match. Elapsed time differs slightly between runs. The rebuilt file is 2.46 MB, a little larger than the 2.39 MB from `to_parquet.py`, because `refresh.py` writes the Parquet from a CSV export and the bytes are not identical to the first build. The data is the same (same rows, same checksum). `--check` alone takes 165 ms versus about 3.7 s for a rebuild.

- **`--check` protects against:** a failed or partial rebuild, a wrong row count, changed values.
- **It does not protect against:** a refresh that never runs, compensating errors that keep the count and sum equal, or bad data already in SQLite.

---

## Evidence checklist

- [x] [`prepare.py`](prepare.py), [`to_parquet.py`](to_parquet.py), matching row counts and checksums ([`check.py`](check.py))
- [x] Parquet size next to SQLite size
- [x] [`race.py`](race.py) and the timing table
- [x] `EXPLAIN ANALYZE` output with the dominating operator ([`plan.py`](plan.py), [`plan_output.txt`](plan_output.txt))
- [x] [`boundary.py`](boundary.py) with the `executemany` variant
- [x] Memo to Lea and Yasmin
- [x] [`zstd_copy.py`](zstd_copy.py) output and timing ([`zstd_race_output.txt`](zstd_race_output.txt))
- [x] [`refresh.py`](refresh.py) and two runs plus `--check`
- [x] [`Reflections/ref06a.md`](../Reflections/ref06a.md)
