---
type: question
confidence: measured
updated: 2026-12-05
depends_on:
  - "[[reference/metrics/borrowed/fastball-velocity]]"
  - "[[reference/knowledge/pitching/extension]]"
tags:
  - question/pitching
---

# Should velocity be the radar reading or the perceived one?

**Open.** Partly measured: the out-of-sample comparison has been run once, and
the difference it found is too small to act on without an uncertainty that
has not been measured.

The project tags velocity on `release_speed`, the speed out of the hand. The
hitter faces `effective_speed`, the same pitch adjusted for how far forward it
was let go. [Velocity columns](../measurement/velocity-columns.md) records
that the project uses the radar reading "without having argued for it". This
note is that argument, unfinished.

## The stack beneath it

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

**The two readings disagree by up to four mph.** Across the 544 pitchers with
150+ fastballs and 300+ pitches, effective minus release speed runs from −1.80
to +2.42 mph, and each foot of extension is worth +1.69 mph of the gap
(r = +0.970, 317,140 fastballs with both speeds). The typical pitcher moves 36
rank places between the two and the most extreme 201 — see
[fastball velocity](../metrics/borrowed/fastball-velocity.md).

**Within the season, perceived speed tracks whiffs slightly better.** On the
same 544 pitchers, all-pitch swinging-strike rate correlates +0.411 with mean
effective speed and +0.398 with mean release speed
([fastball velocity](../metrics/borrowed/fastball-velocity.md)).

**Out of sample, it still does — by +0.017.** **Measured** on
`statcast_2025.parquet` by `extension-release_measure.py`, splitting the
season at the median game date of the cohort's pitches (2025-06-27): on 474
pitchers with a first-half fastball carrying both speeds and a second-half
pitch, first-half mean effective speed predicts second-half all-pitch
swinging-strike rate at r = +0.407, and first-half release speed at +0.390, on
the same fastballs (151,051 first-half fastballs, 300,606 second-half
pitches).

**Extension's whole measured effect on whiffs is the perceived speed.** Its
partial correlation with swinging strikes is +0.154 holding release speed and
+0.031 holding effective speed — see [extension](../knowledge/pitching/extension.md).
That is the strongest argument for the perceived reading: the radar one leaves
a small, real piece of what the hitter faces on the table.

## Why the answer is not yet yes

- **+0.017 has no error bar.** Two correlations on the same 474 pitchers
  differ by less than two hundredths, and no uncertainty was measured. It
  could be noise.
- **It is one season and one split.** The first-half/second-half design
  admits real change as well as noise, and only 2025 is on disk.
- **The tags are percentiles, not correlations.** How many pitchers would
  gain or lose `elite velo`, `plus velo` or `soft tosser` under effective speed
  has not been counted. A 36-place mean rank move says many would.
- **It depends on what the tag claims.** A claim about the arm wants the
  radar; a claim about what the hitter faces wants the perceived speed.
  [Fastball velocity](../metrics/borrowed/fastball-velocity.md) records that
  the project has not said which it means.

## What would settle it

- An uncertainty on the +0.017: a bootstrap over pitchers of the
  difference between the two out-of-sample correlations.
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
- Is effective speed itself measured as reliably as release speed? Both are
  near-perfect for extension and release speed separately; the combination
  has not been split.

---

- [Reference index](../README.md) · [Home](../../HOME.md)
