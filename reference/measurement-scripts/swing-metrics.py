"""Recover swing-metrics samples from statcast_2025.parquet (711,897 regular-season pitches).
Use stored row order for within-batter odd/even splits. Require 150 observations
per half in each metric's denominator, or 50/100 batted balls for barrel rate.
Full-season discipline uses 150 pitches on each side; contact/value uses 300
swings; bat speed/barrel compares 150 canonical or tracked swings and 50 BBE.
The four printed swing-decision reliabilities use pitch_number parity and
recover 376 contact, 368 chase, 364 zone-swing, and 358 discrimination batters.
Print the realized batter/pitch counts with each result. Pass statcast_test.parquet
as the first argument for a smoke run.
"""
import sys
from pathlib import Path

import pandas as pd
from pyarrow.parquet import ParquetFile

sys.dont_write_bytecode = True
sys.path.insert(0, "baseball_construction")
from modules.pitch_aggregates import SWING_EVENTS, WHIFF_EVENTS, ZONE_HALF_WIDTH

source = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(
    "baseball_construction/data/raw/statcast_2025.parquet"
)
pitches = pd.read_parquet(source, columns=[
    "batter", "description", "zone", "pitch_number", "bat_speed",
    "game_date", "game_pk", "at_bat_number",
    "plate_x", "plate_z", "sz_bot", "sz_top", "delta_run_exp",
    "bb_type", "launch_speed", "launch_angle", "launch_speed_angle",
])
pitches["swing"] = pitches.description.isin(SWING_EVENTS)
pitches["tracked"] = pitches.bat_speed.notna()
pitches["whiff"] = pitches.description.isin(WHIFF_EVENTS)
pitches["note_whiff"] = pitches.description.isin(
    WHIFF_EVENTS - {"missed_bunt", "bunt_foul_tip"}
)
pitches["zone_in"] = pitches.zone.between(1, 9).fillna(False)
pitches["zone_out"] = pitches.zone.notna() & ~pitches.zone_in
pitches["pitch_half"] = pitches.groupby("batter", sort=False).cumcount().mod(2)
pitches["barrel"] = pitches.launch_speed_angle.eq(6).fillna(False)
pitches["bbe"] = pitches.bb_type.notna() & pitches.launch_speed.notna()
schema = ParquetFile(source).schema_arrow.names
print(source.name, "pitches", len(pitches), "columns", len(schema))
print("leaderboard columns present", sorted(set(schema) & {
    "squared_up_per_swing", "squared_up_per_bat_contact", "blast_per_swing", "batter_run_value"
}))
tracked = pitches.tracked
swing = pitches.swing
print("tracked", tracked.sum(), "share of pitches", tracked.mean(),
      "canonical swings", swing.sum(), "tracked canonical", (tracked & swing).sum(),
      "untracked canonical", (swing & ~tracked).sum(),
      "tracked outside canonical", (tracked & ~swing).sum())
print("tracked outside canonical descriptions",
      pitches.loc[tracked & ~swing, "description"].value_counts().to_dict())

def split(frame, value, minimum, cap=None, all_pitch_parity=False):
    observation = frame.groupby("batter", sort=False).cumcount()
    half = frame.pitch_half if all_pitch_parity else observation.mod(2)
    if cap is not None:
        frame = frame.loc[observation < 2 * cap]
    groups = frame.groupby(["batter", half.rename("half")])[value]
    counts = groups.count().unstack().reindex(columns=[0, 1])
    rates = groups.mean().unstack().reindex(columns=[0, 1])
    return rates.loc[counts.ge(minimum).all(axis=1)]

def reliability(name, rates):
    r = rates[0].corr(rates[1])
    print(f"{name}: n={len(rates)}, r={r:+.8f}, SB={2*r/(1+r):+.8f}")

def show_corr(name, first, second):
    pair = pd.concat([first.rename("first"), second.rename("second")], axis=1).dropna()
    print(f"{name}: n={len(pair)}, r={pair['first'].corr(pair['second']):+.8f}")

def batter_mean(frame, value):
    return frame.groupby("batter")[value].mean()

for label, mask in [("bat_speed.notna()", tracked), ("SWING_EVENTS", swing)]:
    for whiff in ["whiff", "note_whiff"]:
        frame = pitches.loc[mask]
        print(label, whiff, "league contact", 1 - frame[whiff].mean())
        for all_pitch in [False, True]:
            half_label = "all-pitch parity" if all_pitch else "swing parity"
            reliability(f"contact {label} {whiff} {half_label}",
                        split(frame, whiff, 150, all_pitch_parity=all_pitch))
        # Cross-check contact/value claims under both denominators.
        grouped = frame.groupby("batter")
        season = grouped.agg(
            count=("batter", "size"), contact_loss=(whiff, "mean"),
            speed=("bat_speed", "mean"), value=("delta_run_exp", "mean")
        ).dropna()
        season = season.loc[season["count"].ge(300)]
        show_corr(f"value {label} {whiff}, 300+ swings", 1 - season.contact_loss, season.value)
        speed_tercile = pd.qcut(season.speed, 3, labels=False, duplicates="drop")
        for tercile, group in season.groupby(speed_tercile):
            show_corr(f"value {label} {whiff}, speed tercile {tercile+1}",
                      1 - group.contact_loss, group.value)
        # Check whether the original value analysis discarded rows without run value.
        complete = frame.loc[frame.delta_run_exp.notna()]
        grouped_complete = complete.groupby("batter")
        enough = grouped_complete.size().ge(300)
        both = grouped_complete.agg(speed=("bat_speed", "mean"), loss=(whiff, "mean"),
                                    value=("delta_run_exp", "mean")).loc[enough].dropna()
        show_corr(f"value {label} {whiff}, 300+ swings with run value", 1-both.loss, both.value)
        for tercile, group in both.groupby(pd.qcut(both.speed, 3, labels=False, duplicates="drop")):
            show_corr(f"complete value {label} {whiff}, speed tercile {tercile+1}",
                      1-group.loss, group.value)
        reliability(f"contact {label} {whiff}, run value present",
                    split(complete, whiff, 150))

valid = pitches.loc[pitches.zone.notna()]
print("zone null", pitches.zone.isna().sum(), "share", pitches.zone.isna().mean())
for all_pitch in [False, True]:
    half_label = "all-pitch parity" if all_pitch else "zone-specific parity"
    chase = split(valid.loc[valid.zone_out], "swing", 150, all_pitch_parity=all_pitch)
    zone_swing = split(valid.loc[valid.zone_in], "swing", 150, all_pitch_parity=all_pitch)
    reliability(f"chase {half_label}", chase)
    reliability(f"zone swing {half_label}", zone_swing)
    reliability(f"discrimination {half_label}", (zone_swing - chase).dropna())

def season_zone(frame, in_zone, swing_col):
    inside, outside = frame.loc[in_zone], frame.loc[~in_zone]
    grouped = [side.groupby("batter")[swing_col] for side in [inside, outside]]
    counts = pd.concat([part.size() for part in grouped], axis=1)
    rates = pd.concat([part.mean() for part in grouped], axis=1)
    rates.columns = ["zone_swing", "chase"]
    return rates.loc[counts.ge(150).all(axis=1)].assign(
        discrimination=lambda rates: rates.zone_swing - rates.chase
    )

for swing_col in ["swing", "tracked"]:
    base = season_zone(valid, valid.zone_in, swing_col)
    for name, frame in [("all pitches", pitches), ("known zone", valid)]:
        first = batter_mean(frame.loc[frame.pitch_number.eq(1)], swing_col)
        overall = batter_mean(frame, swing_col)
        for metric in base.columns:
            show_corr(f"{swing_col} {metric} vs first swing ({name})", base[metric], first)
            show_corr(f"{swing_col} {metric} vs overall swing ({name})", base[metric], overall)
    geometry = valid.dropna(subset=["plate_x", "plate_z", "sz_bot", "sz_top"])
    geometric_in = (geometry.plate_x.abs().le(ZONE_HALF_WIDTH)
                    & geometry.plate_z.ge(geometry.sz_bot)
                    & geometry.plate_z.le(geometry.sz_top))
    stat = season_zone(geometry, geometry.zone_in, swing_col)
    geom = season_zone(geometry, geometric_in, swing_col)
    shared = stat.index.intersection(geom.index)
    print("geometry", swing_col, "pitches", len(geometry),
          "Statcast in-zone share", geometry.zone_in.mean(), "geometric share", geometric_in.mean())
    for metric in stat:
        show_corr(f"geometry {swing_col} {metric}", stat[metric], geom[metric])
        print("matched means", stat.loc[shared, metric].mean(), geom.loc[shared, metric].mean())

bbe = pitches.loc[pitches.bbe]
classified_barrels = pitches.loc[pitches.barrel]
print("BBE by hit_into_play", pitches.description.eq("hit_into_play").sum())
print("BBE", len(bbe), "barrels", bbe.barrel.sum(), "rate", bbe.barrel.mean(),
      "code set outside BBE", (pitches.launch_speed_angle.notna() & ~pitches.bbe).sum(),
      "foul descriptions with launch speed",
      (pitches.description.str.contains("foul", na=False) & pitches.launch_speed.notna()).sum())
for label, flag in [
    ("flat", bbe.launch_speed.ge(95) & bbe.launch_angle.between(8, 32)),
    ("narrow", bbe.launch_speed.ge(98) & bbe.launch_angle.between(26, 30)),
    ("hard hit", bbe.launch_speed.ge(95)),
]:
    flag = flag.fillna(False)
    print(label, "n", len(bbe), "flagged", flag.sum(), "share", flag.mean(),
          "agreement", flag.eq(bbe.barrel).mean(), "false positives", (flag & ~bbe.barrel).sum(),
          "false negatives", (~flag & bbe.barrel).sum())
for floor, cap in [(50, None), (50, 50), (100, 100)]:
    reliability(f"barrel, floor {floor}, cap {cap}", split(bbe, "barrel", floor, cap))
print("barrel EV minimum", classified_barrels.launch_speed.min(),
      "angle minimum", classified_barrels.launch_angle.min())
print("barrel launch angle by integer two-mph EV bin")
ev_bin = (classified_barrels.launch_speed // 2 * 2).astype("Int64")
print(classified_barrels.groupby(ev_bin).launch_angle.agg(["size", "min", "max"]).to_string())
tracked_by_batter = pitches.loc[tracked].groupby("batter").bat_speed
bbe_by_batter = bbe.groupby("batter").barrel
show_corr("tracked bat speed vs barrel, 150+ swings and 50+ BBE",
          tracked_by_batter.mean().loc[tracked_by_batter.size().ge(150)],
          bbe_by_batter.mean().loc[bbe_by_batter.size().ge(50)])



# Diagnose whether the published cohort used a different ordering or half assignment.
def named_split(frame, column, assignment):
    return split(frame.assign(pitch_half=assignment), column, 150, all_pitch_parity=True)

for label, assignment in [
    ("global row parity", pd.Series(range(len(pitches)), index=pitches.index).mod(2)),
    ("pitch-number parity", pitches.pitch_number.mod(2)),
    ("plate appearance parity", pitches.at_bat_number.mod(2)),
    ("game parity", pitches.game_pk.mod(2)),
    ("date before/after all-star break", pitches.game_date.ge("2025-07-17").astype(int)),
    ("date median", pitches.game_date.ge(pd.to_datetime(pitches.game_date).median().strftime("%Y-%m-%d")).astype(int)),
]:
    print("illustrative alternate split", label)
    for mask, swing_label in [(tracked, "tracked"), (swing, "canonical")]:
        reliability(swing_label, named_split(pitches.loc[mask], "whiff", assignment))
        if swing_label == "tracked":
            reliability("tracked note whiffs", named_split(pitches.loc[mask], "note_whiff", assignment))
    chase = named_split(valid.loc[valid.zone_out], "swing", assignment)
    zone_swing = named_split(valid.loc[valid.zone_in], "swing", assignment)
    reliability("chase", chase)
    reliability("zone-swing", zone_swing)
    reliability("discrimination", (zone_swing - chase).dropna())

chronological = pitches.sort_values(["game_date", "game_pk", "at_bat_number", "pitch_number"])
for label, frame in [
    ("chronological", chronological),
    ("chronological reverse", chronological.iloc[::-1]),
]:
    for mask, swing_label in [(tracked, "tracked"), (swing, "canonical")]:
        for whiff in ["whiff", "note_whiff"]:
            reliability(f"{label} contact {swing_label} {whiff}", split(frame.loc[mask], whiff, 150))
    chase = split(frame.loc[frame.zone_out], "swing", 150)
    zone_swing = split(frame.loc[frame.zone_in], "swing", 150)
    reliability(f"{label} chase", chase)
    reliability(f"{label} zone-swing", zone_swing)
    reliability(f"{label} discrimination", (zone_swing - chase).dropna())
    for floor, cap in [(50, None), (50, 50), (100, 100)]:
        reliability(f"{label} barrel, floor {floor}, cap {cap}",
                    split(frame.loc[frame.bbe], "barrel", floor, cap))


print("launch speed on non-BBE rows", (pitches.launch_speed.notna() & ~pitches.bbe).sum(),
      "desc", pitches.loc[pitches.launch_speed.notna() & ~pitches.bbe, "description"].value_counts().to_dict())
for whiff in ["whiff", "note_whiff"]:
    # Interleave pitches after dropping null zone, then condition on the denominator.
    known_half = valid.groupby("batter", sort=False).cumcount().mod(2)
    for mask, name in [(tracked, "tracked"), (swing, "canonical")]:
        reliability(f"known-zone pitch parity contact {name} {whiff}",
                    named_split(valid.loc[mask], whiff, known_half))
        reliability(f"known-zone swing parity contact {name} {whiff}",
                    split(valid.loc[mask], whiff, 150))
chase = named_split(valid.loc[valid.zone_out], "swing", known_half)
zone_swing = named_split(valid.loc[valid.zone_in], "swing", known_half)
reliability("known-zone pitch parity chase", chase)
reliability("known-zone pitch parity zone-swing", zone_swing)
reliability("known-zone pitch parity discrimination", (zone_swing - chase).dropna())
reliability("barrel all-pitch parity 50+", split(bbe, "barrel", 50, all_pitch_parity=True))

for label, bbe_rows in [
    ("bb_type present", pitches.loc[pitches.bb_type.notna()]),
    ("hit_into_play", pitches.loc[pitches.description.eq("hit_into_play")]),
    ("launch_speed_angle present", pitches.loc[pitches.launch_speed_angle.notna()]),
]:
    by_batter = bbe_rows.groupby("batter").barrel
    show_corr(f"tracked bat speed vs barrel ({label}), 150+ swings and 50+ BBE",
              tracked_by_batter.mean().loc[tracked_by_batter.size().ge(150)],
              by_batter.mean().loc[by_batter.size().ge(50)])


canonical_swing_counts = pitches.loc[swing].groupby("batter").size()
show_corr("mean tracked bat speed vs barrel, 150+ canonical swings and 50+ BBE",
          tracked_by_batter.mean().loc[canonical_swing_counts.ge(150)],
          bbe_by_batter.mean().loc[bbe_by_batter.size().ge(50)])
for half_label, half in [
    ("pitch number", pitches.pitch_number.mod(2)),
    ("global row", pd.Series(range(len(pitches)), index=pitches.index).mod(2)),
]:
    frame = bbe.assign(pitch_half=half)
    reliability(f"barrel {half_label} parity, 50+ BBE", split(frame, "barrel", 50, all_pitch_parity=True))
    order_in_half = frame.groupby(["batter", "pitch_half"], sort=False).cumcount()
    for cap in [50, 100]:
        reliability(f"barrel {half_label} parity capped {cap}",
                    split(frame.loc[order_in_half.lt(cap)], "barrel", cap, all_pitch_parity=True))
