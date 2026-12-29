---
type: metric
confidence: measured
updated: 2026-12-05
tags:
  - metric/ours
  - metric/pitching
depends_on:
  - "[[reference/measurement/movement-columns]]"
implemented_in:
  - "[[baseball_construction/modules/tunneling.py]]"
  - "[[baseball_construction/modules/ingest.py]]"
  - "[[baseball_construction/modules/pitcher_traits.py]]"
  - "[[baseball_construction/modules/reliability.py]]"
review: ready-for-human
review_date: 2026-12-05
reviewed_by: gpt-6.2-sol
human_read: false
---

# Tunnel score

Tunnel score compares the average separation of consecutive pitches from
different families at two points in flight. The first is a fixed decision
plane, and the second is the front of the plate. At the same average
separation at the decision plane, more plate separation raises the score.
The season rank drives `tunneler`.
[Movement columns](../../measurement/movement-columns.md)
· [Tunneling](../../knowledge/pitching/tunneling.md)

## The fitted path runs backward from the plate crossing

The model sets the tunnel plane at 23 feet from the back of home plate and
the plate front at `17/12` feet on the same axis. It solves
`y = 50 + vy0*t + 0.5*ay*t²` for each plane, using the smaller root and
discarding negative times and negative discriminants. Times are measured from
the 50-foot plane where Statcast references the velocity components.
(`tunneling.py:64–66`, `tunneling.py:96–105`, `tunneling.py:148–151`.)

Starting at the tracked plate crossing, the code adds the fitted displacement
from the plate back to the tunnel plane. For either coordinate `q` (`x` or
`z`), it computes
`q_tunnel = q_plate + vq0*(t_tunnel - t_plate) + 0.5*aq*(t_tunnel² - t_plate²)`.
Taking the difference cancels the unknown position at the reference plane
and keeps both locations on the same constant-acceleration fit.
(`tunneling.py:126–136`, `tunneling.py:143–156`.)

## Only consecutive pitches from different families enter the score

Each pitch needs a type and horizontal and vertical coordinates at each
plane. After dropping
rows with missing inputs, the builder sorts by pitcher, game, at-bat and
pitch number, then compares each row with the preceding row. Pitcher, game
and at-bat must match, and pitch numbers must differ by exactly one. A gap
left by an untracked pitch breaks adjacency. (`tunneling.py:199–221`.)

The fastball family is `FF`, `FA`, `SI`, `FC`, `FS` and `FO`. Offspeed is
`CH` and `SC`. Breaking is `CU`, `KC`, `SL`, `ST`, `SV` and `CS`. Both
families must be recognized and they must differ. Each eligible occurrence
contributes once, so sequences that are thrown more often have more weight.
(`tunneling.py:70–85`, `tunneling.py:170–171`, `tunneling.py:223–256`,
`tunneling.py:301–306`.)

## The league ranks a shrunken ratio of mean distances

For each pair, the code takes the Euclidean distance in the horizontal and
vertical coordinates at each plane. It averages each distance by pitcher
and computes the dimensionless raw score as
`mean_plate_distance / max(mean_tunnel_distance, 1e-6 ft)`.
The output keeps pitchers with at least 10 eligible pairs.
(`tunneling.py:89`, `tunneling.py:248–255`, `tunneling.py:301–314`.)

The shrinkage target is the unweighted mean raw score of eligible pitchers in
the input pool. With `w = min(1, pair_count / 150)`, the weighted score is
`w*raw_score + (1-w)*pool_mean`. The league builder supplies the full season
and converts weighted scores to ascending fractional ranks multiplied by
100, with average ranks for ties.
(`tunneling.py:335–349`, `tunneling.py:374–376`, `tunneling.py:412–444`,
`reliability.py:96`, `ingest.py:1259–1282`, `ingest.py:1289–1299`.)

**Measured** on `statcast_2025.parquet`, by `movement_2025.py`, using the local
regular season with the Tokyo Series games absent. Before the 10-pair gate,
806 pitchers had 257,092 eligible pairs. The distribution below is across
785 pitchers with at least 10 eligible pairs, totaling 256,999 pairs.

| Pitcher-level value | Min | Median [Q1, Q3] | Max |
|---|---:|---:|---:|
| Pair count | 10 | 231 [84, 439] | 1,469 |
| Mean tunnel separation (ft) | 0.5823 | 0.919 [0.866, 0.968] | 3.2157 |
| Mean plate separation (ft) | 1.2080 | 1.697 [1.613, 1.800] | 3.1497 |
| Raw score | 0.7266 | 1.869 [1.763, 1.971] | 2.5848 |
| Weighted score | 1.3517 | 1.867 [1.801, 1.948] | 2.3720 |
| League percentile | 0.1274 | 50.064 [25.096, 75.032] | 100.0000 |

## The tag requires the 75th percentile and 75 batters faced

The classifier looks up the pitcher's league row and adds `tunneler` in the
deception group at or above the 75th percentile. The final filter uses season
batters faced, falling back to team batters faced if the season total is
unavailable. It maps `tunneler` to `tunnel_score` and requires half of the
configured 150-sample threshold, applied here to batters faced. The score
itself uses pairs for eligibility and shrinkage.
(`pitcher_traits.py:374`, `pitcher_traits.py:392–398`,
`pitcher_traits.py:813–817`, `pitcher_traits.py:855–859`,
`reliability.py:96`, `reliability.py:116–119`, `reliability.py:167`,
`reliability.py:252–288`.)

## Reliability

**Measured** on `statcast_2025.parquet`, by `movement_2025.py`, using eligible
cross-family pairs in the local regular season. The script forms pairs first,
then alternates each pitcher's pairs into two halves **in the order thrown**
using each pair's second pitch (game date, game, at-bat, pitch number). Each
row uses the first N pairs from each half for pitchers with at least N in
each half. Both formulas use the current model's locations and the same
pairs.
[Reliability](../../method/reliability.md)

| Pairs per half | Pitchers | Pairs used | Ratio of means Pearson r | Spearman–Brown | Mean of pair ratios Pearson r | Spearman–Brown |
|---:|---:|---:|---:|---:|---:|---:|
| 25 | 673 | 33,650 | 0.650129 | 0.787974 | 0.277657 | 0.434635 |
| 50 | 563 | 56,300 | 0.734169 | 0.846710 | 0.402255 | 0.573726 |
| 150 | 306 | 91,800 | 0.874820 | 0.933231 | 0.582393 | 0.736092 |

The ratio of means repeats better than the mean of pair ratios within each
row. Adjacent pairs can share a pitch, so the two halves can share a pitch
too. At fixed N and a common target, shrinkage preserves the reported Pearson
correlation. The rows describe within-season repeatability in their
respective cohorts.

## The old pitch location tracked release height

The old builder added a linear travel fraction of induced break to the
release coordinates. It divided the feet-valued `pfx` columns by 12 before
adding them, leaving the estimated location close to the release point.
It also averaged the pair ratios to get the pitcher score. In the revision
before `cc48f02`, see `tunneling.py:111–116` and `tunneling.py:242–249`.
[Decisions](../../../docs/DECISIONS.md#break-is-quadratic-in-time-not-linear-in-distance)

**Measured** on `statcast_2025.parquet`, by `movement_2025.py`, the replay
reproduces the historical 0.998 as Pearson `r = 0.997798` between old tunnel
height and release height on 709,112 matched pitches from 873 pitchers with
complete historical location inputs. This is a correlation of pitch
coordinates. The current score is a pitcher-level ratio of separations.

**Measured** on the same file and script, the current weighted score has
Pearson `r = 0.098096` with pitcher mean release height across 785 pitchers
with at least 10 eligible pairs. The scores use 256,999 pairs. Each pitcher's
height mean uses all available release heights, totaling 702,815 pitches.

**Measured** on the same file with the same script, 38.879% of pitchers
changed `tunneler` status when the replay updated the geometry and
aggregation while keeping the old pairing rule. The comparison uses 535
pitchers with both league scores, at least
75 locally completed batters faced (168,408 in total), at least 300 total
pitches and at least 150 `FF`, `SI` or `FT` with recorded release speed.

## Traps

- **A single close crossing can dominate a mean of ratios.** The code keeps
  individual ratios for diagnostics, adding 0.01 feet to each denominator.
  The score divides the means, so each pair contributes its distances before
  division. (`tunneling.py:248–256`, `tunneling.py:301–309`.)
- **The same ratio can describe different sequences.** Large plate
  separation and a tight tunnel can each raise it. The score pools the
  actual mix of eligible sequences, and the fixed plane supplies one
  geometric comparison for all hitters. The two mean distances show the
  scale of each component. (`tunneling.py:64`, `tunneling.py:242–255`,
  `tunneling.py:301–309`.)
- **A height check probes a specific failure.** Location and pair separation
  operate at different levels. The height replay tests their associations
  with release height. The value of a high score for hitter
  decisions needs a separate test with hitter outcomes.
  [What is it really measuring?](../../method/what-is-it-really-measuring.md)

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
