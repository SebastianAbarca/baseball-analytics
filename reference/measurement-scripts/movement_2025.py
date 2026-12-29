"""Measure movement and tunneling on local Statcast regular-season pitches.

Input: statcast_2025.parquet (711,897 pitches), or --test for statcast_test.
Counts and filters are printed for each result. The default pitcher cohort
requires 300 total pitches and 150 FF/SI/FT with recorded release speed.
Pitch-specific and tunnel eligibility cohorts are identified in the output.
Run from the repository root with .venv/Scripts/python.exe -B.
"""
import argparse
from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "baseball_construction")
from modules.pitch_aggregates import SWING_EVENTS, WHIFF_EVENTS, _FASTBALLS
from modules.reliability import STABILIZATION

DATA = Path("baseball_construction/data/raw")
ORDER = ["game_date", "game_pk", "at_bat_number", "pitch_number"]
POSITION = ["plate_x", "plate_z"]
VELOCITY = ["vx0", "vy0", "vz0"]
ACCELERATION = ["ax", "ay", "az"]
BREAK = ["pfx_x", "pfx_z"]
FIELDS = BREAK + ACCELERATION + VELOCITY + POSITION
INPUT = FIELDS + ORDER + [
    "pitcher", "pitch_type", "release_speed", "description", "events",
    "release_pos_x", "release_pos_z", "release_pos_y", "release_extension",
    "release_spin_rate", "home_team",
]
FAMILIES = {
    "FF": "fastball", "FA": "fastball", "SI": "fastball", "FC": "fastball",
    "FS": "fastball", "FO": "fastball", "CH": "offspeed", "SC": "offspeed",
    "CU": "breaking", "KC": "breaking", "SL": "breaking", "ST": "breaking",
    "SV": "breaking", "CS": "breaking",
}
PLATE = 17 / 12
TUNNEL = 23
GRAVITY = 32.174
N_VALUES = (25, 50, 150)
SPLIT = "thrown-order odd/even"
DEFAULT = "default cohort"
ALL = "all qualifying pitchers"


def table(headers, rows):
    print()
    print("| " + " | ".join(headers) + " |")
    print("| " + " | ".join("---" for _ in headers) + " |")
    for row in rows:
        print("| " + " | ".join(map(str, row)) + " |")
    print()


def summary(series):
    q1, median, q3 = series.quantile([0.25, 0.5, 0.75])
    return f"{median:.3f} [{q1:.3f}, {q3:.3f}]"


def time_to_y(df, y):
    # Rationalized smaller root, also valid in the limit ay = 0.
    distance = 50 - y
    discriminant = df.vy0 ** 2 - 2 * df.ay * distance
    return 2 * distance / (-df.vy0 + np.sqrt(discriminant.where(discriminant >= 0)))


def movement_fields(df):
    print("## 1. Movement column coverage and typical values")
    print("Fields are listed as median [Q1, Q3], using each field's non-null pitches.")
    for keys, unit in ((BREAK, "ft"), (ACCELERATION, "ft/s²"),
                       (VELOCITY, "ft/s"), (POSITION, "ft")):
        rows = []
        for pitch_type, group in df.groupby("pitch_type", dropna=False):
            cells = []
            for field in keys:
                valid = group[field].dropna()
                values = summary(valid) if len(valid) else "—"
                cells.append(f"{len(valid):,} · {values}")
            rows.append([str(pitch_type) if pd.notna(pitch_type) else "(missing type)",
                         f"{len(group):,}", *cells])
        table(["Pitch type", "n total", *(f"{key} ({unit}) · non-null n" for key in keys)], rows)


def compare_break_models(df):
    print("### Fit relationship")
    valid = df.dropna(subset=BREAK + ACCELERATION + VELOCITY)
    rows = []
    for y in (40, 50, 54, valid.release_pos_y, 60.5 - valid.release_extension):
        start = time_to_y(valid, y)
        elapsed = time_to_y(valid, PLATE) - start
        vy = valid.vy0 + valid.ay * start
        label = str(y) + " ft" if np.isscalar(y) else "60.5 ft − extension"
        for field, velocity, acceleration in zip(BREAK, ("vx0", "vz0"), ("ax", "az")):
            a = valid[acceleration]
            v = valid[velocity] + a * start
            g = GRAVITY if field == "pfx_z" else 0
            # Compare with the same launch tangent extrapolated to the plate's
            # y plane, adding back vertical gravity over the in-flight interval.
            pred = 0.5 * (a + g - valid.ay * v / vy) * elapsed ** 2
            pair = pd.concat([valid[field], pred.rename("prediction")], axis=1).dropna()
            error = (pair[field] - pair.prediction).abs()
            rows.append([label, field, f"{len(pair):,}", f"{pair.corr().iloc[0, 1]:.6f}",
                         f"{error.median():.4f}", f"{error.quantile(.95):.4f}"])
    table(["Candidate start plane", "Field (ft)", "n complete pitches",
           "Pearson r", "Median abs. error (ft)", "P95 abs. error (ft)"], rows)


def split_values(frame, columns, n):
    seq = frame.sort_values(ORDER).groupby("pitcher").cumcount()
    used = frame.loc[seq < 2 * n].assign(half=seq % 2)
    counts = used.groupby("pitcher").size()
    used = used[used.pitcher.isin(counts[counts == 2 * n].index)]
    return used.groupby(["pitcher", "half"])[columns].mean()


def reliability_row(label, n, paired):
    paired = paired.unstack("half")
    r = paired.corr().iloc[0, 1] if len(paired) >= 2 else np.nan
    return [f"{label}, {SPLIT}", n, f"{len(paired):,}",
            f"{2 * n * len(paired):,}", f"{r:.6f}", f"{2 * r / (1 + r):.6f}"]


def reliability_table(rows, unit):
    table(["Filter and convention", "N per half", "n pitchers", f"n {unit} used",
           "Pearson r", "Spearman–Brown"], rows)


def break_reliability(df):
    print("## 2. Reliability of pitcher mean induced break")
    rows = []
    for types in (["FF"], ["SL", "ST"]):
        for field in ("pfx_z", "pfx_x"):
            frame = df[df.pitch_type.isin(types)].dropna(subset=[field])
            for n in N_VALUES:
                rows.append(reliability_row("+".join(types) + f" valid {field}, hands pooled",
                                            n, split_values(frame, [field], n)[field]))
    reliability_table(rows, "pitches")


def ride_whiffs(df, cohort):
    print("## 3. Four-seam ride and whiffs per swing")
    ff = df[df.pitch_type.eq("FF") & df.pitcher.isin(cohort)].copy()
    ff["swing"] = ff.description.isin(SWING_EVENTS)
    ff["whiff"] = ff.description.isin(WHIFF_EVENTS)
    outcomes = ff.groupby("pitcher").agg(pitches=("pitcher", "size"),
                                         swings=("swing", "sum"), whiffs=("whiff", "sum"))
    tracked = ff.dropna(subset=["pfx_z", "release_speed"]).groupby("pitcher").agg(
        ride=("pfx_z", "mean"), mph=("release_speed", "mean"), tracked=("pfx_z", "size"))
    arms = outcomes.join(tracked, how="inner").query("swings > 0")
    arms["rate"] = arms.whiffs / arms.swings
    if len(arms) >= 3:
        design = np.column_stack([np.ones(len(arms)), arms.mph])
        response = arms[["ride", "rate"]].to_numpy()
        residual = response - design @ np.linalg.lstsq(design, response, rcond=None)[0]
        partial = np.corrcoef(residual.T)[0, 1]
    else:
        partial = np.nan
    table(["Filter", "n pitchers", "n FF", "n tracked FF", "n swings", "n whiffs",
           "Pearson r", "Velocity-partial r"], [[
        "Default cohort with jointly tracked FF ride/speed and at least one FF swing",
        len(arms), *(f"{arms[k].sum():,}" for k in ("pitches", "tracked", "swings", "whiffs")),
        f"{arms.ride.corr(arms.rate):.6f}", f"{partial:.6f}"
    ]])


def late_break(df):
    print("## 4. Essay timing and movement checks")
    y_release = 60.5 - df.release_extension
    start = time_to_y(df, y_release)
    linear = ((y_release - TUNNEL) / y_release).clip(0, 1)
    print(f"Historical linear fraction (all non-null extension, n={linear.count():,} pitches):"
          f" mean {(100 * linear.mean()):.6f}%.")
    old_inputs = df[BREAK + ["release_extension", "release_pos_x", "release_pos_z"]].notna().all(axis=1)
    for field, movement in (("absolute x", df.pfx_x.abs()), ("absolute z", df.pfx_z.abs()),
                            ("Euclidean x/z", np.hypot(df.pfx_x, df.pfx_z))):
        inches = (movement * linear)[old_inputs]
        print(f"Historical linear movement term ({field}, complete old inputs,"
              f" n={len(inches):,} pitches): mean {inches.mean():.6f} in,"
              f" median {inches.median():.6f} in.")
    ff = df[df.pitch_type.eq("FF")].pfx_z.dropna()
    print(f"FF non-null pfx_z, n={len(ff):,} pitches: mean {ff.mean():.6f} ft"
          f" / {12 * ff.mean():.6f} in; median {ff.median():.6f} ft"
          f" / {12 * ff.median():.6f} in.")
    rows = []
    for clock, origin, end in (("Fit starts at 50 ft", 0, PLATE),
                                ("Release from extension", start, 0),
                                ("Release from extension", start, PLATE)):
        elapsed = time_to_y(df, end) - origin
        before = ((time_to_y(df, TUNNEL) - origin) / elapsed) ** 2
        valid = df.assign(late=100 * (1 - before), before=100 * before,
                          correction=12 * before / linear).dropna(subset=["late"])
        for label, group in [("All", valid), *((t, valid[valid.pitch_type.eq(t)]) for t in
                                               ("CU", "ST", "FF", "SI", "FC"))]:
            rows.append([clock, f"{end:.6f}", label, f"{len(group):,}",
                         f"{group.before.mean():.6f}", f"{group.late.mean():.6f}",
                         f"{group.late.std():.6f}", summary(group.late),
                         f"{group.release_speed.mean():.6f}",
                         f"{group.release_speed.median():.6f}",
                         f"{group.release_speed.count():,}"])
        if clock == "Fit starts at 50 ft":
            paired = valid.dropna(subset=["correction"])
            print(f"Mean per-pitch old/new movement-term correction, 50-ft fit clock and"
                  f" recorded extension, n={len(paired):,} pitches: {paired.correction.mean():.6f}x.")
            curve = valid[valid.pitch_type.eq("CU")]
            fastball = valid[valid.pitch_type.eq("FF")]
            print(f"50-ft fit clock, absolute difference in type mean late share: CU vs FF"
                  f" {abs(curve.late.mean() - fastball.late.mean()):.6f} pp"
                  f" (n={len(curve):,} CU, {len(fastball):,} FF valid pitches).")
        if clock == "Fit starts at 50 ft" or end == 0:
            pitcher_late = valid.groupby("pitcher").late.agg(["mean", "size"])
            qualified = pitcher_late[pitcher_late["size"] >= 300]
            print(f"{clock}, plate y={end:.6f} ft, pitchers with 300+ valid timing pitches:"
                  f" n={len(qualified):,} pitchers, {qualified['size'].sum():,} pitches,"
                  f" pitcher late-share means {summary(qualified['mean'])}%,"
                  f" min–max {qualified['mean'].min():.6f}–{qualified['mean'].max():.6f}%.")
    table(["Clock start", "Plate y (ft)", "Type with valid timing for clock",
           "n timing pitches", "Before mean %", "Late mean %", "Late SD (pp)",
           "Late median [Q1, Q3] %", "Mean unit+timing correction ×",
           "Mean mph", "n mph"], rows)


def tunnel_locations(df, old=False):
    if old:
        release_distance = 60.5 - df.release_extension
        fraction = ((release_distance - TUNNEL) / release_distance).clip(0, 1)
        return df.assign(tunnel_x=df.release_pos_x + df.pfx_x / 12 * fraction,
                         tunnel_z=df.release_pos_z + df.pfx_z / 12 * fraction)
    plate = time_to_y(df, PLATE)
    tunnel = time_to_y(df, TUNNEL)
    dt = tunnel - plate
    dt_squared = tunnel ** 2 - plate ** 2
    return df.assign(tunnel_x=df.plate_x + df.vx0 * dt + 0.5 * df.ax * dt_squared,
                     tunnel_z=df.plate_z + df.vz0 * dt + 0.5 * df.az * dt_squared)


def tunnel_pairs(df, allow_gap=False):
    keys = ["pitcher", "game_pk", "at_bat_number"]
    coords = ["tunnel_x", "tunnel_z", *POSITION]
    valid = df.dropna(subset=["pitch_type", *coords]).sort_values(keys + ["pitch_number"])
    groups = valid["pitch_type"].map(FAMILIES)
    prev = valid[keys + ["pitch_number", *coords]].shift()
    same_pa = valid[keys].eq(prev[keys]).all(axis=1)
    consecutive = valid.pitch_number.sub(prev.pitch_number).eq(1)
    known_cross = groups.notna() & groups.shift().notna() & groups.ne(groups.shift())
    selected = same_pa & known_cross & (allow_gap | consecutive)
    delta = (valid.loc[selected, coords] - prev.loc[selected, coords])
    cross = valid.loc[selected, ["pitcher", *ORDER]].copy()
    cross["tunnel"] = np.hypot(delta.tunnel_x, delta.tunnel_z)
    cross["plate"] = np.hypot(delta.plate_x, delta.plate_z)
    cross["ratio"] = cross.plate / (cross.tunnel + .01)
    return cross


def tunnel_scores(pairs, old=False):
    arms = pairs.groupby("pitcher").agg(
        pair_count=("ratio", "size"), tunnel=("tunnel", "mean"), plate=("plate", "mean"),
        ratio=("ratio", "mean"))
    arms = arms[arms.pair_count >= 10].copy()
    arms["raw"] = arms.ratio if old else arms.plate / arms.tunnel.clip(lower=1e-6)
    weight = (arms.pair_count / STABILIZATION["tunnel_score"]).clip(upper=1)
    arms["weighted"] = weight * arms.raw + (1 - weight) * arms.raw.mean()
    arms["pct"] = arms.weighted.rank(pct=True) * 100
    return arms


def release_height(locations, arms, cohort, label):
    valid = locations.dropna(subset=["release_pos_z", "tunnel_x", "tunnel_z"])
    height = locations.groupby("pitcher").release_pos_z.agg(["mean", "count"])
    matched = valid.groupby("pitcher").agg(
        mean_tunnel_z=("tunnel_z", "mean"), mean_release_z=("release_pos_z", "mean"),
        locations=("tunnel_z", "size"))
    rows = []
    for name, index in ((ALL, arms.index), (DEFAULT, arms.index.intersection(cohort))):
        score = arms.loc[index].join(height).dropna(subset=["mean"])
        for field in ("raw", "weighted", "pct"):
            rows.append([label, name + ", score vs all-pitch release height", field,
                         len(score), f"{score.pair_count.sum():,}", f"{score['count'].sum():,}",
                         f"{score[field].corr(score['mean']):.6f}"])
    for name, pitches in (("all matched pitches", valid), (DEFAULT, valid[valid.pitcher.isin(cohort)])):
        rows.append([label, name + ", pitch-level pooled", "tunnel z",
                     pitches.pitcher.nunique(), "—", f"{len(pitches):,}",
                     f"{pitches.tunnel_z.corr(pitches.release_pos_z):.6f}"])
        arms_matched = matched.loc[matched.index.intersection(pitches.pitcher)]
        rows.append([label, name + ", pitcher means of matched pitches", "tunnel z",
                     len(arms_matched), "—", f"{arms_matched.locations.sum():,}",
                     f"{arms_matched.mean_tunnel_z.corr(arms_matched.mean_release_z):.6f}"])
    return rows


def tunnel_report(df, cohort):
    print("## 5. Tunnel score, release height and historical tag changes")
    fixed = tunnel_locations(df)
    legacy = tunnel_locations(df, old=True)
    pairs = tunnel_pairs(fixed)
    current = tunnel_scores(pairs)
    old = tunnel_scores(tunnel_pairs(legacy, allow_gap=True), old=True)
    rows = []
    for label, arms in (("Current", current), ("Historical", old)):
        for field in ("pair_count", "tunnel", "plate", "raw", "weighted", "pct"):
            data = arms[field]
            rows.append([label, field, len(arms), f"{arms.pair_count.sum():,}",
                         f"{data.min():.4f}", summary(data), f"{data.max():.4f}"])
    table(["Method, league arms with 10+ pairs", "Value", "n pitchers", "n pairs",
           "Min", "Median [Q1, Q3]", "Max"], rows)
    print(f"Current pairing across all pitchers: n={len(pairs):,} cross-family"
          f" adjacent pairs, {pairs.pitcher.nunique():,} pitchers before the 10-pair gate.")
    rows = []
    for n in N_VALUES:
        halves = split_values(pairs, ["tunnel", "plate", "ratio"], n)
        score = halves.plate / halves.tunnel.clip(lower=1e-6)
        # Equal N and a fixed shrinkage target make this affine within each half.
        rows.append(reliability_row("Current ratio of means, eligible cross-family pairs",
                                    n, score))
        rows.append(reliability_row("Mean of pair ratios, same current eligible pairs",
                                    n, halves.ratio))
    reliability_table(rows, "pairs")
    rows = release_height(fixed, current, cohort, "Current")
    rows.extend(release_height(legacy, old, cohort, "Historical"))
    table(["Method", "Filter", "Value vs release z", "n pitchers", "n pairs",
           "n height pitches", "Pearson r"], rows)

    # The historical comparison preceded the adjacency change. Rank each full
    # league pool, then compare tag flags only for mutually qualified pitchers.
    geometry_fix = tunnel_scores(tunnel_pairs(fixed, allow_gap=True))
    bf = df[df.events.notna()].groupby("pitcher").size()
    rows = []
    for version, new in (("Geometry/aggregation fix only", geometry_fix),
                         ("Current including adjacency fix", current)):
        common = old[["pct", "pair_count"]].join(new[["pct", "pair_count"]],
                                                lsuffix="_old", rsuffix="_new", how="inner")
        common = common.join(bf.rename("bf")).query("bf >= 75")
        for mask, label in ((common.index.isin(cohort), DEFAULT),
                            (common.pair_count_old.ge(150) & common.pair_count_new.ge(150),
                             "150+ pairs under both versions"),
                            (common.bf.ge(75), ALL)):
            eligible = common[mask]
            tag_old = eligible.pct_old.ge(75)
            tag_new = eligible.pct_new.ge(75)
            rows.append([version + ", " + label, len(eligible), f"{eligible.bf.sum():,}",
                         int((tag_old & tag_new).sum()), int((tag_old & ~tag_new).sum()),
                         int((~tag_old & tag_new).sum()), f"{100 * (tag_old != tag_new).mean():.3f}%",
                         f"{eligible.pct_old.corr(eligible.pct_new, method='spearman'):.6f}"])
    table(["Filter, also 75+ local completed BF and both league scores",
           "n pitchers", "n BF", "Kept tag", "Lost", "Gained", "Changed", "Rank Spearman"], rows)

def physics_spin(df):
    elevation_ft = {
        "ARI": 1060, "AZ": 1060, "ATL": 1050, "BAL": 30, "BOS": 20, "CHC": 600,
        "CWS": 600, "CIN": 490, "CLE": 650, "COL": 5200, "DET": 600, "HOU": 40,
        "KC": 750, "LAA": 160, "LAD": 500, "MIA": 10, "MIL": 600, "MIN": 840,
        "NYM": 20, "NYY": 50, "OAK": 20, "ATH": 30, "PHI": 20, "PIT": 730,
        "SD": 20, "SEA": 20, "SF": 0, "STL": 460, "TB": 20, "TEX": 550,
        "TOR": 300, "WSH": 30,
    }
    levels = {
        "FF": 1.062, "SI": 0.912, "FC": 1.915, "CH": 1.053, "FS": 1.152,
        "CU": 1.215, "KC": 1.244, "SL": 1.650, "ST": 1.032, "SV": 1.054,
    }
    middle = (time_to_y(df, df.release_pos_y.fillna(54)) + time_to_y(df, PLATE)) / 2
    velocity = df[VELOCITY].to_numpy() + df[ACCELERATION].to_numpy() * middle.to_numpy()[:, None]
    speed = np.linalg.norm(velocity, axis=1)
    direction = velocity / speed[:, None]
    acceleration = df[ACCELERATION].to_numpy() + [0, 0, GRAVITY]
    perpendicular = acceleration - (acceleration * direction).sum(axis=1)[:, None] * direction
    speed_m = speed * .3048
    radius_m = 9.125 / (2 * np.pi) * .0254
    air_density = 1.19 * np.exp(-df.home_team.map(elevation_ft).fillna(300) / 27_000)
    lift = np.linalg.norm(perpendicular, axis=1) * .3048 / (
        .5 * air_density * np.pi * radius_m ** 2 * speed_m ** 2 / .145)
    spin_factor = radius_m * df.release_spin_rate * (2 * np.pi / 60) / speed_m
    pitch_type = df.pitch_type.replace({"FA": "FF", "CS": "CU", "SC": "CH"})
    estimate = np.where(lift < .15, lift / 1.5, (lift - .09) / .6)
    return (estimate / spin_factor.where(spin_factor > 0) * pitch_type.map(levels).fillna(1))


def spin_summary(df, estimate, old=False):
    excluded = {"KN", "EP", "PO", "IN", "FO"}
    values = estimate.clip(0, 1).where(~df.pitch_type.isin(excluded))
    types = df.assign(efficiency=values).groupby(["pitcher", "pitch_type"]).efficiency.agg(
        count="count", raw="mean" if old else "median").query("count >= 10").copy()
    weight = (types["count"] / STABILIZATION["spin_efficiency"]).clip(upper=1)
    league_mean = types.raw.mean() if old else types.groupby("pitch_type").raw.transform("mean")
    types["weighted"] = weight * types.raw + (1 - weight) * league_mean
    types["rating"] = (types.weighted if old else types.groupby("pitch_type").weighted.rank(pct=True))
    totals = types.groupby("pitcher")["count"].sum()
    arms = pd.DataFrame({"valid": totals})
    for field in ("weighted", "rating"):
        arms[field] = (types[field] * types["count"]).groupby("pitcher").sum() / totals
    arms["pct"] = arms.rating.rank(pct=True) * 100
    return arms


def spin_report(df, cohort):
    print("## 6. Spin efficiency and slider share")
    old_denom = .00153 * df.release_spin_rate / df.release_speed * 12
    old_estimate = np.hypot(df.pfx_x, df.pfx_z) / old_denom.where(old_denom > 0)
    modern = spin_summary(df, physics_spin(df))
    legacy = spin_summary(df, old_estimate, old=True)
    pitch_counts = df.assign(slider=df.pitch_type.isin(["SL", "ST"])).groupby("pitcher").agg(
        all_pitches=("pitcher", "size"), sliders=("slider", "sum"))
    rows = []
    for label, summary_frame in (("Current physics fallback", modern), ("Historical clipped", legacy)):
        for filter_name, ids in ((DEFAULT, cohort), ("All arms with eligible spin groups",
                                                      summary_frame.index)):
            frame = summary_frame.loc[summary_frame.index.intersection(ids)].join(pitch_counts)
            share = frame.sliders / frame.all_pitches
            for field in ("weighted", "pct"):
                rows.append([label, filter_name, field, len(frame), f"{frame.valid.sum():,}",
                             f"{frame.sliders.sum():,}/{frame.all_pitches.sum():,}",
                             f"{frame[field].corr(share):.6f}",
                             f"{frame[field].corr(share, method='spearman'):.6f}"])
    table(["Spin method, 10+ valid pitches/type", "Pitcher filter", "Spin measure", "n pitchers",
           "n valid spin pitches used", "SL+ST n / total pitches", "Pearson r", "Spearman rho"], rows)


def release_scatter(df):
    release = df.dropna(subset=["release_pos_x", "release_pos_z"])
    group = release.groupby("pitcher")[["release_pos_x", "release_pos_z"]]
    centers = group.transform("mean")
    dist = np.hypot(release.release_pos_x - centers.release_pos_x,
                    release.release_pos_z - centers.release_pos_z)
    counts = group.size()
    qualified = counts[counts >= 300].index
    scatter = dist[release.pitcher.isin(qualified)]
    arms = scatter.groupby(release.pitcher).mean()
    release_sd = group.std().loc[qualified]
    print(f"Release scatter sensitivity (pitchers with 300+ complete release positions,"
          f" all types, n={len(arms):,} pitchers and {len(scatter):,} pitches): median"
          f" pitcher mean radial deviation from own release centroid = {12 * arms.median():.6f} in,"
          f" median pitcher vertical SD = {12 * release_sd.release_pos_z.median():.6f} in,"
          f" median pitcher horizontal SD = {12 * release_sd.release_pos_x.median():.6f} in.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true", help="use statcast_test.parquet")
    args = parser.parse_args()
    path = DATA / ("statcast_test.parquet" if args.test else "statcast_2025.parquet")
    df = pd.read_parquet(path, columns=INPUT)
    df[FIELDS + ["release_pos_x", "release_pos_y", "release_pos_z", "release_extension",
                 "release_speed", "release_spin_rate"]] = df[
                     FIELDS + ["release_pos_x", "release_pos_y", "release_pos_z",
                               "release_extension", "release_speed", "release_spin_rate"]
                 ].astype("float64")
    total = df.groupby("pitcher").size()
    ff_count = df[df.pitch_type.isin(_FASTBALLS) & df.release_speed.notna()].groupby("pitcher").size()
    cohort = total[total >= 300].index.intersection(ff_count[ff_count >= 150].index)
    print(f"Input: {path.as_posix()}, n={len(df):,} pitches (all rows). Default cohort:"
          f" n={len(cohort):,} pitchers, {total.loc[cohort].sum():,} pitches, 300+ total pitches"
          " and 150+ FF/SI/FT with recorded release speed.")
    print()
    movement_fields(df)
    compare_break_models(df)
    break_reliability(df)
    ride_whiffs(df, cohort)
    late_break(df)
    release_scatter(df)
    tunnel_report(df, cohort)
    spin_report(df, cohort)


if __name__ == "__main__":
    main()
