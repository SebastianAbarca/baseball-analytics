---
type: knowledge
confidence: measured
updated: 2026-12-05
tags:
  - knowledge/pitching
depends_on:
  - "[[reference/metrics/borrowed/fastball-velocity]]"
review: ready-for-human
review_date: 2026-12-05
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Velocity

How hard a pitcher throws. The first note in
[pitching](README.md), and the pitcher-side counterpart to
[bat speed](../hitting/bat-speed.md) — a continuous physical measurement of
what a player *does*, sitting upstream of everything that happens to the ball.

Measured with [fastball velocity](../../metrics/borrowed/fastball-velocity.md).

## What it is worth

**Measured** on `statcast_2025.parquet`, 544 pitchers with 150+ fastballs
(`FF`/`SI`/`FT` with recorded release speed) and 300+ total pitches, fastball
velocity against all-pitch swinging-strike rate, r = +0.398.

**One mph buys 0.43 points of swinging-strike rate.** Across the 544 pitchers'
range of mean fastball speed — 83.5 to 101.2 mph — that is about 7.6 points of
swinging-strike rate from end to end, against a league rate of 12.0% over all
711,897 regular-season pitches. The fit itself is in
[whiffs above velocity](../../metrics/ours/whiffs-above-velocity.md).

And it explains **16%** of the variance (R² = 0.158). Velocity matters, and it
matters much less than the folk model says: 84% of the difference between
pitchers who miss bats and pitchers who do not is something else. That is the
whole reason [whiffs above
velocity](../../metrics/ours/whiffs-above-velocity.md) exists, and also why
that metric's residual correlates +0.917 (Pearson; +0.900 Spearman) with raw
whiff rate across the same 544 pitchers.

## It plays faster or slower than it reads

A radar reading is not what the hitter experiences. Releasing the ball closer
to the plate shortens the flight, and Statcast carries both numbers.

**Measured** on `statcast_2025.parquet`: the average difference is **+0.145
mph** over the 709,128 pitches with both speeds — nothing. Across the 544
pitchers with 150+ fastballs and 300+ pitches, the difference between a
pitcher's mean effective and mean release fastball speed runs from **−1.80 to
+2.42 mph**, and it reorders the league: correlation +0.957 between the two,
with the typical pitcher moving 36 places out of 544 and one moving **201**
(pitcher 664747, 215 fastballs: a +2.26 mph gap, the largest rank move rather
than the largest gap). A 93.5 mph fastball released at 7.6 ft arrives like
95.8.

So "how hard does he throw" has two defensible answers, and
[velocity columns](../../measurement/velocity-columns.md) sets out which one
this project uses — the radar one — without having argued for it.

## It is the most knowable thing in the dataset

**Measured** on `statcast_2025.parquet`, each pitcher's pitches alternated
into two halves in the order they were thrown (game date, game, at-bat, pitch
number), up to the stated count per half. Velocity is over fastballs (FF, SI,
FT) with a recorded release speed; the swinging-strike rate is whiffs over
**all** pitches, using the canonical whiff set:

| per half | velocity: pitchers | velocity r | swinging strikes: pitchers | swinging-strike r |
|---|---|---|---|---|
| 25 | 709 | **+0.996** | 782 | +0.113 |
| 50 | 620 | +0.998 | 726 | +0.234 |
| 150 | 400 | +0.999 | 572 | +0.437 |

A pitcher's velocity is effectively known after a single pitch — `k ≈ 0.1`
against roughly **190** (196.8, 164.0, 193.6) for his swinging-strike rate, a
sample-efficiency ratio near 2000× between two quantities recorded on the same
pitches.

Two cautions on that ratio. The two columns are not quite the same pitches:
restricted to the velocity column's own fastballs, the swinging-strike rate
splits at +0.233, +0.328 and +0.610, with `k` of 82–102 and a ratio of roughly
850–1,100×. And the split design matters: alternating in stored row
order instead gives +0.233, +0.339 and +0.504 on all pitches. Both are set out
in [reliability](../../method/reliability.md). Neither rescues whiff rate: it
needs dozens of pitches where velocity needs one.

This is the [reliability](../../method/reliability.md) argument at its most
extreme, and it carries the same practical conclusion as on the hitting side:
**when a pitcher has thrown fifty pitches, his velocity is a fact and his
whiff rate is a rumour.**

Note what it does *not* say. Velocity is measured roughly 1,000–2,000× more
cheaply than whiff rate and correlates only +0.398 with swinging-strike rate.
Being knowable is not being decisive.

## Traps

- **Velocity is a tool, not a result.** The project's own vocabulary files
  `elite velo` under *tool* and `bat-misser` under *result*, which is the
  distinction this note rests on.
- **A pitcher's "velocity" is an average over a chosen subset.** Fastballs
  only, cutters excluded. Adding cutters alone moves ranks 34.3 places on
  average across the 544 pitchers; using all pitches moves them 57.5. See
  [fastball velocity](../../metrics/borrowed/fastball-velocity.md).
- **Cross-sectional and one season.** Comparing hard and soft throwers says
  nothing about what happens when one pitcher adds a tick.
- **Extension is nearly as stable as velocity** (r = +0.997 at 25 per half,
  709 pitchers). It adds to whiffs at +0.154 holding *radar* velocity fixed
  but only +0.031 holding *perceived* velocity fixed (544 pitchers): its effect
  is the speed it buys. See [extension](extension.md) and
  [should velocity be the radar reading or the perceived
  one?](../../questions/radar-or-perceived-velocity.md)

## Concepts this should link to, not yet written

command

Written since: [extension](extension.md) · [release point](release-point.md)
· [spin rate](spin-rate.md) · [spin efficiency](spin-efficiency.md)
· [movement](movement.md) · [tunnelling](tunneling.md)
· [missing bats](missing-bats.md)

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
