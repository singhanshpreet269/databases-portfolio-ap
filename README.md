# Databases: Personal Learning Portfolio

**Anshpreet Singh**
B.Eng. Industrial Engineering | Hochschule Bielefeld (HSBI)
Winter Semester 2026/27

**Course:** Databases (DBS, module 3386), HSBI Gütersloh, taught by Prof. Dr. Ulrich Norbisrath · Course workbook: [syllabus](https://github.com/iotempire/iotempire-teaching/blob/main/full-classes/hsbi-databases-10d/syllabus.md) · [module index](https://github.com/iotempire/iotempire-teaching/blob/main/full-classes/hsbi-databases-10d/modules/00-index.md)

This repository is my individual learning portfolio for the HSBI Databases module. There are no exams: each module has learning goals, and I show that I reached them with reproducible SQL and Python scripts, query plans, my own measurements and short reflections. I used an AI assistant (Claude) to help draft notes and code, and I check every claim against my own execution results. Coursework evidence is not represented as instructor grading.

Last updated: 24 December 2026. Modules 1 to 6b, the final project (Module 7) and the Database Fair (Reflection 8) are documented below. The team's code is in the team repository; my reflections on it are here.

Quick navigation: [Course modules](#course-modules-and-evidence) · [Highlights](#highlights) · [Reproduction instructions](#quick-start-rebuild-everything) · [Pod and team](#pod-and-collaboration) · [Final project](#final-project-shelfwise-medical)

My personal profile and expectations are [here](Module01/README.md#task-personal-profile).

## Course modules and evidence

| Area | Portfolio material | Status |
|---|---|---|
| Module 1: Introduction and Local-First Foundations | [Module 1](Module01/README.md), [Learning-goal map](Module01/README.md#learning-goal-evidence-map), [Reflection 1](Reflections/ref01.md) | Complete: 172,800 simulated readings loaded into SQLite, plus a verified LLM-generated query |
| Module 2: Data Contracts and Legacy Schemas | [Module 2](Module02/README.md), [Learning-goal map](Module02/README.md#learning-goal-evidence-map), [Reflection 2](Reflections/ref02.md) | Complete: legacy schema audited, five integrity defects proved, Pydantic and SQLAlchemy contract |
| Module 3: LLM-Assisted SQL, Profiling and Security | [Module 3](Module03/README.md), [Learning-goal map](Module03/README.md#learning-goal-evidence-map), [Reflection 3](Reflections/ref03.md) | Complete: query plans, index benchmark, SQL injection demo, advanced SQL checks and the pod comparison (Task C) |
| Module 4: Data Integrity, Constraints and Edge Triggers | [Module 4](Module04/README.md), [Learning-goal map](Module04/README.md#learning-goal-evidence-map), [Reflection 4](Reflections/ref04.md) | Complete: constraints, idempotent `UPSERT`, triggers and access control, with measured trigger cost |
| Module 5: Normalization vs. Denormalization | [Module 5](Module05/README.md), [Notes](Module05/normalization-notes.md), [Learning-goal map](Module05/normalization-notes.md#learning-goal-evidence-map), [Reflection 5](Reflections/ref05.md) | Complete: all seven rounds and the DuckDB stretcher, memo read aloud, harvest swapped with a neighbour |
| Module 6a: The Analytical Engine (DuckDB) | [Module 6a](Module06a/README.md), [Notes](Module06a/duckdb-notes.md), [Learning-goal map](Module06a/duckdb-notes.md#learning-goal-evidence-map), [Reflection 6a](Reflections/ref06a.md) | Complete: Parquet move, race, plan, boundary, memo, zstd copy, scripted refresh |
| Module 6b: Polyglot Persistence and the Decision | [Module 6b](Module06b/README.md), [Notes](Module06b/notes.md), [Learning-goal map](Module06b/notes.md#learning-goal-evidence-map), [Decision record](Module06b/decision-record.md), [Reflection 6b](Reflections/ref06b.md) | Complete: two-writer test, JSON column, key-value benchmark, decision record, project ticket, and the pod-swap defence |
| Module 7: Final project (ShelfWise Medical) | [Team repository](https://github.com/shelfwise-medical/shelfwise-db), [Reflection 7](Reflections/ref07.md) ([Module 7 learning-goal self-assessment](Reflections/ref07.md#learning-goal-self-assessment-module-7); one file per sprint: [7a](Reflections/ref07a.md), [7b](Reflections/ref07b.md), [7c](Reflections/ref07c.md)) | Complete: order lifecycle and stock integrity (T-10, T-11, T-29, T-30, T-36, T-37) merged with tests; report section and AI-log entry merged |
| Database Fair (17 December 2026) | [Reflection 8](Reflections/ref08.md): feedback on our team, other teams, links to the project, the datasets and all team portfolios | Complete: presented six times as the warehouse picker |

## Highlights

**Module 1.** Generated and loaded 172,800 telemetry readings into a 10.5 MB SQLite file. An AI-written query ran without errors but used only 43,200 of the 86,400 overnight readings, and I found this by comparing row counts and `EXPLAIN QUERY PLAN`.

**Module 2.** Audited a legacy maintenance database and proved five integrity defects with queries. A join on a comma-separated `parts_used` column reported success while silently losing every multi-part job. The corrected schema is a Pydantic and SQLAlchemy contract.

**Module 3.** Built a warehouse database (60,000 orders, 240,000 order lines) and benchmarked three indexes. One index made the dashboard about 7 to 15× slower, and another made a `product_id` lookup about 90 to 150× faster. I also reproduced a SQL injection that leaked all 2,000 customers and fixed it with bound parameters.

**Module 4.** Showed `STRICT`, `CHECK`, `UNIQUE` and foreign key rejections with exact error messages. Running the `UPSERT` ingest twice left the row count unchanged, and the alarm trigger cost 1.3 µs per insert (about 95%) when every row raises an alarm. A first benchmark with 3 runs had suggested 25%; 30 runs corrected it.

**Module 5.** The normalized tables took 3,976 KB and the denormalized report table 10,832 KB (about 2.7×). One site update touched 1 row in 3NF but 4,000 rows in the report table. An index made the report query slower (92 ms with it, 53 ms without), and DuckDB ran the same join in about 12 ms.

**Module 6a.** Moved a 2,000,000-row report from SQLite to Parquet and DuckDB: 78× faster on the dashboard query, 61× on the monthly query, and a 47× smaller file (2.39 MB against 112.51 MB). SQLite was about 2,500× faster on 1,000 single-row inserts, so everything that writes stays in SQLite. `refresh.py` rebuilds the Parquet, and `refresh.py --check` compares row count and checksum without rebuilding (it exits with status 1 on a mismatch). Scheduled, monitored refresh is a proposed design, not a running service.

**Module 6b.** Proved that a SQLite JSON expression index is used with `json_extract(meta, '$.vendor')` (`SEARCH`) but not with `meta ->> 'vendor'` (`SCAN`). A 20,000-key session benchmark gave shelve 9.25 s to write and SQLite 0.026 s, though the methods differed (one key at a time against one transaction). The decision record assigns each Kortmann workload to an engine with evidence. A two-writer test showed SQLite refusing a second writer (`database is locked` after 279.7 ms) even on a different row.

**Module 7 (final project).** In the ShelfWise Medical team I owned order integrity. My triggers refuse negative stock and invalid status changes, make picking all-or-nothing (an order moves to `picked` together with all its stock movements, or not at all, and never takes held or expired stock), and put stock back when a picked order is cancelled. The FEFO pick list query (first expiring, first out) uses bound parameters. Tests: 23/23 atomic picking, 26/26 cancellation, 29/29 reservation rule, 15/15 pick list.

## Next deliverables

- Final project: portfolio upload on Ilias by Sat 9 January 2027 (the fair on 17 December is done, see [Reflection 8](Reflections/ref08.md)).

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

Module 6a builds on `Module05/normalize.db`, which is not committed. Rebuild it first with the Module 5 scripts (this needs the `sqlite3` shell and replaces the tables if the file already exists):

```bash
sqlite3 Module05/normalize.db ".read Module05/02_build_flat.sql"   # flat_jobpart, 200,000 rows
sqlite3 Module05/normalize.db ".read Module05/03_normalize.sql"    # 3NF tables, row counts must match
sqlite3 Module05/normalize.db ".read Module05/04_report.sql"       # report_jobpart, 200,000 rows
```

Then run Module 6a:

```bash
uv run python Module06a/prepare.py              # history.db, 2,000,000 rows
uv run python Module06a/to_parquet.py           # report_history.parquet
uv run python Module06a/check.py                # row count and sum must MATCH
uv run python Module06a/race.py                 # SQLite vs DuckDB timings
uv run python Module06a/refresh.py --check      # verify the Parquet copy
```

`uv run` always uses the Python version pinned in `.python-version` and the library versions locked in `uv.lock`, so the results are the same on every machine. Databases (`*.db`), Parquet files, large CSVs and secrets are never committed to Git, only the scripts that create them.

## Pod and collaboration

| Name | Student ID | GitHub | Portfolio |
|---|---|---|---|
| Anshpreet Singh (me) | 50232543 | [@singhanshpreet269](https://github.com/singhanshpreet269) | [databases-portfolio-ap](https://github.com/singhanshpreet269/databases-portfolio-ap) |
| Samuel Beza | 5000452804 | [@beza-brandt](https://github.com/beza-brandt) | [Sem3-Database-Portfolio](https://github.com/beza-brandt/Sem3-Database-Portfolio) |
| Smit Pareshbhai Vekariya | 50217696 | [@smitvekariyaa-code](https://github.com/smitvekariyaa-code) | [databases-portfolio](https://github.com/smitvekariyaa-code/databases-portfolio) |
| Chengpu Li | 50235630 | [@chengpuli-sketch](https://github.com/chengpuli-sketch) | [databases-portfolio](https://github.com/chengpuli-sketch/databases-portfolio) |

Smit and Chengpu are also my teammates in the final project (ShelfWise Medical): Smit did queries and indexes, Chengpu the cold-chain integrity next to my order-lifecycle integrity. Some teammates keep their portfolio repositories private, so a portfolio link can show "page not found" to anyone without access; the GitHub profile links always work.

Smit, Chengpu and I helped each other during the modules. Leviscus also helped me in Module 2, and in Module 6b our student assistant Shruti helped me through the shared-server session. In Module 3 I compared my Plan Safari results with a neighbouring Task Pod (our conclusions matched) and read Roberto's Module 3 notes for a broader view of the index trade-offs.

**Final project team:** ShelfWise Medical, Pod 06 merged with Pod 16, eight members: Leviscus Njeru, Roberto Navia Guillen, Erick Liebisch, Ian Okach, Chanbopha Rin, Smit Vekariya, Chengpu Li and me (integrity and transactions: order lifecycle, Pod 06 lead). Roles and portfolio links are in [Reflection 8](Reflections/ref08.md#pod-and-team-portfolios).

## Final project: ShelfWise Medical

My team built the Warehouse Inventory and Order Fulfilment System in the shared repository [shelfwise-db](https://github.com/shelfwise-medical/shelfwise-db). The team shares the work as follows:

| Role | Person |
|---|---|
| Coordination and documentation | Leviscus Njeru |
| Data model | Erick Liebisch |
| Data generator | Roberto Navia Guillen |
| Queries and indexes | Smit Vekariya |
| Integrity and transactions: order lifecycle | me (Pod 06 lead) |
| Integrity and transactions: cold chain | Chengpu Li |
| Benchmark | Chanbopha Rin |
| Interface and demo | Ian Okach |

**Team repository:** [github.com/shelfwise-medical/shelfwise-db](https://github.com/shelfwise-medical/shelfwise-db)

**Demo video:** [shelfwise-demo.mp4](https://github.com/shelfwise-medical/shelfwise-db/blob/main/demo/video/shelfwise-demo.mp4) (about 9 minutes): the team's recording of the full pitch with the slides and the live interface.

ShelfWise Medical is a warehouse inventory and order fulfilment system, and the team repository holds the shared deliverables. My part is integrity and transactions: the order lifecycle (created, allocated, picked, packed, shipped), `UPSERT` against duplicated movements, and triggers. In Sprint 1 I wrote `integrity/order-rules.md`, the rules the database itself enforces. In Sprints 2 and 3 I built them as triggers and a query, each merged with its own test: no negative stock (T-10, PR #53), allowed status changes (T-11, PR #54), atomic picking (T-30, PR #99), cancellation that puts stock back (T-36, PR #100), the FEFO pick list (T-37, PR #101) and, with Smit, the reservation rule (T-29, PR #102 and #103). I also wrote the order-integrity part of the report and AI-log Entry 012 (PR #107). This portfolio holds my own reflections and measurements, and the team repository holds the team work.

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