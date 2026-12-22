"""Do barrel-rate.md:104-110 and contact-rate.md:69-74 reproduce under the
pitch_number-parity split that swing-decisions.md used?
Input statcast_2025.parquet. Spearman-Brown = 2r/(1+r).
"""
import sys, numpy as np, pandas as pd
sys.path.insert(0,"baseball_construction")
from modules.pitch_aggregates import SWING_EVENTS
d=pd.read_parquet("baseball_construction/data/raw/statcast_2025.parquet",
  columns=["batter","description","bat_speed","bb_type","launch_speed","launch_speed_angle","pitch_number"])
sb=lambda r:2*r/(1+r)
def split(df,val,minn,cap=None):
    df=df.assign(h=df.pitch_number%2)
    if cap: df=df[df.groupby(["batter","h"]).cumcount()<cap]
    c=df.groupby(["batter","h"]).size().unstack()
    ok=c.index[(c>=minn).all(axis=1)]
    m=df[df.batter.isin(ok)].groupby(["batter","h"])[val].mean().unstack()
    r=np.corrcoef(m[0],m[1])[0,1]; return len(ok),r
NOTE_WHIFF={"swinging_strike","swinging_strike_blocked","foul_tip"}
for lab,mask in [("bat_speed.notna()",d.bat_speed.notna()),("SWING_EVENTS",d.description.isin(SWING_EVENTS))]:
    s=d[mask].assign(con=lambda x:(~x.description.isin(NOTE_WHIFF)).astype(float))
    n,r=split(s,"con",150); print(f"contact, {lab}, pitch_number parity, 150+/half: n={n} r={r:+.3f} SB={sb(r):+.3f}")
b=d[d.bb_type.notna()&d.launch_speed.notna()].assign(brl=lambda x:(x.launch_speed_angle==6).astype(float))
for lab,minn,cap in [("50+/half",50,None),("cap 50",50,50),("cap 100",100,100)]:
    n,r=split(b,"brl",minn,cap); print(f"barrel, pitch_number parity, {lab}: n={n} r={r:+.3f} SB={sb(r):+.3f}")
