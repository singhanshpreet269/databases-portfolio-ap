# Reflection 05 — Normalization vs. Denormalization

## Take-away

**What do you want to remember? What would be your advice to your past self?**

Denormalization is not automatically faster; it only pays when the join is the expensive part. On 200,000 rows my denormalized report table was slower than the 4-way join (99 ms vs 82 ms) until I dropped its index (53 ms). The real cost showed up on writes and storage: one site change touches 1 row in 3NF but 4,000 in the report table, and the report table is about 2.7x larger. In the DuckDB stretcher the same query ran in about 12.5 ms on the join and 11.8 ms on the report table, so an engine that is good at joins removes the read-side reason to denormalize (but not the write cost). Advice to my past self: measure with a warm cache, read the query plan, and count rows touched instead of trusting milliseconds.

## What was good?

**Which measurement, circuit, or explanation worked well — and why?**

Running `EXPLAIN QUERY PLAN` on both designs explained the surprising timings: with the index, SQLite walked the whole index and then fetched every row from the table; without it, one plain scan was faster. The staleness demo (update `machine` only, report keeps the old site, then fix by rebuild or trigger) made the update anomaly from Round 2 concrete. Comparing SQLite with DuckDB on the same data showed how much the engine matters.

## What was difficult?

**Where did you struggle? What was the root cause?**

Mostly my new Windows setup, not SQL: `sqlite3` was not on PATH in new terminals, I ran commands in the wrong folder (a second clone of the repo existed), I pasted SQL into PowerShell instead of the sqlite shell, and `Set-Content -Encoding utf8` added a hidden BOM that broke the first line of my scripts. Root cause: I did not check which folder and which prompt (PowerShell vs. sqlite) I was in.

## Exploration and show stoppers

**Was there any good or fun "struggling" or exploration? Anything where you should reach out to peers or instructors?**

The index experiment was the fun part: the module predicted the denormalized query should win, my numbers said otherwise, and finding out why (index walk plus row fetches) was more interesting than a plain speedup. I also found that the module's expected 3,500 result rows is 350 in my run (50 machines x 7 technicians), which is worth raising in `#sql-questions`.

## Interaction with peers and instructors

**Who worked with, what did you learn from them, and what did you give back?**

[write this yourself: who you showed your diagrams, anomaly statements, plans and memo to for the gates, what their "what if" question was, and what you gave back]

## How did you verify AI suggestions?

**What did you ask an AI, and how did you check the answer against a datasheet, a measurement, a packet capture, or a live test? Where was it wrong?**

I used an AI to get step-by-step commands for running the module in VS Code on Windows. I verified everything by running it and reading the output. It was wrong several times: `.once -a` is not a valid option in my SQLite (3.54.1), `utf8NoBOM` is not valid in Windows PowerShell 5.1, and the expected 3,500 rows from the module text did not match the real 350. Each time the error message or the data showed the problem, and I fixed the command or the claim.

## Help and extra work

**Who helped you, and was it valuable? Who did you help? Did you present, implement, make a PR, or fix something crucial for the class?**

[write this yourself: anyone you helped (for example with SQLite or PowerShell setup) and any feedback you gave on the new round format]