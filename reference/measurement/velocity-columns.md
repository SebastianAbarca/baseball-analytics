---
type: measurement
confidence: measured
updated: 2026-11-17
tags:
  - measurement/statcast
  - measurement/pitching
---

# Velocity columns

How fast the pitch was, and the geometry that decides how fast it *played*.
Four fields, all **recorded**, all on essentially every pitch.

| column | what it is | coverage |
|---|---|---|
| `release_speed` | speed out of the hand, mph | 99.6% |
| `effective_speed` | speed adjusted for how far forward it was released | 99.6% |
| `release_extension` | how far toward the plate the ball was let go, ft | 99.6% |
| `arm_angle` | the release slot, degrees | 99.5% |

**Measured** on `statcast_2025.parquet`, 711,897 pitches.

## The two speeds, and when they disagree

`effective_speed` is `release_speed` moved by extension: releasing closer to the
plate shortens the flight and buys reaction time the radar gun does not see.

| | |
|---|---|
| mean gap, effective − release | **+0.145 mph** |
| sd of the gap | 0.815 |
| p5 to p95 | −1.20 to +1.50 |
| corr(gap, `release_extension`) | **+0.869** |
| pitch-level corr(release, effective) | +0.9918 |

So on average it is nothing, and for individuals it is not. Across 544 pitchers
with 150+ fastballs the two correlate +0.9573 — and that leaves a **mean
absolute rank change of 36 places out of 544, with a maximum of 201**:

| release | effective | gap | extension | rank move |
|---|---|---|---|---|
| 93.53 | 95.79 | **+2.26** | 7.64 ft | **+201** |
| 95.40 | 97.64 | +2.24 | 7.59 ft | +132 |
| 94.92 | 93.25 | **−1.67** | 5.40 ft | **−162** |
| 95.68 | 94.42 | −1.26 | 5.60 ft | −126 |

A 93.5 mph pitcher with 7.6 ft of extension reaches the hitter like a 95.8 mph
pitcher. **Which of the two columns a velocity claim uses is a real choice**,
and [fastball velocity](../metrics/borrowed/fastball-velocity.md) records which
one this project made.

## Reliability: the most extreme numbers in this vault

**Measured**, odd-numbered fastballs against even, at matched sample sizes.
Recall that `k` is the observations needed for r = 0.5 — see
[reliability](../method/reliability.md):

| per half | fastball velocity | extension | arm angle | swinging-strike rate |
|---|---|---|---|---|
| 25 | **+0.996** | +0.997 | +0.998 | +0.113 |
| 50 | +0.998 | +0.999 | +0.999 | +0.234 |
| 150 | +0.999 | +1.000 | +1.000 | +0.437 |
| **k** | **0.1** | 0.1 | 0.0 | **~190** |

**A pitcher's fastball velocity is essentially known after a single pitch.** Its
`k` of 0.1 against the swinging-strike rate's ~190 is a sample-efficiency ratio
near **2000×**, between two quantities measured on the same pitches by the same
system.

This is the same continuous-versus-binary result found on the hitter side, and
far more extreme — because pitchers differ enormously in velocity (83.5 to
101.2 mph) while any one pitcher's fastball varies by about a mile an hour.
Compare [bat speed](../knowledge/hitting/bat-speed.md), where `k` is about 7
because hitters vary a great deal swing to swing.

**The same quantity can be nearly free to measure on one side of the ball and
expensive on the other.** Reliability is never a property of the instrument.

## Traps

- **`release_speed` is per pitch, not per pitcher.** A pitcher's "velocity" is
  an average over a pitch-type subset, and which subset is a decision — see
  [fastball velocity](../metrics/borrowed/fastball-velocity.md), where the
  fastball-only choice moves rankings by 57 places on average.
- **Extension is not a small correction.** The mean gap of +0.145 mph makes it
  look ignorable. It is ignorable in the aggregate and worth 200 rank places to
  an individual.
- **`arm_angle` goes negative.** Observed range −61.32° to +72.70° across
  pitcher means. `pitcher_traits.py` records that Statcast provides it only
  from 2020, so any multi-season use hits a hard start.
- **These are recorded, `description` is adjudicated.** Every whiff rate built
  from them inherits that, as in [swing columns](swing-columns.md).

## Open questions

- Does `effective_speed` predict outcomes better than `release_speed`? First
  look: +0.411 against +0.398 on swinging-strike rate — slightly better, and
  not enough on its own to justify switching a tag's basis.
- Is extension a skill a pitcher can add, or a consequence of his build? It is
  measured at r = 0.997, so whatever it is, it is stable.
- Does velocity decline within a start and within a season in a way that makes
  a season mean misleading for a reliever used in short bursts?

---

- [Reference index](../README.md) · [Home](../../HOME.md)
