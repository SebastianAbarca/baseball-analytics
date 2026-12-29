"""Which local Statcast seasons carry arm_angle? Checks the comment in
pitcher_traits.py that Statcast supplies it only from 2020. Reads one column
per file; regular season only."""
from pathlib import Path
import pandas as pd

RAW = Path("baseball_construction/data/raw")
for f in sorted(RAW.glob("statcast_20*.parquet")):
    d = pd.read_parquet(f, columns=["game_type", "arm_angle"])
    d = d[d.game_type == "R"]
    n = d.arm_angle.notna().sum()
    print(f"{f.stem[-4:]}: {len(d):,} regular-season pitches, "
          f"{n:,} with arm_angle ({n / len(d):.1%})")
