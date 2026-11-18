---
type: measurement
confidence: measured
updated: 2026-11-17
tags:
  - measurement/statcast
  - measurement/hitting
---

# Contact-point columns

Where the bat met the ball, and — when it did not — by how much it missed.
Three fields that sit beside the [swing columns](swing-columns.md) and were
unexamined until now.

| column | populated on |
|---|---|
| `intercept_ball_minus_batter_pos_x_inches` | **every kind of swing** |
| `intercept_ball_minus_batter_pos_y_inches` | **every kind of swing** |
| `miss_distance` | **whiffs only** |

## The populations are not the same, and it matters

**Measured** on `statcast_2025.parquet`, 338,883 swings:

| | whiffs | fouls | batted balls | non-swings |
|---|---|---|---|---|
| intercept x and y | 98.4% | 98.1% | 95.7% | **0%** |
| `miss_distance` | **90.1%** | 0% | 0% | 0% |

`miss_distance` exists only where the bat missed. It is therefore **conditioned
on the event it appears to measure** — "how badly did you miss, given that you
missed" — and it cannot stand in for a whiff rate, which was the reason for
looking at it. Same trap family as
[squared-up per contact](../metrics/borrowed/squared-up-rate.md) and everything
else in [conditioning](../method/conditioning.md).

The intercept columns are not conditioned. They are present on 98% of swings of
every kind, which makes them the only **continuous, unconditioned, per-swing**
description of bat-to-ball in the feed — and that turns out to be worth more
than the quantity they describe.

## They are the control in the reliability experiment

Because intercept position and whiff rate are properties of the *same swings* at
the same causal depth, differing only in being continuous rather than binary,
the pair separates two things the vault had confounded. **Measured**, odd/even
swings at matched sample size:

| per half | mean intercept depth | whiff rate |
|---|---|---|
| 25 | **+0.703** | +0.444 |
| 50 | **+0.830** | +0.529 |
| 150 | **+0.934** | +0.717 |

The continuous measure wins at every sample size, and by more as the sample
grows — whiff rate needs 150 swings to reach what intercept depth reaches in
about **27**. This is the experiment that
[reliability](../method/reliability.md) is built on, and the intercept columns
earn their place in this vault mostly because they made it possible.

`miss_distance`, conditioned, is much weaker: **+0.425** at 25 whiffs per half,
+0.570 at 50.

## Distributions

Per-swing, inches:

| | whiff | foul | batted ball |
|---|---|---|---|
| intercept x, median | 38.48 | 36.16 | 36.88 |
| intercept y, median | 31.91 | 27.52 | 29.82 |
| intercept y, mean | 32.43 | 28.19 | 29.99 |

`miss_distance` on whiffs: min 0.10, median **1.53**, p95 11.71, max 57.45 — a
heavily skewed quantity, with half of all misses inside an inch and a half.

**The sign conventions are not verified here.** Whiffs and fouls differ by about
four inches in `y` and two in `x`, and the ordering is consistent, but nothing
in this project establishes which direction is toward the pitcher or away from
the plate. The physical reading — that missing happens at a different depth from
fouling — is a guess until the convention is confirmed, so this note does not
make it.

## Consistency of contact point is not a skill — this was predicted and failed

The written prediction was that the *spread* of a hitter's intercept position
would measure barrel control and earn a place in `metrics/ours/`. It does not.

Per-batter standard deviation of intercept depth correlates −0.507 with contact
rate, which looks promising until it is conditioned. Holding contact rate fixed
it adds **−0.003** against xwOBA on contact; holding bat speed fixed it adds
**−0.046** against barrel rate. The lateral version is no better.

So it is re-measuring contact rate and nothing else. **The mean is reliable and
the spread is not**: the spread splits at only +0.572 even at 150 swings per
half, against the mean's +0.934.

## Status in this project

**Unused.** No module reads any of the three as of 17 November 2026 — the same
status as every bat-tracking column.

## Open questions

- What are the sign conventions? Until they are known the columns can be used
  for reliability and comparison but not for any physical claim.
- `miss_distance` is missing on 9.9% of whiffs while the intercept columns are
  missing on 1.6%. Why the difference, when both come from the same tracking?
- Does intercept depth interact with pitch type and location? A hitter meeting
  a curveball deeper than a fastball is a mechanical fact; a hitter meeting
  *everything* deeper may be late.
- Does `miss_distance` distinguish a hitter who was fooled from one who was
  beaten? Half of all misses are under an inch and a half, which is a different
  event from a 57-inch miss.

---

- [Reference index](../README.md) · [Home](../../HOME.md)
