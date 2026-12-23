# Reflection 08: The Database Fair (17 December 2026)

[← Back to Portfolio Overview](../README.md) | [Reflection 7: the project](ref07.md) | [Team repository: shelfwise-db](https://github.com/shelfwise-medical/shelfwise-db)

**Author:** Anshpreet Singh · **Team 6:** ShelfWise Medical, Warehouse Inventory and Order Fulfilment · **My role at the fair:** the warehouse picker

---

## Take-away
- A database project is easiest to follow when it starts with a story and one clear question. Ours: *which products can we really ship today, and how many are we short?*
- The audience asks where the data comes from and why it looks the way it does. Those answers belong in the presentation, not only in the questions afterwards.
- The strongest moment of a demo is when the **database itself** refuses something, because that proves the rule cannot be bypassed by the interface.
- Every team used the same building blocks (tables, constraints, triggers, queries), but the right design depended on each team's workflow and business rules.

## What was good?
- **The story playing:** each of us played the role we built. Leviscus was the planner, Roberto the quality manager, Erick the receiving clerk and I the picker. The instructor noted this as a strength.
- **The switching between speakers and screens** (the live demo, then the "geek time" slides) was also noted as good.
- **My part worked live:** my pick list showed the warm insulin lot as HELD, my attempt to pick it anyway was refused with *"Cannot pick stock under active quarantine hold"*, and after the new delivery the pick list offered the new lot first and my pick of 40 pens for Practice Gütersloh 3 went through.

## What was difficult?
- **"Where did you get the data from?"** We had to explain on the spot that the data is synthetic, built by a seeded generator, and why we could not use real pharmacy data.
- **The date looked strange** when the new lot was registered. Root cause: the whole dataset covers January to March 2026 and "today" in the story is Monday 16 March 2026, 08:00, so every demo form used March 2026 timestamps, not the date of the fair. We never said this date out loud at the start.

## Exploration and show stoppers
- Compared how other teams check a step before it counts. Team 8's layer-by-layer verification by the inspector and the engineer is the same idea as our rules: an order can only move one allowed step at a time, and only quality staff may close a quarantine hold.
- No show stoppers: the demo ran from prepared links ([playbook](https://github.com/shelfwise-medical/shelfwise-db/blob/main/docs/playbook.md)), with screenshots as plan B ([demo screenshots](https://github.com/shelfwise-medical/shelfwise-db/tree/main/demo/screenshots)).

## Interaction with peers and instructors
- **Instructor feedback on our team:** good story playing and good switching; two questions: the data source and the strange registration date (answers in the next section).
- **Our answers:**
  - *Data source:* Roberto's generator (`generator/generate.py`) builds the data with a fixed seed (42), so every machine gets the same data. The shortages, expiring batches and the cold-room failure are planted on purpose, so each teammate's query or trigger has something to find.
  - *Date:* the story's reference date is fixed at 16 March 2026, so every test has a known correct answer. **Lesson:** say the story date at the very start.
- **Team:** after the fair Roberto listed the last steps (reflection T-49, portfolio by Sat 9 January, fresh-clone check of `main`). My reflection was already linked in the team's [docs/team.md](https://github.com/shelfwise-medical/shelfwise-db/blob/main/docs/team.md).

## How did you verify AI suggestions?
I used Claude (Claude Code) to summarise my part of the project and to prepare answers for the fair. I checked every point against the repository: the [playbook](https://github.com/shelfwise-medical/shelfwise-db/blob/main/docs/playbook.md) for my lines, the [generator README](https://github.com/shelfwise-medical/shelfwise-db/blob/main/generator/README.md) for the data and the date, and the committed test receipts for the numbers. Two of its statements were out of date and I corrected them: it first called my AI-log entry "011" (on `main` it is **Entry 012**), and it said my T-29 reservation rule was still a proposal, while Smit had already confirmed and merged it.

## Reflection on the Database Fair

### Team 6 (us): ShelfWise Medical, Warehouse Inventory and Order Fulfilment
- **Story:** a cold room failed over the weekend, and on Monday the system still listed the warm insulin as available.
- **Solution:** SQLite with triggers: the cold chain puts the room on hold, picking refuses held, expired or reserved stock, and the shortage list shows what is really missing.
- **My part:** the picker. The database refused my pick of held insulin, then my pick list offered the new lot first.

### Team 7: database for talent hunting (scouting)
- A database that supports finding and comparing talent.

### Team 8: service database for engine maintenance
- The workflow depends on layer-by-layer verification by the inspector and the engineer: a step only counts once the right person has checked it.

## My takeaway
A story makes a database easy to follow, but the questions show what the story left out. Next time I would open with the story date and one sentence on where the data comes from, and keep the moment where the database says "no" as the centre of the demo.

---

## Links for this reflection

**Project**
- Team repository: [shelfwise-medical/shelfwise-db](https://github.com/shelfwise-medical/shelfwise-db)
- Demo video: [shelfwise-demo.mp4](https://github.com/shelfwise-medical/shelfwise-db/blob/main/demo/video/shelfwise-demo.mp4) (about 9 minutes, the full pitch with the slides and the live interface)
- Fair slides: [shelfwise-fair.pdf](https://github.com/shelfwise-medical/shelfwise-db/blob/main/docs/slides/shelfwise-fair.pdf) · Script: [playbook](https://github.com/shelfwise-medical/shelfwise-db/blob/main/docs/playbook.md) · Story: [story.md](https://github.com/shelfwise-medical/shelfwise-db/blob/main/docs/story.md)
- Report: [report.md](https://github.com/shelfwise-medical/shelfwise-db/blob/main/docs/report.md) (my part: section 5, order integrity) · [AI log](https://github.com/shelfwise-medical/shelfwise-db/blob/main/docs/ai-log.md) (my entry: 012)

**Datasets** (generated, not committed: the repository holds the scripts that rebuild them)
- Generator: [generator/generate.py](https://github.com/shelfwise-medical/shelfwise-db/blob/main/generator/generate.py) and its [design and volumes](https://github.com/shelfwise-medical/shelfwise-db/blob/main/generator/README.md): seed 42, small dataset (20 products, 1,002 movements) and full dataset (200 products, 1,500 batches, 117,993 movements), time window 1 January to 31 March 2026
- Loading: [ingest/ingest.py](https://github.com/shelfwise-medical/shelfwise-db/blob/main/ingest/ingest.py) and [ingest README](https://github.com/shelfwise-medical/shelfwise-db/blob/main/ingest/README.md)
- Receipts: [generator evidence](https://github.com/shelfwise-medical/shelfwise-db/tree/main/generator/evidence) · [ingest evidence](https://github.com/shelfwise-medical/shelfwise-db/tree/main/ingest/evidence)
- Rebuild from the repository root:
  ```bash
  uv sync
  uv run python generator/generate.py          # small dataset (add --full for the full one)
  uv run python ingest/ingest.py --rebuild     # builds shelfwise.db with schema, triggers and data
  ```

**My work in the project** (each with its test receipt)
- [Order rules](https://github.com/shelfwise-medical/shelfwise-db/blob/main/integrity/order-rules.md) · [T-30 atomic picking, 23/23](https://github.com/shelfwise-medical/shelfwise-db/blob/main/integrity/tests-t30.out) · [T-36 cancellation, 26/26](https://github.com/shelfwise-medical/shelfwise-db/blob/main/integrity/tests-t36.out) · [T-37 FEFO pick list, 15/15](https://github.com/shelfwise-medical/shelfwise-db/blob/main/queries/tests-fefo-pick-list.out) · [T-29 reservation rule, 29/29](https://github.com/shelfwise-medical/shelfwise-db/blob/main/integrity/tests-t29.out)

## Pod and team portfolios

Some teammates keep their portfolio repositories private, so a portfolio link can show "page not found" to anyone without access. The links are the ones each teammate gave the team.

**Pod 06 (my pod)**

| Name | Portfolio |
|---|---|
| Anshpreet Singh (me) | [databases-portfolio-ap](https://github.com/singhanshpreet269/databases-portfolio-ap) |
| Smit Vekariya | [databases-portfolio](https://github.com/smitvekariyaa-code/databases-portfolio) |
| Chengpu Li | [databases-portfolio](https://github.com/chengpuli-sketch/databases-portfolio) |
| Samuel Beza | [Sem3-Database-Portfolio](https://github.com/beza-brandt/Sem3-Database-Portfolio) |

**ShelfWise project team (Pod 06 merged with Pod 16)**

| Name | Role | Portfolio |
|---|---|---|
| Leviscus Njeru | Coordination and documentation | [databases](https://github.com/leviscusgnjeru/databases) |
| Roberto Navia Guillen | Data generator, Product Owner | [databases-portfolio](https://github.com/RobertoNaviaGuillen/databases-portfolio) |
| Erick Liebisch | Data model | [databases-portfolio](https://github.com/ErickLiebisch/databases-portfolio) |
| Ian Okach | Interface and demo | [Databases_ianportfolio](https://github.com/Okach81/Databases_ianportfolio) |
| Chanbopha Rin | Benchmark | [databasepractice](https://github.com/chanbopharin/databasepractice) |
| Smit Vekariya | Queries and indexes | see Pod 06 |
| Chengpu Li | Integrity: cold chain | see Pod 06 |
| Anshpreet Singh (me) | Integrity: order lifecycle | see Pod 06 |

---

[← Back to Portfolio Overview](../README.md) | Previous: [Reflection 7](ref07.md)
