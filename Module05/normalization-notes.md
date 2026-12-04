
# Module 5 – Normalization vs. Denormalization (notes)

[← Back to Portfolio Overview](../README.md) | [Reflection (`ref05.md`)](../Reflections/ref05.md)

SQLite 3.54.1 · Windows / PowerShell · database: `Module05/normalize.db`

---

## Round 1 – Functional dependencies

Script for the flat sample table: [`01_flat5.sql`](01_flat5.sql)

Candidate key of the flat table: `(job_id, part_no)`

| FD | Status | Why |
|---|---|---|
| `job_id → machine_id, technician, done_on` | domain fact | a job happens on one machine, done by one technician, on one day |
| `machine_id → site` | domain fact | a machine stands at one site |
| `part_no → part_price` | domain fact | a part has one price |
| `site` is always Gütersloh | observed only | accident of the 5-row sample |
| `technician → machine_id` | observed only | tech-0 only appears on cnc-01 in the sample; not a rule |
| `part_price → part_no` | observed only | prices happen to be unique in the sample |

Transitive dependency: `job_id → machine_id → site` (breaks 3NF).
Partial dependency: `part_no → part_price` on the composite key (breaks 2NF).

### ER sketches

**Diagram A: the flat table (everything tangled in one place)**

```text
+---------------------------------------------------+
|                    flat5                          |
+---------------------------------------------------+
| PK  job_id      (part of the key)                 |
| PK  part_no     (part of the key)                 |
|     machine_id  <- depends only on job_id         |
|     site        <- depends on machine_id (transitive) |
|     technician  <- depends only on job_id         |
|     part_price  <- depends only on part_no        |
+---------------------------------------------------+
```

**Diagram B: the 3NF design (machine – job – job_part – part)**

```mermaid
erDiagram
    machine ||--o{ job : "has"
    job ||--o{ job_part : "uses"
    part ||--o{ job_part : "is used in"
    machine {
        text machine_id PK
        text site
    }
    job {
        int job_id PK
        text machine_id FK
        text technician
        text done_on
    }
    job_part {
        int job_id PK, FK
        text part_no PK, FK
    }
    part {
        text part_no PK
        real part_price
    }
```

**Gate: which arrow disappears in the second diagram?** The transitive arrow `job_id → machine_id → site`. In the 3NF design `site` is reached only through `job.machine_id` to `machine.site`, so it is stored once per machine and can no longer disagree with itself. The partial arrow `part_no → part_price` also disappears from the line items: the price now lives only in `part`.

**FD list proposed by an LLM:** [fill in: the list my LLM gave me, which arrows I accepted, and which ones I rejected as sample coincidences (the "observed only" rows above)]

---

## Round 2 – Anomalies on `flat5`

Write-up: [`round2.md`](round2.md)

**Update anomaly**
```sql
UPDATE flat5 SET site = 'Bielefeld' WHERE machine_id = 'cnc-01';   -- changes() = 3
```
Updating only job 1 left `cnc-01` with two sites:

| machine_id | site |
|---|---|
| cnc-01 | Bielefeld |
| cnc-02 | Gütersloh |
| cnc-01 | Gütersloh |

**Insert anomaly**
```sql
INSERT INTO flat5 (part_no, part_price) VALUES ('P-0099', 12.00);
```
The part only fits as a junk row with NULL `job_id`, `machine_id`, `site`, `technician`.

**Delete anomaly**
```sql
DELETE FROM flat5 WHERE job_id = 1 AND part_no = 'P-0002';
```
`P-0002` and its price 7.00 vanished from the database.

**Why it matters (the gate question: "try to break one of my statements"):**
- The update touched 3 redundant rows instead of 1 machine row. If only some of them are updated (for example, only one job), the table contradicts itself and no constraint can notice.
- The insert anomaly shows that a catalogue part cannot exist without a job, unless the table is polluted with NULLs.
- The delete anomaly shows that deleting a job can erase a fact (a part price) that has nothing to do with the job.
- All three disappear in the 3NF design, because each fact has exactly one home.

---

## Round 3 – 3NF decomposition

Scripts: [`02_build_flat.sql`](02_build_flat.sql), [`03_normalize.sql`](03_normalize.sql) · Build log: [`round3_build.md`](round3_build.md), [`round3_build.txt`](round3_build.txt) · Row counts: [`round3_counts.txt`](round3_counts.txt)

| check | result |
|---|---|
| `flat_jobpart` rows | 200,000 |
| `job_part` rows | 200,000 (matches) |
| `machine` | 50 |
| `part` | 10 |
| `job` | 20,000 |

- `part` has 10 rows, not 40: the generator's `k` only runs 1–10, so only 10 distinct part numbers occur.
- Foreign keys ON (`PRAGMA foreign_keys = ON`) and re-ran the decomposition: loaded without errors.
- `SELECT DISTINCT` on `job` assumes one technician per job; the primary key would reject the insert otherwise.

---

## Round 4 – Race it

Scripts: [`04_report.sql`](04_report.sql) (builds `report_jobpart`; log in [`report_build.md`](report_build.md) and [`report_build.txt`](report_build.txt)), [`05_benchmark.sql`](05_benchmark.sql), [`06_plans.sql`](06_plans.sql)

Query: cost per machine and technician since 2026-03-01 (350 rows, total 722610.0 on both designs). Raw output: [`benchmark.txt`](benchmark.txt), [`benchmark_noindex.txt`](benchmark_noindex.txt)

| Run | A normalized (4-way join) | B denormalized, with index | B denormalized, no index |
|---|---|---|---|
| 1 | 82.2 ms | 115.6 ms | 60.9 ms |
| 2 | 73.4 ms | 98.5 ms | 53.2 ms |
| 3 | 97.1 ms | 92.8 ms | 52.7 ms |
| **median** | **82 ms** | **99 ms** | **53 ms** |

(A in the no-index run: 72.0 / 73.1 / 67.3 ms, median 72 ms.)

Plans ([`plans.txt`](plans.txt), [`plans_noindex.txt`](plans_noindex.txt)):
- A: `SCAN jp` → `SEARCH j/m/p` by primary key or auto-index → temp B-tree for GROUP BY
- B with index: `SCAN report_jobpart USING INDEX ix_report_machine` → temp B-tree
- B without index: plain `SCAN report_jobpart` → temp B-tree

Findings:
1. With the index, B was **slower** than A: the planner walks the whole index and then fetches every row from the table.
2. Dropping the index made B ~46 % faster (99 → 53 ms) and faster than A.
3. At 200,000 rows everything is cached and the joins hit tiny tables (50 / 10 / 20,000), so the join is cheap. The denormalized table does not buy much here.
4. Timings are noisy (A moved between 72 and 82 ms between runs); compare plans and ratios, not single numbers.
5. The module says 3,500 result rows; the query returns 350 (50 machines × 7 technicians).

**Which cost does denormalization actually remove?** Not the cost of reading rows: `report_jobpart` repeats `site`, `technician`, `part_price` and `done_on` on every line item, so each row is wider than a `job_part` row and the scan reads more data (the table is 2.7× bigger). What it removes is the per-row join lookups into `job`, `machine` and `part`. When those tables are tiny and fully cached, as in my 200,000-row test, that saving is small, and a non-covering index can even make the denormalized table slower than the join.

**Gate: same plan?** No. Both plans end with `USE TEMP B-TREE FOR GROUP BY`, because no index delivers the rows in group order. But B with the index chose `SCAN report_jobpart USING INDEX ix_report_machine`, an index that does not cover `done_on` and `part_price`, so every index entry led to a lookup in the table. Without the index, B did one plain `SCAN`.

---

## Round 5 – Price it

Script: [`07_price.sql`](07_price.sql) · Output: [`price.txt`](price.txt) · Table: [`price_table.md`](price_table.md)

| Design | Dashboard query (ms) | Rows changed by one site update | Storage (KB) | Redundancy |
|---|---|---|---|---|
| Normalized (3NF) | 72–82 | 1 | 3,976 | none |
| Denormalized (report) | 99 with index / 53 without | 4,000 | 10,832 | site, technician, price, date repeated |

- Storage ratio ≈ 2.7×. `dbstat` was filtered by table name, so the normalized total excludes automatic key indexes (slightly understated).
- Update timings (46 ms vs 71 ms) are dominated by commit cost, so the **rows touched (1 vs 4,000)** is the number that scales.

**Why dropping the index sped the query up:** `ix_report_machine` only contains `machine_id`, so SQLite walked the whole index and then did a table lookup for 200,000 rows to get `technician`, `done_on` and `part_price`. Without it, SQLite reads the table once in order, which was about 46 % faster (99 → 53 ms).

### Staleness demo ([`staleness.md`](staleness.md))
Scripts: [`08_staleness.sql`](08_staleness.sql), [`08a_reset.sql`](08a_reset.sql), [`08b_staleness.sql`](08b_staleness.sql)

1. Both designs agree.
2. After updating only `machine`: normalized says Hamburg, report still has the old site → stale.
3. Fix A, scheduled rebuild ([`04_report.sql`](04_report.sql)): both agree again.
4. Fix B, trigger on `machine`: one update propagates to all 4,000 report rows.

---

## Round 6 – Memo to Yasmin Kaya

Hi Yasmin,

I suggest we keep the main tables in 3NF, so each fact is stored once, and build a separate report table just for the dashboard. In my test with 200,000 rows, the dashboard query took about 53 ms on the report table. The four-table join took about 72 to 82 ms, so the report table is faster, but only a little. The joins are cheap here because the small tables fit in memory. The cost is on changes: when one machine moves to a new site, 3NF changes 1 row, but the report table changes 4,000 rows. The report table is also about 2.7 times bigger (10.8 MB against 4.0 MB). To stop the report from showing old data, I would rebuild it on a schedule, because site changes are rare. A trigger would keep it always current, but every change would then cost 4,000 row updates. I would not put an index on the report table, because it made my query slower (99 ms against 53 ms).

**"What if…" rehearsals (answer without notes):**
- *What if a machine moves sites several times a day?* Then a scheduled rebuild would be stale for too long, and I would switch to the trigger and accept 4,000 row updates per move. For a rare move, the scheduled rebuild is cheaper.
- *What if the report table grows to millions of rows?* Then the join savings would matter more, and I would measure again with a covering index, instead of assuming my 200,000-row result still holds.

Gate: read aloud to a neighbour and answer one "what if" question without notes.*(done)
with levis group
---

## Round 7 – Harvest (curiosities)

1. **Money stored as text.** `printf('%.2f', 5 + (k % 40))` makes `part_price` a TEXT column in `flat_jobpart`; the decomposition casts it back with `CAST(part_price AS REAL)`. Sorting or summing text prices would give wrong answers. *Source: [`02_build_flat.sql`](02_build_flat.sql), [`03_normalize.sql`](03_normalize.sql).*
2. **`SELECT DISTINCT` hides an assumption.** Building `job` with `DISTINCT job_id, machine_id, technician, done_on` assumes one technician and one machine per job; if that were false, the primary key on `job` would reject the insert. *Source: the module note, checked with the 20,000-row result.*
3. **200,000 rows from a `CROSS JOIN`.** 20,000 jobs × 10 parts = 200,000 rows, and only 10 distinct parts occur (`part` has 10 rows, not 40) because `k` only runs 1–10. *Source: [`03_normalize.sql`](03_normalize.sql) counts.*
4. **An index made a query slower.** With `ix_report_machine` the plan was `SCAN ... USING INDEX` (~99 ms); without it a plain `SCAN` took ~53 ms. *Source: [`plans.txt`](plans.txt), [`plans_noindex.txt`](plans_noindex.txt), [`benchmark.txt`](benchmark.txt), [`benchmark_noindex.txt`](benchmark_noindex.txt).*
5. **The module's 3,500 rows is 350 here.** The query groups by machine and technician: 50 machines × 7 technicians = 350, and the total 722610.0 matches. Open question: is 3,500 a typo in the module? *Source: [`benchmark.txt`](benchmark.txt). Goes to `#sql-questions`.*
6. **A tiny update took 46 ms.** One row should take well under a millisecond, so the time is mostly the commit to disk; the row counts (1 vs 4,000) say more than the timings. *Source: [`price.txt`](price.txt).*
7. **`dbstat` leaves out some storage.** Filtering by table name skips the automatic primary-key indexes of the normalized tables, so 4.0 MB is slightly low. *Source: [`07_price.sql`](07_price.sql).*
8. **Windows PowerShell 5.1 adds a hidden BOM** with `Set-Content -Encoding utf8`, which broke `.timer off` on line 1 of my scripts. *Source: the parse error in my first benchmark run.*

Swap with a neighbour: "I collected these, which did you find?" Anything neither of us can explain goes to `#sql-questions` with the module number (item 5 first).

### Format feedback on the new round structure
- **Worked:** short rounds with one artefact each, the gate questions, and the "theory box when you need it" instead of a separate study phase.
- **Confusing:** the module's expected numbers (3,500 rows, and the "denormalized should win" story) did not match mine, so I could not tell whether I had made a mistake.
- **Missing:** setup notes for Windows (PowerShell has no heredoc, `.read` paths, the BOM problem).
- **Change:** say up front that a negative benchmark result is expected and fine.

---

## Stretcher – DuckDB

Script: [`09_duckdb.py`](09_duckdb.py) · Output: [`duckdb.txt`](duckdb.txt)

Same dashboard query (350 rows, total 722610.0 on every run) in DuckDB via Python (`09_duckdb.py`), tables copied from `normalize.db`, one warm-up run, three timed runs each:

| Design | DuckDB median | SQLite median (for comparison) |
|---|---|---|
| A normalized (4-way join) | 12.5 ms | 72–82 ms |
| B denormalized (`report_jobpart`) | 11.8 ms | 99 ms with index / 53 ms without |

In DuckDB the join is about as fast as the denormalized table (12.5 vs 11.8 ms, within noise), so a columnar, vectorized engine removes the *read-side* reason to denormalize. It does not remove the write cost (4,000 rows per site change) or the 2.7× storage. Caveats: 200,000 rows in memory, load time not included, noisy timings, and the first run was slower (up to ~23 ms).

**Bridge to Module 6a:** the report table from this module is the one I moved to Parquet and DuckDB in 6a, where the dashboard query went from 1378 ms to 18 ms on 2,000,000 rows.

---

## Evidence checklist
- [x] [`02_build_flat.sql`](02_build_flat.sql), [`03_normalize.sql`](03_normalize.sql) (+ row-count check: [`round3_counts.txt`](round3_counts.txt))
- [x] [`04_report.sql`](04_report.sql), [`05_benchmark.sql`](05_benchmark.sql), [`06_plans.sql`](06_plans.sql), [`07_price.sql`](07_price.sql), [`08_staleness.sql`](08_staleness.sql)
- [x] outputs: [`benchmark.txt`](benchmark.txt), [`benchmark_noindex.txt`](benchmark_noindex.txt), [`plans.txt`](plans.txt), [`plans_noindex.txt`](plans_noindex.txt), [`price.txt`](price.txt), [`staleness.md`](staleness.md)
- [x] (Stretcher) [`09_duckdb.py`](09_duckdb.py), [`duckdb.txt`](duckdb.txt)
- [x] Round 7 harvest and format feedback written
- [x] ER sketches
- [x] FD list from an LLM (fill in Round 1) · [x] memo read aloud · [x] harvest swapped with a neighbour