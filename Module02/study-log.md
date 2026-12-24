# Study Log, Module 2

[Back to Module 2](README.md) | [Back to main portfolio](../README.md)

Done with my pod ([Smit Vekariya](https://github.com/smitvekariyaa-code/databases-portfolio), [Chengpu Li](https://github.com/chengpuli-sketch/databases-portfolio), [Sam Beza](https://github.com/beza-brandt/Sem3-Database-Portfolio)) and, for Task C, with the neighbouring pod (Erick Liebisch, Roberto Navia Guillen, Ian Okach, Leviscus Njeru and Chanbopha Rin).

## Task A: Study in the pod

### 1. References I used

| Source | The one concept I understood best from it |
|---|---|
| [Wikipedia: Entity-relationship model](https://en.wikipedia.org/wiki/Entity%E2%80%93relationship_model) | An entity is a thing, an attribute describes it, and a relationship links entities with a cardinality |
| [Wikipedia: Natural key](https://en.wikipedia.org/wiki/Natural_key) and [Surrogate key](https://en.wikipedia.org/wiki/Surrogate_key) | A surrogate key has no business meaning, but the natural key still needs a `UNIQUE` constraint |
| [Wikipedia: First normal form](https://en.wikipedia.org/wiki/First_normal_form) | A comma-separated list in one column breaks 1NF and hides a many-to-many relationship |
| [sqlite.org/foreignkeys.html](https://sqlite.org/foreignkeys.html) | SQLite does not enforce foreign keys unless `PRAGMA foreign_keys = ON` is set |
| [Pydantic](https://docs.pydantic.dev/) and [SQLAlchemy](https://docs.sqlalchemy.org/) docs | Pydantic validates data in the application, SQLAlchemy describes the tables the database enforces |

### 2. Things I googled

| Term or question | What I found | Source |
|---|---|---|
| Why does a comma-separated column break 1NF? | Each cell must hold one atomic value, so a list needs its own table | Wikipedia: First normal form |
| Are SQLite foreign keys enforced? | Not by default, they must be switched on per connection | sqlite.org/foreignkeys.html |
| How do I draw a many-to-many in an ER diagram? | With a junction table that holds both keys | Wikipedia: Entity-relationship model |

### 3. Remarkable things

- **A name looked like a key but was not one:** `machine_name` has no constraint, and `maint_job` contains `cnc-05`, a machine that does not exist.
- **The join succeeded and still lost data:** joining `maint_job` to `part` on `parts_used` dropped job 1 (`'P-1001,P-1002'`) without any error.
- **Text prices compare like text:** `unit_price < '15'` returns only P-1001 (12.50). The cheaper P-1003 (9.90) is missed, because the text `'9...'` sorts after `'15'`.
- **The "date" column holds `'unknown'`:** one machine has `installed = 'unknown'`, which no date type would accept.

### 4. LLM Q&A

I used ChatGPT and Codex for this module. The exact prompts from October are not recorded here; this table shows what I used them for and how I checked the result (from [Reflection 2](../Reflections/ref02.md)).

| What I used the LLM for | How I verified it |
|---|---|
| Queries that look for defects in `legacy.db` | Ran them on the real data; the output shows the orphan job, the duplicate part and the text price ([defects-results.txt](defects-results.txt)) |
| The Pydantic and SQLAlchemy contract | Gave it deliberately bad input and read the errors ([contract-rejects-bad-data.txt](contract-rejects-bad-data.txt)) |
| A one-to-many example | Executed it and counted, instead of only drawing it (see the `COUNT` proof below) |

**Prompt 1: predict a query result (asked on 24 December 2026)**

*Prompt to ChatGPT (suggested by Claude):* "In SQLite, unit_price is TEXT with the values '12.50', '48.00', '9.90', '9.90'. Which rows does WHERE unit_price < '15' return, and why?"

*Summary of the answer:* only `'12.50'`, because SQLite compares text character by character and `'9'` sorts after `'1'`. For a numeric comparison it suggested `CAST(unit_price AS REAL) < 15`, which should return 12.50, 9.90 and 9.90.

*How I verified it:* I ran both queries on `legacy.db` in my own terminal.

| Query | Result |
|---|---|
| `SELECT part_no, unit_price FROM part WHERE unit_price < '15'` | P-1001 (12.50) |
| `SELECT part_no, unit_price FROM part WHERE CAST(unit_price AS REAL) < 15` | P-1001 (12.50), P-1003 (9.90), P-1003 (9.90) |

*Was it right?* Yes, both predictions matched. What the answer did not mention is that the same price appears twice because part `P-1003` is stored twice, which is a separate defect. `CAST` repairs the query, but not the table: the real fix is a numeric price column and a unique part number.

**Prompt 2: find the defects from the schema alone (asked on 24 December 2026)**

*Prompt to ChatGPT (suggested by Claude):* "Here is an old SQLite schema with no keys: machine(machine_name TEXT, serial_no TEXT, site TEXT, installed TEXT), part(part_no TEXT, description TEXT, unit_price TEXT), maint_job(job_id INTEGER, machine_name TEXT, technician TEXT, done_on TEXT, parts_used TEXT). Which data problems could be hidden here? Give me one SQL query for each problem so I can check it myself."

*Summary of the answer:* 15 possible problems with one query each, and a list of schema improvements such as keys, a `job_part` table and prices stored as numbers.

*How it was verified:* I ran all 15 queries on `legacy.db` in my own terminal ([queries](llm-defect-queries.sql), [output](llm-defect-output.txt)). The result was compared with the five defects I had already proved ([defects-results.txt](defects-results.txt)). Claude put the queries into one file and helped with the comparison and the wording.

| My defect | Found by ChatGPT's queries? |
|---|---|
| Orphan job 3 (`cnc-05`) | Yes, query 6 |
| Duplicate part `P-1003` | Yes, query 3 |
| Price stored as text | **No:** query 7 returns no rows |
| Install date `unknown` | Yes, query 8 |
| Comma-separated parts list | Yes, query 13 (job 1) |

*Was it right?* Mostly. ChatGPT found four of the five defects without seeing the data. It missed the price.

*Why query 7 is empty:* the query asks "does this price look like a number?" All my prices do, so it finds nothing. But the problem is not how the prices look, it is how they are stored. They are text, so SQLite sorts them like words, and `'9.90'` comes after `'15'`. You only see this when you compare two prices (see prompt 1). ChatGPT did name "Prices stored as TEXT" as a design problem, but its query cannot show it.

*What I take from it:* a check that finds nothing does not prove that the data is fine. It only proves that this one question found nothing.

### 5. My two best found ER sketches

Both are in [er-sketches.md](er-sketches.md). They were generated with an LLM, and I checked them myself.

**[Sketch 1: University registration](er-sketches.md#sketch-1-university-registration)**
- Source: LLM-generated, redrawn in Mermaid.
- What I learned from it: `ENROLLMENT` is a junction table between students and course offerings, and it also carries its own attribute (`grade`).

**[Sketch 2: Machine maintenance](er-sketches.md#sketch-2-machine-maintenance)**
- Source: LLM-generated, redrawn in Mermaid.
- What I learned from it: a breakdown report leads to work orders, and a machine keeps its history in a separate table instead of in columns.

## Task B: From words to sketch

### 1. One-to-one: machine and nameplate

The nameplate shares its key with the machine, so each machine has at most one nameplate and each nameplate belongs to exactly one machine. I treat it as a separate entity because it has its own attributes.

```mermaid
erDiagram
    MACHINE ||--|| NAMEPLATE : has
    MACHINE {
        int machine_id PK
        string name
    }
    NAMEPLATE {
        int machine_id PK, FK
        string serial_no
        string manufacturer
    }
```

### 2. One-to-many: machine and sensors

The foreign key sits on the "many" side, so `sensor` holds `machine_id`.

```mermaid
erDiagram
    MACHINE ||--o{ SENSOR : carries
    MACHINE {
        int machine_id PK
        string name
    }
    SENSOR {
        int sensor_id PK
        int machine_id FK
        string kind
    }
```

### 3. Many-to-many: work orders and parts

The extra table is `order_part`. Its key is the pair (`order_id`, `part_no`), which also makes sure an order lists a part only once.

```mermaid
erDiagram
    WORK_ORDER ||--o{ ORDER_PART : lists
    PART ||--o{ ORDER_PART : "is used in"
    WORK_ORDER {
        int order_id PK
    }
    PART {
        string part_no PK
        string description
    }
    ORDER_PART {
        int order_id PK, FK
        string part_no PK, FK
    }
```

### 4. Job, machine and technician

The job is an entity, not just a relationship, because it has its own attributes (date, parts). The technician is an entity too, not just a name, so one person is stored once and many jobs point to them.

```mermaid
erDiagram
    MACHINE ||--o{ JOB : has
    TECHNICIAN ||--o{ JOB : performs
    MACHINE {
        int machine_id PK
    }
    TECHNICIAN {
        int technician_id PK
        string name
    }
    JOB {
        int job_id PK
        int machine_id FK
        int technician_id FK
        date done_on
    }
```

### CREATE TABLE and COUNT proof (sketch 2, one-to-many)

```sql
PRAGMA foreign_keys = ON;

CREATE TABLE machine (
    machine_id INTEGER PRIMARY KEY,
    name       TEXT NOT NULL
);
CREATE TABLE sensor (
    sensor_id  INTEGER PRIMARY KEY,
    machine_id INTEGER NOT NULL REFERENCES machine(machine_id),
    kind       TEXT NOT NULL
);

INSERT INTO machine VALUES (1, 'cnc-01');
INSERT INTO sensor  VALUES (1, 1, 'vibration'), (2, 1, 'temperature');

-- one machine, many sensors; each sensor points to exactly one machine
SELECT machine_id, COUNT(*) AS n_sensors FROM sensor GROUP BY machine_id;
```

Result: `machine_id = 1`, `n_sensors = 2`. Machine 1 has two sensors, while each sensor row has exactly one `machine_id`, so the relationship is one-to-many.

## Task C: Explain and share with the neighbouring pod

We explained our study logs and sketches to each other and asked questions.

**Agreed learning (pod discussion)**

- A natural key without `UNIQUE` is not a key.
- Many-to-many relationships need a junction table, and a list in a column hides one.
- Prove cardinalities with `COUNT` queries, not by looking at the drawing.
