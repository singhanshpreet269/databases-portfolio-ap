# Run from the repo root:  uv run python Module02/check_contract_db.py
"""Prove which rules of contract.py the database itself enforces (in-memory SQLite)."""
from sqlalchemy import create_engine, event, text
from sqlalchemy.exc import IntegrityError

from contract import metadata

engine = create_engine("sqlite://")
event.listen(engine, "connect", lambda con, _: con.execute("PRAGMA foreign_keys = ON"))
metadata.create_all(engine)

CASES = [  # (what is tried, expected, SQL)
    ("valid machine", "accepted", "INSERT INTO machine VALUES (1,'SN-1','Bielefeld','2020-01-01')"),
    ("same serial number again", "rejected", "INSERT INTO machine VALUES (2,'SN-1','Bielefeld','2020-01-01')"),
    ("valid part", "accepted", "INSERT INTO part VALUES ('P-1','Ball bearing',12.50)"),
    ("same part number again", "rejected", "INSERT INTO part VALUES ('P-1','Ball bearing',12.50)"),
    ("job for a machine that does not exist", "rejected", "INSERT INTO maint_job VALUES (1,99,'Beier','2026-02-20')"),
    ("job without a date", "rejected", "INSERT INTO maint_job VALUES (1,1,'Beier',NULL)"),
    ("valid job", "accepted", "INSERT INTO maint_job VALUES (1,1,'Beier','2026-02-20')"),
    ("valid job part", "accepted", "INSERT INTO job_part VALUES (1,'P-1')"),
    ("same part twice on one job", "rejected", "INSERT INTO job_part VALUES (1,'P-1')"),
    ("part that does not exist on a job", "rejected", "INSERT INTO job_part VALUES (1,'P-9')"),
    # SQLite does not enforce DATE or NUMERIC, so these two get through:
    ("install date 'unknown'", "accepted", "INSERT INTO machine VALUES (3,'SN-3','Bielefeld','unknown')"),
    ("price 'abc'", "accepted", "INSERT INTO part VALUES ('P-2','Spindle belt','abc')"),
]

ok = 0
for name, expected, sql in CASES:
    try:
        with engine.begin() as con:
            con.execute(text(sql))
        result, why = "accepted", ""
    except IntegrityError as e:
        result, why = "rejected", str(e.orig)
    ok += result == expected
    print(f"{'OK ' if result == expected else 'BAD'} {name:40s} {result:9s} {why}")
print(f"{ok}/{len(CASES)} as expected")
