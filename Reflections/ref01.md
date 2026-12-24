# Reflection 01: Introduction & Local-First Foundations

[← Back to Portfolio Overview](../README.md)

**Module:** Databases (DBS), Module 1
**Session:** 09 October 2026

## Take-away

My biggest takeaway is that I need to understand the tools I use, not just follow instructions until something works. Setting up an environment is something I have to learn too, not a step to finish before the learning starts.

The second takeaway is about databases. A database does not always need a server. For small, local data, a single SQLite file is simpler and cheaper. My 172,800 simulated CNC readings fit in a file of about 10.5 MB, with no administrator and no monthly bill.

**My advice:** measure first, and add a server only when a real requirement forces it.

## What was good?

- **My environment finally worked.** I installed Visual Studio Code, Python and Git, ran a simple Python script, created my personal GitHub repository from the course template, and cloned it into VS Code.
- **The pod discussion.** I joined a Task Pod with Smit, Chengpu and Sam Beza. We described a database as an organized collection of electronically stored information, discussed how SQL retrieves and manages data in larger datasets, and talked about the local-first idea of keeping data on the same device as the application.
- **The pipeline became understandable.** Later I could follow the whole path: the generator writes `telemetry.csv`, the loader inserts it into the SQLite `readings` table, and SQL queries it.

## What was difficult?

Setting up the programming environment. I had very little experience with installation, and I had trouble getting Python, `uv` and Git to work with VS Code. I also felt under time pressure, so I spent most of the session troubleshooting instead of working on the database exercises.

I did not manage to start SQL Island or the SQLite exercises in that session. I did the SQLite exercises afterwards; the results are in [Module 1](../Module01/README.md). SQL Island was played later, on 23 December 2026, by Claude (Claude Code) at my request, so it does not count as my own SQL practice. Reading through its queries still helped me understand filters, joins, `GROUP BY` and `UPDATE`; they are in [sql-island.md](../Module01/sql-island.md) with the certificate.

## Exploration and show stoppers

My show stopper was the setup itself. I followed ChatGPT's instructions and tried different solutions until things worked, but I could not yet explain every tool or command.

Later, in the sqlite3 shell, I explored the dot-commands. `.schema` became my favourite, because it shows how a table was built without needing the original code.

## Interaction with peers and instructors

Smit, Chengpu and Sam Beza were a big help. While I was still connecting GitHub to VS Code, they helped me create my portfolio repository from the professor's template and guided me through cloning it. I could ask questions and get answers quickly.

In this session I mostly received help instead of contributing technical solutions. I want to change that in the next lecture.

## How did you verify AI suggestions?

**Setup.** I tested ChatGPT's instructions by running the commands in PowerShell and VS Code. I confirmed that Python could run a script and that my local repository was connected to GitHub. But a command that works is not the same as a command I understand, and I said so honestly.

**SQL.** I asked an LLM for a query that returns the average spindle load per machine for overnight readings. I did not trust the answer. I checked it three ways:

1. **Run it.** The query ran without errors.
2. **Check the row count.** It kept only 43,200 of the 86,400 overnight rows (14,400 per machine instead of 28,800). The filter `time(ts) >= '18:00:00'` covered 18:00 to midnight but missed 00:00 to 05:59, because "overnight" crosses midnight. Adding `OR time(ts) < '06:00:00'` fixed the count and changed the ranking of the machines.
3. **Read the plan.** `EXPLAIN QUERY PLAN` showed a full table scan. A sloppy `LIKE '%18%'` version was also wrong (18,102 rows).

The lesson: an AI query can run successfully and still answer the wrong question. I explained these corrections with guided coaching from ChatGPT, so I still need to practise reproducing them without prompts.

## Next steps

I want to go through the environment setup again at a slower pace, understand the roles of `uv` and Git, and practise explaining the scripts and the SQLite-versus-server comparison without notes. My goal is to contribute more actively in my Task Pod.

## Learning-goal self-assessment (31 October 2026)

I can show that my repository has working links, a clean `.gitignore` and a reproducible `uv` setup (Goals 2 and 3). I can explain why SQLite fits the measured 172,800-row local workload, without claiming I benchmarked a server (Goal 4). My generator, parameterized loader, query results and checked overnight filter support Goals 5 and 6.