.print === PLAN A normalized ===
EXPLAIN QUERY PLAN
SELECT m.machine_id, m.site, j.technician, SUM(p.part_price) AS cost
FROM job j JOIN machine m ON m.machine_id = j.machine_id
JOIN job_part jp ON jp.job_id = j.job_id
JOIN part p ON p.part_no = jp.part_no
WHERE j.done_on >= date('2026-03-01')
GROUP BY m.machine_id, j.technician;
.print === PLAN B denormalized ===
EXPLAIN QUERY PLAN
SELECT machine_id, site, technician, SUM(part_price) AS cost
FROM report_jobpart
WHERE done_on >= date('2026-03-01')
GROUP BY machine_id, technician;
