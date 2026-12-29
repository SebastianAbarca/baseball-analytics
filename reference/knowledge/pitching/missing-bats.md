---
type: knowledge
confidence: measured
updated: 2026-12-13
tags:
  - knowledge/pitching
depends_on:
  - "[[reference/metrics/borrowed/whiff-rate]]"
  - "[[reference/metrics/borrowed/swinging-strike-rate]]"
  - "[[reference/metrics/borrowed/csw-rate]]"
review: ready-for-human
review_date: 2026-12-13
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Missing bats

A pitcher misses bats by getting hitters to swing without putting the bat
on the ball. A miss can put the pitcher ahead in the count or finish the
plate appearance. A pitcher can be hard to hit when batters swing and still
get few swinging strikes if batters often take the pitch. Called strikes also
move the count along. The recorded whiff can include a caught foul tip
(`pitch_aggregates.py:54–57`).
[Whiff rate](../../metrics/borrowed/whiff-rate.md) ·
[Swinging-strike rate](../../metrics/borrowed/swinging-strike-rate.md) ·
[CSW rate](../../metrics/borrowed/csw-rate.md)

## `bat-misser` identifies pitchers with high strikeout rates

The trait reads `K_pct_pitch_pct`, files the tag as an outcome and reports
the pitcher's strikeout-rate percentile (`pitcher_traits.py:583–587`). Called
strikes can help produce that outcome. The `whiffs above velo` tag asks how
often the pitcher gets swinging strikes relative to the rate expected at
that fastball speed.
[Whiffs above velocity](../../metrics/ours/whiffs-above-velocity.md)

## Fastball velocity explains about 16% of the variation in swinging strikes

**Measured** on `statcast_2025.parquet` by `missing_bats_2025.py`, on 544
pitchers with 300+ total regular-season pitches and 150+ `FF`/`SI`/`FT` with
recorded release speed. Mean fastball release speed used 317,244 tracked
fastballs and swinging-strike rate used all 660,351 pitches. With pitchers
weighted equally, the in-sample fit had **R² = 0.158400**, leaving **84.1600%**
of between-pitcher variance outside the fit. [Velocity](velocity.md)

## Spin, extension and ride relate to whiffs in different ways

**Measured** on `statcast_2025.parquet`, among pitchers with 100+ regular-season
pitches in the listed pitch group, a swing and jointly recorded spin and
release speed. The pitcher means use paired pitches. Whiff rates use all
swings in each group. After holding mean release speed fixed, the partial
correlations with whiffs per swing were as follows. [Spin rate](spin-rate.md)

| Pitch group | Pitchers | Paired pitches | Swings | Partial r |
|---|---:|---:|---:|---:|
| Four-seamers (`FF`) | 499 | 214,808 | 105,329 | +0.185595 |
| Sliders and sweepers pooled (`SL` + `ST`) | 439 | 142,588 | 68,722 | −0.003025 |

**Measured** on `statcast_2025.parquet`, on 544 pitchers with 300+ total
regular-season pitches and 150+ `FF`/`SI`/`FT` with recorded release speed.
The extension and speed means use 317,140 fastballs with both speeds, and
the swinging-strike rates use all 660,351 pitches. Extension's partial r
with swinging-strike rate was **+0.154** holding release speed fixed and
**+0.031** holding effective speed fixed. Effective speed already incorporates
extension, so the comparison shows how much the two measures share.
[Extension](extension.md)

**Measured** on `statcast_2025.parquet`, on 523 pitchers with 300+ total
regular-season pitches, 150+ `FF`/`SI`/`FT` with recorded release speed,
jointly tracked four-seam ride and speed and at least one four-seam swing.
The ride and speed means used 213,651 paired pitches. The whiff rates used
104,578 swings on 213,652 four-seamers. The partial r between ride and
four-seam whiffs per swing was **−0.011273** holding mean release speed
fixed. [Movement](movement.md)

## The measured fastball traits still leave most of the variation unexplained

**Measured** on `statcast_2025.parquet` by `missing_bats_2025.py`, on 524
pitchers with 300+ total regular-season pitches, 150+ `FF`/`SI`/`FT` with
recorded release speed and jointly tracked four-seam predictors. The
predictor means use 213,044 complete four-seamers. The outcome uses all
640,391 pitches from those pitchers.
Four-seam vertical break adds **0.045417** to in-sample R² after
four-seam speed when the outcome is swinging strikes across the arsenal.
That comparison includes other pitches and reflects how often batters swing.
With each pitcher weighted equally, adding spin, extension, vertical break
and absolute horizontal break together brought R² from **0.155947** for
four-seam speed alone to **0.276554**.

Pitch mix, location, sequencing and the hitters a pitcher faces could all
contribute to what the fit leaves behind. Sampling noise in the outcome
also contributes. The fit compares pitchers within the season and leaves
open what happens when a pitcher changes a pitch or uses it differently.
[Conditioning](../../method/conditioning.md)

## Whiff rates agree more as the sample grows

**Measured** on `statcast_2025.parquet` by `missing_bats_2025.py`, among
pitchers with 300+ total regular-season pitches and 150+ `FF`/`SI`/`FT` with
recorded release speed. Each pitcher's eligible pitches were alternated
into two halves **in the order thrown** (game date, game, at-bat, pitch
number). Only swings were eligible for the whiff-rate split. Each row uses
the first eligible observations up to the listed count in each half and
keeps pitchers who reached that count in both halves. The correlations
compare pitcher rates across halves. [Reliability](../../method/reliability.md)

| Rate | Observations per half | Pitchers | Observations used | Pearson r |
|---|---:|---:|---|---:|
| Whiff rate | 50 | 544 | 54,400 swings | +0.315562 |
| Whiff rate | 150 | 404 | 121,200 swings | +0.609530 |
| Swinging-strike rate | 50 | 544 | 54,400 pitches | +0.198120 |
| Swinging-strike rate | 150 | 544 | 163,200 pitches | +0.427903 |
| CSW rate | 50 | 544 | 54,400 pitches | −0.036817 |
| CSW rate | 150 | 544 | 163,200 pitches | +0.136485 |

The two pitch-based rates use identical samples, and adding called strikes
gives substantially weaker agreement here: negative at the shorter count.
That negative is an artifact of splitting single pitches. A CSW pitch makes
the next pitch in the same plate appearance less likely to be one, so
neighbours land in opposite halves and pull the halves apart. Alternating
whole plate appearances instead gives CSW +0.184563 at about 51 pitches per
half (729 pitchers, all pitchers rather than this cohort). The design and
the numbers are in
[CSW rate](../../metrics/borrowed/csw-rate.md#reliability). The whiff-rate
split requires more pitches to collect the same number of observations and
retains fewer pitchers at the longer count. The halves cover the same stretch
of play, so their agreement describes within-season repeatability. A short
burst of misses is weak evidence for a pitcher's ranking.

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
