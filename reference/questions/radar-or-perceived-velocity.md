---
type: question
confidence: measured
updated: 2026-12-29
depends_on:
  - "[[reference/metrics/borrowed/fastball-velocity]]"
  - "[[reference/knowledge/pitching/extension]]"
tags:
  - question/pitching
review: ready-for-human
review_date: 2026-12-05
reviewed_by: gpt-6.2-sol
human_read: false
---

# Should velocity be the radar reading or the perceived one?

**Open.** The first out-of-sample comparison found a small difference.
Acting on it would require an uncertainty estimate, which the study did not
produce.

The project uses `release_speed`, the speed out of the hand, for velocity
tags. `effective_speed` describes the speed the hitter faces after adjusting
for how far forward the pitcher released the ball. The project chose the
radar reading "without having argued for it". This note starts that argument.
[Velocity columns](../measurement/velocity-columns.md)

## The metrics, inputs and methods behind the comparison

| layer | note |
|---|---|
| knowledge | [velocity](../knowledge/pitching/velocity.md), [extension](../knowledge/pitching/extension.md) |
| metric | [fastball velocity](../metrics/borrowed/fastball-velocity.md), [release extension](../metrics/borrowed/release-extension.md), [whiffs above velocity](../metrics/ours/whiffs-above-velocity.md) |
| measurement | [velocity columns](../measurement/velocity-columns.md), [release columns](../measurement/release-columns.md) |
| method | [reliability](../method/reliability.md), [conditioning](../method/conditioning.md) |

In code, `pitch_aggregates.py:330-331` keeps `release_speed` on fastballs
(FF, SI, FT) as `_fb_velo`, which is summed per pitcher at `:374`. Its
percentile becomes `avg_velo_pct`, and `pitcher_traits.py:513-523` fires
`elite velo` (90th and up), `plus velo` (75th) and `soft tosser` (10th and
down) on it — thresholds at `pitcher_traits.py:428-430`. The same velocity is
the predictor that [whiffs above velocity](../metrics/ours/whiffs-above-velocity.md)
residualises against, so the choice reaches a fourth tag, `whiffs above
velo` (`pitcher_traits.py:400-406`), as well.

## What is already known

**The gaps between the two readings span about four mph.** Across the 544
pitchers with 150+ fastballs (`FF`, `SI`, `FT`) with recorded release speed
and 300+ pitches, mean effective minus mean release speed runs from −1.80
to +2.42 mph. Each foot of mean extension adds +1.69 mph to the gap
(r = +0.970, 317,140 fastballs with both speeds). The mean absolute rank
change between readings was 36 places and the largest was 201. See
[fastball velocity](../metrics/borrowed/fastball-velocity.md).

**Within the season, perceived speed tracks whiffs slightly better.** On the
same 544 pitchers, all-pitch swinging-strike rate correlates +0.411 with mean
effective speed and +0.398 with mean release speed
([fastball velocity](../metrics/borrowed/fastball-velocity.md)).

**Out of sample, it still does — by +0.017.** **Measured** on
`statcast_2025.parquet` by `extension-release_measure.py`, splitting the
season at the median game date of the cohort's pitches (2025-06-27). Of that
cohort, 474 pitchers had a first-half fastball with both speeds and a
second-half pitch. First-half mean effective speed correlated with
second-half all-pitch swinging-strike rate at r = +0.407, and first-half
mean release speed at +0.390, using the same 151,051 first-half fastballs
and 300,606 second-half pitches.

**Effective speed accounts for nearly all of extension's measured association
with swinging strikes.** In the same full-season cohort, the partial
correlation is +0.154 at fixed release speed and +0.031 at fixed effective
speed. That is the strongest argument for effective speed. Release speed
omits a small part of what the hitter faces.
[Extension](../knowledge/pitching/extension.md)

## What the comparison leaves open

- **+0.017 has no error bar.** Two correlations on the same 474 pitchers
  differ by less than two hundredths, and no uncertainty was measured. It
  could be noise.
- **It is one season and one split.** The first-half/second-half design
  admits real change as well as noise. Only 2025 was on disk when it was
  measured; other seasons are local now, and the design has not been
  repeated on them.
- **The tags are percentiles, not correlations.** How many pitchers would
  gain or lose `elite velo`, `plus velo` or `soft tosser` under effective speed
  has not been counted. A 36-place mean rank move says many would.
- **It depends on what the tag claims.** A claim about the arm wants the
  radar; a claim about what the hitter faces wants the perceived speed.
  [Fastball velocity](../metrics/borrowed/fastball-velocity.md) records that
  the project has not said which it means.

## What would settle it

- Bootstrap over pitchers to estimate uncertainty in the +0.017 gap between
  the out-of-sample correlations.
- The same comparison across seasons, which needs seasons not cached here.
- A count of tag changes: run the three velocity gates on both readings over
  the same pool and list the pitchers who move.
- A decision on what `elite velo` claims, which no measurement supplies.

## Blockers

Only 2025 is local, so the cross-season check cannot run here. The rest can.

## Open sub-questions

- If the tags switch, should [whiffs above velocity](../metrics/ours/whiffs-above-velocity.md)
  residualise on effective speed too? Doing so would absorb extension's
  contribution into the expected rate.
- Is effective speed as repeatable as release speed? Extension and release
  speed each show near-perfect repeatability, but effective speed, which
  combines them, has no split-half test here.

---

- [Reference index](../README.md) · [Home](../../HOME.md)
