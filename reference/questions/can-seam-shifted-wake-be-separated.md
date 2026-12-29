---
type: question
confidence: measured
updated: 2026-12-05
depends_on:
  - "[[reference/measurement/spin-columns]]"
  - "[[reference/knowledge/pitching/spin-efficiency]]"
tags:
  - question/pitching
review: ready-for-human
review_date: 2026-12-05
reviewed_by: gpt-6.2-sol
human_read: false
---

# Can seam-shifted wake be separated from the spin-efficiency estimate?

**Open.** The local Statcast columns show when the direction of break differs
from the direction implied by spin. They cannot measure how much break comes
from seam-shifted wake, the force from airflow shaped by the seams, beyond
the Magnus force from spin.

## How the estimate is built and used

These notes cover the concepts, the percentile calculation and the recorded
inputs behind the estimate.

| layer | note |
|---|---|
| knowledge | [spin efficiency](../knowledge/pitching/spin-efficiency.md), [spin rate](../knowledge/pitching/spin-rate.md) |
| metric | [spin efficiency percentile](../metrics/ours/spin-efficiency-percentile.md) |
| measurement | [spin columns](../measurement/spin-columns.md), [movement columns](../measurement/movement-columns.md) |

`high spin efficiency` is the tag that directly uses the pitcher-level
`spin_efficiency_pct`. A correction to the physics estimate could change
who clears that percentile gate. `ride four-seam` uses the fastball family's
classification and average induced vertical break. The cause of that break
matters when interpreting how the pitch gets its carry.
[`pitcher_traits.py:409–417`](../../baseball_construction/modules/pitcher_traits.py#L409),
[`pitcher_traits.py:471–479`](../../baseball_construction/modules/pitcher_traits.py#L471)

## The mismatch changes direction with throwing hand

The axis-deviation check takes the direction of the net induced break from
`pfx_x` and `pfx_z` in the catcher's view. It subtracts the reported
`spin_axis`, interpreted as the direction of movement under Magnus lift alone,
and wraps the difference to the shortest signed angle. The direction convention
was checked on four-seamers and curveballs from each throwing hand.
[Savant CSV documentation](https://baseballsavant.mlb.com/csv-docs)

**Measured** on `statcast_2025.parquet` by `spin_2025.py` on regular-season
pitches with the Tokyo Series absent. Each row uses pitches of the given type
and hand with a recorded axis, both break components present, and at least
one nonzero break component. The interquartile width spans the middle half
of the pitch deviations.

| Pitch type | Throwing hand | n pitches | Median deviation | Interquartile width |
|---|---|---:|---:|---:|
| Four-seam (`FF`) | Pooled | 225,504 | −5.144° | 14.603° |
| Four-seam (`FF`) | Left | 60,410 | +8.767° | 10.415° |
| Four-seam (`FF`) | Right | 165,094 | −8.372° | 10.155° |
| Sinker (`SI`) | Pooled | 109,794 | +14.680° | 30.867° |
| Sinker (`SI`) | Left | 31,619 | −18.190° | 14.102° |
| Sinker (`SI`) | Right | 78,175 | +19.708° | 13.526° |
| Changeup (`CH`) | Pooled | 73,037 | +5.461° | 27.242° |
| Changeup (`CH`) | Left | 25,245 | −11.397° | 19.499° |
| Changeup (`CH`) | Right | 47,792 | +13.589° | 20.230° |
| Splitter (`FS`) | Pooled | 23,044 | +18.443° | 24.492° |
| Splitter (`FS`) | Left | 2,274 | −9.862° | 22.943° |
| Splitter (`FS`) | Right | 20,770 | +20.121° | 21.519° |

For every pitch type in the table, the median has opposite signs for left-
and right-handers. Within each hand, four-seamers have the opposite sign
from sinkers, changeups and splitters. Sinkers have the widest pooled spread
in the table. Pooling
mixes opposite directions, and the splitter median reflects a sample heavily
weighted toward right-handers.

## Axis deviation measures direction alone

The physics estimate removes gravity and the acceleration along the flight
direction, then treats the magnitude of the remaining acceleration as Magnus
lift. Any transverse force from the wake is included in that magnitude.
The projected `spin_axis` is summarized separately from the estimate.
[`spin_efficiency.py:193–219`](../../baseball_construction/modules/spin_efficiency.py#L193),
[`spin_efficiency.py:325–326`](../../baseball_construction/modules/spin_efficiency.py#L325)

The sign shows which way observed break deviates from spin-implied break.
The absolute value gives the size of that angle.
A wake force aligned with the spin-implied direction can change the amount of
break while leaving its direction unchanged. The same observed angle can also
arise from many combinations of Magnus and wake forces. A repeatable offset
would still leave the magnitude and cause of the residual to be established.

When the spin-based Savant leaderboard has a matching pitcher and pitch
type, the build substitutes its measured active-spin share for that group.
Unmatched rows and failed lookups keep the physics estimate. Observed break
on each pitch still combines the forces.
[`spin_efficiency.py:70–72`](../../baseball_construction/modules/spin_efficiency.py#L70),
[`spin_efficiency.py:350–353`](../../baseball_construction/modules/spin_efficiency.py#L350),
[`spin_efficiency.py:502–513`](../../baseball_construction/modules/spin_efficiency.py#L502)

## What would settle it

- Match an independently observed optical spin axis to the movement-inferred
  axis on the same pitches, with the conventions and tracking uncertainty
  documented. That would establish the directional discrepancy independently
  of the movement fit.
- Use the full optical spin vector and a calibrated Magnus-only flight model
  to predict both the direction and magnitude of Magnus break. Subtract that
  prediction from the observed break. To attribute the residual to seams,
  measure seam orientation and test whether it predicts the residual in
  controlled throws with comparable spin, speed and flight conditions.
- Rebuild the percentile on the same pitcher and pitch-type pool with
  the independently measured active-spin inputs and the physics estimates.
  Compare tag membership and track which rows still rely on the fallback.

## Blockers

The parquet has a single projected `spin_axis` with unverified per-pitch
optical provenance. It has no separate optical and movement-inferred axis
fields. A movement direction can be computed from `pfx_x` and `pfx_z`, but
the file lacks the full spin vector, seam orientation and an independent
Magnus-only trajectory. The separate Savant leaderboard values are absent
from the local cache. [Spin columns](../measurement/spin-columns.md)

## Open sub-questions

- How much of the directional mismatch persists within pitcher, pitch type
  and throwing hand after allowing for tracking uncertainty?
- Which pitch types show a large residual along the Magnus direction, where
  an angle check would miss it?

---

- [Reference index](../README.md) · [Home](../../HOME.md)
