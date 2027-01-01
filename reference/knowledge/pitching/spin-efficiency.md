---
type: knowledge
confidence: measured
updated: 2026-12-05
tags:
  - knowledge/pitching
depends_on:
  - "[[reference/metrics/ours/spin-efficiency-percentile]]"
review: ready-for-human
review_date: 2026-12-05
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Spin efficiency

Spin efficiency is the share of total spin that is transverse to the ball's
direction of travel. This component, also called **active spin**, produces
Magnus force. **Gyro spin** is rotation around the direction of travel and
contributes no Magnus force. At the same total spin, a pitch with higher
efficiency has more active spin. [Spin rate](spin-rate.md)

## The pitch shape determines which spin helps

Active backspin produces upward Magnus force, so a four-seamer can drop less
than gravity alone would make it drop. A gyro slider uses more of its total
spin on the axis of travel, leaving less to produce Magnus break. Sliders
vary in how much gyro spin they carry. The active share describes the shape
a pitch can take, and the direction of the active spin helps decide where
it breaks. [Movement](movement.md)

Pooling efficiency across types lets arsenal composition drive the ranking.
A pitcher can move up by throwing fewer gyro sliders while keeping the spin
on every pitch type the same. The project compares pitchers within each
type before combining their ranks.
[Spin efficiency percentile](../../metrics/ours/spin-efficiency-percentile.md)

The original estimator used an untraceable constant for the theoretical
maximum and clipped most pitches at the ceiling. Pooling those capped values
rewarded pitchers for throwing fewer sliders. The failure was in the inputs
to the ranking. [Percentiles vs ranks](../../percentiles-vs-ranks.md) ·
[Decisions](../../../docs/DECISIONS.md#spin-efficiency-was-a-clipped-constant-not-a-measurement)

## Active spin is inferred from movement; Savant's replaces it where matched

Savant's spin-based active-spin leaderboard uses the full spin vector. The
local pitch file gives total spin and a projected axis, which cannot recover
the full vector. The project builds a movement-based estimate and replaces
it where the leaderboard supplies a matching pitcher and pitch type. Earlier
seasons and unmatched rows keep the estimate. A failed lookup leaves every
row on the estimate. (`spin_efficiency.py:68–72`, `spin_efficiency.py:350–353`,
`spin_efficiency.py:502–513`) [Spin columns](../../measurement/spin-columns.md)

The estimate removes gravity from the fitted acceleration, then uses the
fitted mid-flight velocity to remove acceleration along the direction of
travel. It treats the remainder as Magnus lift, estimates air density from
park elevation and inverts the Sawicki lift curve to infer active spin. A
factor for each pitch type calibrates the estimate to Savant's scale. The
lift curve is least certain at the small transverse spin factors common to
sliders and cutters, so their estimated efficiencies deserve particular care.
(`spin_efficiency.py:110–119`, `spin_efficiency.py:144–146`,
`spin_efficiency.py:185–219`)

## Seam-shifted wake can change break independently of active spin

The seams can shift the wake behind the ball and produce a force outside the
Magnus model. A movement-based estimate, including Savant's movement-based
version, folds that force into the inferred spin. Changeups and splitters
are especially hard to interpret this way. A force in the same direction as
the spin-implied break changes its magnitude without turning it, so even
agreement in direction can conceal a wake effect.

**Measured** on `statcast_2025.parquet` by `spin_2025.py`, on regular-season
pitches with a reported axis and complete, nonzero induced break. The table
gives median signed angular deviation of observed break from the direction
implied by the reported spin axis, in the catcher's view.

| Pitch type | Left-handed pitches | Median deviation | Right-handed pitches | Median deviation |
|---|---:|---:|---:|---:|
| Four-seam | 60,410 | +8.767° | 165,094 | −8.372° |
| Sinker | 31,619 | −18.190° | 78,175 | +19.708° |
| Changeup | 25,245 | −11.397° | 47,792 | +13.589° |
| Splitter | 2,274 | −9.862° | 20,770 | +20.121° |

Every type in the table reverses the sign of its median by throwing hand.
The four-seam offsets also show why a mismatch alone cannot identify a wake
force. The pitch file provides neither seam orientation nor an independent
Magnus-only trajectory.
[Can seam-shifted wake be separated?](../../questions/can-seam-shifted-wake-be-separated.md)

## Traps

- **A legal fraction can hide a broken estimate.** Check how often estimates
  reach the ceiling before clipping. The full validation suite can compare
  the physics estimates with Savant by pitch type. Offline checks skip that
  comparison. (`validation.py:56`, `validation.py:983–1006`,
  `validation.py:2737–2744`)
- **Elevation follows the listed home team.** A neutral-site pitch gets that
  team's park elevation if the code recognizes the team. Unknown or missing
  codes and an absent `home_team` column use a fixed default.
  (`spin_efficiency.py:98–108`, `spin_efficiency.py:201–205`)

## Open questions

- How much would using the actual venue's elevation change estimates for
  neutral-site games?
- What measurements would separate wake from active spin on a changeup or
  splitter?
  [Can seam-shifted wake be separated?](../../questions/can-seam-shifted-wake-be-separated.md)

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
