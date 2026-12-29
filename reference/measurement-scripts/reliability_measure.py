"""Recover reliability-cluster figures from statcast_2025.parquet.

Use stored-order, alternating observations by player. Print the metric,
eligibility filter, and observed n for each split, distribution, or correlation.
Run with 'test' to use statcast_test.parquet.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, "baseball_construction")
from modules.pitch_aggregates import SWING_EVENTS, WHIFF_EVENTS, _FASTBALLS


X = "intercept_ball_minus_batter_pos_x_inches"
Y = "intercept_ball_minus_batter_pos_y_inches"
EST = "estimated_woba_using_speedangle"
TRACKING = ["bat_speed", "swing_length", "attack_angle", "swing_path_tilt"]
RAW = Path("baseball_construction/data/raw")


def halves(frame, key, floor, cap):
    ordinal = frame.groupby(key, sort=False).cumcount()
    count = frame.groupby(key, sort=False)[key].transform("size")
    keep = count.ge(2 * floor)
    if cap:
        keep &= ordinal.lt(2 * floor)
    return frame.loc[keep].assign(half=ordinal[keep] % 2)


def split(frame, key, metric, floor, cap=True, stat="mean"):
    sliced = halves(frame[[key, metric]].dropna(), key, floor, cap)
    stats = sliced.groupby([key, "half"])[metric].agg(stat).unstack()
    if stats.empty:
        return 0, float("nan")
    stats = stats.dropna()
    return len(stats), stats[0].corr(stats[1])


def show_split(label, frame, key, metric, floors, cap=True, stat="mean"):
    for floor in floors:
        n, r = split(frame, key, metric, floor, cap, stat)
        print(label, floor, "cap" if cap else "floor", "n", n,
              f"r={r:+.6f} SB={2*r/(1+r):+.6f} k={floor*(1-r)/r:.6f}" if r else r)


def partial(frame, a, b, control):
    c = frame[[a, b, control]].dropna().corr()
    r1, r2 = c.loc[a, control], c.loc[b, control]
    return (c.loc[a, b] - r1 * r2) / np.sqrt((1 - r1**2) * (1 - r2**2))


def spread(label, frame, metric):
    means = frame.groupby("batter")[metric].agg(["mean", "std", "count"])
    per = means.dropna()
    print(label, metric, "batters", len(per), "rows", per["count"].sum(),
          f"between SD={per['mean'].std():.6f} mean within SD={per['std'].mean():.6f}",
          f"RMS within SD={np.sqrt(per['std'].pow(2).mean()):.6f}",
          f"between all {means['mean'].count()} SD={means['mean'].std():.6f}",
          f"all {int(means['count'].sum())} rows pooled SD={frame[metric].std():.6f}")


def main():
    suffix = "test" if "test" in sys.argv else "2025"
    cols = ["batter", "pitcher", "pitch_type", "description", "game_date", "events",
            "release_speed", "release_extension", "launch_speed", "bb_type", "game_pk",
            "at_bat_number", "pitch_number",
            "launch_speed_angle", EST, "woba_value", "woba_denom", "delta_run_exp",
            "miss_distance", X, Y, *TRACKING]
    d = pd.read_parquet(RAW / f"statcast_{suffix}.parquet", columns=cols)
    print(f"statcast_{suffix}.parquet", len(d), "pitch rows")
    d["whiff"] = d.description.isin(WHIFF_EVENTS)
    d["legacy_whiff"] = d.description.isin(
        WHIFF_EVENTS - {"bunt_foul_tip", "missed_bunt"}
    )
    d["contact"] = ~d.whiff
    d["legacy_contact"] = ~d.legacy_whiff
    d["barrel"] = d.launch_speed_angle.eq(6)
    d["xnum"] = d[EST].fillna(d.woba_value).fillna(0)
    d["bunt"] = d.description.str.contains("bunt", na=False)
    pitches = d[d.pitch_type.notna()]
    swing = d[d.description.isin(SWING_EVENTS)]
    tracked = d.dropna(subset=["bat_speed"])
    whiffs = swing[swing.whiff]
    fb = d[d.pitch_type.isin(_FASTBALLS)]
    bb = d[d.bb_type.notna() & d.launch_speed.notna()]
    floors = (25, 50, 150)

    for label, frame, metric in [
        ("fastball velocity (FF/SI/FT)", fb, "release_speed"),
        ("extension (all pitches)", d, "release_extension"),
        ("extension (fastballs)", fb, "release_extension"),
        ("SwStr (all pitches)", d, "whiff"),
        ("SwStr (typed pitches)", pitches, "whiff"),
        ("SwStr (legacy whiffs)", d, "legacy_whiff"),
    ]:
        show_split(label, frame, "pitcher", metric, floors)

    for label, frame in [("canonical swings", swing), ("tracked swings", tracked),
                         ("canonical swings with both intercepts", swing.dropna(subset=[X, Y]))]:
        for metric in (X, Y, "whiff", "legacy_whiff"):
            show_split(label, frame, "batter", metric, floors)
        for metric in ("contact", "legacy_contact"):
            show_split(label, frame, "batter", metric, [150], cap=False)

    for metric in (X, Y):
        show_split("intercept spread capped", swing, "batter", metric, [150], stat="std")
        show_split("intercept spread uncapped", swing, "batter", metric, [150], False, "std")
    show_split("miss_distance on whiffs", whiffs, "batter", "miss_distance", [25, 50])
    show_split("miss_distance on whiffs", whiffs, "batter", "miss_distance", [25, 50], False)
    show_split("bat speed", tracked, "batter", "bat_speed", floors)
    show_split("barrels among BBE", bb, "batter", "barrel", [100])
    for metric in TRACKING:
        show_split("tracked full halves", tracked, "batter", metric, [150], False)

    for label, frame in [
        ("whiff", whiffs),
        ("foul", swing[~swing.whiff & swing.description.ne("hit_into_play")]),
        ("BIP", swing[swing.description.eq("hit_into_play")]),
        ("non-swing", d[~d.description.isin(SWING_EVENTS)]),
    ]:
        print(label, "all rows", len(frame))
        print(frame[[X, Y, "miss_distance"]].agg(["count", "mean", "min", "median", "max"]).to_string())
        print("p95", frame.miss_distance.quantile(.95))
    for desc, frame in d.groupby("description"):
        print("coverage", desc, len(frame), frame.bat_speed.count(), frame[Y].count())
    for label, frame in [
        ("whiff", whiffs),
        ("canonical contact excluding classified BBE", swing[~swing.whiff & ~swing.index.isin(bb.index)]),
        ("classified BBE", bb),
    ]:
        print("population", label, len(frame),
              "coverage", frame[Y].notna().mean(), frame.bat_speed.notna().mean())
        print(frame[[X, Y]].agg(["count", "median", "mean"]).to_string())
    terminal = d.events.notna()
    print("swings per terminal PA", len(swing), terminal.sum(), len(swing) / terminal.sum())
    print("attack angle coverage on whiffs", whiffs.attack_angle.count(), len(whiffs))
    print("all tracked coverage", len(tracked), len(d.dropna(subset=TRACKING)),
          "untracked whiffs", len(whiffs[whiffs.bat_speed.isna()]),
          "tracked whiffs", tracked.whiff.sum())
    for r_target in (0.390192, 0.548392, 0.757048):
        cap = 1
        common = swing.dropna(subset=[Y])
        while cap <= 40:
            n, r = split(common, "batter", Y, cap, True)
            if r >= r_target:
                print("intercept crossover", r_target, cap, n, r)
                break
            cap += 1

    for label, frame in [("canonical swings", swing),
                         ("complete intercepts", swing.dropna(subset=[X, Y])),
                         ("tracked swings", tracked)]:
        ct = frame.groupby("batter").size()
        for floor in (0, 50, 100, 150, 200, 300):
            eligible = frame[frame.batter.isin(ct[ct.ge(floor)].index)]
            for metric in ((X, Y, "whiff") if label != "tracked swings" else TRACKING):
                spread(f"{label} >= {floor}", eligible, metric)

    pa = d[d.woba_denom.eq(1)]
    print("league xwOBA", len(pa), pa.batter.nunique(), pa.xnum.mean())
    outcome_halves = halves(swing, "batter", 150, False)
    outcome_halves = outcome_halves[outcome_halves.index.isin(bb.index)]
    outcomes = outcome_halves.groupby(["batter", "half"])[["launch_speed", "barrel", EST]].mean()
    for metric in outcomes:
        w = outcomes[metric].unstack().dropna()
        if len(w):
            print("outcome among BBE within uncapped canonical-swing splits",
                  metric, len(w), w[0].corr(w[1]))
    show_split("xwOBA/PA, eligible denominator", pa, "batter", "xnum", [100, 200], False)
    show_split("xwOBA/PA, eligible denominator", pa, "batter", "xnum", [100, 200])
    results = d[d.events.notna()]
    for label, eligible in [("all terminal events", results), ("non-null woba_denom", d[d.woba_denom.notna()])]:
        for floor in (100, 200):
            h = halves(eligible, "batter", floor, False)
            h = h.groupby(["batter", "half"])[["xnum", "woba_denom"]].sum()
            wide = h.xnum.div(h.woba_denom.replace(0, np.nan)).unstack().dropna()
            if not wide.empty:
                print("xwOBA/PA", label, floor, len(wide), wide[0].corr(wide[1]))

    # Inspect alternate orderings for provenance without changing the primary stored-order split.
    asc = ["game_date", "game_pk", "at_bat_number", "pitch_number"]
    for name, sort in (("ascending chronological", True), ("reverse chronology", False)):
        show_split(name + " bat speed", tracked.sort_values(asc, ascending=sort),
                   "batter", "bat_speed", [25, 50, 150])
        show_split(name + " legacy contact", tracked.sort_values(asc, ascending=sort),
                   "batter", "legacy_contact", [150], False)
        for metric in (Y, "whiff"):
            show_split(name + " common swings", swing.dropna(subset=[Y]).sort_values(asc, ascending=sort),
                       "batter", metric, [25, 50, 150])
        show_split(name + " miss", whiffs.sort_values(asc, ascending=sort),
                   "batter", "miss_distance", [25, 50])
        show_split(name + " SwStr", d.sort_values(asc, ascending=sort),
                   "pitcher", "whiff", [25, 50, 150])

    chronological = d.sort_values(asc)
    for name, ordered in [("reversed stored", d.iloc[::-1]), ("date only", d.sort_values("game_date", kind="stable")),
                          ("chronological", chronological)]:
        keep_swing = ordered[ordered.description.isin(SWING_EVENTS)]
        keep_track = ordered.dropna(subset=["bat_speed"])
        print("ordering probe", name)
        for f, col, floors, cap, stat in [
            (keep_swing, "whiff", [25, 50, 150], True, "mean"),
            (keep_swing.dropna(subset=[Y]), "whiff", [25, 50, 150], True, "mean"),
            (keep_swing, Y, [25, 50, 150], True, "mean"),
            (keep_track, "bat_speed", [25, 50, 150], True, "mean"),
            (keep_track, "legacy_contact", [150], False, "mean"),
            (keep_swing, Y, [150], True, "std"),
            (ordered[ordered.whiff], "miss_distance", [25, 50], True, "mean"),
            (ordered[ordered.woba_denom.eq(1)], "xnum", [100, 200], False, "mean"),
        ]:
            show_split(f"probe {col}", f, "batter", col, floors, cap, stat)
        for pa_label, f in [("ends", ordered[ordered.events.notna()]),
                            ("nonnull den", ordered[ordered.woba_denom.notna()])]:
            for floor in (100, 200):
                part = halves(f[["batter", "xnum", "woba_denom"]], "batter", floor, False)
                h = part.groupby(["batter", "half"])[["xnum", "woba_denom"]].sum()
                w = h.xnum.div(h.woba_denom.replace(0, np.nan)).unstack().dropna()
                if len(w):
                    print("probe", pa_label, floor, len(w), w[0].corr(w[1]))

    bat = pd.read_csv("baseball_construction/data/era/fg_batting_2025.csv",
                      usecols=["Name", "key_mlbam", "bat_speed", "competitive_runs"])
    names = ["Victor Scott II", "Jonatan Clase", "David Hamilton", "Michael A. Taylor",
             "Giancarlo Stanton", "Aaron Judge", "Juan Soto", "Luis Arraez"]
    player = tracked.groupby("batter").bat_speed.agg(["mean", "size"])
    for row in bat[bat.Name.isin(names)].itertuples(index=False):
        if row.key_mlbam in player.index:
            print("leaderboard pitch-file", row.Name, player.loc[row.key_mlbam].to_dict(),
                  "era-cache fields", row.bat_speed, row.competitive_runs)

    analysis(d, swing, tracked, fb, bb, pa)


def analysis(d, swing, tracked, fb, bb, pa):
    by = "batter"
    bat = tracked.groupby(by).agg(speed=("bat_speed", "mean"), track=("bat_speed", "size"),
                                  length=("swing_length", "mean"), angle=("attack_angle", "mean"),
                                  contact=("contact", "mean"), legacy=("legacy_contact", "mean"),
                                  swing_rv=("delta_run_exp", "mean"))
    bat = bat.join(swing.groupby(by).agg(swings=("contact", "size"), all_contact=("contact", "mean"),
                                         xsd=(X, "std"), ysd=(Y, "std")))
    bat = bat.join(bb.groupby(by).agg(bbe=("barrel", "size"), barrel=("barrel", "mean"),
                                      xcon=(EST, "mean")))
    bat = bat.join(swing.dropna(subset=[Y]).groupby(by).contact.mean().rename("depth_contact"))
    bat = bat.join(pa.groupby(by).agg(pa=("xnum", "size"), xpa=("xnum", "mean"),
                                      k=("events", lambda v: v.eq("strikeout").mean()),
                                      walk=("events", lambda v: v.eq("walk").mean())))
    terminal = d[d.events.notna()]
    bat = bat.join(terminal.groupby(by).agg(total_pa=("events", "size"),
                                          strikeouts=("events", lambda v: v.str.startswith("strikeout").sum()),
                                          walks=("events", lambda v: v.isin(["walk", "intent_walk"]).sum())))

    for count in ("track", "swings"):
        for floor, bbe_floor in ((150, 0), (150, 50), (300, 0), (300, 50)):
            b = bat[bat[count].ge(floor) & bat.bbe.ge(bbe_floor)]
            print(f"batter correlations {count}>={floor} and BBE>={bbe_floor} n={len(b)}")
            for a in ("xsd", "ysd", "length", "angle"):
                for c in ("contact", "legacy", "all_contact", "depth_contact"):
                    print(a, c, b[a].corr(b[c]), "residual/ xcon controlling contact",
                          partial(b, a, "xcon", c), "residual/contact controlling speed",
                          partial(b, a, c, "speed"))
                print(a, "barrel", b[a].corr(b.barrel), "residual/barrel controlling speed",
                      partial(b, a, "barrel", "speed"), "corr/speed", b[a].corr(b.speed))

    for b in (bat[bat.swings.ge(150) & bat.bbe.ge(50)],
              bat[bat.swings.ge(150) & bat.bbe.ge(50) & bat.pa.ge(100)]):
        if b.empty:
            continue
        columns = ["speed", "contact", "legacy", "all_contact", "barrel", "xcon", "xpa", "k", "walk"]
        print("frontier", len(b), "deciles, unweighted hitter means")
        print(b.groupby(pd.qcut(b.speed, 10), observed=True)[columns].agg("mean").to_string())
        print("decile counts", pd.qcut(b.speed, 10).value_counts(sort=False).tolist())
        print("mean per-PA xwOBA", b.xpa.mean(), "PA-weighted xwOBA", np.average(b.xpa, weights=b.pa))
        quadrant = b.speed.ge(b.speed.median()).astype(int) * 2 + b.all_contact.ge(b.all_contact.median()).astype(int)
        print("quadrants", b.groupby(quadrant).xcon.agg(["size", "mean"]).to_string())
        print("one-mph bands (floor)")
        print(b.groupby(b.speed.astype(int)).agg(n=("speed", "size"), xpa=("xpa", "mean"),
                                                 k=("k", "mean")).tail(8))
        if b.pa.ge(100).all():
            print("frontier partial", b.speed.corr(b.xpa), partial(b, "speed", "xpa", "all_contact"),
                  b.all_contact.corr(b.xpa), partial(b, "all_contact", "xpa", "speed"))
            for label, bins in (("deciles", pd.qcut(b.speed, 10)), ("mph bands", b.speed.astype(int)),
                                ("quadrants", quadrant)):
                print(label, "PA-weighted")
                for band, g in b.groupby(bins, observed=True):
                    print(band, len(g), *[np.average(g[c], weights=g.pa) for c in ["xpa", "k", "walk"]],
                          "xcon", g.xcon.mean(),
                          "K/terminal PA", g.strikeouts.sum() / g.total_pa.sum(),
                          "BB/terminal PA", g.walks.sum() / g.total_pa.sum())

    b = bat[bat.track.ge(300)]
    print("conditioning 300+ tracked swings", len(b), b.legacy.corr(b.swing_rv),
          b.speed.corr(b.legacy), b.speed.corr(b.swing_rv), ">=73mph", b.speed.ge(73).sum(),
          ">=73mph without bunts", (b.speed.ge(73) & b.index.isin(
              tracked[~tracked.bunt].groupby("batter").size().loc[lambda s: s.ge(300)].index)).sum())
    if len(b) >= 3:
        for name, band in b.groupby(pd.qcut(b.speed, 3), observed=True):
            print("speed tercile", name, len(band), band.legacy.corr(band.swing_rv))
        midpoint = b.speed.quantile(.9)
        print("top speed decile", midpoint, b.speed.ge(midpoint).sum(),
              ">=73mph mean RV/100", b.loc[b.speed.ge(73), "swing_rv"].mean() * 100)

    v = fb.groupby("pitcher").release_speed.agg(["count", "mean"]).rename(columns={"mean": "velo"})
    p = d.groupby("pitcher").whiff.agg(["mean", "size"]).join(v)
    p = p[p["count"].ge(150) & p["size"].ge(300)]
    rr = p["mean"].corr(p.velo)
    print("pitch conditioning >=150 FF/SI/FT, >=300 pitches", len(p), rr**2, np.sqrt(1-rr**2))
    for metric in ("legacy_whiff", "whiff"):
        whiff = d.groupby("pitcher")[metric].mean().reindex(p.index)
        r = whiff.corr(p.velo)
        print("pitch conditioning variant", metric, len(p), r**2, np.sqrt(1-r**2))

    if v.empty:
        return
    velocity_gap(d, tracked, swing, v, b.index)


def velocity_gap(d, tracked, swing, v, eligible):
    for min_fb in (1, 50, 100, 150):
        velocity = v[v["count"].ge(min_fb)].velo
        if len(velocity) < 3:
            continue
        tier = pd.qcut(velocity, 3, labels=["soft", "mid", "hard"])
        for label, frame, floor in (("tracked swings", tracked, 150), ("canonical swings", swing, 150),
                                    ("all wOBA PAs", d[d.woba_denom.eq(1)], 150),
                                    ("all pitches", d, 300)):
            h = halves(frame[["batter", "pitcher", "woba_value", "woba_denom"]], "batter", floor, False)
            h = h.assign(tier=h.pitcher.map(tier)).dropna(subset=["tier"])
            cell = h.groupby(["batter", "half", "tier"], observed=True)[["woba_value", "woba_denom"]].sum()
            if cell.empty:
                continue
            rates = cell.woba_value.div(cell.woba_denom.replace(0, np.nan)).unstack()
            if {"soft", "hard"} <= set(rates):
                gap = (rates.hard - rates.soft).unstack().dropna()
                r = gap[0].corr(gap[1])
                print("velocity gap", min_fb, label, floor, len(gap), r, 2*r/(1+r))

        end = d[d.batter.isin(eligible) & d.woba_denom.eq(1)].copy()
        contacts = tracked[tracked.batter.isin(eligible)].groupby("batter").legacy_contact.mean()
        if len(contacts) >= 3:
            end["contact"] = end.batter.map(pd.qcut(contacts, 3, labels=["low", "mid", "high"]))
            end["tier"] = end.pitcher.map(tier)
            sums = end.groupby(["contact", "tier"], observed=True)[["woba_value", "woba_denom"]].sum()
            print("conditioning PA cells", min_fb)
            print(sums.assign(woba=sums.woba_value / sums.woba_denom).to_string())


if __name__ == "__main__":
    main()
