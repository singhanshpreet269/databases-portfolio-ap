# Reflections

[Back to main portfolio](../README.md)

This folder holds one reflection per class session, named `ref01.md` to `refnn.md`. I write each one on the day of the session (under 10 minutes), while the interesting points are still fresh.

## What each reflection contains

- **Take-away:** what I want to remember and what my advice would be (outstanding points, not just a summary).
- **What was good?**
- **What was difficult?** Where I struggled and the root cause.
- **Exploration and show stoppers:** any good or fun "struggling", and anything where I should reach out to peers or instructors.
- **Interaction with peers and instructors.**
- **How I verified AI suggestions:** what I asked, how I checked it, and where it was wrong.
- **Help and extra work:** who helped me, who I helped, and anything I presented, implemented or fixed for the class.

## Index

| # | Session | Main take-away | Reflection |
|---|---|---|---|
| 1 | Introduction and local-first foundations | A small local dataset does not need a server: 172,800 readings fit in a 10.5 MB SQLite file | [ref01.md](ref01.md) |
| 2 | Data contracts and legacy schemas | Prove schema defects with queries, and write the rules as a contract that code can enforce | [ref02.md](ref02.md) |
| 3 | LLM-assisted SQL, profiling and security | A query that runs and returns a plausible number is not evidence: the plan, the edge cases and an index benchmark are | [ref03.md](ref03.md) |
| 4 | Data integrity, constraints and edge triggers | Let the database refuse bad data: constraints block the impossible, `UPSERT` makes replays safe, and `AFTER` triggers are the safer default | [ref04.md](ref04.md) |
| 5 | Normalization vs. denormalization | Denormalizing moves cost from reads to writes and storage (about 2.7× the space, 4,000 rows per site update), and an index can make a query slower | [ref05.md](ref05.md) |
| 6a | The analytical engine (DuckDB) | The right engine depends on the workload: DuckDB was 78× faster on the report, but SQLite was about 2,500× faster on single-row inserts | [ref06a.md](ref06a.md) |
| 6b | Polyglot persistence and the decision | Match the engine to the access pattern and back it with a measurement; an expression index only works on the exact expression | [ref06b.md](ref06b.md) |
| 7 | Final project: ShelfWise Medical (overview) | The database has to refuse to ship what is not safe to ship: each rule written, enforced and proved by a test | [ref07.md](ref07.md) |
| 7a | Final project, Sprint 1: rules on paper | A rule needs a mechanism; a reservation must stop counting once the stock is picked | [ref07a.md](ref07a.md) |
| 7b | Final project, Sprint 2: first triggers | A correct trigger can still be slow: check its query plan on the full data | [ref07b.md](ref07b.md) |
| 7c | Final project, Sprint 3: integrated and proved | Picking is all or nothing, cancellation balances the ledger, and FEFO is a query | [ref07c.md](ref07c.md) |
| 8 | The Database Fair (17 December 2026) | Open with the story date and the data source; the moment the database says "no" is the centre of the demo | [ref08.md](ref08.md) |

## Recurring themes

- **Measure first, then decide:** numbers (row counts, file size, query plans, timings) beat assumptions.
- **Verify before you trust:** this applies to AI-written SQL as much as to an old schema that "just works".
- **Check the copy:** a Parquet file or a report table is only trusted after row counts and totals match the source.
- **Match the engine to the workload:** SQLite for single-row writes, DuckDB and Parquet for report scans, and a server only when a measured requirement demands it.
- **Let the database enforce the rules:** constraints, `UPSERT` and triggers keep bad data out, so no application can forget.
- **Explaining helps learning:** helping pod mates with the tools and the ER diagram made me understand the material better myself.