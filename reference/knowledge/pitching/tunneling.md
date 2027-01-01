---
type: knowledge
confidence: measured
updated: 2026-12-05
tags:
  - knowledge/pitching
review: ready-for-human
review_date: 2026-12-05
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Tunnelling

Tunnelling happens when consecutive pitches follow similar paths near the
hitter's decision point and separate by the time they reach the plate. A
fastball and a slider can present a similar look there and finish in different
locations, leaving the hitter less time to tell them apart.

## Tunnelling belongs to the pair

The same slider can tunnel behind a fastball and show a different path behind
a changeup. Change the preceding pitch and the tunnel can change even if the
slider itself stays identical. Velocity and movement belong to the individual
pitch. Tunnelling depends on what was thrown before it, so treating it as a
per-pitch tool would erase the comparison that defines it. A pitcher-level
summary describes the sequences the pitcher actually threw. That makes
`tunneler` a sequencing behavior.
[Decisions on late break and tools](../../../docs/DECISIONS.md#late-break-is-a-constant-so-it-is-not-a-tool)

## The score sees separation at fixed planes

The project compares the paths of consecutive pitches from different pitch
families within the same plate appearance. An untracked pitch between them
breaks the sequence, and repeated eligible sequences contribute each time
they occur. The resulting profile reflects the pitch mix and locations the
pitcher used in those sequences. (`tunneling.py:199–220`,
`tunneling.py:241–256`, `tunneling.py:301–306`)
[Decisions on eligible pairs](../../../docs/DECISIONS.md#a-tunnel-pair-is-two-consecutive-pitches-of-different-families)

The score uses a fixed plane as a stand-in for the hitter's decision point
and compares separation there with separation at the plate. The geometry
alone cannot tell when a particular hitter committed, whether the paths
looked alike to that hitter, or whether the sequence caused a whiff.
[Tunnel score](../../metrics/ours/tunnel-score.md)

## The original tunnel location mostly tracked release height

The old estimate started from the release position and added a movement term
that was too small. It treated feet as inches and scaled movement linearly
with distance. The current fit works backward from the tracked plate crossing
using the fitted velocity and acceleration. (`tunneling.py:126–129`,
`tunneling.py:152–156`)
[Decisions on units](../../../docs/DECISIONS.md#pfx_x-and-pfx_z-are-in-feet) ·
[Decisions on the old geometry](../../../docs/DECISIONS.md#break-is-quadratic-in-time-not-linear-in-distance)

**Measured** on `statcast_2025.parquet` by `movement_2025.py`, using the local
regular season. The pitch-level comparison pools pitches with a reconstructed
tunnel location and recorded release height. The pitcher-level comparison
uses league pitchers with at least 10 eligible pairs under the version being
tested and averages release height over all their pitches with a value. The
historical pairing could bridge gaps left by untracked pitches.

| Comparison | Version | Pitchers | Pairs | Pitches with release height | Pearson r |
|---|---|---:|---:|---:|---:|
| Tunnel height vs. release height per pitch | Historical replay | 873 | — | 709,112 | +0.997798 |
| Tunnel height vs. release height per pitch | Current | 873 | — | 709,281 | +0.381896 |
| Weighted score vs. mean release height per pitcher | Historical replay | 785 | 257,014 | 702,815 | +0.029370 |
| Weighted score vs. mean release height per pitcher | Current | 785 | 256,999 | 702,815 | +0.098096 |

The near-perfect historical correlation was between heights on individual
pitches. It diagnosed a problem with the estimated location. The current
locations still show some association with release height, while the current
weighted pitcher score has a weak association with mean release height.

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
