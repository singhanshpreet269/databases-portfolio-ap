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

## Database Fair and pod
The fair (17 December 2026), the feedback we got, the other teams, and all pod and team portfolio links are in [Reflection 8](ref08.md).

---

[← Back to Portfolio Overview](../README.md) | [Sprint 1](ref07a.md) · [Sprint 2](ref07b.md) · [Sprint 3](ref07c.md) · Next: [Reflection 8, the fair](ref08.md)
