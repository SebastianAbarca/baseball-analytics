"""Recover velocity, swinging-strike, and zone samples from Statcast.

Input: baseball_construction/data/raw/statcast_2025.parquet, 711,897 regular-season
pitches. Pass statcast_test.parquet as the first argument for a development run.
Filters and n are printed for coverage, pitcher comparisons (normally 544
pitchers with 150 measured fastballs and 300 total pitches), capped odd/even
splits, and the comparison of zones on pitches with both definitions.
"""

from pathlib import Path
import sys

import numpy as np
import pandas as pd

from pitch_counts import BASE, PHYSICS, SOURCE

sys.path.insert(0, str(BASE))
from modules.pitch_aggregates import SWING_EVENTS, WHIFF_EVENTS, ZONE_HALF_WIDTH, _FASTBALLS


def split_means(rows, player, columns, size):
    index = rows.groupby(player).cumcount()
    subset = rows.loc[index.lt(2 * size)]
    groups = subset.groupby([player, index.mod(2)])
    stats = groups[columns].mean().loc[groups.size().eq(size)].unstack()
    return stats.dropna()


def split_reliability(rows, player, columns, sizes, cohorts=None):
    for size in sizes:
        both = split_means(rows, player, columns, size)
        if both.empty or 1 not in both.columns.get_level_values(1):
            continue
        if cohorts is not None:
            both = both.loc[both.index.isin(cohorts[size])]
        r = {col: float(both[col][0].corr(both[col][1])) for col in columns}
        k = {col: size * (1 / value - 1) for col, value in r.items() if value > 0}
        print(size, "per half, n players", len(both), "n rows", len(both) * 2 * size,
              "r", r, "k", k)


def pitch_checks(pitches, fastballs):
    print("Field coverage, n pitches", len(pitches), pitches[PHYSICS].count().to_dict(),
          (pitches[PHYSICS].notna().mean() * 100).to_dict())
    paired = pitches.dropna(subset=["release_speed", "effective_speed"])
    gap = paired.effective_speed - paired.release_speed
    print("Paired speeds, n pitches", len(paired), "gap mean, sd, quantiles, speed Pearson",
          gap.mean(), gap.std(), gap.quantile([.05, .95]).to_dict(),
          paired.effective_speed.corr(paired.release_speed),
          "extension complete n", paired.release_extension.count())

    pitch_groups = pitches.groupby("pitcher")
    fast_groups = fastballs.groupby("pitcher")
    per = fast_groups[PHYSICS].mean().assign(
        n_fb=fast_groups.size(), n_all=pitch_groups.size(),
        swstr=pitch_groups.whiff.mean(), all_speed=pitch_groups.release_speed.mean(),
        within_fb_sd=fast_groups.release_speed.std(),
    )
    eligible = per.loc[per.n_fb.ge(150) & per.n_all.ge(300)].copy()
    for label, scope in {
        "all pitches": pitches,
        "all pitches 300+": pitches.loc[pitches.pitcher.isin(pitch_groups.size().loc[lambda s: s.ge(300)].index)],
        "fastballs": fastballs,
        "all pitches among 544 cohort": pitches.loc[pitches.pitcher.isin(eligible.index)],
        "fastballs among 544 cohort": fastballs.loc[fastballs.pitcher.isin(eligible.index)],
    }.items():
        arm = scope.groupby("pitcher").arm_angle.mean().dropna()
        if arm.empty:
            continue
        print("Arm-angle ranges", label, "n pitchers", len(arm), "n valid pitches", scope.arm_angle.count(),
              "range and extremal pitchers", arm.min(), arm.max(), arm.idxmin(), arm.idxmax())

    if eligible.empty:
        return
    slope, intercept = np.polyfit(eligible.release_speed, eligible.swstr, 1)
    residual = eligible.swstr - (slope * eligible.release_speed + intercept)
    r = eligible.release_speed.corr(eligible.swstr)
    print("Fit n pitchers", len(eligible), "n fastballs", eligible.n_fb.sum(), "n pitches", eligible.n_all.sum(),
          "slope/intercept/r/R^2", slope, intercept, r, r**2,
          "speed min/max and implied points", eligible.release_speed.min(), eligible.release_speed.max(),
          100 * slope * eligible.release_speed.agg(lambda x: x.max() - x.min()),
          "unweighted/weighted/all MLB mean percent", 100 * eligible.swstr.mean(),
          100 * np.average(eligible.swstr, weights=eligible.n_all), 100 * pitches.whiff.mean(),
          "mean/median within-pitcher speed SD", eligible.within_fb_sd.mean(), eligible.within_fb_sd.median())
    print("Residual vs raw r, Spearman, shared top decile (average ranks)",
          residual.corr(eligible.swstr), residual.rank().corr(eligible.swstr.rank()),
          (residual.rank(pct=True).ge(.90) & eligible.swstr.rank(pct=True).ge(.90)).sum(),
          residual.rank(pct=True).ge(.90).sum(), eligible.swstr.rank(pct=True).ge(.90).sum())

    cutter_fastballs = pitches.loc[pitches.pitch_type.isin(_FASTBALLS | {"FC"})]
    cutter_speed = cutter_fastballs.groupby("pitcher").release_speed.mean().reindex(eligible.index)
    print("Rank comparisons on cohort, n pitchers", len(eligible))
    for label, alternative in [("all pitches", eligible.all_speed), ("fastballs plus FC", cutter_speed)]:
        delta = (eligible.release_speed.rank() - alternative.rank()).abs()
        print(label, "r/mean mph difference/mean abs rank move/max", eligible.release_speed.corr(alternative),
              (eligible.release_speed - alternative).mean(), delta.mean(), delta.max())
    eligible["gap"] = eligible.effective_speed - eligible.release_speed
    eligible["rank_move"] = eligible.effective_speed.rank() - eligible.release_speed.rank()
    print("Rank-move examples (largest on each side)")
    cols = [*PHYSICS, "gap", "rank_move", "n_fb", "n_all"]
    print(pd.concat([eligible.nlargest(5, "rank_move"), eligible.nsmallest(5, "rank_move")])[cols].to_string())
    return slope


def zone_checks(pitches):
    d = pitches.assign(
        grid=pitches.zone.between(1, 9),
        box=pitches.plate_x.abs().le(ZONE_HALF_WIDTH) & pitches.plate_z.between(pitches.sz_bot, pitches.sz_top),
        swing=pitches.description.isin(SWING_EVENTS),
    )
    has_grid = d.zone.notna()
    has_geometry = d[["plate_x", "plate_z", "sz_top", "sz_bot"]].notna().all(axis=1)
    print("Zone counts IDs", d.zone.value_counts(dropna=False).sort_index().to_dict())
    print("Zone null masks equal", has_grid.equals(has_geometry))
    d = d.loc[has_grid & has_geometry]
    print("Both definitions n pitches", len(d), "agree", d.grid.eq(d.box).sum(),
          "agreement", d.grid.eq(d.box).mean(), "grid share/box share/difference",
          d.grid.mean(), d.box.mean(), d.grid.mean() - d.box.mean())

    rates = {}
    eligible = {}
    for kind in ["grid", "box"]:
        by_side = d.groupby(["batter", kind]).swing.agg(["size", "mean"]).unstack()
        if True not in by_side["size"].columns or False not in by_side["size"].columns:
            return
        eligible[kind] = by_side["size"].ge(150).all(axis=1)
        rates[kind] = by_side["mean"].rename(columns={False: "chase", True: "zone swing"})
        rates[kind]["discrimination"] = rates[kind]["zone swing"] - rates[kind].chase
    for label, selected in [("grid minimum", eligible["grid"]), ("box minimum", eligible["box"]),
                            ("minimum under both", eligible["grid"] & eligible["box"])]:
        selected = selected.loc[selected].index
        print(label, "n batters", len(selected), "n pitches", d.batter.isin(selected).sum())
        if len(selected) < 2:
            continue
        grid = rates["grid"].loc[selected]
        box = rates["box"].loc[selected]
        print(pd.DataFrame({"r": grid.corrwith(box), "grid": grid.mean(), "box": box.mean(),
                            "diff": box.mean() - grid.mean()}).to_string())


def main(source):
    columns = [*PHYSICS, "pitcher", "pitch_type", "description", "batter", "bat_speed",
               "zone", "plate_x", "plate_z", "sz_top", "sz_bot", "game_type"]
    pitches = pd.read_parquet(source, columns=columns)
    pitches = pitches.loc[pitches.game_type.eq("R")].copy()
    pitches["whiff"] = pitches.description.isin(WHIFF_EVENTS)
    pitches["strict_swstr"] = pitches.description.isin({"swinging_strike", "swinging_strike_blocked"})
    fastballs = pitches.loc[pitches.pitch_type.isin(_FASTBALLS) & pitches.release_speed.notna()]
    print(source.name, "regular-season pitch rows", len(pitches))
    slope = pitch_checks(pitches, fastballs)
    sizes = [25, 50, 150]
    comparable = fastballs.dropna(subset=["release_extension"])
    fastball_counts = comparable.groupby("pitcher").size()
    cohorts = {size: fastball_counts.loc[fastball_counts.ge(2 * size)].index for size in sizes}
    print("Whiff splits: all pitches, stored row order")
    split_reliability(pitches, "pitcher", ["whiff", "strict_swstr"], sizes)
    print("Whiff splits: all pitches with recorded speed, stored row order")
    split_reliability(pitches.dropna(subset=["release_speed"]), "pitcher", ["whiff", "strict_swstr"], sizes)
    print("Whiff splits: all pitches, with matched fastball pitcher cohorts")
    split_reliability(pitches, "pitcher", ["whiff", "strict_swstr"], sizes, cohorts)
    print("Whiff and physics splits on the same fastballs")
    split_reliability(comparable, "pitcher", ["whiff", "release_speed", "release_extension", "arm_angle"], sizes)
    if slope is not None:
        print("All-pitch whiff residual split; half-specific fastball velocity and full-season slope")
        for size in sizes:
            raw = split_means(pitches, "pitcher", ["whiff"], size)["whiff"]
            speed = split_means(comparable, "pitcher", ["release_speed"], size)["release_speed"]
            raw = raw.loc[speed.index]
            residual = raw - slope * speed
            print(size, "per half, n pitchers", len(raw), "r raw/residual",
                  raw[0].corr(raw[1]), residual[0].corr(residual[1]))
    print("Whiff splits: swinging_strike alone, fastballs then all pitches")
    for selection in [comparable, pitches]:
        split_reliability(selection.assign(only_swstr=selection.description.eq("swinging_strike")),
                          "pitcher", ["only_swstr"], sizes)
    print("Bat-speed k: swings with tracked bat speed, stored row order")
    split_reliability(pitches.loc[pitches.description.isin(SWING_EVENTS) & pitches.bat_speed.notna()],
                      "batter", ["bat_speed"], sizes)
    zone_checks(pitches)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else SOURCE)
