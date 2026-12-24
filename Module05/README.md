# Module 5: Normalization vs. Denormalization

[← Back to Portfolio Overview](../README.md) | [Reflection](../Reflections/ref05.md)

I split a flat maintenance table into 3NF, built a denormalized report table from it, and measured what each design costs to read, write and store.

**Start here:** [normalization-notes.md](normalization-notes.md)

## Key findings

- Storage: 3,976 KB normalized against 10,832 KB denormalized (about 2.7×).
- One site update changes 1 row in 3NF and 4,000 rows in the report table.
- An index made the report query slower: 92 ms with it, 53 ms without.
- A denormalized copy goes stale until a rebuild or a trigger updates it.

## Files

| File | Purpose |
|---|---|
| [normalization-notes.md](normalization-notes.md) | All seven rounds, learning-goal map, memo and harvest |
| [01_flat5.sql](01_flat5.sql), [round2.md](round2.md) | Sample table and the update anomaly |
| [02_build_flat.sql](02_build_flat.sql), [03_normalize.sql](03_normalize.sql), [round3_build.md](round3_build.md), [round3_counts.txt](round3_counts.txt) | 200,000 rows, 3NF decomposition and row counts |
| [04_report.sql](04_report.sql), [report_build.md](report_build.md), [report_build.txt](report_build.txt) | Builds the denormalized report table |
| [05_benchmark.sql](05_benchmark.sql), [benchmark.txt](benchmark.txt), [benchmark_noindex.txt](benchmark_noindex.txt) | Query timings with and without the index |
| [06_plans.sql](06_plans.sql), [plans.txt](plans.txt), [plans_noindex.txt](plans_noindex.txt) | Query plans |
| [07_price.sql](07_price.sql), [price.txt](price.txt), [price_table.md](price_table.md) | Rows changed and storage |
| [08_staleness.sql](08_staleness.sql), [08a_reset.sql](08a_reset.sql), [08b_staleness.sql](08b_staleness.sql), [staleness.md](staleness.md) | Stale copy and two fixes |
| [09_duckdb.py](09_duckdb.py), [duckdb.txt](duckdb.txt) | Stretcher: the same query in DuckDB |
