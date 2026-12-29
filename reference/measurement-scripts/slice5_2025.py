"""Measure Slice 5 from regular-season rows in statcast_2025.parquet.

Use statcast_test.parquet for a smoke run. Print the pitch, PA, swing, catcher,
and player sample sizes with the eligibility filters. The only other inputs
are the local Chadwick birth fields and the frozen talent-count player IDs.
"""

import argparse
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

sys.path.insert(0, "baseball_construction")
from modules import pitch_aggregates as pitch
from modules import talent
from modules.pitch_aggregates import CSW_EVENTS, SWING_EVENTS, WHIFF_EVENTS


DATA = Path("baseball_construction/data")
ORDER = ["game_date", "game_pk", "at_bat_number", "pitch_number"]
AGE_COLUMNS = ["age_bat", "age_bat_legacy", "age_pit", "age_pit_legacy"]
FRAME_COLUMNS = [
    "fielder_2", "description", "plate_x", "plate_z", "sz_top", "sz_bot",
    "stand", "balls", "strikes",
]
COLUMNS = list(dict.fromkeys(ORDER + AGE_COLUMNS + FRAME_COLUMNS + [
    "game_type", "batter", "pitcher", "zone", "events", "woba_value",
    "woba_denom", "bat_speed",
]))


def input_audit(path, rows):
    print(f"Input: {path}; n={len(rows):,} regular-season pitch rows, "
          f"{rows.game_pk.nunique():,} games")
    descriptions = rows.description.value_counts()
    private_sets = [talent._SWING, talent._WHIFF, talent._WHIFF | {"called_strike"}]
    for name, current, canonical in zip(
        ("swing", "whiff", "CSW"), private_sets, (SWING_EVENTS, WHIFF_EVENTS, CSW_EVENTS)
    ):
        for event in sorted(canonical - current):
            print(f"Talent {name}: canonical-only {event}; "
                  f"n={descriptions.get(event, 0):,} regular-season pitch rows")
        assert current <= canonical
    schema = pq.ParquetFile(path).schema.names
    for keyword in ("birth", "competitive"):
        print(f"Pitch schema: n={sum(keyword in col.lower() for col in schema)} "
              f"columns containing {keyword!r}, out of {len(schema)} columns")


def age_inventory(rows):
    birth_fields = ["birth_year", "birth_month", "birth_day"]
    chadwick = pd.read_csv(
        DATA / "reference/chadwick_crosswalk.csv", usecols=["key_mlbam", *birth_fields]
    ).dropna(subset=["key_mlbam"]).drop_duplicates("key_mlbam")
    components = chadwick[birth_fields].set_axis(["year", "month", "day"], axis=1)
    valid_dates = pd.to_datetime(components, errors="coerce").notna()
    birth_ids = chadwick.loc[valid_dates, "key_mlbam"]
    for side in ("batter", "pitcher"):
        ids = rows[side].dropna().unique()
        print(f"Chadwick {side}: n={pd.Index(ids).isin(birth_ids).sum():,}/{len(ids):,} "
              "distinct IDs on regular-season pitch rows match a valid birth date")
        for column in (c for c in AGE_COLUMNS if c.startswith(f"age_{side[:3]}")):
            present = rows.loc[rows[column].notna(), side]
            print(f"{column}: n={len(present):,}/{len(rows):,} regular-season pitch rows, "
                  f"{present.nunique():,}/{len(ids):,} {side}s with any non-null")

    raw = sorted(
        p.stem.rsplit("_", 1)[1] for p in (DATA / "raw").glob("statcast_[0-9][0-9][0-9][0-9].parquet")
    )
    era = sorted((DATA / "era").glob("talent_counts_*.csv"))
    processed = list((DATA / "processed").glob("talent_counts_*.csv"))
    print(f"Raw season-named files: n={len(raw)} files ({', '.join(raw)}), excluding test.")
    print(f"Frozen count files: n={len(era)} files ({era[0].stem[-4:]} to {era[-1].stem[-4:]}); "
          f"processed count files: n={len(processed)} matching CSVs.")
    panels = [pd.read_csv(p, usecols=["side", "player"]).assign(season=int(p.stem[-4:]))
              for p in era]
    counts = pd.concat(panels, ignore_index=True)
    for side, group in counts.groupby("side"):
        seasons_per_player = group.groupby("player").season.nunique()
        have_birth = seasons_per_player.index.isin(birth_ids)
        repeat = seasons_per_player.gt(1)
        print(f"Frozen counts {side}: n={len(group):,} player-season rows, "
              f"{len(repeat):,} distinct IDs; {repeat.sum():,} appear in multiple years, "
              f"{(repeat & have_birth).sum():,} also have a valid Chadwick birth date.")


def discrimination(rows):
    games = rows[["game_pk", "game_date"]].drop_duplicates()
    cutoff = games.game_date.median()
    early = rows[rows.game_date.le(cutoff)]
    z = pd.to_numeric(early.zone, errors="coerce")
    inside = z.between(1, 9).fillna(False)
    outside = z.notna() & ~inside
    swing = early.description.isin(SWING_EVENTS)
    predictors = early.assign(iz=inside, oz=outside, izs=inside & swing, ozs=outside & swing)
    by_batter = predictors.groupby("batter")[["iz", "oz", "izs", "ozs"]].sum()
    by_batter["chase"] = by_batter.ozs / by_batter.oz
    by_batter["discrimination"] = by_batter.izs / by_batter.iz - by_batter.chase

    late = rows[rows.game_date.gt(cutoff)]
    pa = late[late.events.notna() & late.events.ne("truncated_pa")]
    assert not pa.duplicated(["game_pk", "at_bat_number"]).any()
    outcomes = pa.assign(
        strikeout=pa.events.isin(talent._K),
        walk=pa.events.eq("walk"),
        weighted=pa.woba_value.where(pa.woba_denom.gt(0), 0),
    ).groupby("batter").agg(
        pa=("events", "size"), so=("strikeout", "sum"), bb=("walk", "sum"),
        woba_num=("weighted", "sum"), woba_den=("woba_denom", "sum"),
    )
    outcomes["wOBA"] = outcomes.woba_num / outcomes.woba_den
    outcomes["K%"] = outcomes.so / outcomes.pa
    outcomes["BB%"] = outcomes.bb / outcomes.pa
    plays = by_batter.join(outcomes, how="inner")
    print(f"Median game date (one vote per game): {cutoff}; "
          f"n={len(games):,} regular-season games, "
          f"{early.game_pk.nunique():,} first-half games (<= cutoff), "
          f"{late.game_pk.nunique():,} second-half games (> cutoff).")
    for zone_floor, pa_floor in ((150, 100), (50, 50)):
        pool = plays[(plays.iz >= zone_floor) & (plays.oz >= zone_floor)
                     & (plays.pa >= pa_floor) & (plays.woba_den > 0)].astype(float)
        for outcome in ("wOBA", "K%", "BB%"):
            correl = pool[["discrimination", "chase", outcome]].corr()
            raw = correl.at["discrimination", outcome]
            chase = correl.at["chase", outcome]
            predictor = correl.at["discrimination", "chase"]
            partial = (raw - predictor * chase) / np.sqrt(
                (1 - predictor ** 2) * (1 - chase ** 2)
            )
            print(f"{outcome}: r={raw:+.6f}, chase r={chase:+.6f}, "
                  f"partial r | chase={partial:+.6f}, discrim–chase r={predictor:+.6f}; "
                  f"n={len(pool)} batters, {pool.iz.sum():,.0f} early IZ pitches, "
                  f"{pool.oz.sum():,.0f} early OZ pitches, {pool.pa.sum():,.0f} late PA, "
                  f"{pool.woba_den.sum():,.0f} late wOBA denominator; "
                  f"median-game-date split, early {zone_floor}+ pitches in each zone, "
                  f"late {pa_floor}+ completed PA and positive wOBA denominator.")


def describe(values):
    quantiles = [("min", 0), ("p10", .10), ("q1", .25), ("median", .50),
                 ("q3", .75), ("p90", .90), ("max", 1)]
    return ", ".join(
        [f"mean={values.mean():.4f}", f"SD={values.std():.4f}"]
        + [f"{label}={values.quantile(q):.4f}" for label, q in quantiles]
    )


def framing(rows):
    # Capture the league expectation used by production itself. This fits it
    # once and preserves the exact rows and residuals before catcher aggregation.
    production_expectation = pitch._expected_called_strike
    per_pitch = {}

    def capture(takes):
        expected = production_expectation(takes)
        per_pitch["takes"] = takes[["fielder_2", "_px", "_zn", "_cs"]].assign(expected=expected)
        return expected

    pitch._expected_called_strike = capture
    try:
        summary = pitch.compute_catcher_framing(rows, int(rows.game_date.dt.year.max()))
    finally:
        pitch._expected_called_strike = production_expectation

    takes = per_pitch["takes"]
    edge = (
        (takes._px.abs() - pitch.ZONE_HALF_WIDTH).abs().le(pitch._FRAMING_EDGE_X)
        | (takes._zn - 1).abs().le(pitch._FRAMING_EDGE_Z)
        | takes._zn.abs().le(pitch._FRAMING_EDGE_Z)
    )
    scored = takes[edge].join(rows[ORDER]).assign(above=lambda x: x._cs - x.expected)
    grouped = scored.groupby("fielder_2").above.agg(["size", "mean"])
    authoritative = summary.set_index("catcher").loc[grouped.index]
    np.testing.assert_array_equal(grouped["size"], authoritative.shadow_taken)
    np.testing.assert_allclose(grouped["mean"] * 100, authoritative.framing_above)
    print(f"Framing: n={len(takes):,} usable regular-season takes for model fit, "
          f"{len(scored):,} model-edge takes scored across {len(summary)} catchers.")
    for floor in (1, 500, 1000):
        cohort = summary[summary.shadow_taken >= floor]
        print(f"Framing distribution, residual strikes per 100 edge takes: "
              f"n={len(cohort)} catchers, {cohort.shadow_taken.sum():,} regular-season edge takes "
              f"with {floor}+ per catcher; {describe(cohort.framing_above)}")
    scored = scored.sort_values(ORDER, kind="stable")
    scored["half"] = scored.groupby("fielder_2").cumcount() % 2
    halves = scored.groupby(["fielder_2", "half"])
    for n in (25, 50, 150, 500, 1000):
        capped = scored[halves.cumcount() < n]
        pairs = capped.groupby(["fielder_2", "half"]).above.agg(["size", "mean"]).unstack()
        valid = pairs["size"].ge(n).all(axis=1)
        results = pairs.loc[valid, "mean"]
        r = results[0].corr(results[1]) if len(results) >= 2 else float("nan")
        print(f"Framing thrown-order odd/even within catcher, first {n} eligible edge takes "
              f"each half (fixed league expectation); n={len(results)} catchers, "
              f"{2 * n * len(results):,} takes used, {n}+ per half; "
              f"Pearson r={r:+.6f}, Spearman–Brown={2 * r / (1 + r):+.6f}.")


def survivorship(rows):
    tracked = rows[rows.bat_speed.notna()]
    assert tracked.description.isin(SWING_EVENTS).all()
    batters = tracked.groupby("batter").bat_speed.agg(["size", "mean"])
    for label, cohort in (("<150", batters[batters["size"] < 150]),
                          ("150+", batters[batters["size"] >= 150])):
        print(f"Bat speed (mph), {label} tracked swings; n={len(cohort)} batters, "
              f"{cohort['size'].sum():,} regular-season tracked swings; "
              f"{describe(cohort['mean'])}")
    r = batters["size"].corr(batters["mean"]) if len(batters) >= 2 else float("nan")
    print(f"Tracked swing count vs mean bat speed: Pearson r={r:+.6f}; "
          f"n={len(batters)} batters, {len(tracked):,} regular-season swings with bat speed, "
          "at least one tracked swing per batter.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DATA / "raw/statcast_2025.parquet")
    args = parser.parse_args()
    rows = pd.read_parquet(args.input, columns=COLUMNS)
    rows = rows[rows.game_type.eq("R")].reset_index(drop=True)
    rows["game_date"] = pd.to_datetime(rows.game_date)
    input_audit(args.input, rows)
    age_inventory(rows)
    discrimination(rows)
    framing(rows)
    survivorship(rows)


if __name__ == "__main__":
    main()
