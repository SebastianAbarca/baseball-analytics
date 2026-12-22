"""Is CSW's negative thrown-order split-half real, or an artifact of
alternating adjacent pitches? Three checks, 2025 regular season, all pitchers:

1. Pitch alternation (the missing-bats design): each pitcher's pitches in
   thrown order (game_date, game_pk, at_bat_number, pitch_number) alternate
   into two halves, first N each. Reproduces the published table.
2. Plate-appearance alternation: whole PAs alternate, each half capped at N
   batters faced, so no PA is split across halves.
3. Lag-1 dependence inside a PA: P(CSW | previous pitch in the same PA was
   CSW) vs P(CSW | previous pitch was not).
CSW = canonical CSW_EVENTS (WHIFF_EVENTS + called_strike) / pitch rows.
"""
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, "baseball_construction")
from modules.pitch_aggregates import CSW_EVENTS  # noqa: E402

df = pd.read_parquet("baseball_construction/data/raw/statcast_2025.parquet",
                     columns=["pitcher", "game_date", "game_pk", "at_bat_number",
                              "pitch_number", "description", "game_type"])
df = df[df["game_type"] == "R"].copy()
print("regular-season rows", len(df))
df["csw"] = df["description"].isin(CSW_EVENTS).astype(int)
df = df.sort_values(["pitcher", "game_date", "game_pk", "at_bat_number", "pitch_number"])
print("CSW rate", round(df["csw"].mean(), 6))

def r_of(a, b):
    r = np.corrcoef(a, b)[0, 1]
    return r, 2 * r / (1 + r)

print("\n1. pitch alternation, first N pitches per half")
df["k"] = df.groupby("pitcher").cumcount()
df["half"] = df["k"] % 2
df["idx"] = df["k"] // 2
for n in (25, 50, 150):
    sub = df[df["idx"] < n]
    g = sub.groupby(["pitcher", "half"])["csw"].agg(["size", "mean"]).reset_index()
    ok = g.groupby("pitcher")["size"].min()
    ok = ok[ok >= n].index
    g = g[g["pitcher"].isin(ok)].pivot(index="pitcher", columns="half", values="mean")
    r, sb = r_of(g[0], g[1])
    print(f"  N={n} pitches/half: pitchers={len(ok)} r={r:.6f} SB={sb:.6f}")

print("\n2. plate-appearance alternation, first N batters faced per half")
pa = (df.groupby(["pitcher", "game_date", "game_pk", "at_bat_number"], sort=True)
        .agg(p=("csw", "size"), c=("csw", "sum")).reset_index())
pa["k"] = pa.groupby("pitcher").cumcount()
pa["half"] = pa["k"] % 2
pa["idx"] = pa["k"] // 2
for n in (7, 13, 38, 75, 150):
    sub = pa[pa["idx"] < n]
    g = sub.groupby(["pitcher", "half"]).agg(n=("k", "size"), p=("p", "sum"),
                                              c=("c", "sum")).reset_index()
    ok = g.groupby("pitcher")["n"].min()
    ok = ok[ok >= n].index
    g = g[g["pitcher"].isin(ok)]
    rate = (g.pivot(index="pitcher", columns="half", values="c")
            / g.pivot(index="pitcher", columns="half", values="p"))
    pitches = int(g["p"].sum())
    r, sb = r_of(rate[0], rate[1])
    print(f"  N={n} BF/half: pitchers={len(ok)} pitches={pitches} "
          f"pitches/half/pitcher={pitches / len(ok) / 2:.1f} r={r:.6f} SB={sb:.6f}")

print("\n3. lag-1 inside a plate appearance")
key = ["pitcher", "game_date", "game_pk", "at_bat_number"]
df["prev"] = df.groupby(key)["csw"].shift(1)
x = df.dropna(subset=["prev"])
for v in (1, 0):
    s = x[x["prev"] == v]["csw"]
    print(f"  previous pitch CSW={v}: n={len(s)} P(CSW)={s.mean():.6f}")
print(f"  first pitch of PA: n={int(df['prev'].isna().sum())} "
      f"P(CSW)={df[df['prev'].isna()]['csw'].mean():.6f}")
