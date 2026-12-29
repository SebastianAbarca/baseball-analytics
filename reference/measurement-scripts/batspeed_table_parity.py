"""bat-speed.md split-half tables under odd/even pitch_number (design B),
the convention swing-decisions.md reproduces under. statcast_2025.parquet.
Floor = N+ per half; 'first N' rows cap each half at N (stored order within half)."""
import sys, numpy as np, pandas as pd
sys.path.insert(0,"baseball_construction")
from modules.pitch_aggregates import SWING_EVENTS, WHIFF_EVENTS
d=pd.read_parquet("baseball_construction/data/raw/statcast_2025.parquet",columns=["batter","description",
 "bat_speed","attack_angle","swing_length","swing_path_tilt","bb_type","launch_speed","launch_speed_angle",
 "estimated_woba_using_speedangle","pitch_number"])
d["h"]=d.pitch_number%2
sb=lambda r:2*r/(1+r)
def sh(df,val,n,cap=False):
    df=df[df[val].notna()]
    if cap: df=df[df.groupby(["batter","h"]).cumcount()<n]
    c=df.groupby(["batter","h"]).size().unstack(); ok=c.index[(c>=n).all(axis=1)]
    m=df[df.batter.isin(ok)].groupby(["batter","h"])[val].mean().unstack()
    r=np.corrcoef(m[0],m[1])[0,1]; return f"{len(ok):4d} {r:+.3f}/{sb(r):+.3f}"
sw=d[d.description.isin(SWING_EVENTS)].assign(con=lambda x:(~x.description.isin(WHIFF_EVENTS)).astype(float))
tr=d[d.bat_speed.notna()]
bbe=d[d.bb_type.notna()&d.launch_speed.notna()].assign(brl=lambda x:(x.launch_speed_angle==6).astype(float))
print("150+/half floor (swings) or 50+/half (BBE):")
for lab,df,v,n in [("tilt",tr,"swing_path_tilt",150),("swing length",tr,"swing_length",150),("attack angle",tr,"attack_angle",150),
   ("bat speed",tr,"bat_speed",150),("contact",sw,"con",150),("exit velo",bbe,"launch_speed",50),("barrel",bbe,"brl",50),
   ("xwOBAcon",bbe,"estimated_woba_using_speedangle",50)]:
    print(f"  {lab:13s} {sh(df,v,n)}")
print("first 50 per half:")
for lab,df,v in [("attack angle",tr,"attack_angle"),("bat speed",tr,"bat_speed"),("contact",sw,"con"),("barrel",bbe,"brl"),("xwOBAcon",bbe,"estimated_woba_using_speedangle")]:
    print(f"  {lab:13s} {sh(df,v,50,True)}")
print("first N per half, bat speed / barrel:")
for n in (10,25,100): print(f"  N={n:3d} bat {sh(tr,'bat_speed',n,True)}   barrel {sh(bbe,'brl',n,True)}")
