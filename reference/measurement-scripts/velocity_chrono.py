"""velocity.md reliability table, chronological split (alternate within pitcher in
game_date, game_pk, at_bat_number, pitch_number order), first N per half.
Velocity: FF/SI/FT with release_speed. Swinging strikes: WHIFF_EVENTS / all pitches.
k = n(1-r)/r (pitches per half at which r would be 0.5). statcast_2025.parquet."""
import sys, numpy as np, pandas as pd
sys.path.insert(0,"baseball_construction")
from modules.pitch_aggregates import WHIFF_EVENTS
d=pd.read_parquet("baseball_construction/data/raw/statcast_2025.parquet",columns=["pitcher","pitch_type","release_speed","description","game_date","game_pk","at_bat_number","pitch_number"])
d=d.sort_values(["game_date","game_pk","at_bat_number","pitch_number"]).reset_index(drop=True)
def sh(df,val,n):
    df=df[df[val].notna()].copy(); df["h"]=df.groupby("pitcher").cumcount()%2
    df=df[df.groupby(["pitcher","h"]).cumcount()<n]
    c=df.groupby(["pitcher","h"]).size().unstack(); ok=c.index[(c>=n).all(axis=1)]
    m=df[df.pitcher.isin(ok)].groupby(["pitcher","h"])[val].mean().unstack()
    r=np.corrcoef(m[0],m[1])[0,1]; return len(ok),r,n*(1-r)/r
fb=d[d.pitch_type.isin(["FF","SI","FT"])]
ap=d.assign(w=d.description.isin(WHIFF_EVENTS).astype(float))
fbw=fb.assign(w=fb.description.isin(WHIFF_EVENTS).astype(float))
print("N  | velo(FB) n r k | swstr all-pitch n r k | swstr FB-only n r k | ratio all/FB k_swstr_all/k_velo")
for n in (25,50,150):
    v=sh(fb,"release_speed",n); a=sh(ap,"w",n); f=sh(fbw,"w",n)
    print(f"{n:3d} | {v[0]} {v[1]:+.3f} {v[2]:.3f} | {a[0]} {a[1]:+.3f} {a[2]:.1f} | {f[0]} {f[1]:+.3f} {f[2]:.1f} | {a[2]/v[2]:.0f}x / {f[2]/v[2]:.0f}x")
