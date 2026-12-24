# Module 2: Data Contracts & Reading Legacy Schemas (ERD Audits)

[← Back to Portfolio Overview](../README.md) | [Reflection 2](../Reflections/ref02.md)

## Summary

In this module I audited a deliberately flawed legacy maintenance database (`legacy.db`). I reconstructed the ER model it should have had, proved its integrity defects with queries, and wrote the corrected schema as an executable data contract in Python.

## Learning Goals

1. <a id="lg1"></a>**LG1, reconstruct:** Reconstruct an ER/EER model (entities, attributes, keys, relationships, cardinalities) from an undocumented SQL schema.
2. <a id="lg2"></a>**LG2, defects:** Identify integrity defects (missing foreign keys, orphan rows, redundant data, normalization violations) with queries, not intuition.
3. <a id="lg3"></a>**LG3, keys:** Distinguish an entity relationship from an attribute, and a surrogate key from a natural key, and justify the choice.
4. <a id="lg4"></a>**LG4, contract:** Express a schema as a code-first data contract (Pydantic / SQLAlchemy) that an application can enforce.
5. <a id="lg5"></a>**LG5, requirements:** Write the requirements the schema forgot: the business rules nobody encoded.

## Learning-goal evidence map

Goals from the [Module 2 workbook](https://github.com/iotempire/iotempire-teaching/blob/main/full-classes/hsbi-databases-10d/modules/02-data-contracts-and-legacy-schemas.md). The goals are quoted from the professor's workbook. The last column is my own check of what the evidence shows and where it stops; it is not an instructor assessment.

| Learning goal (workbook) | Task | Evidence | Status / limits |
|---|---|---|---|
| 1. Reconstruct an ER/EER model from an undocumented SQL schema | [Task 1](#task-1-reconstruct-the-er-model) | [er-audit.md](er-audit.md), [ER diagram](pictures/er-diagram.png), [cardinality-proof.txt](cardinality-proof.txt) | Done: cardinalities proved by counting |
| 2. Identify integrity defects with queries | [Task 2](#task-2-find-the-integrity-defects-with-queries) | [defects.py](defects.py), [defects-results.txt](defects-results.txt) | Done: five defects proved |
| 3. Relationship vs. attribute, surrogate vs. natural key, and justify | [Task 1](#task-1-reconstruct-the-er-model), [pod study](#pod-study-tasks-a-to-c) | [er-audit.md](er-audit.md), [er-sketches.md](er-sketches.md), [study-log.md](study-log.md) | Done in Task 1 and the pod study; the inheritance stretcher (Task 4) is in [inheritance.md](inheritance.md) |
| 4. Express the schema as a code-first data contract (Pydantic / SQLAlchemy) | [Task 3](#task-3-write-the-data-contract-in-code) | [contract.py](contract.py), [emitted-ddl.txt](emitted-ddl.txt), [contract-rejects-bad-data.txt](contract-rejects-bad-data.txt), [contract-db-output.txt](contract-db-output.txt) | Done: bad data rejected by Pydantic and by the database (12/12 cases as expected); SQLite itself does not enforce `DATE` and `NUMERIC` |
| 5. Write the requirements the schema forgot | [Task 3](#task-3-write-the-data-contract-in-code) | [er-audit.md](er-audit.md), [contract.py](contract.py) | Done: each rule placed in the app or in the database |

## Pod study (Tasks A to C)

Proves: [LG1](#lg1), [LG3](#lg3)

- **Tasks A and B (study, words to sketch):** done with my pod: [Smit Vekariya](https://github.com/smitvekariyaa-code/databases-portfolio), [Chengpu Li](https://github.com/chengpuli-sketch/databases-portfolio) and [Sam Beza](https://github.com/beza-brandt/Sem3-Database-Portfolio). They cover my references, what I googled, LLM Q&A with how I verified each answer, my two best found ER sketches, and four drawn examples (1:1, 1:n, m:n, entity vs. attribute) with one `CREATE TABLE` and `COUNT` proof.
- **Task C (explain and share):** done with the neighbouring pod, including [Erick Liebisch](https://github.com/ErickLiebisch/databases-portfolio), [Roberto Navia Guillen](https://github.com/RobertoNaviaGuillen/databases-portfolio), [Ian Okach](https://github.com/Okach81/Databases_ianportfolio), [Leviscus Njeru](https://github.com/leviscusgnjeru/databases) and [Chanbopha Rin](https://github.com/chanbopharin/databasepractice). We explained our study logs to each other, agreed on the most important points, and shared one image in Discord. The "Agreed learning (pod discussion)" section is in my study log.
- Files: [study-log.md](study-log.md), [llm-defect-queries.sql](llm-defect-queries.sql), [llm-defect-output.txt](llm-defect-output.txt)
- Some of these portfolio repositories are private, so a link can show "page not found" to anyone without access.

## Task 1: Reconstruct the ER model

Proves: [LG1](#lg1), [LG3](#lg3)

This task was executed by myself.

- Rebuilt the intended entities (Machine, Part, MaintenanceJob, Technician) from the legacy schema.
- Proved the cardinalities by counting, not guessing. Jobs and parts are many-to-many, hidden in a text column.
- Files: [setup.sql](setup.sql) (builds `legacy.db`), [er-audit.md](er-audit.md), [cardinality-proof.txt](cardinality-proof.txt)

![ER diagram](pictures/er-diagram.png)

## Task 2: Find the integrity defects with queries

Proves: [LG2](#lg2)

This task was executed by myself.

- Proved five defects with queries ([defects-results.txt](defects-results.txt)):
  1. an orphan job: job 3 refers to machine `cnc-05`, which does not exist
  2. a duplicate part: `P-1003` appears twice
  3. a price stored as text (`'12.50'`), so it compares as text, not as a number
  4. an install date that is not a date (`'unknown'`)
  5. a comma-separated parts list that only joins when it holds one part, so multi-part jobs silently drop out
- Each defect has a one-line note on what breaks in production, in [er-audit.md](er-audit.md).
- Files: [defects.py](defects.py), [defects-results.txt](defects-results.txt)

## Task 3: Write the data contract in code

Proves: [LG4](#lg4), [LG5](#lg5)

This task was executed by myself.

- Pydantic validates data in the app. SQLAlchemy enforces it in the database (foreign keys, `UNIQUE` serial number, `NUMERIC` price, and a `job_part` junction table that fixes the comma-separated list).
- **Where each rule lives:** the `SN-` serial prefix and the real date type are checked in the Pydantic model, before data reaches the database. Foreign keys, `UNIQUE` and `NOT NULL` are enforced by the database, so they hold even if a different program writes to it.
- Tested that the contract rejects bad data, in the application and in the database. The database test (added with Claude on 24 December 2026) also shows the limit: SQLite accepts `'unknown'` as a date and `'abc'` as a price, so the Pydantic layer is needed too.
- Files: [contract.py](contract.py), [emitted-ddl.txt](emitted-ddl.txt), [check_contract.py](check_contract.py), [contract-rejects-bad-data.txt](contract-rejects-bad-data.txt), [check_contract_db.py](check_contract_db.py), [contract-db-output.txt](contract-db-output.txt)

## Stretcher task (Task 4)

Proves: [LG3](#lg3)

- **Task 4, inheritance:** I modeled machines that are CNC mills and injection molders in two ways: one table with a type column, and separate tables joined by key. The write-up, with a comparison and a decision, was made with Claude on 24 December 2026.
- Files: [inheritance.md](inheritance.md), [inheritance.sql](inheritance.sql), [inheritance-output.txt](inheritance-output.txt)

---

[← Back to Portfolio Overview](../README.md) | [Reflection 2](../Reflections/ref02.md)
