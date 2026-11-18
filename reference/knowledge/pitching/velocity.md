---
type: knowledge
confidence: measured
updated: 2026-11-17
tags:
  - knowledge/pitching
depends_on:
  - "[[reference/metrics/borrowed/fastball-velocity]]"
---

# Velocity

How hard a pitcher throws. The first note in
[pitching](README.md), and the pitcher-side counterpart to
[bat speed](../hitting/bat-speed.md) — a continuous physical measurement of
what a player *does*, sitting upstream of everything that happens to the ball.

Measured with [fastball velocity](../../metrics/borrowed/fastball-velocity.md).

## What it is worth

**Measured** on `statcast_2025.parquet`, 544 pitchers with 150+ fastballs:

```
swinging-strike rate = 0.00429 × fastball velocity − 0.28283
r = +0.398      R² = 0.158
```

**One mph buys 0.43 points of swinging-strike rate.** Across the league's
range — 83.5 to 101.2 mph — that is about 7.6 points of swinging-strike rate
from end to end, against a league mean of 12.

And it explains **16%** of the variance. Velocity matters, and it matters much
less than the folk model says: 84% of the difference between pitchers who miss
bats and pitchers who do not is something else. That is the whole reason
[whiffs above velocity](../../metrics/ours/whiffs-above-velocity.md) exists,
and also why that metric ends up ranking pitchers 92% the same as raw whiff
rate.

## It plays faster or slower than it reads

A radar reading is not what the hitter experiences. Releasing the ball closer
to the plate shortens the flight, and Statcast carries both numbers.

The average difference is **+0.145 mph** — nothing. For individuals it is up to
**±2.3 mph**, and it reorders the league: correlation +0.957 between the two,
with the typical pitcher moving 36 places out of 544 and one moving **201**.
A 93.5 mph fastball released at 7.6 ft arrives like 95.8.

So "how hard does he throw" has two defensible answers, and
[velocity columns](../../measurement/velocity-columns.md) sets out which one
this project uses — the radar one — without having argued for it.

## It is the most knowable thing in the dataset

**Measured**, odd-numbered fastballs against even:

| per half | fastball velocity | swinging-strike rate |
|---|---|---|
| 25 | **+0.996** | +0.113 |
| 50 | +0.998 | +0.234 |
| 150 | +0.999 | +0.437 |

A pitcher's velocity is effectively known after a single pitch — `k ≈ 0.1`
against roughly **190** for his swinging-strike rate, a sample-efficiency ratio
near 2000× between two quantities recorded on the same pitches.

This is the [reliability](../../method/reliability.md) argument at its most
extreme, and it carries the same practical conclusion as on the hitting side:
**when a pitcher has thrown fifty pitches, his velocity is a fact and his
whiff rate is a rumour.**

Note what it does *not* say. Velocity is measured ~2000× more cheaply than
whiff rate and correlates only +0.398 with it. Being knowable is not being
decisive.

## Traps

- **Velocity is a tool, not a result.** The project's own vocabulary files
  `elite velo` under *tool* and `bat-misser` under *result*, which is the
  distinction this note rests on.
- **A pitcher's "velocity" is an average over a chosen subset.** Fastballs
  only, cutters excluded — a choice worth 57 rank places. See
  [fastball velocity](../../metrics/borrowed/fastball-velocity.md).
- **Cross-sectional and one season.** Comparing hard and soft throwers says
  nothing about what happens when one pitcher adds a tick.
- **Extension is nearly as stable as velocity** (r = 0.997) and almost
  unexamined. It contributes independently to whiffs at +0.154 holding velocity
  fixed — small, real, and absent from every tag.

## Concepts this should link to, not yet written

spin · movement and break · command · missing bats · release point and extension

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
