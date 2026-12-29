"""velocity.py's physics and residual splits, re-run in chronological order:
rows sorted by game_date, game_pk, at_bat_number, pitch_number before the
within-pitcher alternation. Same helpers (split_means, split_reliability) as velocity.py."""
import sys
import numpy as np, pandas as pd
from velocity import split_means, split_reliability, SOURCE, PHYSICS, WHIFF_EVENTS, _FASTBALLS
cols=[*PHYSICS,"pitcher","pitch_type","description","game_type","game_date","game_pk","at_bat_number","pitch_number"]
p=pd.read_parquet(SOURCE,columns=list(dict.fromkeys(cols)))
p=p.loc[p.game_type.eq("R")].sort_values(["game_date","game_pk","at_bat_number","pitch_number"]).reset_index(drop=True)
p["whiff"]=p.description.isin(WHIFF_EVENTS)
fb=p.loc[p.pitch_type.isin(_FASTBALLS)&p.release_speed.notna()]
comp=fb.dropna(subset=["release_extension"])
sizes=[25,50,150]
print("Physics and fastball whiff splits on the same fastballs, chronological")
split_reliability(comp,"pitcher",["whiff","release_speed","release_extension","arm_angle"],sizes)
print("All-pitch whiff splits, chronological")
split_reliability(p,"pitcher",["whiff"],sizes)
slope=0.00429  # full-season slope printed in velocity.out / whiffs-above-velocity.md
for size in sizes:
    raw=split_means(p,"pitcher",["whiff"],size)["whiff"]
    speed=split_means(comp,"pitcher",["release_speed"],size)["release_speed"]
    idx=raw.index.intersection(speed.index); raw=raw.loc[idx]; speed=speed.loc[idx]
    res=raw-slope*speed
    print(size,"per half, n pitchers",len(idx),"r raw/residual",round(raw[0].corr(raw[1]),3),round(res[0].corr(res[1]),3))
