# Reflection 07b: Final Project — Sprint 2, the first triggers (3 to 7 December 2026)

[← Back to Portfolio Overview](../README.md) | [Project overview: ref07](ref07.md) | Previous: [Sprint 1](ref07a.md) · Next: [Sprint 3](ref07c.md) | [Team repository: shelfwise-db](https://github.com/shelfwise-medical/shelfwise-db)

**Author:** Anshpreet Singh · **Role:** Integrity & transactions (order lifecycle)
**Phase:** Sprint 2 turned the rules into **code the database runs**: the first two triggers, each with a test that tries to break it.

---

## 1. Key Take-Aways & Advice
- **Let the database refuse.** Two of my rules became triggers in `schema/schema.sql`: `trg_no_negative_stock` (T-10) refuses a pick larger than the stock of that batch in that room, and `trg_order_status_transition` (T-11) refuses any status step that is not a row in `order_status_transition`.
- **A test must show both sides.** My tests check a rejection *and* an accepted case: a pick one unit too large is rejected, the exact stock is accepted; `created → shipped` is rejected, `created → allocated` accepted, `allocated → created` rejected.
- **Replays must stay safe.** The negative-stock trigger skips a movement whose `source_ref` already exists, so a re-sent pick is absorbed by `UPSERT` instead of being refused or counted twice.
- **Advice:** a decision is only real when it is written down with names. Decision A (only `allocated` orders reserve, `allocated → picked` writes the pick movements in the same transaction) was recorded as *agreed* under T-01.

## 2. What Was Good?
- Both triggers merged on 7 December: T-10 as [PR #53](https://github.com/shelfwise-medical/shelfwise-db/pull/53), T-11 as [PR #54](https://github.com/shelfwise-medical/shelfwise-db/pull/54). The 7 December review confirmed them independently, including the replay.
- The rule from Sprint 1 survived unchanged: the transition table and the `BEFORE UPDATE` trigger are exactly what the order rules proposed.
- The replay check in the 7 December review: loading the same movements twice changed nothing, the problem I had only practised on in Module 4.

## 3. What Was Difficult & Where I Struggled
- **A trigger that was correct but slow.** The Sprint 2 review found that my negative-stock lookup used the index on `location_id` only, so it read every movement of the room for each pick. Generating the full dataset went from about 3 s to **about 7 minutes**. With a composite index on `stock_movement(batch_id, location_id)` it took **35 s** (fixed in T-27).
- **Two copies of the same trigger.** The trigger lived in `schema/schema.sql` and in a standalone `integrity/triggers.sql`. The standalone copy still had the old version without the replay check, and loading it made a second import reject 217 rows. The fix was one definition per trigger (PR #57, T-27).
- **The atomic pick was still open.** At the end of Sprint 2, an `allocated → picked` change wrote no stock movement at all. That gap became T-30 in Sprint 3.

## 4. Good / Fun Struggling & Exploration
- Reading a query plan (`EXPLAIN QUERY PLAN`) for my own trigger: the rule was right, but the plan showed which index SQLite chose. This is the Module 3 lesson again: a query that runs is not evidence until you look at its plan.
- Using `NOT EXISTS (... source_ref = NEW.source_ref)` to make a `BEFORE INSERT` trigger replay-safe, the problem I had seen in Module 4.

## 5. How I Verified AI Suggestions
I ran `integrity/test_t10.py` and `integrity/test_t11.py` against a database built from the schema and committed their outputs (`tests-t10.out`, `tests-t11.out`), so anyone can compare. My AI-log entry (T-22) was still open at the end of the sprint and was carried into Sprint 3. The tests check the edges: T-10 rejects a pick one unit larger than the stock but accepts an exact pick of the last unit, and T-11 rejects skipping a step (`created` to `shipped`) and going backwards (`allocated` to `created`).

## 6. Interaction with Peers & Instructors
- **Smit, Roberto, Erick:** decision A, agreed with their names in the decision record.
- **Erick and Leviscus:** the review of PR #57 (date `CHECK`s and the trigger copy), handed to me and Erick for Sprint 3.
- **Roberto:** the weekly review that measured the 7-minute generator run and asked for the index.
- **Feedback:** Roberto's review said the trigger was correct but too slow without a composite index, which became my review task in T-27.

## 7. Help & Extra Work
- **Delivered:** T-01 (decision A recorded), T-10 (PR #53), T-11 (PR #54), with committed test outputs.
- **Carried to Sprint 3:** T-22 (AI-log entry), the atomic pick (T-30), cancellation (T-36), the pick list (T-37).
- **Honest boundary:** both triggers were correct in isolation; the speed problem and the duplicate copy only showed up when the whole team's work was built together.

## 8. What I Would Do Differently / Next Steps
- Check the query plan of every trigger I write, on the full dataset, before I open the pull request.
- Keep one definition per rule, in one file that the build loads.
- Next: make picking atomic and add cancellation and the FEFO pick list ([Sprint 3](ref07c.md)).

---

[← Back to Portfolio Overview](../README.md) | [ref07 overview](ref07.md) | Previous: [Sprint 1](ref07a.md) · Next: [Sprint 3](ref07c.md)
