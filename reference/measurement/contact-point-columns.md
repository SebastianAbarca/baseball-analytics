---
type: measurement
confidence: measured
updated: 2026-12-13
tags:
  - measurement/statcast
  - measurement/hitting
review: ready-for-human
review_date: 2026-12-13
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Contact-point columns

Where the bat met the ball, and — when it did not — by how much it missed.
Three fields that sit beside the [swing columns](swing-columns.md) and were
unexamined until now. The table shows which swings can carry each field.

| column | populated on |
|---|---|
| `intercept_ball_minus_batter_pos_x_inches` | **every kind of swing** |
| `intercept_ball_minus_batter_pos_y_inches` | **every kind of swing** |
| `miss_distance` | **whiffs only** |

## Coverage by pitch outcome

**Measured** on `statcast_2025.parquet`, 338,883 swings: 85,561 whiffs,
128,965 other contact swings (including fouls), 124,357 classified batted
balls and 373,014 non-swings. Classified batted balls have both a `bb_type`
and a `launch_speed`.

| | whiffs | other contact | batted balls | non-swings |
|---|---|---|---|---|
| intercept x and y | 98.4% | 98.1% | 95.7% | **0%** |
| `miss_distance` | **90.1%** | 0% | 0% | 0% |

`miss_distance` exists only where the bat missed. It is therefore **conditioned
on the event it appears to measure** — "how badly did you miss, given that you
missed" — and it cannot stand in for a whiff rate, which was the reason for
looking at it. Same trap family as
[squared-up per contact](../metrics/borrowed/squared-up-rate.md) and everything
else in [conditioning](../method/conditioning.md).

The intercept columns are not conditioned. Both coordinates are present on
97.3% of swings (329,693 of 338,883; 95.7% to 98.4% by kind), which makes
them the only **continuous, unconditioned, per-swing** description of
bat-to-ball in the feed — and that turns out to be worth more than the
quantity they describe.

## Intercept depth is the control in the reliability experiment

Because intercept position and whiff rate are properties of the *same swings* at
the same causal depth, differing only in being continuous rather than binary,
the pair separates two things the vault had confounded. **Measured** on
`statcast_2025.parquet`, swings with both intercepts populated, each half
capped at the stated size and alternated in thrown order (game date, game,
at-bat, pitch), 582 batters at 25, 525 at 50 and 387 at 150:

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

A thrown-order re-run of the same design gives, for the y column, +0.701,
+0.829 and +0.936 for depth against +0.442, +0.528 and +0.720 for whiff rate
(582, 525 and 387 batters); the x column gives +0.714, +0.851 and +0.938. The
**27** is a crossover: the smallest cap per half at which depth's split-half r
reaches whiff rate's at 150 per half. It first came from a stored-order run on
swings with the y intercept populated, where whiff rate at 150 per half was
+0.757 and depth matched it at 27 swings per half (581 batters). In the
thrown-order re-run, where whiff rate at 150 is +0.720, the crossover is 28 for
y (579 batters) and 26 for x (581). So "about 27" holds to within one swing.
`miss_distance`, conditioned, is much weaker: **+0.425** at 25 whiffs per half
(438 batters with that many populated whiffs per half) and **+0.584** at 50
(308 batters), same design. An earlier version printed +0.570 at 50; it did not
reproduce in thrown order, and the weaker-than-intercept conclusion is
unchanged.

## Distributions

**Measured** on `statcast_2025.parquet`, swings with populated intercepts —
84,203 whiffs, 126,540 other contact swings and 118,950 classified batted
balls — in inches:

| | whiff | other contact | batted ball |
|---|---|---|---|
| intercept x, median | 38.48 | 36.16 | 36.88 |
| intercept y, median | 31.91 | 27.52 | 29.82 |
| intercept y, mean | 32.43 | 28.19 | 29.99 |

`miss_distance` on the 77,107 whiffs where it is populated: min 0.10, median
**1.53**, p95 11.71, max 57.45 — a heavily skewed quantity, with half of all
misses inside an inch and a half.

**The sign conventions are not verified here.** Whiffs and other contact differ
by about four inches in `y` and two in `x`, and the ordering is consistent.
This project has yet to establish which direction is toward the pitcher or
away from the plate. The physical reading — that missing happens at a
different depth from fouling — is a guess until the convention is confirmed,
so this note does not make it.

## Consistency of contact point is not a skill — this was predicted and failed

The written prediction was that the *spread* of a hitter's intercept position
would measure barrel control and earn a place in `metrics/ours/`. It does not.

**Measured** on `statcast_2025.parquet`, 476 batters with 150+ swings and 50+
batted balls. Per-batter standard deviation of intercept depth correlates
−0.512 with contact rate, which looks promising until it is conditioned.
Holding contact rate fixed it adds **−0.023** against xwOBA on contact;
holding bat speed fixed it adds **−0.054** against barrel rate. The lateral
version is no better. An earlier version printed −0.507, −0.003 and −0.046;
they did not reproduce exactly on this filter, and the conclusion — nothing
survives conditioning — holds with the corrected values.

So the spread is re-measuring contact rate and nothing else. **The mean is
reliable and the spread is not**: on 387 batters the spread splits at only
+0.572 even at 150 swings per half, against the mean's +0.934. The +0.572 is
the figure first printed (commit 7f4fdec); its split design was not recorded.
The reproducible version is a thrown-order re-run on canonical swings with both
intercepts populated, first 150 swings per half, spread being the per-batter
standard deviation of the y intercept: +0.580 on 387 batters (+0.597 for x).
## Provenance: recorded, derived, adjudicated

`intercept_ball_minus_batter_pos_x_inches`, `..._y_inches` and `miss_distance`
are **recorded** by the tracking system and published as-is, like the
[swing columns](swing-columns.md); nothing in this repo computes them, and the
upstream definition of the intercept difference is not documented here — which
is the same gap as the unverified sign conventions above. Everything built on
them in this note is **derived** here: mean depth, per-batter SD, whiff rate on
the same swings, the split halves. The population is **adjudicated**: whether
a swing counts as a whiff, and so whether `miss_distance` is expected, comes
from `description`. That label reflects a decision by a human or the system,
and the `miss_distance` population inherits it.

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
