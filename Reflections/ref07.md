# Reflection 07: Final Project — ShelfWise Medical (overview)

[← Back to Portfolio Overview](../README.md) | [Team repository: shelfwise-db](https://github.com/shelfwise-medical/shelfwise-db)

**Author:** Anshpreet Singh · **Role:** Integrity & transactions (order lifecycle), shared with Chengpu Li (cold chain)
**Project:** the Warehouse Inventory and Order Fulfilment System for ShelfWise Medical. Presentation: Thursday, 17 December 2026. This page is the overview; each sprint has its own reflection.

---

## The three phases

| Sprint | Dates | Phase | What I delivered | Reflection |
|---|---|---|---|---|
| 1 | to 30 Nov | **Rules on paper** | `integrity/order-rules.md`: status transitions, allocation and FEFO, negative stock (two options), duplicate movements, the columns Erick's schema needs ([PR #21](https://github.com/shelfwise-medical/shelfwise-db/pull/21)) | [ref07a.md](ref07a.md) |
| 2 | 3 to 7 Dec | **First triggers** | Decision A recorded (T-01); no negative stock, replay-safe (T-10, [PR #53](https://github.com/shelfwise-medical/shelfwise-db/pull/53)); only allowed status steps (T-11, [PR #54](https://github.com/shelfwise-medical/shelfwise-db/pull/54)) | [ref07b.md](ref07b.md) |
| 3 | 10 to 14 Dec | **Integrated and proved** | Atomic picking (T-30, [PR #99](https://github.com/shelfwise-medical/shelfwise-db/pull/99), 23/23); lifecycle and cancellation (T-36, [PR #100](https://github.com/shelfwise-medical/shelfwise-db/pull/100), 26/26); `fefo_pick_list` (T-37, [PR #101](https://github.com/shelfwise-medical/shelfwise-db/pull/101), 15/15); reservation rule agreed with Smit (T-29, [PR #102](https://github.com/shelfwise-medical/shelfwise-db/pull/102), [PR #103](https://github.com/shelfwise-medical/shelfwise-db/pull/103)); report section 5 (order integrity); AI-log Entry 012 | [ref07c.md](ref07c.md) |

## Main take-away across the project
The database has to refuse to ship what is not safe to ship. Each rule went the same way: written in plain words (Sprint 1), enforced by a trigger or a query (Sprints 2 and 3), and proved by a test that shows a bad case rejected *and* a good case accepted. Stock is a ledger of movements that is never edited, and picking is all or nothing.

## What changed from phase to phase
- **From words to code:** the transition table and the `cancel:` prefix from Sprint 1 became triggers almost unchanged.
- **From correct to fast:** in Sprint 2 my negative-stock trigger was right but slow (about 7 minutes for the full data instead of 3 s) until a composite index brought it to 35 s.
- **From alone to integrated:** in Sprint 3 the rules met the cold chain: picks skip held rooms, and an old test of mine that had broken silently was found and fixed.

## Advice to myself
Write the rule, name the mechanism, try to break it, look at the plan, and run everyone's tests, not only mine.

## Learning-goal self-assessment (Module 7)

Goals from the professor's [Module 7 workbook](https://github.com/iotempire/iotempire-teaching/blob/main/full-classes/hsbi-databases-10d/modules/07-final-project-studio.md). The project is team work, so each row names my own part and links its evidence. The last column is my own check, not an instructor assessment.

| Learning goal (workbook) | My part | Evidence | Status / limits |
|---|---|---|---|
| 1. Turn a named person's problem into a schema, a first query and an interface | The picker's view: the order rules, and the `fefo_pick_list` query that the Datasette pick list uses | [Order rules](https://github.com/shelfwise-medical/shelfwise-db/blob/main/integrity/order-rules.md), [fefo_pick_list.sql](https://github.com/shelfwise-medical/shelfwise-db/blob/main/queries/fefo_pick_list.sql), [interface](https://github.com/shelfwise-medical/shelfwise-db/blob/main/interface/metadata.yml) | Done for my part; the schema (Erick), first query (Smit) and interface (Ian) are teammates' work |
| 2. Build a reproducible, idempotent ingestion pipeline | My negative-stock trigger skips re-sent duplicate movements, so a replayed file loads the same stock (T-10) | [test_t10.py](https://github.com/shelfwise-medical/shelfwise-db/blob/main/integrity/test_t10.py), [tests-t10.out](https://github.com/shelfwise-medical/shelfwise-db/blob/main/integrity/tests-t10.out), [ingest README](https://github.com/shelfwise-medical/shelfwise-db/blob/main/ingest/README.md) | The pipeline itself is Roberto's; my part is that my trigger does not break replays |
| 3. Prove one performance decision with `EXPLAIN QUERY PLAN` and a timing | My trigger was correct but slow: the plan showed it used the `location_id` index only. A composite index (T-27) cut full generation from about 7 minutes to 35 s | [Reflection 7b](ref07b.md), [T-27 receipt](https://github.com/shelfwise-medical/shelfwise-db/blob/main/integrity/tests-t27.out) | Done; the index was added in T-27, which I reviewed with Erick |
| 4. Enforce one domain rule in the database and secure every external input | No negative stock (T-10), allowed status steps (T-11), atomic picking (T-30), cancellation restock (T-36), one reservation rule (T-29); `fefo_pick_list` takes only bound parameters | [T-30, 23/23](https://github.com/shelfwise-medical/shelfwise-db/blob/main/integrity/tests-t30.out), [T-36, 26/26](https://github.com/shelfwise-medical/shelfwise-db/blob/main/integrity/tests-t36.out), [T-29, 29/29](https://github.com/shelfwise-medical/shelfwise-db/blob/main/integrity/tests-t29.out), [T-37, 15/15](https://github.com/shelfwise-medical/shelfwise-db/blob/main/queries/tests-fefo-pick-list.out) | Done; SQLite does not authenticate the caller, so the "who" in the demo forms is typed, not checked |
| 5. Demo the system live and defend the part you own | The warehouse picker at the fair: the database refused my pick of held insulin, then I picked from the new lot | [Reflection 8](ref08.md), [playbook](https://github.com/shelfwise-medical/shelfwise-db/blob/main/docs/playbook.md), [demo video](https://github.com/shelfwise-medical/shelfwise-db/blob/main/demo/video/shelfwise-demo.mp4), [AI log, Entry 012](https://github.com/shelfwise-medical/shelfwise-db/blob/main/docs/ai-log.md) | Done: presented six times on 17 December |

## Database Fair and pod
The fair (17 December 2026), the feedback we got, the other teams, and all pod and team portfolio links are in [Reflection 8](ref08.md).

---

[← Back to Portfolio Overview](../README.md) | [Sprint 1](ref07a.md) · [Sprint 2](ref07b.md) · [Sprint 3](ref07c.md) · Next: [Reflection 8, the fair](ref08.md)
