[← Back to Portfolio Overview](../README.md) | [Module 2](README.md)

# Task 4 (stretcher): CNC mills and injection molders

*Written with Claude (Claude Code) on 24 December 2026. The script was run on SQLite 3.54.1; the raw output is in [inheritance-output.txt](inheritance-output.txt).*

Every CNC mill and every injection molder is a machine, but each has its own extra attributes. A machine is one or the other, never both (disjoint). Both versions are in [inheritance.sql](inheritance.sql).

```mermaid
classDiagram
    Machine <|-- CncMill
    Machine <|-- InjectionMolder
    class Machine {
        int machine_id
        string serial_no
        string kind
    }
    class CncMill {
        int spindle_rpm
        int axes
    }
    class InjectionMolder {
        int clamp_force_kn
    }
```

| | A: one table with a `kind` column | B: parent table and one table per subtype |
|---|---|---|
| Subtype attributes | Nullable columns, guarded by one long `CHECK` | `NOT NULL` in their own table |
| Mill with a clamp force | Rejected by the `CHECK` | Not possible, the column does not exist there |
| Machine that is both | Not possible, one row has one `kind` | Rejected by the foreign key on `(machine_id, kind)` |
| Mill without its mill data | Rejected by the `CHECK` | **Not caught:** machine 3 is a mill with no row in `cnc_mill` |
| List all machines with details | One table | Two `LEFT JOIN`s |
| Add a new machine type | New columns and a longer `CHECK` | One new table |

**Decision:** ship version A, because with two types and three extra columns it needs no joins and its `CHECK` also catches incomplete machines, which version B misses. Version B becomes the better choice when there are many types, or when types have many attributes of their own.
