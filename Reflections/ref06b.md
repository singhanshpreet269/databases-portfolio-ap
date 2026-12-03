# Reflection 06b: Module 06b — Client-Server vs. Embedded, JSON, Key-Value and the Decision Record

[← Back to Portfolio Overview](../README.md) | [Module 06b Notes](../Module06b/notes.md) | [Decision Record](../Module06b/decision-record.md)

**Topic:** Module 06b — client-server database vs. embedded SQLite, a `JSON` column with an expression index, key-value benchmarking, and the Kortmann decision record

---

## Take-away, what I want to remember, and advice
My biggest take-away is that choosing a database is not about picking the best engine, it is about matching the engine to the workload and proving the choice with a measurement. The rule I want to remember: **match the engine to the access pattern, and back it with numbers.** Module 6a showed this from both sides: DuckDB was about 78× faster than SQLite on the 2,000,000-row dashboard aggregate, but SQLite was about 2,500× faster on 1,000 single-row inserts. My advice to anyone building a similar pipeline is to keep the writes (like the 30-second sensor ingest) separate from the heavy report scans, so one never blocks the other.

## What was good?
The professor introduced a server-based database alongside SQLite, and I logged in with my pod's user name. With help from Shruti, the student assistant, I completed the shared-server session very easily. Seeing the same kind of SQL run against a server and against a local file made the difference between the two concrete. I also liked the `JSON` task: the first plan used `SEARCH device USING INDEX ix_device_vendor` and the second used a full `SCAN device`, which showed in one output why the form of a query matters. In the key-value benchmark at home, SQLite wrote 20,000 session keys in 0.026 s against 9.25 s for Python `shelve`, which gave me my own numbers for the decision record.

## What was difficult, where did I struggle?
My terminal got stuck at the `>>` prompt, and nothing ran, because I pasted text with a broken quote into PowerShell. I fixed it by pressing Ctrl+C and running one clean command, and I learned to paste only the command itself. I also had not added `Module06b/sessions*` to my `.gitignore` before running the key-value benchmark. `shelve` creates `.dat`, `.dir` and `.bak` files on Windows that `*.db` does not catch, so I added it before committing.

## Was there any good/fun "struggling"/exploration? Any show stoppers?
The `JSON` expression index was the best moment. `json_extract(meta, '$.vendor')` used the index, but `meta ->> 'vendor'` did a full scan, because SQLite only uses an expression index when the query has exactly the same expression. Same question and same result, but a different speed. The key-value test also taught me to be careful with comparisons: SQLite looked about 350× faster at writing, but it wrote everything in one transaction while `shelve` wrote one key at a time, so part of the gap was the method, not only the engine. No show stoppers.

**From the server session:** [fill in what I saw when two people updated the same row, and what happened when the instructor stopped the database process]

## How was your interaction with peers/instructors?
The professor introduced the server-based database and showed us how to log in with our pod user name. The student assistant, Shruti, helped me through the session. [fill in: how the pod swap went, which questions the other pod asked, and which row I changed in the decision record and why]

## Help and extra work
- **Who helped me / gave feedback:** Shruti (student assistant), during the shared-server session. [fill in: the other pod's feedback from the defence]
- **Who I helped / gave feedback to:** [fill in: who I helped in this module, if anyone]
- **Extra implementation / contributions:** I ran the 20,000-key benchmark ([`kv_compare.py`](../Module06b/kv_compare.py)) at home and used my own numbers in the decision record. I wrote the JSON benchmark ([`json_bench.py`](../Module06b/json_bench.py)) and saved its output, and I wrote five project ticket candidates in [`Module06b/project-ticket.md`](../Module06b/project-ticket.md) for the kickoff.
- **AI assistance:** I used Claude to help draft notes and the decision record, and I checked every number against my own script outputs.

---

[← Back to Portfolio Overview](../README.md) | [Module 06b Notes](../Module06b/notes.md) | [Decision Record](../Module06b/decision-record.md)