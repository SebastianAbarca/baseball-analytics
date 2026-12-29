"""Share of 2025 pitches missing strike-zone geometry.
Input: baseball_construction/data/raw/statcast_2025.parquet, all rows (no filter).
Settles: the-strike-zone.md / DECISIONS.md say 0.27%; zone-columns.md says 0.37%.
"""
import sys
import pandas as pd
p = sys.argv[1] if len(sys.argv) > 1 else "baseball_construction/data/raw/statcast_2025.parquet"
d = pd.read_parquet(p, columns=["sz_top", "sz_bot", "plate_x", "plate_z", "zone", "game_type"])
n = len(d)
print("rows", n, "game_type", d.game_type.value_counts().to_dict())
for name, m in {
    "sz_top null": d.sz_top.isna(),
    "sz_bot null": d.sz_bot.isna(),
    "sz_top or sz_bot null": d.sz_top.isna() | d.sz_bot.isna(),
    "plate_x or plate_z null": d.plate_x.isna() | d.plate_z.isna(),
    "zone null": d.zone.isna(),
    "any of the five null": d[["sz_top","sz_bot","plate_x","plate_z","zone"]].isna().any(axis=1),
}.items():
    print(f"{name:26s} {int(m.sum()):6d}  {100*m.mean():.3f}%")
