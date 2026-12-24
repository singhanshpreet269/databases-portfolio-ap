# Module 6b: Polyglot Persistence and the Decision

[← Back to Portfolio Overview](../README.md) | [Reflection](../Reflections/ref06b.md)

I tested a JSON column, a key-value store and two writers on one SQLite file, and then decided which workload belongs in which engine.

**Start here:** [decision-record.md](decision-record.md)

## Key findings

- `json_extract(meta, '$.vendor')` uses the expression index (`SEARCH`), `meta ->> 'vendor'` does not (`SCAN`).
- SQLite refused a second writer after 279.7 ms, even on a different row.
- `shelve` reads single keys about 5× faster, but both take microseconds, so SQLite is enough for sessions.

## Files

| File | Purpose |
|---|---|
| [decision-record.md](decision-record.md) | Which workload lives in which engine, with evidence |
| [notes.md](notes.md) | Task notes, learning-goal map, ACID, BASE and CAP |
| [project_ticket.md](project_ticket.md) | Three candidates for the final project |
| [task1_concurrency.py](task1_concurrency.py), [task1-results.txt](task1-results.txt) | Two writers on one file |
| [json_bench.py](json_bench.py), [json_bench_output.txt](json_bench_output.txt) | JSON column and expression index |
| [kv_compare.py](kv_compare.py) | Key-value benchmark |
| [rerun-output.txt](rerun-output.txt) | The scripts run again on 24 December 2026 |
| [reference-notes.md](reference-notes.md) | Study page for Modules 6a and 6b: terms, numbers, questions, sources |
