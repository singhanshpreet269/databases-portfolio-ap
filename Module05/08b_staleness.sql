.output staleness.md
.mode markdown
.print === 1. before: both agree ===
SELECT (SELECT site FROM machine WHERE machine_id='cnc-03') AS normalized_site,
       (SELECT group_concat(DISTINCT site) FROM report_jobpart WHERE machine_id='cnc-03') AS report_site;

UPDATE machine SET site = 'Hamburg' WHERE machine_id = 'cnc-03';

.print === 2. after updating only machine: report is STALE ===
SELECT (SELECT site FROM machine WHERE machine_id='cnc-03') AS normalized_site,
       (SELECT group_concat(DISTINCT site) FROM report_jobpart WHERE machine_id='cnc-03') AS report_site;

.print === 3. fix A: scheduled rebuild ===
.read 04_report.sql
SELECT (SELECT site FROM machine WHERE machine_id='cnc-03') AS normalized_site,
       (SELECT group_concat(DISTINCT site) FROM report_jobpart WHERE machine_id='cnc-03') AS report_site;

.print === 4. fix B: trigger keeps the report in sync ===
DROP TRIGGER IF EXISTS trg_machine_site_sync;
CREATE TRIGGER trg_machine_site_sync AFTER UPDATE OF site ON machine
BEGIN
  UPDATE report_jobpart SET site = NEW.site WHERE machine_id = NEW.machine_id;
END;
UPDATE machine SET site = 'Berlin' WHERE machine_id = 'cnc-03';
SELECT (SELECT site FROM machine WHERE machine_id='cnc-03') AS normalized_site,
       (SELECT group_concat(DISTINCT site) FROM report_jobpart WHERE machine_id='cnc-03') AS report_site;
.output stdout
