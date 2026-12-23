[← Back to Portfolio Overview](../README.md) | [Module 4](README.md)

# Module04: Task B - Pod Integrity & Constraint Discussion Notes

## 1. Most Surprising Unconstrained Table Behavior
* **Type coercion / blind acceptance:** An unconstrained table (`CREATE TABLE t(sensor_id INTEGER, metric TEXT, value REAL);`) silently accepted string text (`'hot'`) into a numeric `REAL` column and extreme out-of-range sensor values (`9000`) without raising any exceptions. This demonstrates that raw SQLite tables provide zero semantic safety out of the box.

---

## 2. Hardest Constraint Analysis
* **Consensus on Hardest Constraint:** **`CHECK` with `NULL` values** proved to be the most counterintuitive and tricky constraint to get right.
* **Why:** In SQL three-valued logic, any expression involving `NULL` evaluated inside a `CHECK` constraint resolves to `UNKNOWN` (neither `TRUE` nor `FALSE`). SQLite treats any `CHECK` condition that evaluates to `TRUE` or `UNKNOWN` as passing validation. Therefore, a column with a `CHECK` constraint will still happily accept `NULL` unless an explicit `NOT NULL` restriction is paired with it.

---

## 3. Unresolved Questions (`#sql-questions`)
* **Index & Composite Uniqueness:** How does a `UNIQUE` constraint over two columns (`UNIQUE(sensor_id, metric)`) behave when one or more of those columns contain `NULL` values in SQLite versus standard SQL databases? (Discussion point for the broader seminar).