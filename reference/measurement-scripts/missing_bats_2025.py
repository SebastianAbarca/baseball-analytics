"""Measure pitch descriptions, whiff denominators, and the swing frontier.

Read selected columns of statcast_2025.parquet (711,897 regular-season rows,
excluding the Tokyo Series), or statcast_test.parquet with --test. Default
pitchers have 300+ pitches and 150+ recorded-speed FF/SI/FT. Output states
the actual n and any metric-specific filters. Run with Python -B.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, "baseball_construction")
from modules.pitch_aggregates import (
    CSW_EVENTS,
    SWING_EVENTS,
    WHIFF_EVENTS,
    _FASTBALLS,
    _contact_quality_flags,
)
from modules.pitcher_traits import OUT_PITCH_WHIFF_FLOOR, OUT_PITCH_WHIFF_FLOOR_OTHER


ORDER = ["game_date", "game_pk", "at_bat_number", "pitch_number"]
DEFAULT = "Default (300+ pitches, 150+ speed-tracked FF/SI/FT)"
OUT_FASTBALLS = {"FF", "FA", "FT", "SI", "FC"}
HISTORICAL_WHIFFS = {"swinging_strike", "swinging_strike_blocked", "foul_tip"}


def table(*columns):
    row(*columns)
    row(*(["---"] * len(columns)))


def row(*fields):
    print("| " + " | ".join(str(field) for field in fields) + " |")


def pct(rate):
    return f"{100 * rate:.4f}%" if pd.notna(rate) else "—"


def count(n):
    return f"{n:,.0f}"


def rate_summary(pitches, arms, label):
    print(f"\n{label}, n={len(arms):,} pitchers and {len(pitches):,} pitch rows.\n")
    table("Rate", "Filter and population", "Numerator n", "Denominator n", "Rate")
    for metric, numerator, denominator in [
        ("Whiff per swing", "whiff", "swing"),
        ("Swinging strikes per pitch", "whiff", "pitch"),
        ("CSW per pitch", "csw", "pitch"),
        ("Swings per pitch", "swing", "pitch"),
        ("Called strikes per pitch", "called", "pitch"),
    ]:
        num = pitches[numerator].sum()
        den = len(pitches) if denominator == "pitch" else pitches[denominator].sum()
        row(metric, label, count(num), count(den), pct(num / den) if den else "—")


def split(pitches, metric, unit, label):
    seq = pitches.groupby("pitcher").cumcount()
    for n in (25, 50, 150):
        use = seq.lt(2 * n)
        grouped = pitches.loc[use, metric].groupby(
            [pitches.loc[use, "pitcher"], seq[use] % 2]
        )
        sizes = grouped.size().unstack().reindex(columns=[0, 1])
        eligible = sizes.eq(n).all(axis=1)
        values = grouped.mean().unstack().reindex(columns=[0, 1]).loc[eligible]
        r = values[0].corr(values[1]) if len(values) > 1 else np.nan
        row(label, "Thrown-order odd/even, first N each", n, count(len(values)),
            f"{2 * n * len(values):,} {unit}", f"{r:.6f}", f"{2*r/(1+r):.6f}",
            f"{n*(1-r)/r:.3f}" if r > 0 else "—")


def outcome_rates(pitches, arms, cohort):
    rate_summary(pitches, arms, "All local regular-season pitch rows")
    delivered = pitches[~pitches.description.isin({"automatic_ball", "automatic_strike"})]
    rate_summary(delivered, arms.loc[delivered.pitcher.unique()], "Local rows excluding automatic balls/strikes")
    rate_summary(cohort, arms.loc[cohort.pitcher.unique()], DEFAULT)
    a = arms.loc[cohort.pitcher.unique()]
    print()
    table("Rate", "Filter (one weight per pitcher)", "n pitchers", "n denominator",
          "Min", "P10", "Q1", "Median", "Q3", "P90", "Max", "Mean", "SD (pp)")
    for key, name, den in [
        ("per_swing", "Whiff per swing", "swing"),
        ("per_pitch", "Swinging strikes per pitch", "pitch"),
        ("csw_rate", "CSW per pitch", "pitch"),
    ]:
        v = a[key]
        row(name, DEFAULT, count(len(v)), count(a[den].sum()),
            *map(pct, v.quantile([0, .1, .25, .5, .75, .9, 1])),
            pct(v.mean()), f"{100*v.std():.4f}")
    print()
    table("Metric and population (each player has N+ units per half)", "Split design",
          "N/half", "n pitchers", "n units used", "Pearson r", "Spearman–Brown",
          "k (same unit)")
    for data, label in [(cohort, DEFAULT), (pitches, "League (no full-season floor)")]:
        split(data[data.swing], "whiff", "swings", f"Whiff/swing, {label}")
        split(data, "whiff", "pitch rows", f"SwStr/pitch, {label}")
        split(data, "csw", "pitch rows", f"CSW/pitch, {label}")


def denominator_relationship(a):
    w, s, y = a.per_swing, a.swing_rate, a.per_pitch
    csw, called = a.csw_rate, a.called_rate
    context = f"{DEFAULT}, n={len(a):,} pitchers, {a.pitch.sum():,} pitches, {a.swing.sum():,} swings"
    table("Comparison", "Filter and n", "Pearson r", "Spearman rho")
    for label, x, z in [
        ("Whiff per swing vs SwStr per pitch", w, y),
        ("Swing rate vs SwStr per pitch", s, y),
        ("Swing rate vs whiff per swing", s, w),
        ("Called strike rate vs SwStr per pitch", called, y),
        ("CSW vs SwStr per pitch", csw, y),
        ("CSW vs called strike rate", csw, called),
        ("Strikeouts per completed PA vs whiff per swing", a.k / a.completed, w),
        ("Strikeouts per completed PA vs SwStr per pitch", a.k / a.completed, y),
        ("Strikeouts per completed PA vs CSW per pitch", a.k / a.completed, csw),
    ]:
        n = context + f", {a.completed.sum():,} completed PA" if label.startswith("Strikeouts") else context
        row(label, n, f"{x.corr(z):.6f}", f"{x.corr(z, method='spearman'):.6f}")
    if len(a) < 3:
        return
    # Centered identity: w*s = mean(w)*mean(s) + w_part + s_part + interaction.
    # Covariance shares add to 1 and split joint covariance symmetrically.
    parts = pd.DataFrame({
        "Whiff component": s.mean() * (w - w.mean()),
        "Swing component": w.mean() * (s - s.mean()),
        "Interaction": (w - w.mean()) * (s - s.mean()),
    })
    share = parts.apply(lambda v: v.cov(y) / y.var())
    for label, value in share.items():
        print(f"\n{label} share of SwStr variance via covariance with SwStr: {pct(value)} ({context}).")
    constant_swing = w * s.mean()
    gap = y - constant_swing
    print(f"\nHolding swing rate at the unweighted pitcher mean {pct(s.mean())}, "
          f"absolute difference from observed SwStr averages {100 * gap.abs().mean():.4f} pp "
          f"and ranges from {100 * gap.min():+.4f} to {100 * gap.max():+.4f} pp ({context}).")
    print(f"\nRegression of SwStr on whiff per swing alone gives R²={w.corr(y)**2:.6f}, "
          f"leaving {pct(1-w.corr(y)**2)} outside the linear relationship ({context}).")
    ranks = pd.DataFrame({"per_swing": w.rank(ascending=False),
                          "per_pitch": y.rank(ascending=False)})
    shift = ranks.per_swing - ranks.per_pitch
    change = shift.abs()
    print()
    table("Absolute shift in rank (average ranks for ties)", "Filter and n", "n pitchers")
    row("0", context, count(change.eq(0).sum()))
    row(">0–<10", context, count((change.gt(0) & change.lt(10)).sum()))
    for label, low, high in [("10–<25", 10, 25), ("25–<50", 25, 50),
                             ("50–<100", 50, 100), ("100+", 100, np.inf)]:
        row(label, context, count((change.ge(low) & change.lt(high)).sum()))
    decile_size = int(np.ceil(len(w) / 10))
    top_w = w.ge(w.nlargest(decile_size).min())
    top_y = y.ge(y.nlargest(decile_size).min())
    print(f"\nAbsolute shift mean {change.mean():.2f}, median {change.median():.2f}, "
          f"max {change.max():g} ranks. Top-decile lists (ceil n/10, include ties "
          f"at the cutoff) overlap at {(top_w & top_y).sum()} pitchers "
          f"out of {top_w.sum()} per-swing and {top_y.sum()} per-pitch leaders ({context}).")
    print()
    table("Pitcher MLBAM and extreme", "Filter", "n pitches", "n swings", "n whiffs",
          "Whiff/swing", "Swing rate", "SwStr/pitch", "Rank per swing → per pitch")
    for who, label in [(shift.idxmax(), "most up"), (shift.idxmin(), "most down")]:
        p = a.loc[who]
        row(f"{who} ({label})", DEFAULT, count(p.pitch), count(p.swing), count(p.whiff),
            pct(p.per_swing), pct(p.swing_rate), pct(p.per_pitch),
            f"{ranks.loc[who, 'per_swing']:g} → {ranks.loc[who, 'per_pitch']:g}")


def fit(sample, features):
    x = sample[features].to_numpy(dtype=float)
    design = np.column_stack([np.ones(len(x)), x])
    y = sample.per_pitch.to_numpy(dtype=float)
    coeff = np.linalg.lstsq(design, y, rcond=None)[0]
    resid = y - design @ coeff
    return 1 - (resid @ resid) / ((y - y.mean()) @ (y - y.mean())), coeff, pd.Series(resid, index=sample.index)


def velocity(a, cohort):
    fast = cohort[cohort.pitch_type.isin(_FASTBALLS) & cohort.release_speed.notna()]
    ff = fast[fast.pitch_type.eq("FF")]
    fields = ["release_speed", "release_spin_rate", "release_extension", "pfx_z", "abs_pfx_x"]
    models = [
        (fast, ["release_speed"], "FF/SI/FT speed (velocity.md definition)"),
        (ff, ["release_speed"], "FF-only speed (at least one tracked FF)"),
        (ff[ff.pitcher.map(ff.groupby("pitcher").size()).ge(150)],
         ["release_speed"], "FF-only speed (150+ tracked FF)"),
    ]
    complete = ff.dropna(subset=fields)
    common_label = "FF common tracked sample"
    models.extend([
        (complete, ["release_speed"], common_label),
        *((complete, ["release_speed", field], common_label) for field in fields[1:]),
        (complete, fields, common_label),
        (fast.dropna(subset=["release_speed", "effective_speed", "release_extension"]),
         ["release_speed", "release_extension"], "FF/SI/FT common radar/effective/extension sample"),
        (fast.dropna(subset=["release_speed", "effective_speed", "release_extension"]),
         ["effective_speed", "release_extension"], "FF/SI/FT common radar/effective/extension sample"),
    ])
    table("Predictors of all-pitch SwStr", "Filter, unweighted pitchers in default cohort",
          "n pitchers", "n predictor pitches", "n outcome pitches", "Base Pearson r",
          "Base R²", "Full R²", "ΔR²", "Partial r (one addition)")
    notes = []
    for data, features, label in models:
        sample = data.groupby("pitcher")[features].mean().join(a[["per_pitch", "pitch"]])
        if len(sample) <= len(features):
            continue
        base, coeff, residual = fit(sample, features[:1])
        full, full_coeff, _ = fit(sample, features)
        partial = np.sign(full_coeff[-1]) * np.sqrt(max(0, (full-base)/(1-base))) if len(features) == 2 else np.nan
        row(", ".join(features), label, count(len(sample)), count(len(data)), count(sample.pitch.sum()),
            f"{sample[features[0]].corr(sample.per_pitch):.6f}", f"{base:.6f}",
            f"{full:.6f}", f"{full-base:.6f}", f"{partial:.6f}" if len(features) == 2 else "—")
        if label.startswith("FF/SI/FT speed"):
            limit = sample.release_speed.agg(["min", "max"])
            notes.append(f"Slope {100*coeff[1]:+.6f} pp/mph, intercept {coeff[0]:+.6f} "
                         f"(rate fraction). Mean speed {limit['min']:.4f}–{limit['max']:.4f} mph "
                         f"implies {100*coeff[1]*(limit['max']-limit['min']):.4f} pp end to end. "
                         f"Residual vs raw SwStr Pearson {residual.corr(sample.per_pitch):.6f}, "
                         f"Spearman {residual.corr(sample.per_pitch, method='spearman'):.6f}. "
                         f"Unexplained variance {pct(1-base)}. {label}, {DEFAULT}, "
                         f"n={len(sample):,} pitchers, {len(data):,} speed pitches and {sample.pitch.sum():,} outcome pitches.")
    for note in notes:
        print(f"\n{note}")

    ff_outcomes = cohort[cohort.pitch_type.eq("FF")].groupby("pitcher").agg(
        ff=("pitch_type", "size"), swings=("swing", "sum"), whiffs=("whiff", "sum")
    )
    tracked = ff.dropna(subset=["pfx_z"]).groupby("pitcher").agg(
        speed=("release_speed", "mean"), ride=("pfx_z", "mean"), tracked=("pfx_z", "size")
    )
    paired = tracked.join(ff_outcomes).query("swings > 0")
    if len(paired) > 2:
        whiff_rate = paired.whiffs / paired.swings
        design = np.column_stack([np.ones(len(paired)), paired.speed])
        responses = np.column_stack([paired.ride, whiff_rate])
        resid = responses - design @ np.linalg.lstsq(design, responses, rcond=None)[0]
        print(f"\nFF vertical break vs FF whiff per swing: raw r={paired.ride.corr(whiff_rate):.6f}, "
              f"partial r={np.corrcoef(resid.T)[0, 1]:.6f} controlling for mean FF speed. "
              f"{DEFAULT}, n={len(paired):,} pitchers with jointly tracked FF speed/ride "
              f"and at least one FF swing, {paired.ff.sum():,} FF, {paired.tracked.sum():,} "
              f"jointly tracked FF, {paired.swings.sum():,} FF swings.")


def foul_tip_check(pitches):
    eligible = pitches[pitches.swing & pitches.pitch_type.notna()]
    grouped = eligible.groupby(["pitcher", "pitch_type"]).agg(
        swings=("swing", "size"), tips=("tip", "sum")
    )
    table("Local sample", "n pitcher × type rows", "n swings", "n tips",
          "Rows affected", "Pooled drop (pp)", "Median row drop (pp)", "Min–max row drop (pp)")
    for data, label in [(grouped, "All typed groups with a swing"),
                        (grouped[grouped.swings.ge(100)], "Typed groups with 100+ swings")]:
        delta = 100 * data.tips / data.swings
        if not data.empty:
            row(label, count(len(data)), count(data.swings.sum()), count(data.tips.sum()),
                count(data.tips.gt(0).sum()), f"{100*data.tips.sum()/data.swings.sum():.4f}",
                f"{delta.median():.4f}", f"{delta.min():.4f}–{delta.max():.4f}")
    n = pitches.swing.sum()
    print(f"\nAll local canonical swings, n={n:,}: with foul tips {pct(pitches.whiff.sum()/n)}, "
          f"with foul tips as contact {pct((pitches.whiff.sum()-pitches.tip.sum())/n)} "
          f"({pitches.tip.sum():,} foul tips).")


def out_pitch_replay(pitches, default_ids):
    typed = pitches[pitches.pitch_type.notna() & pitches.pitch_type.ne("")
                    & ~pitches.pitch_type.isin({"PO", "EP", "SC"})].copy()
    typed["historical_whiff"] = typed.description.isin(HISTORICAL_WHIFFS)
    totals = typed.groupby("pitcher").size()
    grouped = typed.groupby(["pitcher", "p_throws", "pitch_type"], as_index=False).agg(
        n=("pitch_type", "size"), current=("whiff", "sum"),
        historical=("historical_whiff", "sum"), swings=("swing", "sum"),
    )
    for col in ["current", "historical"]:
        grouped[col] /= grouped.n
    grouped["usage"] = grouped.n / grouped.pitcher.map(totals)
    pool = grouped[grouped.n.ge(50) & grouped.pitcher.map(totals).ge(150)].copy()
    bf = pitches.drop_duplicates(["pitcher", "game_pk", "at_bat_number", "batter"]).groupby("pitcher").size()
    knuckle = pool.loc[pool.pitch_type.eq("KN") & pool.usage.round(4).ge(.30), "pitcher"]
    non_fb = pool[~pool.pitch_type.isin(OUT_FASTBALLS | {"KN", "EP"}) & ~pool.pitcher.isin(knuckle)].copy()
    cand = non_fb[non_fb.usage.round(4).ge(.05) |
                  ~non_fb.pitcher.isin(non_fb.loc[non_fb.usage.round(4).ge(.05), "pitcher"])]
    print()
    table("Replay definition", "Filter", "n pitchers", "n typed pitches",
          "Ungated n (%)", "Floor-only n (%)", "Floor and BF evidence n (%)")
    bassitt = []
    overlap = {}
    for col in ["historical", "current"]:
        rank = cand[col].round(4) * cand.usage.round(4)
        top = cand.assign(leverage=rank).sort_values("leverage", ascending=False).drop_duplicates("pitcher")
        floor = top.pitch_type.map(OUT_PITCH_WHIFF_FLOOR).fillna(OUT_PITCH_WHIFF_FLOOR_OTHER)
        hits = top.loc[top[col].round(4).map(lambda rate: round(float(rate), 3)).ge(floor)]
        gated = hits[hits.pitcher.map(bf).ge(75)]
        for ids, label in [(pool.pitcher.unique(), "Pitch-mix profiles with 150+ typed pitches and a type with 50+"),
                           (default_ids, DEFAULT)]:
            sub = [len(ids), totals.reindex(ids).sum()]
            if not len(ids):
                continue
            incidence = [data.pitcher.isin(ids).sum() for data in (top, hits, gated)]
            row(col, label, *map(count, sub), *(f"{n:,} ({pct(n/sub[0])})" for n in incidence))
        bassitt.extend((col, pitch.pitch_type, pitch.n, pitch[col], pitch.swings, pitch.usage,
                        pitch.pitcher in gated.pitcher.values) for _, pitch in top[top.pitcher.eq(605135)].iterrows())
        overlap[col] = set(zip(gated.pitcher, gated.pitch_type))
    for col, code, n, rate, swings, usage, passes in bassitt:
        print(f"\nChris Bassitt ({col} selection, n=1 2025 pitch-mix profile): {code}, "
              f"n={n:,} of {totals[605135]:,} typed pitches ({pct(usage)}), {swings:,} swings, "
              f"{pct(rate)} whiffs/pitch, floor + BF {'passes' if passes else 'fails'} "
              f"({bf[605135]} local BF).")
    print("\nThe floor + BF replays disagree on "
          f"{len(overlap['current'] ^ overlap['historical']):,} pitcher × selected-type tags, "
          f"n={pool.pitcher.nunique():,} eligible 2025 pitch-mix profiles.")
    print()
    table("Pitch type", "Filter", "n pitcher × type rows", "n pitches", "Historical median",
          "Historical P80", "Canonical P80", "Configured floor")
    thresholds = pool[pool.n.ge(100) & ~pool.pitch_type.isin(OUT_FASTBALLS)]
    for code, g in [*thresholds.groupby("pitch_type"), ("Pooled non-fastballs", thresholds)]:
        row(code, "2025 pitch-mix profiles, 100+ of type", count(len(g)), count(g.n.sum()),
            pct(g.historical.median()), pct(g.historical.round(4).quantile(.8)), pct(g.current.round(4).quantile(.8)),
            pct(OUT_PITCH_WHIFF_FLOOR.get(code, OUT_PITCH_WHIFF_FLOOR_OTHER)))


def frontier(pitches):
    _contact_quality_flags(pitches)
    swings = pitches[pitches.swing].assign(contact=lambda d: ~d.whiff)
    bbe = pitches[pitches._bbe]
    hitter = swings.groupby("batter").agg(swings=("swing", "size"), contact=("contact", "mean"),
                                        speed=("bat_speed", "mean"))
    hitter = hitter.join(bbe.groupby("batter").agg(
        bbe=("_bbe", "size"), estimated=("estimated_woba_using_speedangle", "count"),
        xcon=("estimated_woba_using_speedangle", "mean"),
        xcon_sum=("estimated_woba_using_speedangle", "sum"),
    ))
    pa = pitches.assign(k=pitches.events.isin(["strikeout", "strikeout_double_play"]),
                        terminal=pitches.events.notna())
    hitter = hitter.join(pa.groupby("batter").agg(
        pa=("_woba_den", "sum"), xnum=("_woba_num", "sum"), k=("k", "sum"),
        terminal=("terminal", "sum"),
    ))
    base = hitter[hitter.swings.ge(150) & hitter.bbe.ge(50)].dropna(subset=["speed"])
    filtered = base[base.pa.ge(100)]
    table("Population", "Bat speed / contact group", "n batters", "n swings",
          "n tracked BBE with xwOBA / n tracked BBE", "n wOBA PA", "n terminal PA",
          "xwOBA/BBE (mean batter)", "xwOBA/PA (pooled)", "K% (terminal)",
          "xwOBA/BBE (pooled)", "xwOBA/PA (mean batter)")
    for sample, label in [(base, "150+ canonical swings, 50+ BBE, tracked speed"),
                          (filtered, "Same plus 100+ wOBA PA; medians refit")]:
        cells = sample.groupby([sample.speed.gt(sample.speed.median()),
                                sample.contact.gt(sample.contact.median())])
        for (fast, high), group in cells:
            row(label, f"{'High' if fast else 'Low'} / {'High' if high else 'Low'}",
                count(len(group)), count(group.swings.sum()),
                f"{group.estimated.sum():,.0f} / {group.bbe.sum():,.0f}", count(group.pa.sum()),
                count(group.terminal.sum()), f"{group.xcon.mean():.6f}",
                f"{group.xnum.sum()/group.pa.sum():.6f}", pct(group.k.sum()/group.terminal.sum()),
                f"{group.xcon_sum.sum()/group.estimated.sum():.6f}",
                f"{(group.xnum/group.pa).mean():.6f}")


def main():
    season = "test" if "--test" in sys.argv else "2025"
    path = Path(f"baseball_construction/data/raw/statcast_{season}.parquet")
    cols = """pitcher batter description pitch_type game_type p_throws release_speed
        effective_speed release_extension release_spin_rate pfx_x pfx_z events
        bat_speed bb_type launch_speed launch_speed_angle estimated_woba_using_speedangle
        estimated_ba_using_speedangle woba_value woba_denom""".split()
    pitches = pd.read_parquet(path, columns=[*ORDER, *cols])
    pitches = pitches[pitches.game_type.eq("R")].sort_values(ORDER).reset_index(drop=True)
    pitches["swing"] = pitches.description.isin(SWING_EVENTS)
    pitches["whiff"] = pitches.description.isin(WHIFF_EVENTS)
    pitches["csw"] = pitches.description.isin(CSW_EVENTS)
    pitches["called"] = pitches.description.eq("called_strike").fillna(False)
    pitches["tip"] = pitches.description.eq("foul_tip").fillna(False)
    pitches["k"] = pitches.events.isin(["strikeout", "strikeout_double_play"])
    pitches["abs_pfx_x"] = pitches.pfx_x.abs()
    assert (pitches.whiff <= pitches.swing).all()
    assert (pitches.csw == (pitches.whiff | pitches.called)).all()
    print(f"{path.name}, n={len(pitches):,} regular-season pitch rows.")
    arms = pitches.groupby("pitcher").agg(
        pitch=("description", "size"), swing=("swing", "sum"), whiff=("whiff", "sum"),
        csw=("csw", "sum"), called=("called", "sum"), k=("k", "sum"),
        completed=("events", "count"),
    )
    arms = arms.assign(per_swing=arms.whiff / arms.swing, per_pitch=arms.whiff / arms.pitch,
                      swing_rate=arms.swing / arms.pitch, csw_rate=arms.csw / arms.pitch,
                      called_rate=arms.called / arms.pitch)
    fast = pitches[pitches.pitch_type.isin(_FASTBALLS) & pitches.release_speed.notna()]
    default = arms[arms.pitch.ge(300) & fast.groupby("pitcher").size().reindex(arms.index).ge(150)]
    cohort = pitches[pitches.pitcher.isin(default.index)]

    print("\n## 1. Description values\n")
    table("Description", "Filter", "n rows", "Swing", "Whiff", "CSW")
    counts = pitches.description.value_counts(dropna=False)
    for event in sorted(set(counts.index.dropna()) | SWING_EVENTS | CSW_EVENTS |
                        {"pitchout", "swinging_pitchout", "foul_pitchout", "intent_ball"}):
        row(event, "All local pitch rows", count(counts.get(event, 0)),
            "Yes" if event in SWING_EVENTS else "—", "Yes" if event in WHIFF_EVENTS else "—",
            "Yes" if event in CSW_EVENTS else "—")
    row("(null)", "All local pitch rows", count(pitches.description.isna().sum()), "—", "—", "—")
    print()
    table("Pitch type", "Filter", "Description", "n rows")
    for desc, n in pitches.loc[pitches.pitch_type.eq("PO"), "description"].value_counts().items():
        row("PO", "All local PO pitch rows", desc, count(n))
    print()
    table("Description", "Filter", "n rows", "n missing pitch type", "n missing release speed", "n terminal events")
    for desc in ("automatic_ball", "automatic_strike", "hit_by_pitch", "pitchout"):
        sample = pitches[pitches.description.eq(desc)]
        row(desc, "All local rows for description", count(len(sample)),
            count(sample.pitch_type.isna().sum()), count(sample.release_speed.isna().sum()),
            count(sample.events.notna().sum()))
    print("\n## 2. Rates and splits")
    outcome_rates(pitches, arms, cohort)
    print("\n## 3. Relationship and rankings\n")
    if not default.empty:
        denominator_relationship(default)
    print("\n## 5. Velocity and other predictors\n")
    if not default.empty:
        velocity(default, cohort)
    print("\n## 6. Local essay checks\n")
    foul_tip_check(pitches)
    out_pitch_replay(pitches, default.index)
    print("\n## 7. Swing frontier\n")
    frontier(pitches)


if __name__ == "__main__":
    main()
