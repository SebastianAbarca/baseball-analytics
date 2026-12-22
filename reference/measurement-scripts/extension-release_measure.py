"""Measure release geometry and mechanics tags using Statcast parquet.

Default input is the 2025 regular-season file (711,897 pitches). Pass the test
parquet as the first argument for development. Pitcher comparisons normally use
the 544 pitchers with 150 measured fastballs and 300 total pitches. Coverage,
split halves, tag pools, and each correlation print their own sample counts.
"""

from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "baseball_construction")
from modules.pitch_aggregates import CSW_EVENTS, SWING_EVENTS, WHIFF_EVENTS, _FASTBALLS


RAW = Path("baseball_construction/data/raw")
ORDER = ["game_date", "game_pk", "at_bat_number", "pitch_number"]
RELEASE = ["release_extension", "release_pos_x", "release_pos_y", "release_pos_z", "arm_angle"]
PHYSICS = ["release_extension", "release_pos_x", "release_pos_z", "arm_angle", "release_speed", "effective_speed"]


def coverage(pitches):
    print("\nCOVERAGE")
    fields = pitches[RELEASE]
    print(pd.DataFrame({"n": fields.count(), "%": fields.notna().mean() * 100,
                        "min": fields.min(), "median": fields.median(), "max": fields.max()}).to_string())
    paired = pitches.dropna(subset=["release_pos_y", "release_extension"])
    delta = paired.release_pos_y - (60.5 - paired.release_extension)
    exact_hundredths = (paired.release_pos_y * 100).round() + (paired.release_extension * 100).round() == 6050
    print("Y identity n paired, exact floating, exact hundredths, max abs difference",
          len(delta), delta.eq(0).sum(), exact_hundredths.sum(), delta.abs().max())
    print("Y identity abs difference <= .05 ft, Y only, extension only",
          delta.abs().round(8).le(.05).sum(), (pitches.release_pos_y.notna() & pitches.release_extension.isna()).sum(),
          (pitches.release_pos_y.isna() & pitches.release_extension.notna()).sum())
    print("Release X by hand\n", pitches.groupby("p_throws").release_pos_x.agg(["count", "mean"]).to_string())

    tracked = pitches.dropna(subset=["arm_angle"])
    sd = tracked.groupby("pitcher").arm_angle.std().dropna()
    print("Arm within-pitcher n tracked pitches, n pitchers, n SD, zero SD, min/median/mean/max SD",
          len(tracked), tracked.pitcher.nunique(), len(sd), sd.eq(0).sum(), sd.min(), sd.median(), sd.mean(), sd.max())
    games = tracked.groupby(["pitcher", "game_pk"]).arm_angle.agg(["size", "nunique"])
    for label, selection in [("all tracked", games), ("2+ tracked pitches", games.loc[games['size'].ge(2)])]:
        distinct = selection["nunique"]
        print("Arm distinct by pitcher-game", label, "n games/pitches; min/median/max distinct; exactly 1",
              len(selection), selection['size'].sum(), distinct.min(), distinct.median(), distinct.max(), distinct.eq(1).sum())


def split_reliability(rows, field, label, require_field=True):
    if require_field:
        rows = rows.dropna(subset=[field])
    rows = rows.sort_values(ORDER)
    order = rows.groupby("pitcher").cumcount()
    for size in (25, 50, 150):
        groups = rows.loc[order.lt(size * 2)].groupby(["pitcher", order.mod(2)])[field]
        means = groups.mean().loc[groups.size().eq(size)].unstack().dropna()
        r = means[0].corr(means[1]) if len(means) >= 2 else np.nan
        print(label, field, "per half", size, "n pitchers", len(means), "n pitches", len(means) * 2 * size,
              f"r {r:+.9f} SB {2 * r / (1 + r):+.9f}")


def mechanics_pool(pitches):
    # Mirror load_league_mechanics without importing its module or writing a cache.
    per = pitches.groupby(["pitcher", "p_throws"]).agg(
        n_pitches=("release_extension", "count"), arm_angle=("arm_angle", "mean"),
        extension=("release_extension", "mean"), rel_x=("release_pos_x", "mean"),
    )
    return per.loc[per.n_pitches.ge(150) & per.extension.notna()].copy()


def tag_rates(pool, cohort, label):
    extension_pct = pool.extension.rank(pct=True) * 100
    width_pct = pool.rel_x.abs().groupby("p_throws").rank(pct=True) * 100
    fired = pd.DataFrame({
        "deep extension": extension_pct.ge(90), "short extension": extension_pct.le(10),
        "over-the-top": pool.arm_angle.ge(55), "sidearm": pool.arm_angle.ge(10) & pool.arm_angle.lt(25),
        "submarine": pool.arm_angle.lt(10), "wide release": width_pct.ge(90),
    })
    selected = fired.loc[fired.index.get_level_values("pitcher").isin(cohort)].groupby("pitcher").any()
    print(label, "pool rows", len(pool), "pitchers", pool.index.get_level_values("pitcher").nunique(),
          "by hand", pool.groupby("p_throws").size().to_dict(), "n cohort ranked", len(selected),
          "cohort denominator", len(cohort))
    if len(cohort):
        print(pd.DataFrame({"firing n": selected.sum(), "firing %": selected.sum() / len(cohort) * 100}).to_string())


def correlate(frame, left, right, controls=(None,)):
    for control in controls:
        columns = [left, right] if control is None else [left, right, control]
        paired = frame[columns].dropna()
        if len(paired) < 2:
            print(left, right, "control", control, "n pitchers", len(paired), "r unavailable")
            continue
        corr = paired.corr()
        r = corr.at[left, right]
        if control is not None:
            a, b = corr.loc[[left, right], control]
            r = (r - a * b) / np.sqrt((1 - a**2) * (1 - b**2))
        print(left, right, "control", control, "n pitchers", len(paired), f"r {r:+.9f}")


def pitcher_relationships(all_cohort, fb_cohort, cohort):
    print("\nCOHORT MEANS n pitchers/pitches/fastballs", len(cohort), len(all_cohort), len(fb_cohort))
    if len(cohort) < 2:
        return
    by_fb = fb_cohort.groupby("pitcher")
    per = by_fb[PHYSICS].mean()
    per["abs_mean_release_x"] = per.release_pos_x.abs()
    per["swstr_all"] = all_cohort.groupby("pitcher").whiff.mean()
    per["fb_whiff_per_swing"] = by_fb.whiff.sum() / by_fb.swing.sum()
    per["fb_called_strike_per_pitch"] = by_fb.called.mean()
    for other in ("release_speed", "release_pos_z", "arm_angle"):
        correlate(per, "release_extension", other)

    paired_speeds = fb_cohort.dropna(subset=["effective_speed"])
    gap = (paired_speeds.effective_speed - paired_speeds.release_speed).groupby(paired_speeds.pitcher).mean()
    gap_data = per[["release_extension"]].join(gap.rename("speed_gap")).dropna()
    slope = np.polyfit(gap_data.release_extension, gap_data.speed_gap, 1)[0]
    print(f"Paired fastball speed gap slope {slope:+.9f} mph/ft on {len(gap_data)} pitchers, {len(paired_speeds)} speed pairs")
    correlate(gap_data, "release_extension", "speed_gap")

    # Reuse the prior raw all-pitch correlations and release-speed partial for extension.
    correlate(per, "release_extension", "swstr_all", ("effective_speed",))
    for outcome in ("fb_whiff_per_swing", "fb_called_strike_per_pitch"):
        correlate(per, "release_extension", outcome, (None, "release_speed", "effective_speed"))

    for other in ("release_pos_z", "abs_mean_release_x"):
        correlate(per, "arm_angle", other)
    # The reported raw arm-angle correlation is already in the prior audit.
    correlate(per, "arm_angle", "swstr_all", ("release_speed",))


def ff_break(fastballs, label):
    ff = fastballs.loc[fastballs.pitch_type.eq("FF")]
    counts = ff.groupby("pitcher").size()
    qualified = ff.loc[ff.pitcher.isin(counts.index[counts.ge(100)])]
    tracked = qualified.dropna(subset=["pfx_z", "arm_angle", "release_pos_z"])
    per = tracked.groupby("pitcher")[["pfx_z", "arm_angle", "release_pos_z"]].mean()
    per["ivb_in"] = 12 * per.pfx_z
    print(label, "100+ measured FF, n pitchers/FF/complete FF", len(per), len(qualified), len(tracked))
    for geometry in ("arm_angle", "release_pos_z"):
        correlate(per, "ivb_in", geometry)


def season_halves(all_cohort, fb_cohort):
    if all_cohort.empty:
        return
    cutoff = all_cohort.game_date.median().normalize()
    first_fb = fb_cohort.loc[fb_cohort.game_date.le(cutoff)].dropna(subset=["effective_speed"])
    second = all_cohort.loc[all_cohort.game_date.gt(cutoff)]
    first_speed = first_fb.groupby("pitcher")[["release_speed", "effective_speed"]].mean()
    joined = first_speed.join(second.groupby("pitcher").whiff.mean().rename("second_swstr"), how="inner")
    print("Season halves median date", cutoff.date(), "n cohort pitches", len(all_cohort),
          "n first/second all pitches", all_cohort.game_date.le(cutoff).sum(), len(second),
          "n matched pitchers, paired first FB, second all pitches", len(joined),
          first_fb.pitcher.isin(joined.index).sum(), second.pitcher.isin(joined.index).sum())
    r = joined[["release_speed", "effective_speed"]].corrwith(joined.second_swstr)
    print("First-half release/effective speed r, effective minus release", r.to_dict(), r.effective_speed - r.release_speed)


def main(source):
    columns = [*RELEASE, *ORDER, "pitcher", "pitch_type", "p_throws", "game_type",
               "description", "release_speed", "effective_speed", "pfx_z"]
    pitches = pd.read_parquet(source, columns=columns)
    pitches = pitches.loc[pitches.game_type.eq("R")].copy()
    pitches["game_date"] = pd.to_datetime(pitches.game_date)
    pitches["whiff"] = pitches.description.isin(WHIFF_EVENTS)
    pitches["swing"] = pitches.description.isin(SWING_EVENTS)
    pitches["called"] = pitches.description.isin(CSW_EVENTS - WHIFF_EVENTS)
    pitches["arm_side_x"] = pitches.release_pos_x * pitches.p_throws.map({"L": 1, "R": -1})
    fastballs = pitches.loc[pitches.pitch_type.isin(_FASTBALLS) & pitches.release_speed.notna()]
    eligible = pd.DataFrame({"n_fb": fastballs.groupby("pitcher").size(),
                             "n_all": pitches.groupby("pitcher").size()})
    cohort = eligible.index[eligible.n_fb.ge(150) & eligible.n_all.ge(300)]
    all_cohort = pitches.loc[pitches.pitcher.isin(cohort)]
    fb_cohort = fastballs.loc[fastballs.pitcher.isin(cohort)]
    print(source.name, "regular-season pitches", len(pitches), "pandas", pd.__version__)
    coverage(pitches)

    print("\nCHRONOLOGICAL SPLIT, odd/even per pitcher by", ORDER, "first N each")
    extension_fb = fastballs.dropna(subset=["release_extension"])
    for field in ("release_extension", "release_pos_z", "arm_side_x", "arm_angle"):
        split_reliability(fastballs, field, "fastballs with measured release speed")
    for field in ("release_speed", "whiff"):
        split_reliability(extension_fb, field, "fastballs with measured release speed and extension")
    split_reliability(extension_fb, "arm_angle", "prior fastball angle filter (skip null angle in capped halves)",
                      require_field=False)
    for field in ("release_extension", "whiff"):
        split_reliability(pitches, field, "all pitch types")

    print("\nTAG RATES")
    tag_rates(mechanics_pool(pitches), cohort, "Full local season ranks")
    tag_rates(mechanics_pool(all_cohort), cohort, "Cohort-only ranks")
    pitcher_relationships(all_cohort, fb_cohort, cohort)
    print("\nFOUR-SEAM BREAK")
    ff_break(fb_cohort, "Within the default cohort")
    ff_break(fastballs, "Full local season")
    print("\nSEASON HALVES")
    season_halves(all_cohort, fb_cohort)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else RAW / "statcast_2025.parquet")
