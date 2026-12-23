# Reflection 07c: Final Project — Sprint 3, integrated and proved (10 to 14 December 2026)

[← Back to Portfolio Overview](../README.md) | [Project overview: ref07](ref07.md) | Previous: [Sprint 2](ref07b.md) | [Team repository: shelfwise-db](https://github.com/shelfwise-medical/shelfwise-db)

**Author:** Anshpreet Singh · **Role:** Integrity & transactions (order lifecycle)
**Phase:** Sprint 3 was about **integration and proof** before the feature freeze on Monday 14 December: the last order rules, the pick list for the demo, the report section and the AI-log entry.

---

## 1. Key Take-Aways & Advice
- **All or nothing is the real requirement.** T-30 makes `allocated → picked` write its pick movements in the same statement as the status change. If one check fails (expired or destroyed lot, held stock, too little stock), SQLite undoes everything. My key test is an order with one good line and one line on held insulin: the order stays `allocated` and not even the good line writes a movement (9 movements before and after).
- **Stock is a ledger.** T-36 does not delete a cancelled pick: one `cancel:` row with the opposite quantity balances each pick row, so the stock is back and the history is complete. Every cancelled order nets to zero.
- **FEFO as a query.** T-37 `fefo_pick_list` answers "which lot and room do I pick, and how many?" for one order: released, not expired, not held, minus what other `allocated` orders reserved, first expiring first, with a `SHORT` row for what is missing.
- **Advice:** read what each test really proves. A failing test can be wrong, and a passing test can prove nothing.

## 2. What Was Good?
- Three pull requests in one day, each with its own test: T-30 ([PR #99](https://github.com/shelfwise-medical/shelfwise-db/pull/99), merged, 23/23), T-36 ([PR #100](https://github.com/shelfwise-medical/shelfwise-db/pull/100), 26/26) and T-37 ([PR #101](https://github.com/shelfwise-medical/shelfwise-db/pull/101), 15/15).
- The demo story is in the data: on the generated small dataset my pick list gives the Monday insulin order no lot and `SHORT 40`, because its only lot is held in cold room 2. That is my scene at 1:45 in the playbook.
- Reusing the generator's reference format (`OPK-<order>-<batch>-<room>`), so a pick booked by the trigger looks exactly like a generated one.
- What I liked most: my pick list and the team's shortage query, written separately, give the same answer for the insulin order (short by 40).

## 3. What Was Difficult & Where I Struggled
- **Allocation has no room** (open question 4 from Sprint 1). The trigger walks the rooms of the batch in order with a running total (`SUM() OVER`), skips held rooms and takes from each room until the allocation is covered.
- **Rules that interact.** After the cold chain was switched on (T-28), my T-10 test picked a batch that was now held and failed on `main` with the held-pick message. Nobody had noticed. I fixed the test to use stock without an open hold.
- **SQLite limits:** a `WITH` clause is not allowed inside a trigger, so the room walk uses nested subqueries.
- **My laptop:** the project's `.venv` Python is blocked by an application-control policy, so `uv run` fails; I run the scripts with uv's own Python 3.14.

## 4. Good / Fun Struggling & Exploration
- **A test that tested nothing:** `CAST('1 OR 1=1' AS INTEGER)` is just `1`, so that input proves nothing about SQL injection. The standard string `' OR '1'='1` casts to 0 and returns no rows.
- **Reservations above the stock:** the T-29 finding (50 reserved on 30 eligible units gives −20) shaped the pick list: a reservation only blocks up to the eligible stock of its batch.

## 5. How I Verified AI Suggestions
I used Claude (Claude Code) to write the T-30, T-36 and T-37 code and tests. I ran `integrity/test_t30.py` myself in my own terminal: 23/23 PASS. The AI was wrong in two directions: two of its own expected results in the T-37 test were wrong while the query was right (it expected stock that another order had reserved, and its injection input was not an injection), and its first test run exposed my old T-10 test, which had been failing on `main`. Full entry: Entry 012 in the team's [AI log](https://github.com/shelfwise-medical/shelfwise-db/blob/main/docs/ai-log.md). **Lesson:** a failing test is not automatically a bug in the code. I have to check whether the test's expectation is right, and run every test on `main`, not only my new ones.

## 6. Interaction with Peers & Instructors
- **Erick:** T-27 (PR #57 and the composite index) is merged; his PR #96 adds a key so an allocation's batch must belong to the ordered product, and I checked that T-30 and its tests already follow it.
- **Smit:** we agreed T-29, the reservation rule (a reservation counts only up to its batch's eligible stock), merged in [PR #102](https://github.com/shelfwise-medical/shelfwise-db/pull/102) and [PR #103](https://github.com/shelfwise-medical/shelfwise-db/pull/103); T-37 is in his named queries as UC2 (T-40).
- **Chengpu:** my picks respect his held-pick trigger, and returned stock in a held room stays blocked.
- **Roberto:** asked everyone to finish open tasks before Monday so the meeting can be about the presentation.
- **Teamwork:** every step of mine depended on someone else's (Erick's schema, Chengpu's holds, Smit's query), so pull requests and the issue board were where we actually coordinated.

## 7. Help & Extra Work
- **Delivered:** T-30, T-36, T-37, the fix to the T-10 test, the order-integrity part of report section 5, T-29 with Smit, and AI-log Entry 012.
- **Who helped me / whom I helped:** Smit and I agreed the T-29 rule together; my fix to the T-10 test helped everyone, because that test had been failing on `main`; I used Claude Code for the code and tests, recorded in the AI log.
- **Honest boundaries:** pick rows carry `created_by = 0` because orders have no picker column yet; SQLite does not authenticate the caller; the rules rely on one writer at a time and would need a row lock on PostgreSQL.

## 8. What I Would Do Differently / Next Steps
- Run the whole test suite on `main` after every merge, not only my own test: the broken T-10 test would have been found days earlier.
- Add a `picked_by` column so every pick row names the real picker.
- The fair (Thursday 17 December) is done: I presented my lines as the warehouse picker (0:30, 1:45 to 2:10, 4:40 and 4:50) in all six runs. The feedback and the questions we got are in [Reflection 8](ref08.md).

---

[← Back to Portfolio Overview](../README.md) | [ref07 overview](ref07.md) | Previous: [Sprint 2](ref07b.md)
