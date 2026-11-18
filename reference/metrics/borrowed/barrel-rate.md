---
type: metric
confidence: measured
updated: 2026-11-16
tags:
  - metric/borrowed
  - metric/hitting
implemented_in:
  - "[[baseball_construction/modules/pitch_aggregates.py]]"
---

# Barrel rate

Barrels per batted ball. The project's damage gate, and the one borrowed metric
here that **is not computed from a rule** — it reads Statcast's own verdict.

```python
_BARREL_CODE = 6
df["_barrel"] = pd.to_numeric(df["launch_speed_angle"], errors="coerce") == _BARREL_CODE
```

`launch_speed_angle` is Statcast's 1–6 classification of a batted ball, where 6
is the barrel. So this project never implements the barrel rule; it accepts
someone else's edge, exactly as [chase rate](chase-rate.md) does with
[`zone` 1–9](../../measurement/zone-columns.md). That is the right call here,
and the reason is worth writing down: **the rule is not a threshold, it is a
wedge**, and reimplementing it from memory goes wrong.

## The definition, measured rather than quoted

Savant defines a barrel as the exit-velocity and launch-angle combination that
has historically produced at least a .500 batting average and a 1.500 slugging.
That is a *value* definition, so the geometry is a consequence, not the rule.

**Measured** on `statcast_2025.parquet`, all 10,732 barrels among 124,357
batted balls:

| | |
|---|---|
| exit-velocity floor | **97.5 mph** (p1 97.8, median 104.7) |
| barrel rate | **8.6%** of batted balls |
| xBA on barrels | **.635** |
| xSLG on barrels | **2.285** |

Both of Savant's floors clear with room to spare, which is the definition
confirming itself in the data.

The launch-angle window **opens as exit velocity rises** — about two degrees
each way per mph:

| exit velocity | n | launch-angle window |
|---|---|---|
| 96–97 | 161 | 26° to 30° |
| 98–99 | 989 | 24° to 33° |
| 100–101 | 1,551 | 22° to 36° |
| 102–103 | 1,984 | 20° to 39° |
| 104–105 | 1,908 | 18° to 42° |
| 106–107 | 1,749 | 16° to 44° |
| 108–109 | 1,211 | 14° to 47° |
| 110–111 | 707 | 12° to 46° |
| 112–113 | 313 | 10° to 43° |
| 114–115 | 117 | 9° to 37° |

At the floor the window is five degrees wide. Only past about 112 mph does it
reach down to the 8°-ish angles that get quoted as though they applied
everywhere.

## Why the flat rule fails

A flat "95 mph and 8–32°" rule is the version that circulates, and it is a
different metric:

| rule | barrels | share of BBE |
|---|---|---|
| `launch_speed_angle == 6` | 10,732 | **8.6%** |
| flat: EV ≥ 95 and LA 8–32° | 24,217 | **19.5%** |
| narrow: EV ≥ 98 and LA 26–30° | 3,312 | 2.7% |

The flat rule **more than doubles** the barrel count: 86.8% agreement with the
real classification, 14,937 false positives against 1,452 false negatives. It
fails on both counts at once — too generous on exit velocity at steep angles,
and far too generous on angle at 95–100 mph, where the true window is narrow.
The narrow rule is the window *at the floor* mistaken for the whole wedge.

**95 mph is the hard-hit threshold, not the barrel threshold.** The two sit
three lines apart in `pitch_aggregates.py` and measure different things:

| | threshold | share of BBE |
|---|---|---|
| hard-hit | EV ≥ 95 mph | **41.1%** |
| barrel | Statcast code 6 | **8.6%** |

Hard-hit at 95 mph is MLB's own definition and the constant in the code is
right. Hard-hit is five times as common and worth a quarter as much:

| | n | xwOBA |
|---|---|---|
| barrel | 10,732 | **1.181** |
| hard-hit, not a barrel | 40,319 | 0.442 |
| every other batted ball | 73,300 | 0.208 |

## Reliability

**Measured**, odd-numbered batted balls against even, 2025:

| per half | split-half r | Spearman-Brown | n |
|---|---|---|---|
| 50+ BBE each | +0.766 | +0.868 | 384 |
| capped at 50 | +0.444 | +0.615 | 389 |
| capped at 100 | +0.664 | +0.798 | 273 |

Barrel rate is a rate on a rare event — 8.6% — so it needs volume before it
means anything. It is the least repeatable member of the damage family and far
behind the swing that produced it: see
[bat speed](../../knowledge/hitting/bat-speed.md).

## Traps

- **The barrel flag is not gated on `bb_type`, and hard-hit is.** In
  `_contact_quality_flags`, `_hard` carries `is_bb &` and `_barrel` does not.
  Measured: **0** rows have `launch_speed_angle` set with `bb_type` null, so the
  gate is redundant today and the numerator is clean. But 111,178 fouls *do*
  carry `launch_speed`, which is why `_hard` needs its gate — so `_barrel` is
  correct only because Statcast withholds the code on fouls. It depends on
  someone else's behaviour rather than on this project's own filter.
- **The 8.1% in the code comment is a 2023 figure.** 2025 measures **8.6%**.
  The comment is a validation record, not a current rate, and reading it as the
  league rate will be a couple of points low.
- **A percentile is not a rate.** Savant's leaderboard ships `barrel_percent`
  alongside percentile-ranked columns; the same confusion that made
  `chase_percent` unusable applies. `_contact_quality_flags` says so in its own
  docstring.
- **Never reimplement the wedge.** If the classification ever has to be
  computed locally, it is a lookup table over exit velocity, not a pair of
  thresholds.

## Open questions

- Does the wedge move between seasons? The envelope above is 2025 only, and a
  value-defined rule should drift as the run environment drifts.
- `launch_speed_angle` is missing on some batted balls. How many, and are they
  missing at random with respect to damage?
- Nothing in the project gates a tag on barrel rate. Should it, given that
  [bat speed](../../knowledge/hitting/bat-speed.md) predicts it at +0.707 and is
  measured far more reliably?

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
