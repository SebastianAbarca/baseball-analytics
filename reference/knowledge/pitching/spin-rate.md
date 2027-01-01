---
type: knowledge
confidence: measured
updated: 2026-12-05
tags:
  - knowledge/pitching
depends_on:
  - "[[reference/measurement/spin-columns]]"
review: ready-for-human
review_date: 2026-12-05
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Spin rate

How fast the ball rotates out of the pitcher's hand, in revolutions per
minute (rpm). Raw spin counts all of that rotation. Pitches with the same
rpm can move differently because the orientation of the spin governs how
much of it produces Magnus force and in what direction.
[Spin columns](../../measurement/spin-columns.md) ·
[Spin efficiency](spin-efficiency.md)

## Typical rpm depends on the pitch type

**Measured** on `statcast_2025.parquet` by `spin_2025.py`, using
regular-season pitches with a recorded spin rate in each listed type:

| Pitch type | Pitches with recorded spin | Median rpm |
|---|---:|---:|
| Four-seam fastball (`FF`) | 225,550 | 2,324 |
| Slider (`SL`) | 101,556 | 2,432 |
| Sweeper (`ST`) | 54,321 | 2,601 |
| Curveball (`CU`) | 47,320 | 2,584 |
| Changeup (`CH`) | 73,061 | 1,792 |
| Splitter (`FS`) | 23,044 | 1,379 |

A pitcher can raise the average rpm of the arsenal just by throwing more
sweepers and fewer changeups. Compare like pitch types to see who spins a
given pitch faster. The full set of medians and the middle half of each
distribution are in [spin columns](../../measurement/spin-columns.md).

## Pitcher averages agree closely across short thrown-order splits

**Measured** on `statcast_2025.parquet` by `spin_2025.py`, using
regular-season pitches with recorded spin from the listed type or group.
Each pitcher's qualifying pitches were alternated into two halves **in the
order thrown** (game date, game, at-bat, pitch number). Each row uses the
first qualifying pitches up to the stated count from each half, among
pitchers who reached that count in both halves. Pearson r compares the two
halves' pitcher means. [Reliability](../../method/reliability.md)

| Pitch type or group | Pitches per half | Pitchers | Pitches used | Pearson r | Spearman–Brown |
|---|---:|---:|---:|---:|---:|
| Four-seam fastballs (`FF`) | 25 | 596 | 29,800 | +0.991573 | 0.995768 |
| Sliders and sweepers pooled (`SL` + `ST`) | 25 | 566 | 28,300 | +0.995190 | 0.997589 |

The shortest split tested already gives a consistent picture of how pitchers
differ in average spin. The halves cover the same stretch of play, so these
results describe repeatability within a season.
[Longer splits](../../measurement/spin-columns.md#spin-rate-and-spin-axis-reliability)

## Four-seam spin tracks whiffs modestly at similar release speeds

**Measured** on `statcast_2025.parquet` by `spin_2025.py`, across
pitchers with at least 100 regular-season pitches in the listed type or
group, a recorded swing, and paired spin and release speed. Pitcher mean
spin and mean release speed use the paired pitches. The correlations give
each pitcher equal weight and use whiffs per swing from all pitches in
that pitcher's type or group.
[Whiff rate](../../metrics/borrowed/whiff-rate.md)

| Pitch type or group | Pitchers | Type pitches | Paired pitches | Swings | Raw Pearson r | Partial r holding release speed |
|---|---:|---:|---:|---:|---:|---:|
| Four-seam fastballs (`FF`) | 499 | 215,373 | 214,808 | 105,329 | +0.239310 | +0.185595 |
| Sliders and sweepers pooled (`SL` + `ST`) | 439 | 142,975 | 142,588 | 68,722 | −0.007071 | −0.003025 |

Higher-spin four-seam pitchers missed bats more often per swing. The
association shrank when holding mean release speed fixed and stayed
positive. That comparison is across pitchers in the same season. It leaves
open what happens when an individual pitcher adds spin.
[Conditioning](../../method/conditioning.md)

## Pooled slider and sweeper spin has essentially no whiff association here

In the table above, the pooled group's raw and partial r are both near zero.
The earlier split shows that a pitcher's average rpm for this
group is repeatable within the season. How hard the pitch is to hit may
depend on its shape, which total rpm alone cannot describe. Separate slider
and sweeper whiff relationships have not been measured.

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
