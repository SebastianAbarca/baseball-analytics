# Measures 2025 Statcast pitch counts, swing tracking, and extension statistics.
# Input: baseball_construction/data/raw/statcast_2025.parquet (n=711,897 rows).
# Filters: all rows for coverage, game-type splits for season counts, and
# documented fastball/pitch thresholds for pitcher statistics (prints each n).
import ast
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "baseball_construction"
SOURCE = BASE / "data/raw/statcast_2025.parquet"
TRACKING = ["bat_speed", "swing_length", "attack_angle", "attack_direction", "swing_path_tilt"]
PHYSICS = ["release_speed", "effective_speed", "release_extension", "arm_angle"]
PITCH_KEYS = ["game_pk", "at_bat_number", "pitch_number"]


def code_sets(file, names):
    tree = ast.parse((BASE / "modules" / file).read_text(encoding="utf-8"))
    values = {}
    for node in tree.body:
        if isinstance(node, ast.AnnAssign) and getattr(node.target, "id", None) in names:
            values[node.target.id] = ast.literal_eval(node.value.args[0])
    assert values.keys() == set(names)
    return values


def pitcher_stats(scope, pitches, fastballs):
    fast_groups = fastballs.groupby("pitcher")
    means = fast_groups[PHYSICS].mean()
    means["n_fb"] = fast_groups.size()
    means["n_all"] = pitches.groupby("pitcher").size()
    eligible = means.loc[means.n_fb.ge(150)].copy()
    eligible["gap"] = eligible.effective_speed - eligible.release_speed
    print(scope, "pitches/fb/pitchers", len(pitches), len(fastballs), len(eligible))
    gap_stats("150+ fastballs", eligible)
    gap_stats("150+ fastballs, 300+ pitches", eligible.loc[eligible.n_all.ge(300)])
    common = fastballs.dropna(subset=["effective_speed"])
    common_means = common.groupby("pitcher")[PHYSICS].mean()
    common_means["n_fb"] = common.groupby("pitcher").size()
    common_means["n_all"] = means.n_all
    common_means["gap"] = common_means.effective_speed - common_means.release_speed
    gap_stats("paired pitches; 150+ fastballs, 300+ pitches",
              common_means.loc[common_means.n_fb.ge(150) & common_means.n_all.ge(300)])
    for description, controls in [("all-pitch means", pitches), ("fastball means", fastballs)]:
        scope_means = controls.groupby("pitcher")[["effective_speed", "release_extension", "arm_angle"]].mean()
        for outcome_name, outcome in [("all-pitch outcome", pitches), ("fastball outcome", fastballs)]:
            for whiff in ["whiff_code", "whiff_decisions", "whiff_strike", "whiff_strike_bunt"]:
                data = eligible.loc[eligible.n_all.ge(300), ["release_speed"]].join(scope_means)
                data["swstr"] = outcome.groupby("pitcher")[whiff].mean()
                data = data.dropna(subset=["release_speed", "release_extension", "swstr"])
                corr = data.corr()
                ext_whiff = corr.at["release_extension", "swstr"]
                ext_velo = corr.at["release_extension", "release_speed"]
                velo_whiff = corr.at["release_speed", "swstr"]
                numerator = ext_whiff - ext_velo * velo_whiff
                partial = numerator / np.sqrt((1 - ext_velo**2) * (1 - velo_whiff**2))
                residual_only = numerator / np.sqrt(1 - velo_whiff**2)
                print(" ", description, outcome_name, whiff, "n", len(data),
                      "r(velo, eff, ext, arm)", velo_whiff, corr.at["effective_speed", "swstr"], ext_whiff,
                      corr.at["arm_angle", "swstr"], "partial/semipartial", partial, residual_only)


def gap_stats(label, data):
    paired = data.dropna(subset=["gap"]).copy()
    paired["rank_move"] = paired.effective_speed.rank() - paired.release_speed.rank()
    print(label, "n", len(paired), "gap min/max", paired.gap.min(), paired.gap.max(), "corr",
          paired.release_speed.corr(paired.effective_speed), "mean/max rank move",
          paired.rank_move.abs().mean(), paired.rank_move.abs().max())
    ids = [paired.gap.idxmin(), paired.gap.idxmax(), paired.rank_move.idxmax(), paired.rank_move.idxmin()]
    print(paired.loc[ids, PHYSICS + ["gap", "rank_move", "n_fb", "n_all"]].to_string(float_format=str))


def split_stats(fastballs):
    for order, ordered in [("file", fastballs), ("reverse file", fastballs.iloc[::-1]),
                           ("chronological", fastballs.sort_values(["game_date", *PITCH_KEYS]))]:
        print("Split order", order)
        for complete in [False, True]:
            rows = ordered.dropna(subset=PHYSICS) if complete else ordered.dropna(subset=["release_extension"])
            index = rows.groupby("pitcher").cumcount()
            for half_n in [25, 50, 150]:
                sample = rows.loc[index.lt(2 * half_n)]
                groups = sample.groupby(["pitcher", index.mod(2)])
                stats = groups[PHYSICS + ["whiff_code", "whiff_decisions", "whiff_strike"]].mean()
                stats = stats[groups.size().eq(half_n)].unstack()
                both = stats.dropna(subset=[("release_extension", 0), ("release_extension", 1)])
                print(" ", "complete physics" if complete else "nonnull extension", half_n,
                      "n pitchers", len(both), "n pitches", len(both) * 2 * half_n,
                      "r", {col: both[col][0].corr(both[col][1]) for col in both.columns.levels[0]})


def main():
    sets = code_sets("pitch_aggregates.py", {"SWING_EVENTS", "WHIFF_EVENTS", "_FASTBALLS"})
    pitches = pd.read_parquet(SOURCE, columns=[*PHYSICS, *TRACKING, *PITCH_KEYS,
                                               "game_date", "game_type", "pitcher", "pitch_type", "description"])
    print("Rows metadata/data", pq.ParquetFile(SOURCE).metadata.num_rows, len(pitches))
    print("Game types", pitches.game_type.value_counts(dropna=False).to_dict())
    for label, data in [("all", pitches), ("regular", pitches.loc[pitches.game_type.eq("R")])]:
        print(label, "games", data.game_pk.nunique(), "dates", data.game_date.min(), data.game_date.max(),
              "distinct pitch keys", len(data.drop_duplicates(PITCH_KEYS)),
              "non-null release speed", data.release_speed.count(), "non-null pitch type", data.pitch_type.count())
    counts = pitches.groupby("pitcher").size()
    print("Pitcher volume cuts, count of pitchers and pitches",
          {minimum: (counts.ge(minimum).sum(), counts[counts.ge(minimum)].sum())
           for minimum in [50, 100, 150, 200, 250, 300, 350, 400, 450, 500]})
    print("Pitch type counts", pitches.pitch_type.value_counts(dropna=False).to_dict())
    swing = pitches.description.isin(sets["SWING_EVENTS"])
    tracked = pitches.bat_speed.notna()
    print("Tracking", pitches[TRACKING].count().to_dict(), "all five", pitches[TRACKING].notna().all(axis=1).sum())
    print("Bat speed n/share", tracked.sum(), tracked.mean(), "swing n/share", swing.sum(), swing.mean(),
          "all-five share", pitches[TRACKING].notna().all(axis=1).mean(),
          "tracked/swing", tracked.sum() / swing.sum(), "tracked non-swings", (tracked & ~swing).sum(),
          "untracked swings", (swing & ~tracked).sum())
    print("Untracked swing descriptions", pitches.loc[swing & ~tracked, "description"].value_counts().to_dict())
    strike = {"swinging_strike", "swinging_strike_blocked"}
    pitches["whiff_code"] = pitches.description.isin(sets["WHIFF_EVENTS"])
    pitches["whiff_decisions"] = pitches.description.isin(strike | {"foul_tip"})
    pitches["whiff_strike"] = pitches.description.isin(strike)
    pitches["whiff_strike_bunt"] = pitches.description.isin(strike | {"missed_bunt"})
    print("Swing whiffs", {col: (pitches.loc[swing, col].sum(), pitches.loc[swing, col].mean(),
                                 pitches.loc[swing & tracked, col].mean(), pitches.loc[swing & ~tracked, col].mean())
                           for col in pitches.columns if col.startswith("whiff_")})
    fb = pitches.loc[pitches.pitch_type.isin(sets["_FASTBALLS"]) & pitches.release_speed.notna()]
    print("Fastball counts", fb.pitch_type.value_counts().to_dict())
    gap = pitches.effective_speed - pitches.release_speed
    print("Pitch-level gap", gap.count(), gap.mean(), gap.min(), gap.max(), gap.corr(pitches.release_extension))
    pitcher_stats("all", pitches, fb)
    if not pitches.game_type.eq("R").all():
        pitcher_stats("regular", pitches.loc[pitches.game_type.eq("R")], fb.loc[fb.game_type.eq("R")])
    split_stats(fb)


if __name__ == "__main__":
    main()
