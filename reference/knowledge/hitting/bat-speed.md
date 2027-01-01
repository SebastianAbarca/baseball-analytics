---
type: knowledge
confidence: measured
updated: 2026-12-13
tags:
  - knowledge/hitting
depends_on:
  - "[[reference/measurement/swing-columns]]"
review: ready-for-human
review_date: 2026-12-13
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Bat speed

How fast the barrel is moving at the sweet spot, in mph. **Recorded** by
Hawk-Eye, not inferred from the ball. Like [attack angle](attack-angle.md),
swing length, swing-path tilt and the intercept columns, it measures what the
*hitter* did rather than what happened to the ball. Among them it is one of the
most reliably measured — only tilt, swing length and attack angle repeat
better — and, of the
three with a measured link to barrel rate, the tightest. That reliability turns
out to matter more than anything else about it.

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
| xwOBA **per plate appearance**, 458 batters (100+ PA in the wOBA denominator) | +0.396 |

At the 300+ swing threshold the contact cost is **−0.550** on 389 batters,
which is within 0.005 of the −0.545 first recorded in
[contact](contact.md).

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
strikeouts.** xwOBA per plate appearance, pooled over each decile's plate
appearances among the 458 batters with 100+ PA in the wOBA denominator, runs
.294 in the slowest decile to **.349** in the fastest, while strikeout rate per
plate appearance goes 15.8% to 25.9% — so the lost contact is real and it is
paid for. Bat speed's correlation with per-PA value *rises* from +0.396 to
**+0.516** once contact rate is held fixed, because the two confound each
other. [The swing frontier](swing-frontier.md) has the full table and the
quadrant reversal it produces.

Poles: Giancarlo Stanton at **79.0 mph** with .626 contact and a .221 barrel
rate; Luis Arráez at **60.4 mph** with .947 contact and a .011 barrel rate.
Both are good hitters and they have almost nothing in common mechanically.
Stanton has 503 swings and 154 batted balls in the sample, Arráez 1,219 and 614.

**Every bat speed in this note is the parquet's, over all tracked swings.**
Savant's 2025 leaderboard (100+ swings; borrowed, and not stored locally)
publishes 80.61 for Stanton and 62.54 for Arráez, about 2.25 mph higher across
the league, because its figure covers *competitive* swings only. The gap
is not constant and it re-ranks hitters who check and bunt — see the
[bat-tracking leaderboard](../../measurement/bat-tracking-leaderboard.md).

## Why it is among the most trustworthy numbers here

**Measured** on `statcast_2025.parquet`, 150+ tracked swings per half for the
swing columns, 150+ swings for contact rate and 50+ batted balls per half for
the batted-ball rows. Split halves here are chronological: each batter's
observations are sorted by `game_date`, `game_pk`, `at_bat_number` and
`pitch_number` and alternated into two halves, as in
[reliability](../../method/reliability.md). Reliability by quantity:

| quantity | split-half r | Spearman-Brown | n |
|---|---|---|---|
| `swing_path_tilt` | +0.992 | +0.996 | 387 |
| `swing_length` | +0.988 | +0.994 | 387 |
| [attack angle](attack-angle.md) | +0.975 | +0.987 | 387 |
| **bat speed** | **+0.974** | **+0.987** | 387 |
| contact rate | +0.857 | +0.923 | 389 |
| launch speed | +0.780 | +0.876 | 389 |
| barrel rate | +0.702 | +0.825 | 389 |
| xwOBA on contact | +0.630 | +0.773 | 389 |

The chronological split reproduces the figures first printed here to within
0.01 for the top five rows, which keep their printed values (a 2025 re-run
gives +0.994, +0.986, +0.969, +0.970 and +0.856). The exceptions are launch
speed, barrel rate and xwOBA on contact: their earlier figures (+0.794, +0.766,
+0.675) did not reproduce on 2025 and are replaced by the re-run values shown.
The ordering — bat-tracking columns far above outcome columns — is unchanged,
which is the argument.

**The swing is far more measurable than its outcomes**, and the gap is not a
sample-size artifact. Capped at an identical **50 observations per half**, the
first 50 in each half (same split):

| quantity | split-half r | n |
|---|---|---|
| attack angle | +0.861 | 525 |
| bat speed | **+0.854** | 525 |
| contact rate | +0.530 | 530 |
| barrel rate | +0.444 | 389 |
| xwOBA on contact | +0.427 | 389 |

The earlier xwOBA-on-contact figure (+0.399) did not reproduce and is replaced;
the others match to within 0.01, and the n for attack angle and bat speed is 525
where 524 was printed. The ordering is unchanged, so the effect is the quantity
and not the count. How much volume each one needs, first N per half (n for bat
speed / barrel rate):

| observations per half | bat speed | barrel rate | n |
|---|---|---|---|
| 10 | +0.618 | +0.190 | 630 / 576 |
| 25 | **+0.776** | +0.341 | 582 / 486 |
| 50 | +0.854 | +0.444 | 525 / 389 |
| 100 | +0.925 | **+0.664** | 445 / 273 |

The earlier bat-speed figure at 10 (+0.583) did not reproduce and is replaced.
The other cells are the earlier figures; a 2025 re-run matches them to within
0.011 (barrel rate at 100 is the widest: +0.675 against the +0.664 shown).

**Bat speed after 25 swings is a better-known quantity than barrel rate after
100 batted balls.** A batter's swing is legible in about a week;
what the ball does off it takes most of a season.

## Being reliable turns out to be worth more than being close to the outcome

Reliable is not the same as useful — a precise measurement of something
irrelevant is still irrelevant, and bat speed is three causal steps from a run.
The test is out of sample. **Measured** on Savant's half-season splits of
2025 (borrowed; 335 batters with 100+ swings in each half; the split files are
not stored locally): each quantity from the first half, against run value in
the second.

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
**ordering**, since every predictor faces the same noisy target.

## Traps

- **Reliability here is a property of the average, not of the swing.**
  **Measured** on `statcast_2025.parquet` over individual swings, within-batter
  spread is *larger* than between-batter spread. Within: the mean of per-batter
  sample sds across 668 batters with 2+ tracked swings (330,142 swings).
  Between: the sd of batter means across 672 batters with 1+ tracked swings
  (330,146 swings). Bat speed has a within-batter sd of 8.97 mph against a
  between-batter sd of 3.85 (ratio 0.43); attack angle, 11.42 against 4.38. Any
  one swing tells you very little. The +0.974 is what averaging 150 of them
  buys, and quoting it as though a single swing were precise inverts the
  finding.
- **A null `bat_speed` is almost always a take.** Tracking is present on
  97.4% of swings (330,146 of 338,883) and on **zero** of the 373,014
  non-swings — see
  [swing columns](../../measurement/swing-columns.md).
- **Squaring up is a third leg, not an escape.** On Savant's 2025 leaderboard
  (borrowed; 524 batters with 100+ swings) it correlates **−0.434** with bat
  speed, so the hitters who get the most out of each swing are the ones swinging
  softest — [squared-up rate](../../metrics/borrowed/squared-up-rate.md).
- **`swing_length` is not a second axis.** Across 476 batters with 150+ swings
  and 50+ batted balls it correlates +0.647 with bat speed and carries nothing
  once bat speed is held constant: its raw −0.382 against contact becomes
  −0.095, and +0.461 against barrel rate becomes +0.008. [Attack
  angle](attack-angle.md) is the axis that survives that test.
- **Cross-sectional, one season.** Every figure above compares *different*
  hitters. None of it says what happens when one hitter swings harder.
- **Nothing in the project reads it.** As of 16 November 2026 no module in
  `baseball_construction/` touches any bat-tracking column, so none of this
  reaches a tag or the dashboard.

## Open questions

- Does more bat speed ever stop paying? [That question has its own
  note](../../questions/does-more-bat-speed-stop-paying.md) and the honest
  answer is that this sample cannot see the cutoff.
- Within a hitter, across seasons: is the contact cost of adding speed the same
  −0.5 slope seen across hitters? Only 2025 is cached locally.
- Bat speed is reliable and unused, while the project gates its bat-to-ball axis
  on strikeout rate. Is the proxy chain worth keeping now that the direct
  measurement is this stable?

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
