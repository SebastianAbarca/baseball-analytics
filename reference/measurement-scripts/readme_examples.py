"""Real tag evidence for README examples, from the app's own code.

The gates behind power bat / plus power / walk machine / patient / free
swinger / high-K / rarely strikes out read talent.player_talent()'s
within-season percentiles first (hitter_traits.py:232). Those are computed
from the frozen per-season counts in data/era/talent_counts_*.csv, so this
calls talent.player_talent(season, "H") with counts_path pointed at data/era
(read-only), then hitter_traits.build_hitter_traits() with only those
inputs. Tags needing other inputs (spray, speed, defence ...) cannot fire
here, so the output is a subset of the profile's tags, never a superset.
"""
import sys
from pathlib import Path
import pandas as pd

ROOT = Path("baseball_construction")
sys.path.insert(0, str(ROOT / "modules"))
import talent  # noqa: E402
from hitter_traits import build_hitter_traits  # noqa: E402

ERA = ROOT / "data" / "era"
talent.counts_path = lambda s: ERA / f"talent_counts_{s}.csv"

names = {}
for s in range(2015, 2027):
    f = ERA / f"fg_batting_{s}.csv"
    if f.exists():
        d = pd.read_csv(f, usecols=["Name", "key_mlbam"], low_memory=False)
        names.update({int(k): n for k, n in zip(d.key_mlbam, d.Name) if k == k})

want = {int(a) for a in sys.argv[2:]} if len(sys.argv) > 2 else None
season = int(sys.argv[1])
counts = pd.read_csv(ERA / f"talent_counts_{season}.csv")
pa = dict(zip(counts[counts.side == "H"].player, counts[counts.side == "H"].pa))
tal = talent.player_talent(season, "H")
rows = []
for pid, t in tal.items():
    if want and pid not in want:
        continue
    traits, _ = build_hitter_traits(metrics={}, pa=int(pa.get(pid, 0)),
                                    talent_metrics=t["talent"],
                                    talent_season_metrics=t["talent_season"])
    rows.append((pid, names.get(pid, "?"), int(pa.get(pid, 0)), traits))
for pid, name, n, traits in sorted(rows, key=lambda r: -r[2]):
    if want or len(traits) >= 3:
        print(f"{name} ({pid}) {season} PA={n}")
        for t in traits:
            print(f"  {t['tag']:<18} {t.get('evidence') or t.get('earned') or t}")
