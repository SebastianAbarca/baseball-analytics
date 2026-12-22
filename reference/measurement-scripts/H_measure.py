"""Batch H: thrown-order intercept-depth vs whiff-rate crossover, intercept
spread split-half, and sample counts. statcast_2025.parquet, canonical swings
(SWING_EVENTS) with both intercept columns populated, rows ordered by
game_date, game_pk, at_bat_number, pitch_number; per batter, alternate rows
into two halves (cumcount % 2); capped designs keep the first N per half."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "baseball_construction")
from modules.pitch_aggregates import SWING_EVENTS, WHIFF_EVENTS
X = "intercept_ball_minus_batter_pos_x_inches"
Y = "intercept_ball_minus_batter_pos_y_inches"
d = pd.read_parquet("baseball_construction/data/raw/statcast_2025.parquet",
    columns=["batter", "description", X, Y, "game_date", "game_pk", "at_bat_number", "pitch_number"])
d = d.sort_values(["game_date", "game_pk", "at_bat_number", "pitch_number"]).reset_index(drop=True)
print("pitches", len(d))
sw = d[d.description.isin(SWING_EVENTS)]
print("canonical swings", len(sw))
sw = sw[sw[X].notna() & sw[Y].notna()].copy()
print("canonical swings with both intercepts", len(sw))
sw["whiff"] = sw.description.isin(WHIFF_EVENTS).astype(float)
sw["h"] = sw.groupby("batter").cumcount() % 2
sw["k"] = sw.groupby(["batter", "h"]).cumcount()

def sh(val, n, stat="mean"):
    s = sw[sw.k < n]
    c = s.groupby(["batter", "h"]).size().unstack()
    ok = c.index[(c >= n).all(axis=1)]
    m = s[s.batter.isin(ok)].groupby(["batter", "h"])[val].agg(stat).unstack()
    r = np.corrcoef(m[0], m[1])[0, 1]
    return len(ok), r

for n in (25, 50, 150):
    for v in (Y, X, "whiff"):
        nb, r = sh(v, n)
        print(f"capped {n}/half {v[:20]:20s} n={nb} r={r:+.4f} SB={2*r/(1+r):+.4f}")
target = sh("whiff", 150)[1]
print("whiff target at 150", f"{target:+.4f}")
for v in (Y, X):
    for n in range(5, 151):
        nb, r = sh(v, n)
        if r >= target:
            print(f"crossover {v[:20]}: first N/half with r >= whiff@150: N={n} n={nb} r={r:+.4f}")
            break
for v in (Y, X):
    nb, r = sh(v, 150, "std")
    print(f"spread (std) capped 150/half {v[:20]} n={nb} r={r:+.4f}")
# uncapped halves, floor 150 per half
c = sw.groupby(["batter", "h"]).size().unstack()
ok = c.index[(c >= 150).all(axis=1)]
for v in (Y, X):
    m = sw[sw.batter.isin(ok)].groupby(["batter", "h"])[v].std().unstack()
    print(f"spread (std) uncapped floor 150/half {v[:20]} n={len(ok)} r={np.corrcoef(m[0], m[1])[0,1]:+.4f}")
