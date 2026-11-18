---
type: knowledge
confidence: measured
updated: 2026-11-16
tags:
  - knowledge/hitting
depends_on:
  - "[[reference/measurement/swing-columns]]"
---

# Bat speed

How fast the barrel is moving at the sweet spot, in mph. **Recorded** by
Hawk-Eye, not inferred from the ball — which makes it the only thing in this
feed that measures what the *hitter* did rather than what happened to the ball.
That distinction turns out to matter more than anything else about it.

Measured from [`bat_speed`](../../measurement/swing-columns.md).

## What it buys and what it costs

**Measured** on `statcast_2025.parquet`, 476 batters with 150+ swings and 50+
batted balls:

| against | r |
|---|---|
| hard-hit rate | **+0.743** |
| [launch speed](../../metrics/borrowed/barrel-rate.md) | +0.713 |
| [barrel rate](../../metrics/borrowed/barrel-rate.md) | **+0.707** |
| xwOBA on contact | +0.649 |
| `swing_length` | +0.647 |
| [contact rate](../../metrics/borrowed/contact-rate.md) | **−0.494** |
| xwOBA **per plate appearance** | +0.396 |

At the 300+ swing threshold the contact cost is **−0.550** on 389 batters,
which reproduces the −0.545 recorded in [contact](contact.md) to within rounding.

By decile, both directions hold the whole way:

| decile | bat speed | contact | barrel | xwOBAcon |
|---|---|---|---|---|
| 1 | 64.0 | .805 | .030 | .301 |
| 5 | 69.1 | .756 | .084 | .367 |
| 10 | 74.3 | **.697** | **.140** | **.425** |

Barrel rate nearly **five times over** from the slowest decile to the fastest,
and contact down eleven points. This is the measured core of
[the swing frontier](swing-frontier.md).

**The trade is worth making, measured on a denominator that keeps the
strikeouts.** xwOBA per plate appearance runs .294 in the slowest decile to
**.349** in the fastest, while strikeout rate goes 15.8% to 25.9% — so the lost
contact is real and it is paid for. Bat speed's correlation with per-PA value
*rises* from +0.396 to **+0.516** once contact rate is held fixed, because the
two confound each other. [The swing frontier](swing-frontier.md) has the full
table and the quadrant reversal it produces.

Poles: Giancarlo Stanton at **79.0 mph** with .626 contact and a .221 barrel
rate; Luis Arráez at **60.4 mph** with .947 contact and a .011 barrel rate.
Both are good hitters and they have almost nothing in common mechanically.

**Every bat speed in this note is the parquet's, over all tracked swings.**
Savant publishes 80.61 for Stanton and 62.54 for Arráez, about 2.25 mph higher
across the league, because its figure covers *competitive* swings only. The gap
is not constant and it re-ranks hitters who check and bunt — see the
[bat-tracking leaderboard](../../measurement/bat-tracking-leaderboard.md).

## Why it is the most trustworthy number here

**Measured**, odd-numbered swings against even, 150+ per half:

| quantity | split-half r | Spearman-Brown |
|---|---|---|
| `swing_path_tilt` | +0.992 | +0.996 |
| `swing_length` | +0.988 | +0.994 |
| [attack angle](attack-angle.md) | +0.975 | +0.987 |
| **bat speed** | **+0.974** | **+0.987** |
| contact rate | +0.857 | +0.923 |
| launch speed | +0.794 | +0.885 |
| barrel rate | +0.766 | +0.868 |
| xwOBA on contact | +0.675 | +0.806 |

**The swing is far more measurable than its outcomes**, and the gap is not a
sample-size artifact. Capped at an identical **50 observations per half**:

| quantity | split-half r | n |
|---|---|---|
| attack angle | +0.861 | 524 |
| bat speed | **+0.854** | 524 |
| contact rate | +0.530 | 530 |
| barrel rate | +0.444 | 389 |
| xwOBA on contact | +0.399 | 388 |

The ordering is unchanged, so the effect is the quantity and not the count. How
much volume each one needs:

| observations per half | bat speed | barrel rate |
|---|---|---|
| 10 | +0.583 | +0.190 |
| 25 | **+0.776** | +0.341 |
| 50 | +0.854 | +0.444 |
| 100 | +0.925 | **+0.664** |

**Bat speed after 25 swings is a better-known quantity than barrel rate after
100 batted balls.** A batter's swing is legible in about a week; what the ball
does off it takes most of a season.

## Being reliable turns out to be worth more than being close to the outcome

Reliable is not the same as useful — a precise measurement of something
irrelevant is still irrelevant, and bat speed is three causal steps from a run.
The test is out of sample. **Measured** on Savant's half-season splits, 335
batters: each quantity from the first half of 2025, against run value in the
second.

| first-half predictor | second-half run value |
|---|---|
| **bat speed** | **+0.228** |
| blast rate per swing | +0.226 |
| *run value itself* | **+0.119** |
| whiff rate | +0.072 |
| [squared-up rate](../../metrics/borrowed/squared-up-rate.md) | −0.012 |

**A hitter's bat speed predicts his next half-season's run value roughly twice
as well as his own run value does.** The outcome metric is so unrepeatable
(+0.119 across halves) that it is a worse forecast of itself than a measurement
taken three steps upstream.

That is the payoff of the reliability chain in
[does contact stabilize early](../../questions/does-contact-stabilize-early.md),
and it is the argument for reading the swing rather than the results — not
because the swing matters more, but because it is the part that can be known.

Two honest limits. This is within one season, not year over year, so it tests
reliability more than it tests aging or development. And every number in the
column is dragged down by the target's own noise; what survives is the
**ordering**, since all four predictors face the same noisy target.

## Traps

- **Reliability here is a property of the average, not of the swing.** Measured
  on individual swings, within-batter spread is *larger* than between-batter
  spread: bat speed has a within-batter sd of 8.97 mph against a between-batter
  sd of 3.85 (ratio 0.43); attack angle, 11.42 against 4.38. Any one swing tells
  you very little. The +0.974 is what averaging 150 of them buys, and quoting it
  as though a single swing were precise inverts the finding.
- **A null `bat_speed` is a take, not a gap.** Tracking is present on 97.4% of
  swings and on **zero** non-swings — see
  [swing columns](../../measurement/swing-columns.md).
- **Squaring up is a third leg, not an escape.** It correlates **−0.434** with
  bat speed, so the hitters who get the most out of each swing are the ones
  swinging softest — [squared-up rate](../../metrics/borrowed/squared-up-rate.md).
- **`swing_length` is not a second axis.** It correlates +0.647 with bat speed
  and carries nothing once bat speed is held constant: its raw −0.382 against
  contact becomes −0.095, and +0.461 against barrel rate becomes +0.008.
  [Attack angle](attack-angle.md) is the axis that survives that test.
- **Cross-sectional, one season.** Every figure above compares *different*
  hitters. None of it says what happens when one hitter swings harder.
- **Nothing in the project reads it.** As of 16 November 2026 no module in
  `baseball_construction/` touches any bat-tracking column, so none of this
  reaches a tag or the dashboard.

## Open questions

- Does more bat speed ever stop paying?
  [That question has its own note](../../questions/does-more-bat-speed-stop-paying.md)
  and the honest answer is that this sample cannot see the cutoff.
- Within a hitter, across seasons: is the contact cost of adding speed the same
  −0.5 slope seen across hitters? Only 2025 is cached locally.
- Bat speed is reliable and unused, while the project gates its bat-to-ball axis
  on strikeout rate. Is the proxy chain worth keeping now that the direct
  measurement is this stable?

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
