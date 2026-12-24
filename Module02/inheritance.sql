-- Module 2, Task 4 (stretcher): machines that are CNC mills or injection molders.
-- Run from the repo root:  sqlite3 :memory: ".read Module02/inheritance.sql"
-- Rejected statements print an error on purpose; the script continues.
PRAGMA foreign_keys = ON;

-- Version A: one table with a discriminator column
CREATE TABLE machine_a (
    machine_id     INTEGER PRIMARY KEY,
    serial_no      TEXT NOT NULL UNIQUE,
    kind           TEXT NOT NULL CHECK (kind IN ('cnc_mill', 'injection_molder')),
    spindle_rpm    INTEGER,
    axes           INTEGER,
    clamp_force_kn INTEGER,
    CHECK (
        (kind = 'cnc_mill' AND spindle_rpm IS NOT NULL AND axes IS NOT NULL
                           AND clamp_force_kn IS NULL)
     OR (kind = 'injection_molder' AND clamp_force_kn IS NOT NULL
                           AND spindle_rpm IS NULL AND axes IS NULL)
    )
) STRICT;

-- Version B: a parent table and one table per subtype.
-- (machine_id, kind) as foreign key makes the subtypes disjoint.
CREATE TABLE machine_b (
    machine_id INTEGER PRIMARY KEY,
    serial_no  TEXT NOT NULL UNIQUE,
    kind       TEXT NOT NULL CHECK (kind IN ('cnc_mill', 'injection_molder')),
    UNIQUE (machine_id, kind)
) STRICT;
CREATE TABLE cnc_mill (
    machine_id  INTEGER PRIMARY KEY,
    kind        TEXT NOT NULL DEFAULT 'cnc_mill' CHECK (kind = 'cnc_mill'),
    spindle_rpm INTEGER NOT NULL,
    axes        INTEGER NOT NULL,
    FOREIGN KEY (machine_id, kind) REFERENCES machine_b (machine_id, kind)
) STRICT;
CREATE TABLE injection_molder (
    machine_id     INTEGER PRIMARY KEY,
    kind           TEXT NOT NULL DEFAULT 'injection_molder' CHECK (kind = 'injection_molder'),
    clamp_force_kn INTEGER NOT NULL,
    FOREIGN KEY (machine_id, kind) REFERENCES machine_b (machine_id, kind)
) STRICT;

.print == A: valid mill and molder
INSERT INTO machine_a VALUES (1, 'SN-88120', 'cnc_mill', 12000, 5, NULL);
INSERT INTO machine_a VALUES (2, 'SN-90000', 'injection_molder', NULL, NULL, 800);
SELECT * FROM machine_a;
.print == A: a mill with a clamp force (must be rejected)
INSERT INTO machine_a VALUES (3, 'SN-88121', 'cnc_mill', 12000, 5, 800);
.print == A: a mill without spindle data (must be rejected)
INSERT INTO machine_a VALUES (4, 'SN-88122', 'cnc_mill', NULL, NULL, NULL);

.print == B: valid mill and molder
INSERT INTO machine_b VALUES (1, 'SN-88120', 'cnc_mill'), (2, 'SN-90000', 'injection_molder');
INSERT INTO cnc_mill (machine_id, spindle_rpm, axes) VALUES (1, 12000, 5);
INSERT INTO injection_molder (machine_id, clamp_force_kn) VALUES (2, 800);
SELECT m.machine_id, m.serial_no, m.kind, c.spindle_rpm, c.axes, i.clamp_force_kn
FROM machine_b m
LEFT JOIN cnc_mill c USING (machine_id)
LEFT JOIN injection_molder i USING (machine_id);
.print == B: machine 1 is a mill, now also a molder (must be rejected)
INSERT INTO injection_molder (machine_id, clamp_force_kn) VALUES (1, 800);
.print == B: a mill with no row in cnc_mill (NOT caught by version B)
INSERT INTO machine_b VALUES (3, 'SN-88121', 'cnc_mill');
SELECT m.machine_id, m.serial_no FROM machine_b m
LEFT JOIN cnc_mill c USING (machine_id)
WHERE m.kind = 'cnc_mill' AND c.machine_id IS NULL;
