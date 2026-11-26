.timer on
UPDATE machine SET site = 'Bielefeld' WHERE machine_id = 'cnc-02';
SELECT changes() AS rows_changed_normalized;
UPDATE report_jobpart SET site = 'Bielefeld' WHERE machine_id = 'cnc-02';
SELECT changes() AS rows_changed_report;
.timer off
SELECT 'normalized (job + job_part + part + machine)' AS design,
       (SELECT SUM(pgsize) FROM dbstat WHERE name IN ('job','job_part','part','machine')) AS bytes;
SELECT 'denormalized (report_jobpart)' AS design,
       (SELECT SUM(pgsize) FROM dbstat WHERE name = 'report_jobpart') AS bytes;