---
type: measurement
confidence: measured
updated: 2026-12-29
tags:
  - measurement/statcast
  - measurement/pitching
review: ready-for-human
review_date: 2026-12-13
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Velocity columns

The feed records how fast a pitch leaves the hand, how fast it plays at the
plate, and the geometry of the release. See
[velocity](../knowledge/pitching/velocity.md).

**Measured** on `statcast_2025.parquet`, 711,897 regular-season pitches, with
coverage counted separately as the non-null share of each field.

| column | what it is | coverage |
|---|---|---|
| `release_speed` | speed out of the hand, mph | 99.6% |
| `effective_speed` | speed adjusted for how far forward it was released | 99.6% |
| `release_extension` | how far toward the plate the ball was let go, ft | 99.6% |
| `arm_angle` | the release slot, degrees | 99.5% |

## When release speed and effective speed disagree

`effective_speed` adjusts `release_speed` for extension. Releasing the ball
closer to the plate shortens its flight and gives the hitter less time to
react.

**Measured** on `statcast_2025.parquet`, the 709,128 pitches with both speeds
recorded (709,124 of them with extension too, for the correlation between the
gap and extension):

| | |
|---|---|
| mean gap, effective − release | **+0.145 mph** |
| sd of the gap | 0.815 |
| p5 to p95 | −1.20 to +1.50 |
| corr(gap, `release_extension`) | **+0.869** |
| pitch-level corr(release, effective) | +0.9918 |

The small mean gap masks large changes in pitcher rankings. Across the 544
pitchers with 150+ fastballs and 300+ pitches, pitcher mean effective and
release fastball speed correlate +0.9573 — and that leaves a **mean absolute
rank change of 36 places out of 544, with a maximum of 201**. The pitcher-mean
gap runs from −1.80 to +2.42 mph. Four large moves, on 215, 812,
2,039 and 397 fastballs respectively:

| release | effective | gap | extension | rank move |
|---|---|---|---|---|
| 93.53 | 95.79 | **+2.26** | 7.64 ft | **+201** |
| 95.40 | 97.64 | +2.24 | 7.59 ft | +132 |
| 94.92 | 93.25 | **−1.67** | 5.40 ft | **−162** |
| 95.68 | 94.42 | −1.26 | 5.60 ft | −126 |

In the first example, a 93.5 mph fastball released with 7.6 ft of extension
plays like a 95.8 mph fastball. **Which of the two columns a velocity claim
uses is a real choice**,
and [fastball velocity](../metrics/borrowed/fastball-velocity.md) records which
one this project made.

## Velocity, release geometry and swinging-strike rate reliability

**Measured** on `statcast_2025.parquet`, each pitcher's fastballs (FF, SI,
FT) with recorded release speed and extension, alternated into two halves in
the order they were thrown (game date, game, at-bat, pitch number), at matched
sample sizes: 709 pitchers at 25 per half, 620 at 50, 400 at 150. Recall that
`k` is the observations needed for r = 0.5 — see
[reliability](../method/reliability.md):

| per half | fastball velocity | extension | arm angle | swinging-strike rate, same fastballs | swinging-strike rate, all pitches |
|---|---|---|---|---|---|
| 25 | **+0.996** | +0.997 | +0.998 | +0.233 | +0.113 |
| 50 | +0.998 | +0.999 | +0.999 | +0.328 | +0.234 |
| 150 | +0.999 | +1.000 | +1.000 | +0.610 | +0.437 |
| **k** (pitches) | **0.10** | 0.07 | 0.03–0.05 | **82 / 102 / 96** | **197 / 164 / 194** |

The project uses the all-pitch swinging-strike rate. That column includes
782, 726 and 572 pitchers at the listed sample sizes. `k` is
solved from each unrounded r, so it varies a little with the sample size; the
velocity, extension and arm-angle values are the same at all three to the
precision shown.

**A pitcher's fastball velocity is essentially known after a single pitch.**
Its `k` of about 0.1 against roughly 190 for the all-pitch swinging-strike rate
is a sample-efficiency ratio near **2000×**; against the swinging-strike rate
on the same fastballs it is still roughly 850–1,100×. The fastball comparison
uses the same pitches for both measurements. Alternating in stored row
order instead of thrown order gives higher swinging-strike r on the same
pitchers and pitches: +0.233, +0.339 and +0.504 at 25, 50 and 150 all pitches
per half (782, 726 and 572 pitchers), against +0.113, +0.234 and +0.437 in
thrown order. The split design is part of the number, as
[reliability](../method/reliability.md) records.

This is the same continuous-versus-binary result found on the hitter side, and
far more extreme — because pitchers differ enormously in velocity (83.5 to
101.2 mph mean fastball speed across the 544 pitchers with 150+ fastballs and
300+ pitches) while any one pitcher's fastball varies by about a mile an hour
(mean within-pitcher SD 1.11 mph over 317,244 fastballs). Compare
[bat speed](../knowledge/hitting/bat-speed.md), where `k` is 6.9, 8.1 and 9.5
swings at 25, 50 and 150 tracked swings per half (582, 525 and 387 batters,
same thrown-order split) because hitters vary a great deal swing to swing.

**The same quantity can be nearly free to measure on one side of the ball and
expensive on the other.** Reliability is never a property of the instrument.

## Traps

- **`release_speed` is per pitch, not per pitcher.** A pitcher's "velocity" is
  an average over a pitch-type subset, and which subset is a decision — see
  [fastball velocity](../metrics/borrowed/fastball-velocity.md), where the
  fastball-only choice moves rankings by 57.5 places on average across the 544
  pitchers.
- **Extension is not a small correction.** The mean gap of +0.145 mph makes it
  look ignorable. It is ignorable in the aggregate (709,128 pitches) and worth
  200 rank places to an individual (201, among the 544 pitchers).
- **`arm_angle` goes negative.** Observed range −61.32° to +72.70° across
  fastball means for the 544 pitchers (316,829 fastballs with a valid angle).
  `pitcher_traits.py` records, in a comment, that Statcast provides it only from
  2020. The local 2015–2026 files agree: no pitch carries it before 2020
  (`arm_angle_seasons.py`, 29 December 2026). Any multi-season use hits a hard
  start.
- **These are recorded, `description` is adjudicated.** Every whiff rate built
  from them inherits that, as in [swing columns](swing-columns.md).

## Open questions

- Does `effective_speed` predict outcomes better than `release_speed`? First
  look, 544 pitchers with 150+ fastballs and 300+ pitches: +0.411 against
  +0.398 on all-pitch swinging-strike rate — slightly better, and not enough on
  its own to justify switching a tag's basis.
- Is extension a skill a pitcher can add, or a consequence of his build? It is
  measured at r = +0.997 (709 pitchers, 25 per half), so whatever it is, it is
  stable.
- Does velocity decline within a start and within a season in a way that makes
  a season mean misleading for a reliever used in short bursts?

---

- [Reference index](../README.md) · [Home](../../HOME.md)
