---
type: method
confidence: measured
updated: 2026-12-05
tags:
  - method/measurement
implemented_in:
  - "[[baseball_construction/modules/reliability.py]]"
review: ready-for-human
review_date: 2026-12-13
reviewed_by: claude-opus-5-5
human_read: false
---

# Reliability

**Reliability is not a property of a statistic. It is a property of a statistic
and a sample size.** Every comparison in this vault that ranks one metric as
more repeatable than another is meaningless unless the two were measured on the
same number of observations, and most published comparisons are not.

## The arithmetic

For a mean of `n` observations:

```
r  =  n / (n + k)        where  k = σ²within / σ²between
```

`k` is the whole content. It is the number of observations at which split-half
reliability reaches **0.5** — the classical definition of a stabilization point
— and once it is known for a metric, the reliability at every other sample size
follows without running another split.

**Measured** on `statcast_2025.parquet`, solving for `k` at 25, 50 and 150
observations per half. Each half is capped at that number, and the halves
alternate within each player in thrown order (game date, game, at-bat, pitch).
Players per column are in the second column:

| quantity | players at 25 / 50 / 150 | k at n=25 | k at n=50 | k at n=150 |
|---|---|---|---|---|
| pitcher fastball velocity (FF, SI, FT) | 709 / 620 / 400 pitchers | 0.1 | 0.1 | **0.1** |
| pitcher release extension, all pitches | 782 / 726 / 572 pitchers | 0.1 | 0.1 | 0.1 |
| mean intercept depth | 582 / 525 / 387 batters | 10.6 | 10.2 | **10.6** |
| mean bat speed | 582 / 525 / 387 batters | 6.9 | 8.0 | 9.7 |
| hitter whiff rate | 582 / 525 / 387 batters | 31.3 | 44.5 | **59.2** |
| pitcher swinging-strike rate, all pitches | 782 / 726 / 572 pitchers | 196.8 | 164.0 | **193.6** |

Hitter rows use swings with both intercept coordinates populated (see
[contact-point columns](../measurement/contact-point-columns.md)); bat speed
uses swings with a non-null bat speed. Fastball velocity at k≈0.1 is the
[velocity](../knowledge/pitching/velocity.md) result; fastballs alone give
extension k of 0.07 at each size. Re-run in thrown order, the hitter rows
come out at 10.7 / 10.3 / 10.2 for depth, 6.9 / 8.1 / 9.5 for bat
speed and 31.6 / 44.8 / 58.5 for whiff rate — within a few percent of the
printed figures, which are kept — and the swinging-strike row reproduces
exactly.

**For a continuous measurement `k` is a constant and the model simply works.**
Intercept depth lands on 10.5 from every direction; pitcher velocity on 0.1.
For a **binary rate `k` is not stable** — hitter whiff rate's nearly doubles
between 25 and 150 swings, and pitcher swinging-strike rate wanders between 164
and 197 without settling. A rate's per-observation variance depends on the
player's own rate and on which players clear the sample filter, and neither is
constant.

The practical consequence is a rule: **a rate's stabilization point cannot be
extrapolated from a small sample.** Measure it at the sample size you intend to
use it at, or you will be optimistic.

Note the span. In one dataset, measured the same way, `k` runs from **0.1 to
194** — a pitcher's velocity is known from a single pitch, his swinging-strike
rate needs most of a season. Three orders of magnitude separate two quantities
recorded by the same system on the same pitches, which is why no intuition
about "how much data is enough" survives contact with a second metric.

The same quantity also behaves differently on each side of the ball. Bat speed
has `k ≈ 7` because hitters vary a great deal swing to swing; pitcher velocity
has `k ≈ 0.1` because pitchers barely vary at all and differ enormously from
each other. **Reliability is never a property of the instrument.**

## Two things set k, and they are separable

A quantity is hard to measure for two independent reasons, and the vault spent
two days conflating them:

- **Causal depth.** Each step from the hitter toward the outcome adds variance
  that is not the hitter — the pitch, the collision, the defence.
- **Measurement type.** A continuous physical quantity has a far lower
  per-observation noise floor than a binary event, whose floor is fixed at
  `p(1−p)` no matter how good the instrument.

These were confounded in the first reliability table here, because the upstream
quantities were also the continuous ones. **The experiment that separates them**
holds causal depth fixed and varies only the type. Intercept position and whiff
rate are both properties of the same swing, recorded by the same system, at the
same point in the causal chain — one is continuous, one is binary:

**Measured** on `statcast_2025.parquet`, swings with both intercepts, capped
per half, alternating in thrown order — 582 batters at 25, 525 at 50, 387 at
150:

| observations per half | mean intercept depth | whiff rate |
|---|---|---|
| 25 | **+0.703** | +0.444 |
| 50 | **+0.830** | +0.529 |
| 150 | **+0.934** | +0.717 |

(Thrown-order re-runs: +0.701 / +0.442, +0.829 / +0.528, +0.936 / +0.720.)

At equal `n`, on identical swings, the continuous measure wins everywhere. The
exchange rate is not constant — it widens along the curve, from about **3×** at
the low end to **5.6×** at the high: whiff rate needs 150 swings to reach the
+0.717 that intercept depth reaches in **27**. Measurement type is doing real
work on its own, and the between- and within-hitter spreads say why:
3.871 / 11.057 for intercept depth (672 batters between, 668 within) against
0.102 / 0.436 for the whiff binary (672 and 669), all canonical swings.

So **both mechanisms are real.** The first table's ordering was right and its
explanation was half an explanation.

## What this is for

- **Stabilization points become computable.** Measure `k` once per metric and
  every sample-size question is answered. No more split-half runs per question.
- **It says when to stop collecting.** `r = n/(n+k)` is flat past about `4k`;
  past that, more data buys almost nothing.
- **It prices a metric swap.** Replacing a binary rate with a continuous
  measurement of the same skill is worth more than tripling the sample, and is
  usually cheaper.
- **It is a floor on validity.** An observed correlation cannot exceed
  `√(r_xx · r_yy)`. A target measured at r = 0.12 —
  [`batter_run_value`](../measurement/bat-tracking-leaderboard.md) — caps every
  correlation against it near 0.3 regardless of how good the predictor is, so
  such figures are floors, not estimates. The 0.12 is from Savant date halves
  (335 batters, 100+ competitive swings each), a source not stored locally.

## What the project does with this

`reliability.py` already uses stabilization points, and uses them well: each tag
declares the metric its claim rests on, `STABILIZATION` supplies that metric's
sample, and a tag fires only at or above `RELIABILITY_FLOOR` (0.5,
`reliability.py:119`, `:282`) of it. One knob
instead of ninety cutoffs. The floor itself was calibrated against outcomes —
20.4% of hitter tags once fired on fewer than 50 plate appearances, and the
median carrier of `free swinger` had **nine** — from a pre-gate sample of 360
portraits recorded in a comment at `reliability.py:7–10`, not stored locally.

Three gaps, all now actionable:

- **The table's numbers are published, not measured here.** `K_pct` 60,
  `Contact_pct` 150, `OSwing_pct` 100, `Barrel_pct` 300
  (`reliability.py:68-87`), from sources the module does not name (their
  samples are not recorded). The gate reads every entry in plate appearances
  for hitters (`hitter_traits.py:483`) and in batters faced for pitchers
  (`pitcher_traits.py:859`); whether each source meant that unit is not
  recorded. Different sources use different designs and different definitions
  of "stabilized", so the entries are not comparable to each other. Measuring
  `k` in-house under one stated design would make them comparable for the
  first time.
- **One entry can now be checked, and in its own unit it is conservative.**
  `SwStr_pct` is assigned a stabilization sample of **150**, and the pitcher
  gate is handed batters faced (`pitcher_traits.py:859`). **Measured** on
  `statcast_2025.parquet`, each pitcher's plate appearances alternated into
  halves in thrown order, capped per half, canonical whiffs over all pitches:
  r = **0.391** at 38 batters faced per half (572 pitchers), **0.665** at 75
  (445) and **0.752** at 150 (187). The 0.5 point falls between 38 and 75
  batters faced, well under 150. The cohort shrinks as the cap rises, so the
  rows are not the same pitchers. Read in pitches instead, 150 per half gives
  r = 0.437 on 572 pitchers (`k ≈ 190`) — the earlier reading of this entry,
  which took the unit to be pitches and called it optimistic.
- **No bat-tracking metric is in the table.** `reliability()` returns 0.0 for an
  unknown metric, which means "claim unsupported" — so if
  [bat speed](../knowledge/hitting/bat-speed.md) is ever wired in, any tag
  resting on it would be silently suppressed forever. The entry has to be added
  at the same time as the metric.

## Traps

- **Never compare reliabilities measured at different n.** The whole table above
  exists to make that mistake visible.
- **Spearman-Brown answers a different question.** `2r/(1+r)` estimates the
  reliability of the *full* sample from a half. Both numbers are reported
  throughout this vault; the raw split-half is the one to compare across
  metrics, the corrected one is the one to quote about a season.
- **Interleaved and date splits are not the same design.** Odd/even measures
  sampling noise; a first-half/second-half split also admits real change. Bat
  speed splits at +0.974 interleaved (387 batters with 150+ swings per half;
  +0.970 on re-run) and +0.965 by date (335 batters, 100+ competitive swings per
  half, from Savant leaderboards not stored locally), so the difference is about
  0.009 and the designs can be mixed here — but that was checked, not assumed,
  and it will not hold for a quantity players actually change.
- **The split design is part of the number.** The vault uses two stated
  designs, and each note names its own: the bat-tracking, damage and velocity
  notes alternate within each player in thrown order, and the plate-discipline
  notes split odd against even `pitch_number` within the plate appearance. They
  do not give the same r. On 2025, alternating in stored row order instead of
  thrown order raises pitcher all-pitch swinging-strike r at 150 per half from
  +0.437 to +0.504 (572 pitchers), and moves hitter tables by up to about 0.06
  (bat speed at 25 swings, +0.784 against +0.725 in stored order). Thrown order
  is preferred where a note has a choice: it does not depend on how the file
  happens to be sorted, and each half spans the season. Never compare an r
  across designs without saying which.
- **A reliable measure of something irrelevant is still irrelevant.**
  Reliability bounds usefulness; it does not supply it. The test is
  out-of-sample prediction — see
  [bat speed](../knowledge/hitting/bat-speed.md), where the
  upstream measure wins, and
  [squared-up rate](../metrics/borrowed/squared-up-rate.md), where a
  reliable-enough measure predicts nothing at all.

## Open questions

- What is `k` for each metric in `STABILIZATION`, measured here, in one unit?
  That is one run against the parquet and it would replace a table of borrowed
  numbers with a measured one.
- Why does `k` grow with `n` for binary rates? Heterogeneous per-player rates
  and the sample filter are both candidates and they are separable.
- The gate reads the entries in plate appearances and these measurements are
  in swings. At about 1.85 swings per plate appearance (338,883 canonical swings
  over 183,092 completed plate appearances, 2025) the two can be converted, but
  no source states the unit it measured in, so the conversion may not match
  the number the source meant.

---

- [Reference index](../README.md) · [Home](../../HOME.md)
