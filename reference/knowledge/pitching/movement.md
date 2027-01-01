---
type: knowledge
confidence: measured
updated: 2026-12-05
tags:
  - knowledge/pitching
depends_on:
  - "[[reference/measurement/movement-columns]]"
review: ready-for-human
review_date: 2026-12-05
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Movement

Movement is how far a pitch bends away from its initial direction. Induced
break isolates the bend beyond gravity. Horizontal break is the sideways
component, and induced vertical break (IVB) describes how much higher or lower
the ball is than on a gravity-only path. High positive IVB gives a four-seam
fastball its ride. A pitch with ride can still drop on its way to the plate.
[Movement columns](../../measurement/movement-columns.md)

## Break accumulates as the square of elapsed time

In Statcast's constant-acceleration fit, the break relative to the starting
tangent grows as `t²`. If `t` is the elapsed time at the decision plane and
`T` is the elapsed time at the plate, the share already accumulated is
`(t/T)²`. The late share is the remainder. The size of the acceleration term
cancels in the share. The longitudinal fit still affects the time ratio.

**Measured** on `statcast_2025.parquet` by `movement_2025.py`, using the
project's 23-ft decision plane (`tunneling.py:64`) and the front of home
plate. The release start is estimated from recorded extension.

| Timing start and filter | Pitches | Mean share by decision plane | Mean share after decision plane | Late-share SD (percentage points) |
|---|---:|---:|---:|---:|
| 50-ft plane, valid longitudinal fit times | 709,340 | 29.706910% | 70.293090% | 0.114253 |
| Estimated release, valid fit times and recorded extension | 709,245 | 33.494726% | 66.505274% | 0.424618 |

The earlier distance-linear calculation put **57.460369%** of the break
before the decision plane, measured by replaying the historical formula on
709,248 pitches with recorded extension in the same file.
[Decisions](../../../docs/DECISIONS.md#break-is-quadratic-in-time-not-linear-in-distance)

## The fitted late share is too constant to be a pitcher tool

**Measured** on `statcast_2025.parquet` by `movement_2025.py`, using valid
50-ft-to-plate-front fit times for each pitch type. The mean late shares were
70.366161% for 47,390 curveballs and 70.299287% for 226,128 four-seamers.
The fitted share varies little even though flight times differ. Starting the
clock at release shifts the average and adds some spread, as the table shows.

What a scout calls late break can come from the amount of movement, the
[velocity](velocity.md) that leaves less time to react, or the pitch separating
from the one before it. That last source belongs to a pair of pitches
and is what [tunneling](tunneling.md) measures.
[Decisions](../../../docs/DECISIONS.md#late-break-is-a-constant-so-it-is-not-a-tool)

## Pitcher mean break is repeatable within the season

**Measured** on `statcast_2025.parquet` by `movement_2025.py`, using
regular-season pitches in each listed type or group with the listed break
field present. Each pitcher's qualifying pitches were alternated into two
halves **in the order thrown** (game date, game, at-bat, pitch number). Each
row takes the first qualifying pitches up to the stated count from each half
and keeps pitchers who reached that count in both halves. Pearson r compares
the pitcher means across halves. [Reliability](../../method/reliability.md)

| Pitch type or group | Break field | Pitches per half | Pitchers | Pitches used | Pearson r | Spearman–Brown |
|---|---|---:|---:|---:|---:|---:|
| Four-seam fastballs (`FF`) | Vertical | 25 | 597 | 29,850 | +0.989557 | 0.994751 |
| Four-seam fastballs (`FF`) | Horizontal | 25 | 597 | 29,850 | +0.998194 | 0.999096 |
| Sliders and sweepers pooled (`SL` + `ST`) | Vertical | 25 | 566 | 28,300 | +0.979227 | 0.989505 |
| Sliders and sweepers pooled (`SL` + `ST`) | Horizontal | 25 | 566 | 28,300 | +0.995369 | 0.997679 |

The horizontal comparison pools both hands and preserves the sign of the
break, so differences between left- and right-handed pitchers help the halves
agree. The splits describe repeatability over the same stretch of play.

## Four-seam ride has essentially no whiff association at a given speed

**Measured** on `statcast_2025.parquet` by `movement_2025.py`, among pitchers
with 300+ total regular-season pitches, 150+ `FF`/`SI`/`FT` with recorded
release speed, jointly recorded four-seam IVB and speed, and at least one
four-seam swing. Each pitcher gets equal weight. Mean ride and release speed
use the paired four-seam pitches. The whiff rate uses swings and misses from
all four-seam pitches. [Whiff rate](../../metrics/borrowed/whiff-rate.md)

| Pitchers | Four-seam pitches | Paired pitches | Swings | Whiffs | Raw Pearson r | Partial r holding release speed |
|---:|---:|---:|---:|---:|---:|---:|
| 523 | 213,652 | 213,651 | 104,578 | 22,748 | +0.002351 | −0.011273 |

Pitchers with more ride missed bats at essentially the same rate per swing,
both in the raw comparison and after holding mean release speed fixed. This
compares pitchers within one season. The effect of adding ride on a given
pitcher's fastball is an open question.
[Conditioning](../../method/conditioning.md)

## The `ride four-seam` tag describes fastball shape

The tag reads `fastball.avg_ivb` from the arsenal profile when the fastball
family is four-seam (`pitcher_traits.py:471`, `pitcher_traits.py:476`,
`pitcher_traits.py:477`). That value comes from the most-used fastball type's
mean `pfx_z`, in feet (`pitch_mix.py:174`, `pitch_mix.py:364`,
`pitch_mix.py:393`).

## Open questions

Could finer tracking detect mid-flight changes in acceleration? The measured
late share reflects Statcast's assumption of constant acceleration throughout
the pitch.

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
