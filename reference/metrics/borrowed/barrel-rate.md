---
type: metric
confidence: measured
updated: 2026-12-13
tags:
  - metric/borrowed
  - metric/hitting
implemented_in:
  - "[[baseball_construction/modules/pitch_aggregates.py]]"
review: ready-for-human
review_date: 2026-12-13
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Barrel rate

Barrels per batted ball. The project's damage gate, and the one borrowed metric
here that **is not computed from a rule** — it reads Statcast's own verdict. It
operationalises [damage](../../knowledge/hitting/damage.md).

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
batted balls (`bb_type` and `launch_speed` present):

| | |
|---|---|
| exit-velocity floor | **97.5 mph** (p1 97.8, median 104.7) |
| barrel rate | **8.6%** of batted balls |
| xBA on barrels | **.635** |
| xSLG on barrels | **2.285** |

Both of Savant's floors clear with room to spare, which is the definition
confirming itself in the data.

The launch-angle window **opens as exit velocity rises**. From the 96–97 mph
bin to the 108–109 bin, 12 mph of bin shift, the lower bound falls 12° and the
upper rises 17°: about 1.0° and 1.4° per mph. An earlier version of this note
said about 2° per side per mph and was wrong. Observed bounds, 2-mph bins:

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

At the floor the window is five degrees wide. The lower edge is still 10° at
112–113 mph (313 barrels), 9° at 114–115 (117), 7° at 116–117 (32) and 6° at
118–119 (8). The 8°-ish angles that get quoted as though they applied
everywhere appear only past about 112 mph, on a few dozen barrels.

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
right. Hard-hit is five times as common as a barrel, and a hard-hit ball that is
not a barrel is worth little over a third as much. **Measured** on
`statcast_2025.parquet`, all 124,357 batted balls, split into three groups that
partition them (mean of `estimated_woba_using_speedangle`):

| | n | xwOBA |
|---|---|---|
| barrel | 10,732 | **1.181** |
| hard-hit, not a barrel | 40,319 | 0.442 |
| every other batted ball | 73,306 | 0.208 |

The three groups sum to 124,357. The "every other" mean is over the 72,751 of
its 73,306 balls that carry an xwOBA estimate; the other 555 have none. Every
barrel and every hard-hit ball carries one. An earlier version printed 73,300
for the third row, which made the table look six balls short of the total.

## What consumes it

Barrel rate is half of a gate. `power bat` and `plus power` read the mean of the
barrel and hard-hit percentiles: `POWER_BAT_CONTACT = 80.0` and
`PLUS_POWER_CONTACT = 60.0` (`hitter_traits.py:74-75`, applied at `:246`). The
code comment reports a correlation of 0.81 for the composite against 0.61 for
ISO (300+ PA, 2022-25; sample as recorded there).

## Reliability

**Measured** on `statcast_2025.parquet`, batted balls with `bb_type` and
`launch_speed` present, each batter's pitches alternated into two halves in
the order thrown (game date, game, at-bat, pitch number), as in
[bat speed](../../knowledge/hitting/bat-speed.md). Caps keep each half's first
50 or 100 batted balls:

| per half | split-half r | Spearman-Brown | n |
|---|---|---|---|
| 50+ BBE each | +0.702 | +0.825 | 389 |
| capped at 50 | +0.449 | +0.619 | 389 |
| capped at 100 | +0.675 | +0.806 | 273 |

The capped rows match what this note first printed (+0.444, +0.664) to within
0.011. The uncapped row does not: the note printed +0.766, and 2025 gives
+0.702. Split by odd/even `pitch_number` instead, the three rows are +0.719,
+0.557 and +0.684 — the design moves a rate this rare by up to 0.11 at 50 per
half, which is why each note names its own split design; see
[reliability](../../method/reliability.md).

Barrel rate is a rate on a rare event — 8.6% — so it needs volume before it
means anything. It is the least repeatable member of the damage family and far
behind the swing that produced it: see
[bat speed](../../knowledge/hitting/bat-speed.md).

## Traps

- **The barrel flag is not gated on `bb_type`, and hard-hit is.** In
  `_contact_quality_flags`, `_hard` carries `is_bb &` and `_barrel` does not.
  **Measured** on all 711,897 pitches of `statcast_2025.parquet`: **0** rows
  have `launch_speed_angle` set with `bb_type` null, so the gate is redundant
  today and the numerator is clean. But 111,178 rows outside the batted-ball
  filter carry `launch_speed`: 111,171 are fouls and 7 are `hit_into_play`
  without `bb_type`. That is why `_hard` needs its gate, and `_barrel` is
  correct only because Statcast withholds the code on fouls. It depends on
  someone else's behaviour rather than on this project's own filter.
- **The 8.1% in the code comment is a 2023 figure** (10,035 barrels over
  123,874 batted balls, `pitch_aggregates.py:92-94`; no local 2023 file). 2025
  measures **8.6%**, 10,732 of 124,357. The comment is a validation record,
  not a current rate, and reading it as the league rate will be a couple of
  points low.
- **A percentile is not a rate.** Savant's leaderboard ships `barrel_percent`
  alongside percentile-ranked columns; the same confusion that made
  `chase_percent` unusable applies. `_contact_quality_flags` says so in its
  own docstring.
- **Never reimplement the wedge.** If the classification ever has to be
  computed locally, it is a lookup table over exit velocity, not a pair of
  thresholds.

## Open questions

- Does the wedge move between seasons? The envelope above is 2025 only, and a
  value-defined rule should drift as the run environment drifts.
- `launch_speed_angle` is missing on some batted balls. How many, and are they
  missing at random with respect to damage?
- Should the power gate use bat speed rather than barrel rate? **Measured** on
  `statcast_2025.parquet`, 476 batters with 150+ canonical swings and 50+
  batted balls, mean [bat speed](../../knowledge/hitting/bat-speed.md) over
  tracked swings predicts the barrel rate at +0.707 and is measured far more
  reliably.

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
