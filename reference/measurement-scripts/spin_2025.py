"""Measure spin coverage, reliability, whiff correlations, and axis deviation.

Input: baseball_construction/data/raw/statcast_2025.parquet, 711,897
regular-season pitches. Pass a parquet filename to use the development fixture.
Coverage uses the full file. Split halves use pitcher and pitch-type-specific
valid observations. Whiff correlations require 100 pitches of the relevant
type or group. Axis deviation uses pitches with both axis and nonzero break.
Each result prints its filter and sample size.
"""

from pathlib import Path
import sys

import numpy as np
import pandas as pd
from pyarrow.parquet import ParquetFile

sys.path.insert(0, "baseball_construction")
from modules.pitch_aggregates import SWING_EVENTS, WHIFF_EVENTS


DATA = Path("baseball_construction/data/raw")
ORDER = ["game_date", "game_pk", "at_bat_number", "pitch_number"]
TYPES = ["FF", "SI", "FC", "SL", "ST", "CU", "KC", "CH", "FS"]
SPIN_GROUPS = {"FF": ["FF"], "SL+ST": ["SL", "ST"], "CU": ["CU"]}


def quartiles(values):
    return ", ".join(f"{v:.3f}" for v in values.quantile([0.25, 0.5, 0.75]))


def wrap_signed(degrees):
    return (degrees + 180) % 360 - 180


def coverage(pitches, spin_columns):
    for col in spin_columns:
        valid = pitches[col].dropna()
        print(f"{col}: n={len(valid):,}/{len(pitches):,} pitches; "
              f"{len(valid) / len(pitches):.6%}; range={valid.min()} to {valid.max()}")
    for pitch_type in TYPES:
        rows = pitches.loc[pitches.pitch_type.eq(pitch_type), "release_spin_rate"]
        valid = rows.dropna()
        q1, _, q3 = valid.quantile([0.25, 0.5, 0.75])
        print(f"{pitch_type}: n={len(valid):,}/{len(rows):,} pitches with spin rate; "
              f"Q1, median, Q3={quartiles(valid)}; IQR width={q3-q1:.3f}")


def reliability(pitches):
    print("Reliability: chronological by", ", ".join(ORDER))
    order = pitches.dropna(subset=["pitcher", *ORDER]).sort_values(ORDER)
    print(f"Missing pitcher/order fields: {len(pitches) - len(order):,}/{len(pitches):,} pitches")
    print(f"Duplicate pitcher/order keys: {order.duplicated(['pitcher', *ORDER]).sum():,}"
          f"/{len(order):,} pitches")
    for label, column in [("FF", "release_spin_rate"), ("SL+ST", "release_spin_rate"),
                          ("FF", "spin_axis")]:
        rows = order.loc[order.pitch_type.isin(SPIN_GROUPS[label]), ["pitcher", column]].dropna()
        # With the origin at 180°, the FF mean uses nearby directions at
        # either endpoint consistently. The raw-degree result is also printed.
        rows["value"] = rows[column] if column != "spin_axis" else wrap_signed(rows[column] - 180)
        sequence = rows.groupby("pitcher").cumcount()
        for size in (25, 50, 150):
            capped = sequence.lt(2 * size)
            groups = rows.loc[capped].groupby(["pitcher", sequence.loc[capped].mod(2)])
            halves = groups[["value", column]].mean().loc[groups.size().eq(size)].unstack()
            if not {0, 1}.issubset(halves.columns.get_level_values(1)):
                print(f"{label} {column}: N={size}; n=0 qualifying pitchers")
                continue
            halves = halves.dropna()
            r = halves["value"][0].corr(halves["value"][1])
            raw = halves[column][0].corr(halves[column][1])
            print(f"{label} {column}: chronological odd/even, first N={size} valid per half; "
                  f"n={len(halves):,} pitchers, {2 * size * len(halves):,} pitches; "
                  f"r={r:.6f}; SB={2 * r / (1 + r):.6f}"
                  + (f"; raw degrees r={raw:.6f}; raw SB={2 * raw / (1 + raw):.6f}"
                     if column == "spin_axis" else ""))


def whiff_correlations(pitches):
    print("Whiffs: spin and velocity means on paired observations. Whiff rate on all swings.")
    for label, types in SPIN_GROUPS.items():
        rows = pitches.loc[pitches.pitch_type.isin(types)].copy()
        rows["swing"] = rows.description.isin(SWING_EVENTS)
        rows["whiff"] = rows.description.isin(WHIFF_EVENTS)
        grouped = rows.groupby("pitcher")
        outcomes = grouped.agg(pitches=("pitch_type", "size"), swings=("swing", "sum"),
                               whiffs=("whiff", "sum"))
        paired = rows.dropna(subset=["release_spin_rate", "release_speed"]).groupby("pitcher")
        inputs = paired.agg(spin=("release_spin_rate", "mean"), velocity=("release_speed", "mean"),
                            measured=("release_spin_rate", "size"))
        cohort = outcomes.query("pitches >= 100 and swings > 0").join(inputs).dropna()
        cohort["whiff_rate"] = cohort.whiffs / cohort.swings
        cohort["rpm_per_mph"] = cohort.spin / cohort.velocity
        for metric in (["spin", "rpm_per_mph"] if label == "FF" else ["spin"]):
            if len(cohort) < 3 or cohort.velocity.nunique() < 2:
                print(f"{label} {metric}: n={len(cohort):,}; insufficient for partial correlation")
                continue
            covariate = np.column_stack([np.ones(len(cohort)), cohort.velocity.to_numpy(dtype=float)])
            values = cohort[[metric, "whiff_rate"]].to_numpy(dtype=float)
            coefficients = np.linalg.lstsq(covariate, values, rcond=None)[0]
            residuals = values - covariate @ coefficients
            partial = np.corrcoef(residuals.T)[0, 1]
            raw = np.corrcoef(values.T)[0, 1]
            print(f"{label} {metric}: 100+ type pitches, positive swings, paired spin/velocity; "
                  f"n={len(cohort):,} pitchers, {cohort.pitches.sum():,} pitches, "
                  f"{cohort.measured.sum():,.0f} paired measurements, {cohort.swings.sum():,} swings; "
                  f"r={raw:.6f}; velocity-partial r={partial:.6f}")


def axis_deviation(pitches):
    rows = pitches.dropna(subset=["spin_axis", "pfx_x", "pfx_z"])
    rows = rows.loc[rows.pfx_x.ne(0) | rows.pfx_z.ne(0)].copy()
    # Catcher's view: positive x is catcher's right, positive z is up.
    # 0° is down, 90° right, 180° up, 270° left.
    rows["observed"] = np.degrees(np.arctan2(rows.pfx_x, -rows.pfx_z)) % 360
    rows["deviation"] = wrap_signed(rows.observed - rows.spin_axis)
    for pitch_type in ["FF", "SI", "CH", "FS"]:
        type_rows = rows.loc[rows.pitch_type.eq(pitch_type)]
        for label, part in [("all hands", type_rows), *type_rows.groupby("p_throws")]:
            deviation = part.deviation
            q1, _, q3 = deviation.quantile([0.25, 0.5, 0.75])
            print(f"{pitch_type} {label}: n={len(part):,} pitches with axis and nonzero complete break; "
                  f"deviation Q1, median, Q3={quartiles(deviation)}; IQR width={q3-q1:.3f}")
    for (pitch_type, hand), part in rows.loc[rows.pitch_type.isin(["FF", "CU"])].groupby(
        ["pitch_type", "p_throws"]
    ):
        print(f"Convention check {pitch_type} {hand}: n={len(part):,} complete pitches; "
              f"median x={part.pfx_x.median():.3f}, z={part.pfx_z.median():.3f}; "
              f"median spin axis={part.spin_axis.median():.3f}, "
              f"observed direction={part.observed.median():.3f}, "
              f"wrapped deviation={part.deviation.median():.3f}")


def main():
    path = DATA / (sys.argv[1] if len(sys.argv) > 1 else "statcast_2025.parquet")
    file = ParquetFile(path)
    names = file.schema_arrow.names
    spin_columns = [name for name in names if "spin" in name.lower()]
    columns = ["game_type", "pitcher", "p_throws", "pitch_type", "description",
               "release_speed", "pfx_x", "pfx_z", *ORDER, *spin_columns]
    pitches = pd.read_parquet(path, columns=columns)
    print(f"{path}: n={len(pitches):,} rows, {len(names)} schema columns; "
          f"game types={pitches.game_type.value_counts(dropna=False).to_dict()}")
    print(f"Spin-named columns: {spin_columns}")
    print("Potential active-spin, efficiency, gyro, or seam fields:",
          [name for name in names if any(term in name.lower()
                                       for term in ("active", "efficiency", "gyro", "seam"))])
    for folder in [DATA.parent, Path("baseball_construction/modules/processed")]:
        matches = sorted(str(path) for path in folder.rglob("*")
                         if path.is_file() and "spin" in path.name.lower())
        print(f"Spin files under {folder} (exists={folder.exists()}): {matches}")
    coverage(pitches, spin_columns)
    reliability(pitches)
    whiff_correlations(pitches)
    axis_deviation(pitches)


if __name__ == "__main__":
    main()
