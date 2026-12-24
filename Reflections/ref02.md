# Reflection 02: Data Contracts & Reading Legacy Schemas

[← Back to Portfolio Overview](../README.md) | [Module 2](../Module02/README.md)

**Course:** Databases (DBS), Hochschule Bielefeld, Winter Semester 2026/27
**Module:** 2, Data Contracts & Reading Legacy Schemas

## Take-away & Advice

A query that runs is not a query that is right. In the legacy maintenance database, joins executed without any error and still gave misleading answers: a job with two part numbers in one cell was left out of the parts-list join, and a duplicated part number produced duplicated rows. Nothing warned me.

A good schema writes its rules down and enforces them. That means primary keys, foreign keys and unique constraints in the database, and a data contract (Pydantic and SQLAlchemy) at the application boundary.

**My advice:** audit a legacy schema with `COUNT` and `LEFT JOIN` queries instead of trusting column names. The data tells you which rules were never enforced.

## What was good?

- **Finding concrete defects with SQL.** I documented a job that refers to a machine that does not exist (job 3, `cnc-05`), a duplicated part number, a date stored as `unknown`, a price comparison broken by text storage, and a comma-separated list of parts. The queries are in [defects.py](../Module02/defects.py), the results in [defects-results.txt](../Module02/defects-results.txt), and the audit in [er-audit.md](../Module02/er-audit.md).
- **Seeing the contract reject bad data.** In a separate in-memory SQLite database, the corrected design rejected duplicates and invalid references on purpose-built bad inputs.
- **More ER practice.** I worked through four extra ER scenarios and a small Machine–Sensor example for a one-to-many relationship.

## What was difficult?

Understanding *why* relationships and constraints are designed the way they are, instead of just getting code that runs. I first struggled with which table holds the foreign key in a one-to-many relationship. Working through examples showed me it normally sits on the many side.

I also need more practice with crow's-foot cardinality, especially **one or more** versus **zero or more**. A diagram can state a business rule that the SQL schema does not enforce. I can't yet defend every ER model without my notes.

## Exploration and show stoppers

- **Orphans.** Looking at `maint_job` alone cannot show that `cnc-05` has no machine record. I had to compare it with the machine table. A `LEFT JOIN machine` keeps the unmatched jobs, and `WHERE machine.machine_name IS NULL` isolates them. An `INNER JOIN` would have hidden the defect.
- **Prevention vs detection.** With `PRAGMA foreign_keys = ON` on the connection, inserting a job with a missing machine is rejected. That stops *new* orphans. It does not find the ones already in the legacy database.
- **Many-to-many.** A job can use several parts and a part can appear in several jobs. Storing `P-1001,P-1002` in one `parts_used` cell hides the individual links and breaks ordinary joins. The corrected `job_part(job_id, part_no)` table stores one row per link, with the pair as a composite primary key.

## Interaction with peers and instructors

My Task Pod (Smit, Chengpu Li and Sam Beza) is working to catch up with the course material. I prepared study notes and discussion points so I could take part more actively and help organize our next conversation.

## How did you verify AI suggestions?

I used ChatGPT and Codex a lot to interpret the workbook, prepare scripts and diagrams, and investigate technical problems. AI-generated files are not evidence that I have mastered the topic, so I checked them:

1. **SQL against the real data.** The suggested queries ran on the legacy database, and the output showed the orphan job, the duplicate part number, and the difference between comparing prices as text and as numbers.
2. **The contract against bad input.** I ran the corrected contract in a separate in-memory SQLite database and fed it deliberate errors, to test Pydantic validation, unique constraints, composite keys and foreign keys.
3. **The cardinality example, executed.** I ran it instead of only presenting a diagram.

These checks show the scripts behave as documented. I still need to practise explaining and reproducing them without step-by-step AI guidance.

## Help and extra work

Smit, Chengpu Li and Sam Beza were my pod for this module. I worked on the ER scenarios and the study notes alongside them. Leviscus also helped me during this module, together with my pod.

My other work: the four extra ER scenarios and the Machine–Sensor example (one-to-many) were my own additional work.

## Next steps & self-assessment (31 October 2026)

Before the first checkpoint I want to strengthen my understanding of ER cardinalities, key selection, normalization, and the difference between application-level validation and database constraints. I want to be able to explain the actual repository evidence, not just present finished files.

- **Goals 1 and 3:** the reconstructed ER/EER diagrams and four modeling examples (entities, cardinalities, attributes, key choices).
- **Goal 2:** five integrity defects proven with SQL, including the orphan job and duplicated part identifier.
- **Goal 4:** the Pydantic/SQLAlchemy contract and its documented checks.
- **Goal 5:** the missing uniqueness, referential and normalization rules found during the audit.

I can explain the main defects and how the corrected design fixes them. I want to practise defending cardinalities and EER participation constraints more independently.

---

[← Back to Portfolio Overview](../README.md) | [Module 2](../Module02/README.md)