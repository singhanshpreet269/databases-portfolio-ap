.timer off
SELECT COUNT(*), SUM(cost) FROM (SELECT m.machine_id, m.site, j.technician, SUM(p.part_price) AS cost FROM job j JOIN machine m ON m.machine_id = j.machine_id JOIN job_part jp ON jp.job_id = j.job_id JOIN part p ON p.part_no = jp.part_no WHERE j.done_on >= date('2026-03-01') GROUP BY m.machine_id, j.technician);
SELECT COUNT(*), SUM(cost) FROM (SELECT machine_id, site, technician, SUM(part_price) AS cost FROM report_jobpart WHERE done_on >= date('2026-03-01') GROUP BY machine_id, technician);

.timer on
.print A1 normalized
SELECT COUNT(*), SUM(cost) FROM (SELECT m.machine_id, m.site, j.technician, SUM(p.part_price) AS cost FROM job j JOIN machine m ON m.machine_id = j.machine_id JOIN job_part jp ON jp.job_id = j.job_id JOIN part p ON p.part_no = jp.part_no WHERE j.done_on >= date('2026-03-01') GROUP BY m.machine_id, j.technician);
.print B1 denormalized
SELECT COUNT(*), SUM(cost) FROM (SELECT machine_id, site, technician, SUM(part_price) AS cost FROM report_jobpart WHERE done_on >= date('2026-03-01') GROUP BY machine_id, technician);
.print A2 normalized
SELECT COUNT(*), SUM(cost) FROM (SELECT m.machine_id, m.site, j.technician, SUM(p.part_price) AS cost FROM job j JOIN machine m ON m.machine_id = j.machine_id JOIN job_part jp ON jp.job_id = j.job_id JOIN part p ON p.part_no = jp.part_no WHERE j.done_on >= date('2026-03-01') GROUP BY m.machine_id, j.technician);
.print B2 denormalized
SELECT COUNT(*), SUM(cost) FROM (SELECT machine_id, site, technician, SUM(part_price) AS cost FROM report_jobpart WHERE done_on >= date('2026-03-01') GROUP BY machine_id, technician);
.print A3 normalized
SELECT COUNT(*), SUM(cost) FROM (SELECT m.machine_id, m.site, j.technician, SUM(p.part_price) AS cost FROM job j JOIN machine m ON m.machine_id = j.machine_id JOIN job_part jp ON jp.job_id = j.job_id JOIN part p ON p.part_no = jp.part_no WHERE j.done_on >= date('2026-03-01') GROUP BY m.machine_id, j.technician);
.print B3 denormalized
SELECT COUNT(*), SUM(cost) FROM (SELECT machine_id, site, technician, SUM(part_price) AS cost FROM report_jobpart WHERE done_on >= date('2026-03-01') GROUP BY machine_id, technician);
.timer off
