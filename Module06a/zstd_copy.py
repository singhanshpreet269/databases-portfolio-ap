# Module06a/zstd_copy.py
import duckdb
from pathlib import Path

here = Path(__file__).parent
src, dst = here / "report_history.parquet", here / "report_zstd.parquet"
duckdb.connect().execute(
    f"COPY (SELECT * FROM read_parquet('{src}')) TO '{dst}' (FORMAT parquet, COMPRESSION zstd)")
print("snappy MB:", round(src.stat().st_size / 1e6, 2))
print("zstd   MB:", round(dst.stat().st_size / 1e6, 2))