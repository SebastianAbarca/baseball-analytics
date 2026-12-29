"""How closely does contact rate track batting average? 2025 regular season.
Contact = 1 - canonical whiffs / canonical swings (pitch_aggregates sets).
BA = hits / at-bats from Statcast `events` on the last pitch of each PA.
Also: strikeout rate and BABIP, to show which path the link runs through.
"""
import sys
import pandas as pd
from scipy.stats import pearsonr, spearmanr
sys.path.insert(0, "baseball_construction")
from modules.pitch_aggregates import SWING_EVENTS, WHIFF_EVENTS  # noqa: E402

df = pd.read_parquet("baseball_construction/data/raw/statcast_2025.parquet",
                     columns=["batter", "description", "events", "game_type"])
df = df[df["game_type"] == "R"]
sw = df.groupby("batter")["description"].agg(
    swings=lambda s: s.isin(SWING_EVENTS).sum(),
    whiffs=lambda s: s.isin(WHIFF_EVENTS).sum())
ev = df.dropna(subset=["events"])
HITS = {"single", "double", "triple", "home_run"}
NOT_AB = {"walk", "intent_walk", "hit_by_pitch", "sac_fly", "sac_bunt",
          "sac_fly_double_play", "sac_bunt_double_play", "catcher_interf",
          "truncated_pa"}
K = {"strikeout", "strikeout_double_play"}
g = ev.groupby("batter")["events"].agg(
    pa=lambda s: len(s),
    ab=lambda s: (~s.isin(NOT_AB)).sum(),
    h=lambda s: s.isin(HITS).sum(),
    hr=lambda s: (s == "home_run").sum(),
    k=lambda s: s.isin(K).sum(),
    sf=lambda s: s.isin({"sac_fly", "sac_fly_double_play"}).sum())
t = sw.join(g, how="inner")
t["contact"] = 1 - t["whiffs"] / t["swings"]
t["ba"] = t["h"] / t["ab"]
t["k_rate"] = t["k"] / t["pa"]
t["babip"] = (t["h"] - t["hr"]) / (t["ab"] - t["k"] - t["hr"] + t["sf"])
for floor in (100, 300, 502):
    s = t[t["pa"] >= floor]
    out = [f"PA>={floor}: n={len(s)}"]
    for a, b in (("contact", "ba"), ("contact", "k_rate"), ("k_rate", "ba"),
                 ("contact", "babip"), ("babip", "ba")):
        out.append(f"{a}~{b} r={pearsonr(s[a], s[b])[0]:+.6f} "
                   f"rho={spearmanr(s[a], s[b])[0]:+.6f}")
    print("\n  ".join(out))
