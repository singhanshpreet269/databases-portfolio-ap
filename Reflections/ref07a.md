# Reflection 07a: Final Project — Sprint 1, the rules on paper (to 30 November 2026)

[← Back to Portfolio Overview](../README.md) | [Project overview: ref07](ref07.md) | Next: [Sprint 2](ref07b.md) | [Team repository: shelfwise-db](https://github.com/shelfwise-medical/shelfwise-db)

**Author:** Anshpreet Singh · **Role:** Integrity & transactions (order lifecycle), shared with Chengpu Li (cold chain)
**Phase:** Sprint 1 was about **rules on paper**, so that the schema could support them before anyone wrote a trigger.

---

## 1. Key Take-Aways & Advice
- **The story decides the rules.** ShelfWise is a medical-supplies warehouse where a picker shipped 40 packs of insulin from a failed cold room because the system still listed them as available. My part, the order lifecycle (created, allocated, picked, packed, shipped), is where the database has to refuse that.
- **A rule needs a mechanism.** For each rule in `integrity/order-rules.md` I wrote the mechanism next to it: a lookup table `order_status_transition` and a `BEFORE UPDATE` trigger for the status steps, FEFO for allocation, a `BEFORE INSERT` trigger (option B) or a stored balance with a `CHECK` (option A) for negative stock, and the unique `source_ref` with `UPSERT` for duplicate movements (as in Module 4).
- **Advice:** write the rule in plain words first, then name what enforces it, then list the questions you cannot answer alone.

## 2. What Was Good?
- Working from a story with named people made the requirements easier to understand than a list of tables.
- The team's way of working: everyone commits from their own account, one branch per task, a pull request for every change. My first commit was ticking the setup checkbox, then the order rules on `anshpreet/sprint-1`, merged as [PR #21](https://github.com/shelfwise-medical/shelfwise-db/pull/21) on 30 November.
- Keeping the allowed transitions as **data** (rows in a table) instead of code: adding a status later is an `INSERT`.

## 3. What Was Difficult & Where I Struggled
- **Aligning with schema v1.** The rules could only be final once Erick's tables were settled. My second commit, "align with schema v1, fix reservation rule", reworked about half the document.
- **The reservation rule was wrong at first.** If an allocation keeps counting as reserved after the order is picked, the same stock is subtracted twice: once as a reservation and once by the pick movement. The fix: an allocation counts **only while its order is `allocated`**.
- **Two definitions of "not expired".** Smit's first query accepted `expiry_date >= reference date`, my rules said *later than* the reference date. The Sprint 1 close-out listed it as an open decision for Smit, Erick, Chengpu and me.
- **Open questions I could not answer alone:** `allocation` has no room, but a pick movement needs one; cancel from `packed` or only up to `picked`; return stock as `adjustment` or a new kind `return`.

## 4. Good / Fun Struggling & Exploration
- **Using my module evidence.** Module 4 gave me the pattern for duplicates (a unique key plus `ON CONFLICT`) and the warning that a `BEFORE` trigger can fire twice on a replay. In Module 6a I measured that SQLite handles single-row writes about 2,500× faster than DuckDB, which supports the team's local-first SQLite choice.
- Writing both negative-stock options with their trade-off made me see that the choice depends on a measurement (Chanbopha's benchmark), not on taste.

## 5. How I Verified AI Suggestions
I used an AI assistant to help draft and word the rules. I checked every table and column name against `schema/schema.sql` (v1) and marked anything new as **new** or **(proposed addition)**, so Erick could see exactly what I was asking for. The first draft did not match schema v1 everywhere and stated the reservation rule wrongly, so my second commit was "Order rules: align with schema v1, fix reservation rule".

## 6. Interaction with Peers & Instructors
- **Erick:** I sent him the columns my rules need (section 5 of the order rules): `order_status_transition`, `status_changed_at`, the cancellation columns and `created_by`. They all appear in schema v2.
- **Smit and Roberto:** the picking and reservation semantics had to match Smit's query and Roberto's generator; the 30 November meeting made this a shared decision (decision A).
- **The first week:** most of the work was agreeing on words. "Reserved" and "picked" had to mean the same thing in my rules, Smit's query and Roberto's generator before anyone could write a trigger.

## 7. Help & Extra Work
- **Delivered:** `integrity/order-rules.md` (transitions, allocation and FEFO, negative stock, duplicates, columns for Erick, reference date, picking and reservations), PR #21, status *Review* at the Sprint 1 close-out.
- **Honest boundary:** a document is not a tested contribution. The rules only count as evidence once a trigger enforces them and a test shows a bad case rejected. That happened in Sprints 2 and 3.

## 8. What I Would Do Differently / Next Steps
- Turn each rule into a trigger and a test that tries to break it (done in [Sprint 2](ref07b.md)).
- Agree the definition of available stock with Smit and Erick before writing more rules.

---

[← Back to Portfolio Overview](../README.md) | [ref07 overview](ref07.md) | Next: [Sprint 2](ref07b.md)
