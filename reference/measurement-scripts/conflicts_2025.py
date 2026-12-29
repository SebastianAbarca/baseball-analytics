"""Reproduce the three Statcast comparisons and print Markdown run tables."""

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "baseball_construction"))
from modules.pitch_aggregates import SWING_EVENTS, WHIFF_EVENTS, _contact_quality_flags

SOURCE = Path("baseball_construction/data/raw/statcast_2025.parquet")
LEGACY_WHIFFS = WHIFF_EVENTS - {"bunt_foul_tip", "missed_bunt"}
ESTIMATE = "estimated_woba_using_speedangle"
COLUMNS = [
    "game_type", "batter", "description", "pitch_number", "bat_speed",
    "delta_run_exp", "bb_type", "launch_speed", "launch_speed_angle", "events",
    ESTIMATE, "estimated_ba_using_speedangle", "woba_denom", "woba_value",
]


def row(*values):
    fields = [repr(float(value)) if pd.api.types.is_float(value) else str(value)
              for value in values]
    print("| " + " | ".join(fields) + " |")


def denominator_counts(pitches):
    return ", ".join(
        f"{'missing' if pd.isna(value) else value}: {count:,}"
        for value, count in pitches.woba_denom.value_counts(dropna=False).items()
    )


def header(*labels):
    print()
    row(*labels)
    row(*(["---"] * len(labels)))


def contact_variants(swings):
    for label, events in [("Canonical", WHIFF_EVENTS), ("Legacy", LEGACY_WHIFFS)]:
        yield label, ~swings.description.isin(events)


def contact_value(swing_samples):
    print("\n### Contact versus run value")
    header("Swing filter", "Whiff set", "Group", "Batters", "Swings",
           "Missing RV", "Bunt whiffs added by canonical set", "Pearson r")
    for swing_label, swings in swing_samples:
        for whiff_label, contact in contact_variants(swings):
            hitter = swings.assign(
                contact=contact,
                bunt_whiff=swings.description.isin(WHIFF_EVENTS - LEGACY_WHIFFS),
            ).groupby("batter").agg(
                swings=("description", "size"), speed=("bat_speed", "mean"),
                contact=("contact", "mean"), value=("delta_run_exp", "mean"),
                rv_count=("delta_run_exp", "count"), bunt_whiff=("bunt_whiff", "sum"),
            )
            eligible = hitter[hitter.swings.ge(300)].dropna(subset=["speed", "value"])
            terciles = pd.qcut(eligible.speed, 3, labels=["Slow", "Middle", "Fast"])
            groups = [("Pooled", eligible), *eligible.groupby(terciles, observed=True)]
            for group_label, group in groups:
                row(swing_label, whiff_label, group_label, len(group), group.swings.sum(),
                    (group.swings - group.rv_count).sum(), group.bunt_whiff.sum(),
                    group.contact.corr(100 * group.value))


def contact_split(swing_samples):
    print("\n### Contact split by odd and even pitch number")
    header("Swing filter", "Whiff set", "Batters", "Odd swings", "Even swings",
           "Pearson r", "Spearman–Brown")
    for swing_label, swings in swing_samples:
        for whiff_label, contact in contact_variants(swings):
            half = swings.pitch_number.mod(2).rename("half")
            grouped = contact.groupby([swings.batter, half])
            counts = grouped.size().unstack().reindex(columns=[0, 1])
            eligible = counts.ge(150).all(axis=1)
            counts = counts.loc[eligible]
            rates = grouped.mean().unstack().loc[eligible]
            r = rates[0].corr(rates[1])
            row(swing_label, whiff_label, len(rates), int(counts[1].sum()),
                int(counts[0].sum()), r, 2 * r / (1 + r))


def xwoba_quadrants(pitches, swings):
    print("\n### Pooled xwOBA by bat speed and contact")
    _contact_quality_flags(pitches)
    hitters = swings.assign(contact=~swings.description.isin(WHIFF_EVENTS)).groupby(
        "batter"
    ).agg(swings=("description", "size"), speed=("bat_speed", "mean"),
          contact=("contact", "mean"))
    bbe = pitches[pitches._bbe].groupby("batter").agg(
        bbe=("_bbe", "size"), estimated=(ESTIMATE, "count"), xcon=(ESTIMATE, "mean"),
    )
    all_pa = pitches.groupby("batter")[["_woba_num", "_woba_den"]].sum()
    counting_pa = pitches.loc[pitches.woba_denom.eq(1)].groupby("batter")._woba_num.agg(
        unit_num="sum", unit_den="size",
    )
    zero_pa = pitches.loc[pitches.woba_denom.eq(0)]
    excluded_pa = zero_pa.groupby("batter")._woba_num.agg(
        zero_num="sum", zero_rows="size",
    )
    hitter = hitters.join(bbe).join(all_pa).join(counting_pa).join(excluded_pa)
    base = hitter[hitter.swings.ge(150) & hitter.bbe.ge(50)].dropna(subset=["speed"])
    cohort = base[base._woba_den.ge(100)]
    unit_cohort = base[base.unit_den.ge(100)]
    speed_median, contact_median = cohort[["speed", "contact"]].median()
    print(f"\nQualified batters before PA floor = {len(base)}. "
          f"After PA floor = {len(cohort)} under the summed denominator and "
          f"{len(unit_cohort)} under the unit-row denominator. "
          f"Same batter IDs = {cohort.index.equals(unit_cohort.index)}. "
          f"Median bat speed = {float(speed_median)!r} mph, "
          f"median contact = {float(contact_median)!r}.")
    print("\nwOBA denominator values, including missing, in loaded pitch rows:",
          denominator_counts(pitches))
    groups = cohort.groupby([cohort.speed.gt(speed_median), cohort.contact.gt(contact_median)])
    header("Speed / contact", "Batters", "Tracked BBE", "BBE with xwOBA",
           "Mean batter xwOBA/BBE", "Summed wOBA denominator", "Unit PA rows",
           "All non-null denom numerator", "Unit PA numerator", "Zero-denom rows",
           "Zero-denom numerator", "xwOBA/PA (all non-null denoms)", "xwOBA/PA (unit PA only)")
    for fast, high in [(True, True), (True, False), (False, True), (False, False)]:
        group = groups.get_group((fast, high))
        totals = group.sum(numeric_only=True)
        label = f"{'High' if fast else 'Low'} / {'High' if high else 'Low'}"
        row(label, len(group), int(totals.bbe), int(totals.estimated), group.xcon.mean(),
            int(totals._woba_den), int(totals.unit_den), totals._woba_num, totals.unit_num,
            int(totals.zero_rows), totals.zero_num,
            totals._woba_num / totals._woba_den, totals.unit_num / totals.unit_den)

    print("\nZero-denominator rows among qualifying batters by event.")
    header("Event", "Rows", "Rows with nonzero numerator", "Numerator sum")
    for event, group in zero_pa[zero_pa.batter.isin(cohort.index)].groupby("events", dropna=False):
        row(event, len(group), group._woba_num.ne(0).sum(), group._woba_num.sum())


def main():
    raw = pd.read_parquet(ROOT / SOURCE, columns=COLUMNS)
    pitches = raw.loc[raw.game_type.eq("R")].copy()
    print(f"Input `{SOURCE.as_posix()}`. Loaded {len(raw):,} rows and kept "
          f"{len(pitches):,} regular-season rows with `game_type == 'R'`.")
    canonical_swings = pitches.description.isin(SWING_EVENTS)
    tracked = pitches.bat_speed.notna()
    print(f"\nCanonical swing rows = {canonical_swings.sum():,}. "
          f"Tracked swing rows = {tracked.sum():,}. "
          f"Tracked rows outside canonical swings = {(tracked & ~canonical_swings).sum():,}.")
    swing_samples = [("Tracked", pitches.loc[tracked]),
                     ("Canonical description", pitches.loc[canonical_swings])]
    contact_value(swing_samples)
    contact_split(swing_samples)
    xwoba_quadrants(pitches, swing_samples[1][1])


if __name__ == "__main__":
    main()
