# Reflection 05: Module 05 — Normalization, Denormalization & Reporting Trade-offs

[← Back to Portfolio Overview](../README.md) | [Module 5 Notes](../Module05/normalization-notes.md)

**Topic:** Module 05 — functional dependencies, 1NF/2NF/3NF decomposition, anomalies, and the read/write trade-offs of a denormalized report table

---

## 1. Key Take-Aways & Advice
- **Functional dependencies come from the domain, not from a sample.** In the 5-row extract, `technician → machine_id` and `part_price → part_no` looked true, but they were accidents of the sample. Only `job_id → machine_id, technician, done_on`, `machine_id → site` and `part_no → part_price` are real rules.
- **Denormalization moves cost from reads to writes and storage.** The normalized tables took 3,976 KB and the denormalized report table 10,832 KB (about 2.7×). One site update touched 1 row in 3NF but 4,000 rows in the report table, so the number of rows touched is the figure that scales.
- **An index can make a query slower.** With `ix_report_machine` the dashboard query took about 92 ms. Without it, a plain `SCAN` took about 53 ms, which was also faster than the 4-way join (72 to 76 ms). The planner walked the whole index and then fetched every row from the table.
- **A denormalized copy goes stale.** In my staleness demo, after updating only `machine`, the normalized design said Hamburg and the report still showed the old site. A scheduled rebuild fixed it, and so did a trigger, but the trigger costs 4,000 row updates on every site change.
- **Advice:** Keep the main tables in 3NF, build a separate report table only when you can show it is worth it, and compare plans and ratios, not single timings.

## 2. What Was Good?
- **Short rounds with one artefact each.** Moving from dependencies, to anomalies, to the 3NF decomposition, to the race and the price made each step concrete. The gate questions and the theory boxes "when you need them" worked better for me than a separate study phase.
- **A negative result.** The denormalized table did not win at first, which taught me more than a textbook speedup would have.
- **Reproducing the three anomalies.** The update anomaly left `cnc-01` with two sites, the insert anomaly forced a junk row with NULLs, and the delete anomaly made `P-0002` and its price disappear.

## 3. What Was Difficult & Where I Struggled
- **My numbers did not match the module.** The module expected 3,500 result rows and a "denormalized wins" story, but my query returned 350 rows (50 machines × 7 technicians, total 722610.0) and the denormalized table only won once the index was dropped. For a while I could not tell whether I had made a mistake, so I checked the plans and the totals.
- **Noisy timings.** The normalized query moved between 72 and 76 ms (median) from run to run, so I compared plans and ratios and not single numbers.
- **Windows PowerShell.** There is no heredoc, and `Set-Content -Encoding utf8` in PowerShell 5.1 adds a hidden BOM that broke `.timer off` on line 1 of my scripts.

## 4. Good / Fun Struggling & Exploration
- **The DuckDB stretcher.** The same dashboard query took 12.5 ms on the normalized tables and 11.8 ms on the denormalized one (within noise), against 53 to 92 ms in SQLite. A columnar engine removes the read-side reason to denormalize, but not the write cost (4,000 rows per site change) or the 2.7× storage.
- **The harvest.** I collected eight curiosities, such as money stored as text (`part_price` became TEXT and had to be cast back), `SELECT DISTINCT` hiding an assumption about one technician per job, and a one-row update taking 46 ms because commit cost dominates. I also noticed that `part` has 10 rows, not 40, because the generator's `k` only runs 1 to 10.
- **The memo.** I wrote a memo to Yasmin Kaya that recommends 3NF main tables plus a scheduled rebuild of the report table, and no index on it.

## 5. How I Verified AI Suggestions
I treated LLM output as a draft and checked it with my own runs. After the decomposition the row counts matched (200,000 rows in `job_part` and in the flat table), and both designs returned the same 350 rows with the same total (722610.0) before I compared any timings. I read the query plans instead of trusting a description of them, and I repeated the benchmark with and without the index. When my results disagreed with the module's expected numbers, I checked the plans and totals before deciding whether I had made a mistake.

## 6. Interaction with Peers & Instructors
I worked with my pod members Smit and Chengpu, and we helped each other. I wrote the memo to Yasmin Kaya and prepared the "what if" answers for it.

## 7. Help & Extra Work
- **Who helped me / whom I helped:** My pod members Smit and Chengpu and I helped each other.
- **Extra implementation:** I wrote the SQL scripts for each round (`01_flat5.sql` to `08b_staleness.sql`) and a DuckDB script (`09_duckdb.py`), and I ran the report benchmark both with and without the index (`benchmark_noindex.txt`, `plans_noindex.txt`). I also tested what happens when the denormalized copy goes stale (`08_staleness.sql`, `08b_staleness.sql`), and I kept the plans, timings, memo and curiosities in `Module05/normalization-notes.md`.
- **Feedback on the module:** I wrote format feedback: what worked (short rounds, gate questions), what was confusing (my numbers did not match the module's), what was missing (Windows setup notes) and one change I would make (say up front that a negative benchmark result is fine).

## 8. Link to Module 6a
The report table from this module is the one that outgrew SQLite in Module 6a. There I moved it to Parquet and DuckDB and measured the dashboard query about 78× faster.

---

[← Back to Portfolio Overview](../README.md) | [Module 5 Notes](../Module05/normalization-notes.md)