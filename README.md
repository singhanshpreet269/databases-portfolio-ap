# # Databases: Personal Learning Portfolio

**Anshpreet Singh**
B.Eng. Industrial Engineering | Hochschule Bielefeld (HSBI)
Winter Semester 2026/27

This repository is my individual learning portfolio for the HSBI Databases module. There are no exams: each module has learning goals, and I show that I reached them with reproducible SQL and Python scripts, query plans, my own measurements and short reflections. I used an AI assistant (Claude) to help draft notes and code, and I check every claim against my own execution results. Coursework evidence is not represented as instructor grading.

Last updated: 3 December 2026. Modules 1 to 6a are documented below. Module 6b is nearly complete (see its status), and the final project work is in the team repository.

Quick navigation: [Course modules](#course-modules-and-evidence) · [Highlights](#highlights) · [Reproduction instructions](#quick-start-rebuild-everything) · [Pod and team](#pod-and-collaboration) · [Final project](#final-project-shelfwise-medical)

My personal profile and expectations are [here](Module01/README.md#task-personal-profile).

## Course modules and evidence

| Area | Portfolio material | Status |
|---|---|---|
| Module 1: Introduction and Local-First Foundations | [Module 1](Module01/README.md), [Reflection 1](Reflections/ref01.md) | Complete: 172,800 simulated readings loaded into SQLite, plus a verified LLM-generated query |
| Module 2: Data Contracts and Legacy Schemas | [Module 2](Module02/README.md), [Reflection 2](Reflections/ref02.md) | Complete: legacy schema audited, five integrity defects proved, Pydantic and SQLAlchemy contract |
| Module 3: LLM-Assisted SQL, Profiling and Security | [Module 3](Module03/README.md), [Reflection 3](Reflections/ref03.md) | Complete: query plans, index benchmark, SQL injection demo, advanced SQL checks and the pod comparison (Task C) |
| Module 4: Data Integrity, Constraints and Edge Triggers | [Module 4](Module04/README.md), [Reflection 4](Reflections/ref04.md) | Complete: constraints, idempotent `UPSERT`, triggers and access control, with measured trigger cost |
| Module 5: Normalization vs. Denormalization | [Module 5 notes](Module05/normalization-notes.md), [Reflection 5](Reflections/ref05.md) | Technical rounds and DuckDB stretcher done. Still open: memo read aloud and harvest swap with a neighbour |
| Module 6a: The Analytical Engine (DuckDB) | [Module 6a notes](Module06a/duckdb-notes.md), [Reflection 6a](Reflections/ref06a.md) | Complete: Parquet move, race, plan, boundary, memo, zstd copy, scripted refresh |
| Module 6b: Polyglot Persistence and the Decision | [Module 6b notes](Module06b/notes.md), [Decision record](Module06b/decision-record.md), [Reflection 6b](Reflections/ref06b.md) | JSON, key-value and decision record done; shared-server session done. Still open: written server observations, pod swap and defence notes, project ticket |

## Highlights

**Module 1.** Generated and loaded 172,800 telemetry readings into a 10.5 MB SQLite file. An AI-written query ran without errors but used only 43,200 of the 86,400 overnight readings, and I found this by comparing row counts and `EXPLAIN QUERY PLAN`.

**Module 2.** Audited a legacy maintenance database and proved five integrity defects with queries. A join on a comma-separated `parts_used` column reported success while silently losing every multi-part job. The corrected schema is a Pydantic and SQLAlchemy contract.

**Module 3.** Built a warehouse database (60,000 orders, 240,000 order lines) and benchmarked three indexes. One index made the dashboard roughly 8 to 10× slower, and another made a `product_id` lookup more than 10× faster. I also reproduced a SQL injection that leaked all 2,000 customers and fixed it with bound parameters.

**Module 4.** Showed `STRICT`, `CHECK`, `UNIQUE` and foreign key rejections with exact error messages. Running the `UPSERT` ingest twice left the row count unchanged, and the alarm trigger cost about 25% on 10,000 inserts.

**Module 5.** The normalized tables took 3,976 KB and the denormalized report table 10,832 KB (about 2.7×). One site update touched 1 row in 3NF but 4,000 rows in the report table. An index made the report query slower (99 ms with it, 53 ms without), and DuckDB ran the same join in about 12 ms.

**Module 6a.** Moved a 2,000,000-row report from SQLite to Parquet and DuckDB: 78× faster on the dashboard query, 61× on the monthly query, and a 47× smaller file (2.39 MB against 112.51 MB). SQLite was about 2,500× faster on 1,000 single-row inserts, so everything that writes stays in SQLite. `refresh.py --check` rebuilds the Parquet and compares row count and checksum (it exits with status 1 on a mismatch). Scheduled, monitored refresh is a proposed design, not a running service.

**Module 6b.** Proved that a SQLite JSON expression index is used with `json_extract(meta, '$.vendor')` (`SEARCH`) but not with `meta ->> 'vendor'` (`SCAN`). A 20,000-key session benchmark gave shelve 9.25 s to write and SQLite 0.026 s, though the methods differed (one key at a time against one transaction). The decision record assigns each Kortmann workload to an engine with evidence.

## Next deliverables

- Finish the Module 6b evidence: my observations from the shared-server session, the pod-swap defence notes, and the project ticket (five candidates drafted) for the final project kickoff.
- Final project: Sprint 1 deliverable `integrity/order-rules.md` in the team repository.

## Quick start: rebuild everything

You need [uv](https://docs.astral.sh/uv/) and Git. Run these at the repo root:

```bash
git clone https://github.com/singhanshpreet269/databases-portfolio-ap.git
cd databases-portfolio-ap
uv sync                                         # installs the pinned Python and libraries
uv run uv-check.py                              # checks the environment
uv run python Module01/generate_telemetry.py    # creates the simulated data (CSV)
uv run python Module01/load_telemetry.py        # loads the CSV into SQLite
uv run python Module01/run_queries.py           # runs the queries
```

Module 6a builds on `Module05/normalize.db`, which is not committed. Rebuild it with the Module 5 setup block first, then:

```bash
uv run python Module06a/prepare.py              # history.db, 2,000,000 rows
uv run python Module06a/to_parquet.py           # report_history.parquet
uv run python Module06a/check.py                # row count and sum must MATCH
uv run python Module06a/race.py                 # SQLite vs DuckDB timings
uv run python Module06a/refresh.py --check      # verify the Parquet copy
```

`uv run` always uses the Python version pinned in `.python-version` and the library versions locked in `uv.lock`, so the results are the same on every machine. Databases (`*.db`), Parquet files, large CSVs and secrets are never committed to Git, only the scripts that create them.

## Pod and collaboration

| Name | Student ID | Portfolio |
|---|---|---|
| Anshpreet Singh (me) | 50232543 | [databases-portfolio-ap](https://github.com/singhanshpreet269/databases-portfolio-ap) |
| Samuel Beza | 5000452804 | [Sem3-Database-Portfolio](https://github.com/beza-brandt/Sem3-Database-Portfolio) |
| Smit Pareshbhai Vekariya | 50217696 | [databases-portfolio](https://github.com/smitvekariyaa-code/databases-portfolio) |
| Chengpu Li | 50235630 | [databases-portfolio](https://github.com/chengpuli-sketch/databases-portfolio) |

Smit, Chengpu and I helped each other during the modules. Levis also helped me in Module 2, and in Module 6b our student assistant Shruti helped me through the shared-server session. In Module 3 I compared my Plan Safari results with a neighbouring Task Pod (our conclusions matched) and read Roberto's Module 3 notes for a broader view of the index trade-offs.

## Final project: ShelfWise Medical

My team builds the Warehouse Inventory and Order Fulfilment System in the shared repository [shelfwise-db](https://github.com/shelfwise-medical/shelfwise-db). The team shares the work as follows:

| Role | Person |
|---|---|
| Coordination and documentation | Leviscus Njeru |
| Data model | Erick Liebisch |
| Data generator | Roberto Navia Guillen |
| Queries and indexes | Smit Vekariya |
| Integrity and transactions | Chengpu Li and me |
| Benchmark | Chanbopha Rin |
| Interface and demo | Ian Okach |

**Team repository:** [github.com/shelfwise-medical/shelfwise-db](https://github.com/shelfwise-medical/shelfwise-db)

ShelfWise Medical is a warehouse inventory and order fulfilment system, and the team repository holds the shared deliverables. My part is integrity and transactions: the order lifecycle (created, allocated, picked, packed, shipped), `UPSERT` against duplicated movements, and triggers. My Sprint 1 deliverable there, `integrity/order-rules.md`, sets out the rules the database itself enforces, such as valid status changes, no negative stock and replay-safe stock movements. This portfolio holds my own reflections and measurements, and the team repository holds the team work.

## Tools

| Tool | What it does |
|---|---|
| **uv** | Installs a fixed Python and the libraries, reproducibly |
| **SQLite** | The embedded database (inside Python and the `sqlite3` shell) |
| **DuckDB** | In-process analytical engine used for the month-end report |
| **Parquet** | Columnar file format for the analytical copy of the data |
| **PostgreSQL, pgweb** | The shared server used in the Module 6b server session |
| **Datasette** | Browse a SQLite file in a web browser |
| **Pydantic, SQLAlchemy** | Data validation and database schema in code |
| **VS Code, Git, GitHub** | Editing, commits and hosting the portfolio |

## Miscellaneous

- [Hardware in my/our possession](Hardware/README.md)