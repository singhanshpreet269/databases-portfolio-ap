[← Back to Portfolio Overview](../README.md) | [Module 1](README.md)

# Story seed

*Drafted with Claude (Claude Code) on 23 December 2026 from my own Module 1 data and results; the persona comes from the course's recurring cast.*

**Kai Lehmann** is the plant manager of **Wittkamp Zerspanung GmbH** in Gütersloh. In this story he watches three CNC machines. His goal is to fix a machine before it breaks, and his constraint (my assumption, not from the course) is that he can only take one machine out of production at a time without missing orders. The data has to change one decision: **which machine gets the next maintenance slot**. The first query the database must answer is *how many readings per machine went above the 2.0 vibration alarm?* In my data it is not a close call: cnc-02 has 11,675 alarm readings against 21 for cnc-01 and 18 for cnc-03, and the highest peak vibration (3.168, against 2.398 and 2.55). The data comes from [`generate_telemetry.py`](generate_telemetry.py), which simulates 172,800 readings (temperature, vibration, spindle load) with a fixed seed, so anyone can rebuild the same 10.5 MB SQLite file with [`load_telemetry.py`](load_telemetry.py). It matters to Kai because an unplanned breakdown stops a whole machine, and to me because choosing where limited maintenance time goes is a typical Industrial Engineering decision.

Sources for the numbers: [query-results.txt](query-results.txt), [datasette-task8.md](datasette-task8.md), [db-size.txt](db-size.txt).
