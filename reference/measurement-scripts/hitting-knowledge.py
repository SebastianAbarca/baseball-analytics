"""Reproduce measurements in the five hitting-knowledge notes.

Input: selected columns from statcast_2025.parquet (711,897 regular-season
pitches). Pass 'test' to exercise the calculations on statcast_test.parquet.
Filters and sample sizes for each measure are printed beside its result.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, "baseball_construction")
from modules.pitch_aggregates import (
    SWING_EVENTS, WHIFF_EVENTS, _FASTBALLS, _contact_quality_flags,
)

season = "test" if "test" in sys.argv else "2025"
source = Path(f"baseball_construction/data/raw/statcast_{season}.parquet")
columns = """batter pitcher description events pitch_type release_speed bb_type
launch_speed launch_angle launch_speed_angle estimated_woba_using_speedangle
estimated_ba_using_speedangle woba_denom woba_value game_type bat_speed
attack_angle swing_length swing_path_tilt delta_run_exp inning_topbot
home_team away_team""".split()
p = pd.read_parquet(source, columns=columns)
p = p[p.game_type.eq("R")].copy()
print(source.name, len(p), "regular-season pitches")
swing = p.description.isin(SWING_EVENTS)
whiff = p.description.isin(WHIFF_EVENTS)
p["contact"] = ~whiff
p["barrel"] = p.launch_speed_angle.eq(6).fillna(False)
p["hard"] = p.launch_speed.ge(95)
p["hit"] = p.events.isin(["single", "double", "triple", "home_run"])
p["xbh"] = p.events.isin(["double", "triple", "home_run"])
p["k"] = p.events.isin(["strikeout", "strikeout_double_play"])
p["bb"] = p.events.isin(["walk", "intent_walk"])
_contact_quality_flags(p)
s = p[swing]
b = p[p._bbe]
track = s[s.bat_speed.notna()]
terminal = p[p.events.notna()]
pa = p[p._woba_den.gt(0)]
s_count = s.groupby("batter").size()
b_count = b.groupby("batter").size()
track_cols = ["bat_speed", "attack_angle", "swing_length", "swing_path_tilt"]

def split(rows, column, minimum, cap=False, eligible=None):
    rows = rows.dropna(subset=[column])
    if eligible is not None:
        rows = rows[rows.batter.isin(eligible)]
    seq = rows.groupby("batter").cumcount()
    if cap:
        rows = rows[seq.lt(2 * minimum)]
        seq = seq.loc[rows.index]
    halves = rows.groupby([rows.batter, seq % 2])[column].agg(["size", "mean"])
    counts = halves["size"].unstack()
    means = halves["mean"].unstack()
    if counts.shape[1] != 2:
        return 0, float("nan"), float("nan")
    means = means[counts.min(axis=1, skipna=False).ge(minimum)]
    r = means[0].corr(means[1]) if len(means) >= 2 else float("nan")
    return len(means), round(r, 6), round(2 * r / (1 + r), 6) if r != -1 else r

print("\nSplit halves in stored row order: n, Pearson, Spearman-Brown")
for col in track_cols:
    print(col, "tracked swings 150+", split(s, col, 150))
print("contact, canonical swings 150+", split(s, "contact", 150))
for col in ["launch_speed", "barrel", "estimated_woba_using_speedangle"]:
    print(col, "50+ BBE raw and with 300+ canonical swings season-wide",
          split(b, col, 50), split(b, col, 50, eligible=s_count[s_count.ge(300)].index))
for k in [10, 25, 50, 100]:
    print("first", k, "observations per half",
          {col: split(rows, col, k, cap=True) for rows, col in [
              (s, "bat_speed"), (s, "attack_angle"), (s, "contact"),
              (b, "barrel"), (b, "estimated_woba_using_speedangle")]})
print("xwOBA/PA, 200+ wOBA-counting PA per half", split(pa, "_woba_num", 200))
seq = terminal.groupby("batter").cumcount()
terminal_halves = terminal.groupby([terminal.batter, seq % 2])[["_woba_num", "_woba_den"]].sum()
ratio = terminal_halves["_woba_num"].div(terminal_halves["_woba_den"]).unstack()
keep = terminal_halves["_woba_den"].unstack().min(axis=1, skipna=False).ge(200)
if ratio.shape[1] == 2:
    print("xwOBA/PA, split terminal rows then require 200+ counting PA each",
          keep.sum(), ratio.loc[keep, 0].corr(ratio.loc[keep, 1]))
    keep = terminal.groupby([terminal.batter, seq % 2]).size().unstack().min(axis=1, skipna=False).ge(200)
    print("xwOBA/PA, split terminal rows then require 200+ terminal rows each",
          keep.sum(), ratio.loc[keep, 0].corr(ratio.loc[keep, 1]))

print("\nTracking, per-swing denominators")
for label, rows in [("whiffs", p[whiff]), ("foul/other", s[~whiff.loc[s.index] & ~s._bbe]),
                    ("BBE", b), ("all swings", s), ("takes", p[~swing])]:
    print(label, len(rows), rows.attack_angle.count(), rows.attack_angle.notna().mean())
print("attack angle quantiles", track.attack_angle.quantile([.1, .5, .9]).tolist())
g = track.groupby("batter")[track_cols]
for threshold in [2, 50, 100, 150, 200, 300]:
    keep = g.size().ge(threshold)
    sd = g.std()[keep]
    print("SD", threshold, keep.sum(), g.size()[keep].sum(),
          "within mean", sd.mean().round(4).to_dict(),
          "within pooled", (sd.pow(2).mul(g.size()[keep] - 1, axis=0).sum()
                            / (g.size()[keep] - 1).sum()) ** .5,
          "between", g.mean()[keep].std().round(4).to_dict())
for label, rows in [("BBE", b), ("any EV", p[p.launch_speed.notna()]),
                    ("non-BBE with EV", p[p.launch_speed.notna() & ~p._bbe]),
                    ("foul codes with EV", p[p.launch_speed.notna() & p.description.str.contains("foul")])]:
    print("foul contamination", label, len(rows), rows.launch_speed.mean(),
          rows.hard.mean(), rows.barrel.mean())
print("damage bins", b.groupby(pd.Series("ordinary", index=b.index).mask(b.hard, "hard")
      .mask(b.barrel, "barrel")).estimated_woba_using_speedangle.agg(["size", "count", "mean"]))

h = s.groupby("batter").agg(swings=("contact", "size"), contact=("contact", "mean"),
    bat_speed=("bat_speed", "mean"), attack_angle=("attack_angle", "mean"),
    swing_length=("swing_length", "mean"), swing_path_tilt=("swing_path_tilt", "mean"),
    value=("delta_run_exp", "mean"), xbh=("xbh", "mean"))
h = h.join(b.groupby("batter").agg(bbe=("barrel", "size"), barrel=("barrel", "mean"),
    hard=("hard", "mean"), launch_speed=("launch_speed", "mean"),
    launch_angle=("launch_angle", "mean"), xcon=("estimated_woba_using_speedangle", "mean")))
total = p.groupby("batter")[["_woba_num", "_woba_den"]].sum()
h["woba_pa"] = total._woba_den
h["xpa"] = total._woba_num / total._woba_den
h = h.join(terminal.groupby("batter")[["k", "bb"]].mean())
q = h.query("swings >= 150 and bbe >= 50")
qpa = q[q.woba_pa.ge(100)]

def partial(r, x, y, z):
    return (r.loc[x, y] - r.loc[x, z]*r.loc[y, z]) / (
        (1 - r.loc[x, z]**2) * (1 - r.loc[y, z]**2)) ** .5

print("\nQualified cohorts")
for label, sample in [("150 canonical swings", h[h.swings.ge(150)]),
                      ("150 canonical swings + 50 BBE", q),
                      ("150 tracked swings + 50 BBE", q[q.index.isin(g.size()[g.size().ge(150)].index)]),
                      ("also 100 wOBA-denominator PA", qpa),
                      ("300 canonical swings", h[h.swings.ge(300)])]:
    r = sample.corr()
    print(label, len(sample), "attack vs launch/tilt", r.loc["attack_angle", ["launch_angle", "swing_path_tilt"]].tolist(),
          "speed vs contact/xbh", r.loc["bat_speed", ["contact", "xbh"]].tolist(),
          "contact vs per-PA", r.loc["contact", "xpa"], partial(r, "contact", "xpa", "bat_speed"),
          "speed vs per-PA", r.loc["bat_speed", "xpa"], partial(r, "bat_speed", "xpa", "contact"),
          "swing length raw/partial contact/barrel", [(
              r.loc["swing_length", other], partial(r, "swing_length", other, "bat_speed"))
              for other in ["contact", "barrel"]])
    if len(sample) >= 10 and label == "300 canonical swings":
        print("300+ swing bat-speed terciles", sample.groupby(pd.qcut(sample.bat_speed, 3), observed=True)
              .apply(lambda group: pd.Series({"n": len(group), "contact": group.contact.mean(),
                   "r": group.contact.corr(group.value)})),
              "pooled r", sample.contact.corr(sample.value))
    if len(sample) >= 10 and label in ("150 canonical swings + 50 BBE", "also 100 wOBA-denominator PA"):
        fields = ["bat_speed", "contact", "barrel", "hard", "xcon", "xpa", "k", "bb"]
        print("deciles", sample.groupby(pd.qcut(sample.bat_speed, 10, labels=False))[fields].agg(["size", "mean"]).round(4).to_string())
        print("quadrants", sample.groupby([sample.bat_speed.gt(q.bat_speed.median()),
              sample.contact.gt(q.contact.median())])[fields].agg(["size", "mean"]).round(4).to_string())

team = terminal.copy()
team["club"] = team.away_team.where(team.inning_topbot.eq("Top"), team.home_team)
team["obp_num"] = team.hit | team.bb | team.events.eq("hit_by_pitch")
team["obp_den"] = ~team.events.isin(["sac_bunt", "catcher_interf"])
team["ab"] = team._ab
team["bases"] = team.events.map({"single": 1, "double": 2, "triple": 3, "home_run": 4}).fillna(0)
t = team.groupby("club").sum(numeric_only=True)
obp = t.obp_num / t.obp_den
print("\nTeam OBP vs damage proxies", len(t), len(team),
      {label: round(obp.corr(rate), 6) for label, rate in {
          "ISO": (t.bases - t.hit) / t.ab, "SLG": t.bases / t.ab,
          "XBH/PA": t.xbh / t.obp_den, "XBH/AB": t.xbh / t.ab,
          "barrel/BBE": t.barrel / t._bbe, "hard-hit/BBE": t.hard / t._bbe,
      }.items()})

print("\nAdditional checks on shared cohorts")
r = q.corr()
print("476-hitter bat speed correlations", r.bat_speed.round(6).to_dict())
print("476-hitter attack correlations", {
    col: (float(r.loc["attack_angle", col]), float(partial(r, "attack_angle", col, "bat_speed")))
    for col in ["barrel", "contact", "xcon"]})
if len(q):
    angle_bands = pd.cut(q.attack_angle, [-float("inf"), 2, 6, 10, 14, float("inf")])
    print(q.groupby(angle_bands, observed=True)[["attack_angle", "contact", "barrel", "xcon"]]
          .agg(["size", "mean"]).round(4).to_string())
    print("lowest attack angles", q.nsmallest(5, "attack_angle").attack_angle)
    print("between all tracked hitters", len(g.size()), g.mean().std().round(5).to_dict(),
          "within mean based on 2+ tracked swings", g.size().ge(2).sum())
    for label, sample in [("458-hitter quadrants", qpa),
                          ("458-hitter deciles", qpa)]:
        if sample.empty:
            continue
        groups = ([sample.bat_speed.gt(sample.bat_speed.median()),
                   sample.contact.gt(sample.contact.median())] if "quadrants" in label else
                  pd.qcut(sample.bat_speed, 10, labels=False))
        print(label, "sample-weighted xwOBA/K/BB and hitter means")
        for name, cell in sample.groupby(groups):
            counts = pa[pa.batter.isin(cell.index)]
            pooled_barrel = b.loc[b.batter.isin(cell.index), "barrel"].mean()
            print(name, len(cell), len(counts),
                  [round(float(v), 5) for v in
                   [p.loc[p.batter.isin(cell.index), "_woba_num"].sum() / len(counts),
                    terminal.loc[terminal.batter.isin(cell.index), "k"].mean(),
                    terminal.loc[terminal.batter.isin(cell.index), "bb"].mean(),
                    pooled_barrel, cell.xcon.mean(), cell.contact.mean()]])
    all_ev = p[p.launch_speed.notna()]
    print("all-EV rates with missing barrel classification counted as false",
          all_ev.barrel.fillna(False).mean(), all_ev.hard.mean())
    print("only previously eligible BBE counted as hits over any EV denominator",
          len(b), len(all_ev), b.barrel.sum() / len(all_ev), b.hard.sum() / len(all_ev))
    speeds = h[h.swings.ge(300)]
    print("value per 100 swings by speed decile")
    print(speeds.groupby(pd.qcut(speeds.bat_speed, 10, labels=False)).value
          .agg(["size", "mean"]).assign(mean=lambda df: df["mean"] * 100))
    print("Arráez on 300+ canonical swing filter", speeds.reindex([650333])[["swings", "contact", "bat_speed"]])

if season == "2025":
    import numpy as np

    # The original contact/velocity matchups supply neither qualification cut.
    # Screen common cutoffs, PA- and wOBA-denominator counts, and pitch definitions.
    matchups = terminal.groupby(["batter", "pitcher"]).agg(
        num=("woba_value", "sum"), den=("_woba_den", "sum"), pa=("events", "size")).reset_index()
    target = np.array([[.3379, .3154], [.3338, .3095], [.3221, .3206]])
    target_contact = np.array([.680, .747, .816])
    hitter_options = {}
    for statistic, count in [("swings", s_count), ("tracked swings", g.size()),
                             ("terminal PA", terminal.groupby("batter").size()),
                             ("wOBA PA", total._woba_den)]:
        for cutoff in [0, 50, 100, 150, 200, 250, 300, 350, 400, 450, 500]:
            sample = h.loc[h.index.intersection(count[count.ge(cutoff)].index)].dropna(subset=["contact"])
            key = tuple(sample.index)
            if key not in hitter_options:
                groups = pd.qcut(sample.contact, 3, labels=False)
                means = sample.groupby(groups).contact.mean().to_numpy()
                mapped = matchups.batter.map(groups).fillna(-1).to_numpy(dtype=int)
                hitter_options[key] = (statistic, cutoff, groups, means, mapped)
    candidates = []
    fast = p[p.pitch_type.isin(_FASTBALLS)]
    four = p[p.pitch_type.eq("FF")]
    speeds = [("all", p), ("fastball", fast), ("four-seam", four),
              ("fastball fallback to all", fast)]
    all_vel = p.groupby("pitcher").release_speed.agg(["mean", "count"])
    for label, pitches in speeds:
        velocity = pitches.groupby("pitcher").release_speed.agg(["mean", "count"])
        if "fallback" in label:
            velocity = velocity.reindex(all_vel.index).fillna(all_vel)
        for eligibility in ["velocity pitches", "all pitches", "terminal PA"]:
            ranked = velocity.copy()
            if eligibility == "all pitches":
                ranked["count"] = all_vel["count"]
            if eligibility == "terminal PA":
                ranked["count"] = terminal.groupby("pitcher").size()
            for cut in [0, 25, 50, 75, 100, 150, 200, 250, 300, 350, 400, 500, 750, 1000]:
                eligible = ranked[ranked["count"].ge(cut)].dropna(subset=["mean"])
                if len(eligible) < 3:
                    continue
                thirds = pd.qcut(eligible["mean"], 3, labels=False)
                pitcher_group = matchups.pitcher.map(thirds).fillna(-1).to_numpy(dtype=int)
                for hit_stat, hit_cut, groups, means, batter_group in hitter_options.values():
                    valid = (pitcher_group >= 0) & (batter_group >= 0)
                    cells = batter_group[valid] * 3 + pitcher_group[valid]
                    num, den, pas = [np.bincount(cells, weights=matchups[col].to_numpy()[valid],
                                                minlength=9).reshape(3, 3)
                                      for col in ["num", "den", "pa"]]
                    if np.any(den == 0):
                        continue
                    actual = num / den
                    error = np.abs(actual[:, [0, 2]] - target).sum()
                    error += np.abs(means - target_contact).sum()
                    error += min(abs(weights.min() - 11434) for weights in [den, pas, den[:, [0, 2]], pas[:, [0, 2]]]) / 100000
                    entry = (round(error, 6), hit_stat, hit_cut, len(groups), label, eligibility, cut,
                             len(eligible), means.round(4).tolist(), actual.round(5).tolist(),
                             den.astype(int).tolist(), pas.astype(int).tolist())
                    candidates.append(entry)
    print("\nBest contact/velocity cutoffs from grid, qualification/means/rates/wOBA counts/terminal counts")
    for result in sorted(candidates)[:5]:
        print(result)

if season == "2025":
    batting = pd.read_csv("baseball_construction/data/era/fg_batting_2025.csv",
                          usecols=["Name", "key_mlbam"])
    names = ["Giancarlo Stanton", "Luis Arraez", "Davis Schneider", "Kyle Isbel",
             "Vladimir Guerrero Jr.", "Juan Soto", "Corbin Carroll", "Ben Rice",
             "Yordan Alvarez", "Seiya Suzuki"]
    named = batting[batting.Name.isin(names)].drop_duplicates("key_mlbam").set_index("key_mlbam")
    print("\nNamed hitter measurements",
          named.join(h)[["Name", "swings", "bbe", "bat_speed", "contact",
                         "attack_angle", "barrel", "xcon"]].to_string(index=False))
    print("Arráez's tracked-only swing record",
          track.loc[track.batter.eq(650333), "contact"].agg(["size", "mean"]).to_dict())
    print("non-whiff, non-EV-qualified-BBE swings",
          len(s[~whiff.loc[s.index] & ~s._bbe]),
          s.loc[~whiff.loc[s.index] & ~s._bbe, "attack_angle"].count())
    print("all-contact subgroup rates on tracked swings with 300+ observations")
    hs = track.groupby("batter").agg(swings=("contact", "size"),
        contact=("contact", "mean"), bat_speed=("bat_speed", "mean"),
        value=("delta_run_exp", "mean"), xbh=("xbh", "mean"))
    for label, original in [("tracked contact/value", hs), ("canonical contact/value", h)]:
        subset = original.loc[hs[hs.swings.ge(300)].index]
        groups = subset.groupby(pd.qcut(subset.bat_speed, 3), observed=True)
        print(label, len(subset),
              subset[["contact", "bat_speed", "value", "xbh"]].corr().round(5).to_dict())
        print(groups.contact.agg(["size", "mean"]).to_string(),
              [cell.contact.corr(cell.value) for _, cell in groups])
    qterminal = terminal[terminal.batter.isin(qpa.index)]
    qcounts = pa[pa.batter.isin(qpa.index)]
    print("458 hitters pooled", len(qterminal), len(qcounts),
          qterminal._woba_num.sum() / len(qcounts), qterminal.loc[qterminal.woba_denom.notna(), "woba_value"].sum() / len(qcounts), qterminal.k.mean(),
          qterminal.bb.mean())
    cohorts = pd.qcut(qpa.bat_speed, 10, labels=False)
    print("458-hitter deciles pooled, with K and BB per terminal PA")
    for label, cell in qpa.groupby(cohorts):
        counting = qcounts[qcounts.batter.isin(cell.index)]
        endings = qterminal[qterminal.batter.isin(cell.index)]
        print(label + 1, len(cell), len(counting), len(endings),
              endings._woba_num.sum() / len(counting), endings.k.mean(), endings.bb.mean())
    print("league pooled", len(pa), pa._woba_num.mean(), pa.woba_value.mean(),
          terminal.k.mean(), terminal.bb.mean())
    wedge = b.launch_speed.ge(95) & b.launch_angle.between(8, 32)
    print("flat barrel rule", len(b), wedge.sum(), b.barrel.sum(), wedge.sum() / b.barrel.sum())
    arraez = pd.read_csv("baseball_construction/data/era/fg_batting_2023.csv",
                         usecols=["Name", "PA", "AB", "H", "AVG"]).query("Name == 'Luis Arraez'")
    print("Arraez 2023 season", arraez.to_string(index=False))


