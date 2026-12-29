"""Chronological-order split (alternate within player, ordered by game_date,
game_pk, at_bat_number, pitch_number) for the tables that did not reproduce
in stored order: bat-speed.md, damage.md, barrel-rate.md, contact-rate.md,
and velocity.md's all-pitch swinging-strike series. statcast_2025.parquet."""
import sys, numpy as np, pandas as pd
sys.path.insert(0,"baseball_construction")
from modules.pitch_aggregates import SWING_EVENTS, WHIFF_EVENTS
d=pd.read_parquet("baseball_construction/data/raw/statcast_2025.parquet",columns=["batter","pitcher","description",
 "bat_speed","attack_angle","swing_length","swing_path_tilt","bb_type","launch_speed","launch_speed_angle",
 "estimated_woba_using_speedangle","game_date","game_pk","at_bat_number","pitch_number"])
d=d.sort_values(["game_date","game_pk","at_bat_number","pitch_number"]).reset_index(drop=True)
sb=lambda r:2*r/(1+r)
def sh(df,who,val,n,cap=False):
    df=df[df[val].notna()].copy(); df["h"]=df.groupby(who).cumcount()%2
    if cap: df=df[df.groupby([who,"h"]).cumcount()<n]
    c=df.groupby([who,"h"]).size().unstack(); ok=c.index[(c>=n).all(axis=1)]
    m=df[df[who].isin(ok)].groupby([who,"h"])[val].mean().unstack()
    r=np.corrcoef(m[0],m[1])[0,1]; return f"{len(ok):4d} {r:+.3f}/{sb(r):+.3f}"
NOTE_WHIFF={"swinging_strike","swinging_strike_blocked","foul_tip"}
sw=d[d.description.isin(SWING_EVENTS)].assign(con=lambda x:(~x.description.isin(WHIFF_EVENTS)).astype(float))
swn=d[d.bat_speed.notna()].assign(con=lambda x:(~x.description.isin(NOTE_WHIFF)).astype(float))
tr=d[d.bat_speed.notna()]
bbe=d[d.bb_type.notna()&d.launch_speed.notna()].assign(brl=lambda x:(x.launch_speed_angle==6).astype(float))
print("floor 150/half swings, 50/half BBE  (printed: tilt .992 len .988 AA .975 BS .974 con .857 EV .794 brl .766 xw .675)")
for lab,df,v,n in [("tilt",tr,"swing_path_tilt",150),("swing length",tr,"swing_length",150),("attack angle",tr,"attack_angle",150),
   ("bat speed",tr,"bat_speed",150),("contact",sw,"con",150),("contact(note)",swn,"con",150),("exit velo",bbe,"launch_speed",50),("barrel",bbe,"brl",50),
   ("xwOBAcon",bbe,"estimated_woba_using_speedangle",50)]:
    print(f"  {lab:14s} {sh(df,'batter',v,n)}")
print("first 50/half (printed AA .861 BS .854 con .530 brl .444 xw .399)")
for lab,df,v in [("attack angle",tr,"attack_angle"),("bat speed",tr,"bat_speed"),("contact",sw,"con"),("barrel",bbe,"brl"),("xwOBAcon",bbe,"estimated_woba_using_speedangle")]:
    print(f"  {lab:14s} {sh(df,'batter',v,50,True)}")
print("first N/half bat/barrel (printed 10: .583/.190, 25: .776/.341, 100: .925/.664)")
for n in (10,25,100): print(f"  N={n:3d} bat {sh(tr,'batter','bat_speed',n,True)}  barrel {sh(bbe,'batter','brl',n,True)}")
print("barrel 50+ floor / cap50 / cap100 (printed .766 / .444 / .664)")
print("  ", sh(bbe,'batter','brl',50), sh(bbe,'batter','brl',50,True), sh(bbe,'batter','brl',100,True))
ap=d.assign(w=d.description.isin(WHIFF_EVENTS).astype(float))
print("all-pitch swstr, capped (printed .113/.234/.437):", [sh(ap,'pitcher','w',n,True) for n in (25,50,150)])
