import duckdb, time

con = duckdb.connect()
con.execute("INSTALL sqlite; LOAD sqlite;")
con.execute("ATTACH 'normalize.db' AS nd (TYPE sqlite, READ_ONLY)")
for t in ["machine", "part", "job", "job_part", "report_jobpart"]:
    con.execute(f"CREATE TABLE {t} AS SELECT * FROM nd.{t}")

A = """SELECT COUNT(*), SUM(cost) FROM (
  SELECT m.machine_id, m.site, j.technician, SUM(p.part_price) AS cost
  FROM job j JOIN machine m ON m.machine_id = j.machine_id
  JOIN job_part jp ON jp.job_id = j.job_id
  JOIN part p ON p.part_no = jp.part_no
  WHERE CAST(j.done_on AS DATE) >= DATE '2026-03-01'
  GROUP BY m.machine_id, m.site, j.technician)"""
B = """SELECT COUNT(*), SUM(cost) FROM (
  SELECT machine_id, site, technician, SUM(part_price) AS cost
  FROM report_jobpart
  WHERE CAST(done_on AS DATE) >= DATE '2026-03-01'
  GROUP BY machine_id, site, technician)"""

for q in (A, B):                      # warm-up, discarded
    con.execute(q).fetchall()

for i in (1, 2, 3):
    for name, q in (("A normalized", A), ("B denormalized", B)):
        t0 = time.perf_counter()
        r = con.execute(q).fetchall()
        ms = (time.perf_counter() - t0) * 1000
        print(f"{name} run {i}: {r[0]}  {ms:.1f} ms")