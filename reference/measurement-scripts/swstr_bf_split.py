"""Split-half reliability of pitcher swinging-strike rate, sampled in
batters faced (the unit the reliability gate is given: pitcher_traits.py:859).

Each pitcher's plate appearances, in thrown order (game_date, game_pk,
at_bat_number), alternate into two halves; each half is capped at N PAs.
SwStr = pitches with description in canonical WHIFF_EVENTS / all pitches in
those PAs. Pitchers need N PAs in each half. Pearson r between halves,
Spearman-Brown 2r/(1+r). Regular season only.
"""
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, "baseball_construction")
from modules.pitch_aggregates import WHIFF_EVENTS  # noqa: E402

df = pd.read_parquet("baseball_construction/data/raw/statcast_2025.parquet",
                     columns=["pitcher", "game_date", "game_pk", "at_bat_number",
                              "pitch_number", "description", "game_type"])
print("rows loaded", len(df))
df = df[df["game_type"] == "R"]
print("regular-season rows", len(df))
df["whiff"] = df["description"].isin(WHIFF_EVENTS)
pa = (df.groupby(["pitcher", "game_date", "game_pk", "at_bat_number"], sort=True)
        .agg(pitches=("whiff", "size"), whiffs=("whiff", "sum")).reset_index())
pa = pa.sort_values(["pitcher", "game_date", "game_pk", "at_bat_number"])
pa["k"] = pa.groupby("pitcher").cumcount()
pa["half"] = pa["k"] % 2
pa["idx"] = pa["k"] // 2
print("plate appearances", len(pa), "pitchers", pa["pitcher"].nunique())
print("pitches per PA, mean", round(pa["pitches"].sum() / len(pa), 4))

for n in (38, 75, 150, 250):
    sub = pa[pa["idx"] < n]
    g = sub.groupby(["pitcher", "half"]).agg(pas=("k", "size"), p=("pitches", "sum"),
                                              w=("whiffs", "sum")).reset_index()
    ok = g.groupby("pitcher")["pas"].min()
    ok = ok[ok >= n].index
    g = g[g["pitcher"].isin(ok)]
    w = g.pivot(index="pitcher", columns="half", values="w")
    p = g.pivot(index="pitcher", columns="half", values="p")
    rate = w / p
    r = np.corrcoef(rate[0], rate[1])[0, 1]
    sb = 2 * r / (1 + r)
    print(f"N={n} BF per half: pitchers={len(ok)} pitches={int(p.values.sum())} "
          f"r={r:.6f} SB={sb:.6f}")
