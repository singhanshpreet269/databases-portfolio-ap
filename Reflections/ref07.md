# Reflection 07: Final Project — ShelfWise Medical, Sprint 1

[← Back to Portfolio Overview](../README.md) | [Team repository: shelfwise-db](https://github.com/shelfwise-medical/shelfwise-db)

**Author:** Anshpreet Singh · **Role:** Integrity & transactions (order lifecycle), shared with Chengpu Li (cold chain)
**Topic:** Sprint 1 of the final project, the Warehouse Inventory and Order Fulfilment System for ShelfWise Medical. The presentation is on Thursday, 17 December 2026.

---

## 1. Key Take-Aways & Advice
- **The story decides the rules.** ShelfWise is a medical-supplies warehouse where a picker shipped 40 packs of insulin from a failed cold room because the system still listed them as available. That makes the database's job concrete: it has to refuse to ship what is not safe to ship, and not only store rows. My part, the order lifecycle (created, allocated, picked, packed, shipped), is where that refusal happens.
- **A rule needs a mechanism and evidence.** In Module 4 I learned that the database can enforce rules itself: `CHECK` and foreign keys reject bad rows, `UPSERT` makes a replay safe, and triggers react to valid changes. The same toolkit applies to my deliverable: status transitions, allocation and FEFO, negative stock, and duplicate movements.
- **Architecture decisions come from measurements.** The team chose a local-first SQLite database, with a nightly Parquet export only if performance testing justifies it, and PostgreSQL only if `database is locked` happens too often. This is the same reasoning as my Module 6a and 6b decision record: match the engine to the workload and prove it.
- **Advice:** write down the rule in plain words first, then name the constraint or trigger that enforces it, then test it by trying to break it.

## 2. What Was Good?
- Working from a story with named people (the quality manager, the inventory planner) made the requirements easier to understand than a list of tables.
- The team's rules for working: everyone commits from their own account, work happens on branches with pull requests, and Roberto reviews merged work each week before the Monday meeting. Every claim needs a script, an output, a query plan or a measurement.
- [fill in: what I liked most about my own part of Sprint 1]

## 3. What Was Difficult & Where I Struggled
- **Aligning with the schema.** My `integrity/order-rules.md` had to match the data model in `schema/` (schema v1), so the rules could only be final once Erick's tables were settled. The repository history shows a commit to the order rules to align them with schema v1 and to fix a reservation rule. [fill in: what exactly I had to change, and why the reservation rule was wrong at first]
- **A shared definition of "available stock".** The first query asks which products lack safe available stock for outstanding orders. The working definition is still under review, because stock must exclude expired and quarantined units and must subtract active reservations without double-counting. My allocation rules have to agree with it.
- [fill in: any problem with Git, branches or pull requests]

## 4. Good / Fun Struggling & Exploration
- **Using my module evidence.** My Module 4 work gave me a working pattern: a unique key plus `ON CONFLICT DO UPDATE` for duplicated movements, and `AFTER` triggers for audit rows (my `BEFORE` experiment created a duplicate alarm on replay). In Module 6a I measured that SQLite handles single-row writes about 2,500× faster than DuckDB, which supports keeping the operational database in SQLite.
- [fill in: one rule or edge case from the order lifecycle that I found interesting, for example what should happen when stock is allocated and then goes into quarantine]

## 5. How I Verified AI Suggestions
I use an AI assistant to help draft documents, and I check its output against the schema and against a test I run myself. [fill in: one example in Sprint 1 where an AI suggestion did not match the schema or the rules, and how I found out]

## 6. Interaction with Peers & Instructors
I work with Chengpu Li on integrity (order lifecycle and cold chain), and the rest of the team covers the data model (Erick Liebisch), the generator (Roberto Navia Guillen), queries (Smit Vekariya), the benchmark (Chanbopha Rin), the interface (Ian Okach) and coordination (Leviscus Njeru). [fill in: how my work with Chengpu and the team went, and any feedback from the weekly review]

## 7. Help & Extra Work
- **Who helped me / whom I helped:** [fill in]
- **My contribution in the team repository:** `integrity/order-rules.md` (status transitions, allocation and FEFO, negative stock, duplicate movements), on my branch `anshpreet/sprint-1` and merged by pull request. [fill in: the pull request number or link, once merged, and the status of the deliverable]
- **Honest boundary:** a document draft is not a tested contribution. The rules count as evidence only when a script or trigger enforces them and I have shown it rejecting a bad case.

## 8. What I Would Do Differently / Next Steps
- Turn each rule in `order-rules.md` into a test: a bad status change, an over-allocation and a replayed movement should each be rejected.
- Agree the definition of available stock with Smit and Erick before writing more rules.
- Use my Module 4 measurement of trigger cost to decide which rules belong in triggers and which in constraints.

---

[← Back to Portfolio Overview](../README.md) | [shelfwise-db repository](https://github.com/shelfwise-medical/shelfwise-db)