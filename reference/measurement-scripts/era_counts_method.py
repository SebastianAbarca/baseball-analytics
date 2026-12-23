"""Were the frozen 2025 talent counts built with the old private sets?
Recomputes 2025 counts with the current talent.season_counts (in memory;
nothing is written) and compares league totals with the frozen file."""
import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, "baseball_construction/modules")
import talent  # noqa: E402

sc = pd.read_parquet("baseball_construction/data/raw/statcast_2025.parquet")
reg = sc[sc["game_type"] == "R"]
desc = reg["description"]
print(f"statcast_2025.parquet: {len(reg):,} regular-season rows, "
      f"{reg['game_pk'].nunique():,} games, first {reg['game_date'].min()}")
now = talent.season_counts(sc)
frozen = pd.read_csv(Path("baseball_construction/data/era/talent_counts_2025.csv"))
print("foul_tip rows:", int((desc == "foul_tip").sum()),
      " bunt_foul_tip rows:", int((desc == "bunt_foul_tip").sum()))
for side in ("H", "P"):
    a, b = now[now.side == side], frozen[frozen.side == side]
    for col in ("pitch", "swing", "whiff", "csw", "pa"):
        x, y = a[col].sum(), b[col].sum()
        print(f"{side} {col:6} current code {x:>10,.0f}  frozen {y:>10,.0f}  diff {x - y:>+8,.0f}")
