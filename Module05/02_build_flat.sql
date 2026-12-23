-- Builds flat_jobpart: 20,000 jobs x 10 parts = 200,000 rows.
-- The original file was committed empty. This version was reconstructed on
-- 2026-12-23 and gives the same rows as the normalize.db used for the notes.
-- part_price is TEXT on purpose: 03_normalize.sql casts it back to REAL.
DROP TABLE IF EXISTS flat_jobpart;
CREATE TABLE flat_jobpart(
  job_id INTEGER, machine_id TEXT, site TEXT, technician TEXT,
  part_no TEXT, part_price TEXT, done_on TEXT
);

WITH RECURSIVE
  j(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM j WHERE i < 20000),
  p(k) AS (SELECT 1 UNION ALL SELECT k + 1 FROM p WHERE k < 10)
INSERT INTO flat_jobpart
SELECT i,
       printf('cnc-%02d', i % 50 + 1),
       CASE WHEN i % 50 = 0 THEN 'Bielefeld' ELSE 'Gütersloh' END,
       'tech-' || (i % 7),
       printf('P-%04d', k + 1),
       printf('%.2f', 5 + k),
       date('2026-01-01', '+' || (i % 90) || ' days')
FROM j, p;

CREATE INDEX ix_flat_machine ON flat_jobpart(machine_id);
SELECT COUNT(*) AS rows FROM flat_jobpart;
