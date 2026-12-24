[← Back to Portfolio Overview](../README.md) | [Module 2](README.md)

# ER Audit: legacy.db

## Entities in the schema

| Table | Attributes | Intended primary key |
|---|---|---|
| machine | machine_name, serial_no, site, installed | serial_no (unique, 4 of 4) |
| part | part_no, description, unit_price | part_no (but 4 rows, only 3 distinct) |
| maint_job | job_id, machine_name, technician, done_on, parts_used | job_id |

## Entity the designer meant but never created
- Technician: right now only a name in `maint_job.technician`.

## Reconstructed ER diagram

```mermaid
erDiagram
    MACHINE ||--o{ MAINT_JOB : "has"
    TECHNICIAN ||--o{ MAINT_JOB : "performs"
    MAINT_JOB ||--o{ JOB_PART : "uses"
    PART ||--o{ JOB_PART : "used in"
```

![ER diagram](pictures/er-diagram.png)

## Cardinalities (proved with counts)
- **1:1:** the schema models none, and none is needed here.
- **1:n** machine to maint_job: hidden. It exists only as a text name, with no foreign key.
- **1:n** technician to maint_job: hidden, because technician is just a text column.
- **m:n** maint_job to part: hidden in the `parts_used` text column. Job 1 lists 2 parts, which `cardinality-proof.txt` shows.

## What each defect breaks in production

*This section and the next were written up with Claude (Claude Code) on 24 December 2026 from [defects-results.txt](defects-results.txt) and [contract.py](contract.py). The database rules were tested in [contract-db-output.txt](contract-db-output.txt).*

| Defect | Evidence | What breaks |
|---|---|---|
| Orphan job | Job 3 refers to `cnc-05`, which is not in `machine` | An `INNER JOIN` to `machine` drops the job, so its work and cost disappear from reports |
| Duplicate part | `P-1003` is stored twice | Job 2 appears twice after a join, so parts and costs are counted double |
| Price stored as text | `unit_price < '15'` returns only 12.50 and misses 9.90 | Price filters and sorting give wrong answers without an error |
| Date that is not a date | `installed = 'unknown'` | Age and maintenance intervals cannot be calculated for that machine |
| List in one column | Job 1 has `P-1001,P-1002` and is missing from the parts join | Jobs with several parts silently drop out of parts usage |

## Requirements the schema forgot

| Rule | Where the contract enforces it |
|---|---|
| Every job belongs to an existing machine | Database: foreign key (SQLite needs `PRAGMA foreign_keys = ON` on each connection) |
| A serial number exists once | Database: `UNIQUE` |
| A part number exists once | Database: primary key on `part` |
| A job lists each part once, one row per part | Database: `job_part` with the pair as primary key |
| Serial numbers start with `SN-` | Application: Pydantic validator |
| Install and job dates are real dates | Application: Pydantic `date`. SQLite itself would still accept the text `'unknown'` in a `DATE` column |
| A price is a number | Declared as `NUMERIC(9, 2)`, but SQLite does not enforce the type and there is no Pydantic model for `part` yet: still open |
| A technician is stored once | Not enforced yet: `technician` is still a text column in the contract, although the ER model shows it as its own entity |
