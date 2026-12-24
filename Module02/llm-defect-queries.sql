-- Queries written by ChatGPT on 24 December 2026 for the prompt in study-log.md (LLM Q&A).
-- The SQL is ChatGPT's; only the .print headings were added.
-- Run from the repo root:  sqlite3 Module02/legacy.db ".read Module02/llm-defect-queries.sql"
.mode list
.print == 1. Duplicate machine serial numbers
SELECT serial_no, COUNT(*) AS occurrences FROM machine GROUP BY serial_no HAVING COUNT(*) > 1;
.print == 2. Duplicate machine names
SELECT machine_name, COUNT(*) AS occurrences FROM machine GROUP BY machine_name HAVING COUNT(*) > 1;
.print == 3. Duplicate part numbers
SELECT part_no, COUNT(*) AS occurrences FROM part GROUP BY part_no HAVING COUNT(*) > 1;
.print == 4. Duplicate job IDs
SELECT job_id, COUNT(*) AS occurrences FROM maint_job GROUP BY job_id HAVING COUNT(*) > 1;
.print == 5. Missing or blank serial numbers
SELECT * FROM machine WHERE serial_no IS NULL OR TRIM(serial_no) = '';
.print == 6. Jobs referencing nonexistent machines
SELECT j.* FROM maint_job AS j LEFT JOIN machine AS m ON j.machine_name = m.machine_name
WHERE m.machine_name IS NULL;
.print == 7. Invalid or negative part prices
SELECT * FROM part
WHERE unit_price IS NULL
   OR TRIM(unit_price) = ''
   OR TRIM(unit_price) GLOB '*[^0-9.]*'
   OR REPLACE(TRIM(unit_price), '.', '') = ''
   OR LENGTH(TRIM(unit_price)) - LENGTH(REPLACE(TRIM(unit_price), '.', '')) > 1;
.print == 8. Invalid installation dates
SELECT * FROM machine
WHERE installed IS NOT NULL
  AND (LENGTH(installed) <> 10 OR date(installed, '+0 days') IS NOT installed);
.print == 9. Invalid maintenance dates
SELECT * FROM maint_job
WHERE done_on IS NOT NULL
  AND (LENGTH(done_on) <> 10 OR date(done_on, '+0 days') IS NOT done_on);
.print == 10. Maintenance before installation
SELECT j.job_id, j.machine_name, j.done_on, m.installed
FROM maint_job AS j JOIN machine AS m ON j.machine_name = m.machine_name
WHERE date(j.done_on) < date(m.installed);
.print == 11. Inconsistent machine names
SELECT LOWER(TRIM(machine_name)) AS normalized_name,
       COUNT(DISTINCT machine_name) AS variants,
       GROUP_CONCAT(DISTINCT machine_name) AS stored_names
FROM machine GROUP BY LOWER(TRIM(machine_name)) HAVING COUNT(DISTINCT machine_name) > 1;
.print == 12. Missing technician names
SELECT * FROM maint_job WHERE technician IS NULL OR TRIM(technician) = '';
.print == 13. Multiple part numbers in one field
SELECT * FROM maint_job WHERE INSTR(parts_used, ',') > 0;
.print == 14. Missing job IDs
SELECT * FROM maint_job WHERE job_id IS NULL;
.print == 15. Duplicate maintenance records
SELECT machine_name, technician, done_on, parts_used, COUNT(*) AS occurrences
FROM maint_job GROUP BY machine_name, technician, done_on, parts_used HAVING COUNT(*) > 1;
.print == done
