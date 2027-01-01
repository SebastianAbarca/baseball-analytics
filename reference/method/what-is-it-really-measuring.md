---
type: method
confidence: measured
updated: 2026-12-05
tags:
  - method/inference
  - method/confounding
review: ready-for-human
review_date: 2026-12-05
reviewed_by: claude-sonnet-5-5
human_read: false
---

# What is it really measuring?

Before trusting a metric's name, correlate the quantity you plan to use
with the simpler variables it might be picking up. Release height, velocity
and pitch mix are useful first checks for pitching metrics. A strong
association gives you a place to look in the formula.

## The old tunnel location mostly recovered release height

The old calculation added a movement term to the release point. It treated
feet as inches and scaled break linearly with distance, leaving the estimate
dominated by its starting point (`cc48f02^:tunneling.py:111–116`).
[Decision on break timing](../../docs/DECISIONS.md#break-is-quadratic-in-time-not-linear-in-distance)

**Measured** on `statcast_2025.parquet` by `movement_2025.py`, 709,112 pitches
from 873 pitchers with complete historical location and release-height
inputs. Old tunnel height versus release height had Pearson **r = 0.997798**,
reproducing the historical **0.998** at its printed precision.

**Measured** on `statcast_2025.parquet` by the same script, 785 league
pitchers with 10+ eligible consecutive, cross-family pairs, using 256,999
pairs and 702,815 pitches with recorded release height. The current weighted
score versus each pitcher's mean all-pitch release height had Pearson
**r = 0.098096**. The first check concerns the height of one pitch in flight.
The second concerns separation between pitches, summarized by pitcher.
[Tunnel score](../metrics/ours/tunnel-score.md)

## The old spin percentile picked up slider share

The retired formula clipped many pitches to the same ceiling and pooled
pitch types (`91aa7b0^:spin_efficiency.py:75–85`). The historical Spearman
correlation with slider share was **−0.58**. The original sample size and
eligibility filter are undocumented, so the exact result cannot be reproduced
on its original cohort. The replay below gives a weaker correlation on this
cohort.
[Spin efficiency decision](../../docs/DECISIONS.md#spin-efficiency-was-a-clipped-constant-not-a-measurement)

**Measured** on `statcast_2025.parquet` by `movement_2025.py`, 544 pitchers
with 300+ total pitches and 150+ FF, SI or FT with recorded release speed.
Slider share counts SL and ST pitches over all pitches, including pitchers
who threw neither. This cohort threw 143,132 SL or ST out of 660,351 pitches.
Both ratings used pitcher-by-type groups with 10+ valid spin estimates.

| Pitcher rating | Valid spin pitches used | Spearman with slider share |
|---|---:|---:|
| Retired clipped formula replayed on this cohort | 654,849 | −0.319034 |
| Current physics fallback, rolled up from within-type ranks | 654,982 | **−0.110772** |

Ranking within pitch type compares sliders with other sliders before the
pitcher-level rollup (`spin_efficiency.py:419–420`, `:450–465`). The local
parquet and caches lacked Savant's measured active-spin inputs, so the
current result covers the physics fallback.
[Spin efficiency percentile](../metrics/ours/spin-efficiency-percentile.md)

## Four-seam ride showed little association with whiffs

**Measured** on `statcast_2025.parquet` by `movement_2025.py`, 523 pitchers
with 300+ total pitches, 150+ FF, SI or FT with recorded release speed,
jointly tracked four-seam ride and speed, and at least one four-seam swing.
Mean ride and speed used 213,651 jointly tracked four-seams. Whiffs per
swing used all 213,652 four-seams from those pitchers, with 104,578 swings.
With pitchers weighted equally, mean ride versus whiffs per swing had
partial **r = −0.011273** after adjusting both for mean four-seam release
speed. That describes the between-pitcher comparison in this sample.
[Pitch movement](../knowledge/pitching/movement.md)

## Check what the score tracks before interpreting it

- [ ] Name the quantity the metric should capture and the simpler variables
  it could inherit through its inputs, denominator or reference population.
- [ ] Match the unit of analysis and take the correlation on the same
  eligible observations. Record the filter, sample size and correlation
  method. Use rank correlation when the claim is about a ranking.
- [ ] If a nuisance variable dominates, inspect the formula and repeat the
  check after a targeted correction. Keep the cohort and unit fixed where
  possible. [Conditioning](conditioning.md)
- [ ] If the metric implies an outcome, test that outcome separately. Check
  repeatability before interpreting a weak association.
  [Reliability](reliability.md)

---

- [Reference index](../README.md) · [Home](../../HOME.md)
