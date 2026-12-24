[← Back to Portfolio Overview](../README.md) | [Module 1](README.md)

# Task 5: SQL Island


[SQL Island](https://sql-island.informatik.uni-kl.de/) is a text adventure from RPTU Kaiserslautern: WHERE USER HAVE TO survive a plane crash and can only act on the island by writing SQL against three tables, `village (villageid, name, chief)`, `inhabitant (personid, name, villageid, gender, job, gold, state)` and `item (item, owner)`. The game ends when the kidnapped pilot is freed and flies you home.

## Certificate

![SQL Island certificate of completion](pictures/sql-island-certificate.png)

The certificate can be checked online with its ID: [cert.php?id=e59228663e](https://sql-island.cs.uni-kl.de/cert.php?id=e59228663e).

## Questions and queries

Steps the game played on its own as examples (the first `SELECT * FROM village`, the registration `INSERT`, the first `UPDATE`, the first join, the first `COUNT`, the first `SUM`, the `GROUP BY` example and the first `DELETE`) are left out.

| # | What the game asked | Query | Result |
|---|---|---|---|
| 1 | List all inhabitants | `SELECT * FROM inhabitant` | 19 inhabitants |
| 2 | Who is friendly? | `SELECT * FROM inhabitant WHERE state = 'friendly'` | 11 rows |
| 3 | A friendly weaponsmith | `SELECT * FROM inhabitant WHERE state = 'friendly' AND job = 'weaponsmith'` | Ernest Perry |
| 4 | Any friendly smith (`LIKE`) | `SELECT * FROM inhabitant WHERE state = 'friendly' AND job LIKE '%smith'` | Ernest Perry, Peter Drummer, Ryan Horse |
| 5 | My personid | `SELECT personid FROM inhabitant WHERE name = 'Stranger'` | 20 |
| 6 | My gold | `SELECT gold FROM inhabitant WHERE personid = 20` | 0 |
| 7 | Items without an owner | `SELECT * FROM item WHERE owner IS NULL` | teapot, ring, coffee cup, bucket, carton, lightbulb |
| 8 | Collect all ownerless items | `UPDATE item SET owner = 20 WHERE owner IS NULL` | 6 items now mine |
| 9 | List my items | `SELECT * FROM item WHERE owner = 20` | the same 6 items |
| 10 | A friendly dealer or merchant (`AND` with `OR`) | `SELECT * FROM inhabitant WHERE state = 'friendly' AND (job = 'dealer' OR job = 'merchant')` | Carl Ox, Otto Alexander, Helen Grasshead |
| 11 | Give Helen (personid 15) the ring and the teapot | `UPDATE item SET owner = 15 WHERE item = 'ring' OR item = 'teapot'` | accepted; she paid 120 gold |
| 12 | Change my name from Stranger | `UPDATE inhabitant SET name = 'Anshpreet Singh' WHERE personid = 20` | accepted |
| 13 | Bakers, richest first | `SELECT * FROM inhabitant WHERE job = 'baker' ORDER BY gold DESC` | Paul Bakerman (850) on top |
| 14 | Is there a pilot? | `SELECT * FROM inhabitant WHERE job = 'pilot'` | Arthur Tailor, state `kidnapped` |
| 15 | The chief of Onionville (join) | `SELECT inhabitant.name FROM village, inhabitant WHERE village.chief = inhabitant.personid AND village.name = 'Onionville'` | Fred Dix |
| 16 | How many women live in Onionville? | `SELECT COUNT(*) FROM inhabitant, village WHERE village.villageid = inhabitant.villageid AND village.name = 'Onionville' AND inhabitant.gender = 'f'` | 1 |
| 17 | Her name | `SELECT inhabitant.name FROM inhabitant, village WHERE village.villageid = inhabitant.villageid AND village.name = 'Onionville' AND inhabitant.gender = 'f'` | Dirty Diane |
| 18 | Total gold of all bakers, dealers and merchants | `SELECT SUM(gold) FROM inhabitant WHERE job = 'baker' OR job = 'dealer' OR job = 'merchant'` | 4130 |
| 19 | Average gold per state | `SELECT state, AVG(gold) FROM inhabitant GROUP BY state ORDER BY AVG(gold)` | evil inhabitants are richest (about 1513) |
| 20 | Deal with the kidnapper's sister | `DELETE FROM inhabitant WHERE name = 'Dirty Diane'` | accepted |
| 21 | Free the pilot | `UPDATE inhabitant SET state = 'friendly' WHERE job = 'pilot'` | game over, certificate unlocked |

## What I took from it

Reading through the 21 queries and their results helped me understand what the different SQL commands do:

- **Finding rows:** `WHERE` with `AND`, `OR`, `LIKE` and `IS NULL`, and why brackets matter (question 10).
- **Calculating:** `COUNT`, `SUM` and `AVG`, and `GROUP BY` for one result per group (questions 16, 18 and 19).
- **Changing data:** `UPDATE` and `DELETE` need the right `WHERE`, otherwise they change every row (questions 8, 20 and 21).
- **Joining tables:** two tables are connected by matching keys (questions 15 to 17).

Creating tables, `UNIQUE` and error messages are not part of the game. I worked on those in [Module 2](../Module02/README.md), [Module 3](../Module03/README.md#task-3-injection-drill) (a syntax error caused by `O'Brien`) and [Module 4](../Module04/evidence.md#task-1-prove-the-constraints-reject) (`UNIQUE constraint failed`).

## What the game covers

The game moves from plain `SELECT` to filters (`WHERE`, `AND`, `OR`, `LIKE`, `IS NULL`), sorting, data changes (`INSERT`, `UPDATE`, `DELETE`), joins written as `FROM a, b WHERE a.key = b.key`, and aggregates (`COUNT`, `SUM`, `AVG`, `GROUP BY`). Two details are easy to get wrong: missing brackets in question 10 would let every merchant through, friendly or not (`AND` is evaluated before `OR`), and `owner IS NULL` cannot be written as `owner = NULL`, because a comparison with `NULL` is never true.
