"""Which frozen talent-count files carry the method stamp talent.py now
writes (COUNTS_METHOD_VERSION, added by #64)? Reads each header only."""
from pathlib import Path
import csv

ERA = Path("baseball_construction/data/era")
files = sorted(ERA.glob("talent_counts_*.csv"))
stamped = 0
for f in files:
    with f.open(encoding="utf-8", newline="") as fh:
        header = next(csv.reader(fh))
    has = "method_version" in header
    stamped += has
    print(f"{f.name}: {'method_version' if has else 'no method_version'}")
print(f"{len(files)} files, {stamped} stamped, {len(files) - stamped} unstamped")
