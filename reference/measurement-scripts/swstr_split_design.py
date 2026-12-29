"""Which split design produced velocity.md's swinging-strike split-half series
(+0.113 / +0.234 / +0.437 at 25 / 50 / 150 per half)?
Input: statcast_2025.parquet. Fastballs = FF/SI/FT with release_speed and
release_extension (as in the note). Designs:
  A  alternate rows within pitcher, stored order (what Codex ran)
  B  odd vs even `pitch_number` (position within the plate appearance)
  C  A, but in chronological order (game_date, game_pk, at_bat_number, pitch_number)
Pearson across pitchers with >= N per half; first N of each half.
"""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, "baseball_construction")
from modules.pitch_aggregates import WHIFF_EVENTS
d = pd.read_parquet("baseball_construction/data/raw/statcast_2025.parquet",
    columns=["pitcher","pitch_type","release_speed","release_extension","description",
             "pitch_number","game_date","game_pk","at_bat_number"])
d = d[d.pitch_type.isin(["FF","SI","FT"]) & d.release_speed.notna() & d.release_extension.notna()].copy()
d["whiff"] = d.description.isin(WHIFF_EVENTS).astype(float)
def run(df, half_col, label):
    out=[]
    for n in (25,50,150):
        g = df.groupby(["pitcher",half_col])
        df2 = df.assign(_k=g.cumcount())
        df2 = df2[df2._k < n]
        cnt = df2.groupby(["pitcher",half_col]).size().unstack()
        ok = cnt.index[(cnt >= n).all(axis=1)]
        m = df2[df2.pitcher.isin(ok)].groupby(["pitcher",half_col])[["release_speed","whiff"]].mean().unstack()
        rv = np.corrcoef(m["release_speed"].iloc[:,0], m["release_speed"].iloc[:,1])[0,1]
        rw = np.corrcoef(m["whiff"].iloc[:,0], m["whiff"].iloc[:,1])[0,1]
        out.append(f"n={n}: pitchers {len(ok)}, velo {rv:+.3f}, swstr {rw:+.3f}")
    print(label); [print("  ",x) for x in out]
a = d.copy(); a["h"] = a.groupby("pitcher").cumcount() % 2
run(a, "h", "A alternate rows, stored order")
b = d.copy(); b["h"] = b.pitch_number % 2
run(b, "h", "B odd vs even pitch_number")
c = d.sort_values(["game_date","game_pk","at_bat_number","pitch_number"]).copy(); c["h"] = c.groupby("pitcher").cumcount() % 2
run(c, "h", "C alternate rows, chronological")

# D/E: whiffs per SWING among the capped fastballs (fewer effective observations)
from modules.pitch_aggregates import SWING_EVENTS
def run_per_swing(df, half_col, label):
    print(label)
    for n in (25,50,150):
        df2 = df.assign(_k=df.groupby(["pitcher",half_col]).cumcount())
        df2 = df2[df2._k < n]
        cnt = df2.groupby(["pitcher",half_col]).size().unstack()
        ok = cnt.index[(cnt >= n).all(axis=1)]
        s = df2[df2.pitcher.isin(ok) & df2.description.isin(SWING_EVENTS)]
        m = s.groupby(["pitcher",half_col]).whiff.mean().unstack().dropna()
        print(f"   n={n}: pitchers {len(m)}, whiff/swing {np.corrcoef(m.iloc[:,0], m.iloc[:,1])[0,1]:+.3f}")
run_per_swing(a, "h", "D whiff per swing, alternate rows")
run_per_swing(b, "h", "E whiff per swing, odd vs even pitch_number")
