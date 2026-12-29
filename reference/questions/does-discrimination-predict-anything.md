---
type: question
confidence: measured
updated: 2026-12-05
depends_on:
  - "[[reference/metrics/ours/discrimination]]"
  - "[[reference/metrics/borrowed/chase-rate]]"
tags:
  - question/hitting
review: ready-for-human
review_date: 2026-12-05
reviewed_by: gpt-6.2-sol
human_read: false
---

# Does discrimination predict anything beyond chase rate?

**Open.** Early swing discrimination is associated with more walks later in
the season. Holding early chase rate fixed largely erases that association.
At the same early chase rate, more discrimination is associated with more
strikeouts later in the season.

[TODO](../../docs/TODO.md#5-questions-the-reference-notes-raised) asks whether
discrimination predicts downstream outcomes. The existing validation tests
whether discrimination separates swing decisions from overall aggression.
The downstream question is whether discrimination adds information about
later outcomes beyond what chase rate supplies.

## The metrics, inputs and method behind the test

| layer | note |
|---|---|
| knowledge | [Swing decisions](../knowledge/hitting/swing-decisions.md) |
| metric | [Discrimination](../metrics/ours/discrimination.md), [zone-swing rate](../metrics/borrowed/zone-swing-rate.md), [chase rate](../metrics/borrowed/chase-rate.md) |
| measurement | [Zone columns](../measurement/zone-columns.md), [the description column](../measurement/description-column.md) |
| method | [Conditioning](../method/conditioning.md) |

The test subtracts observed chase rate from observed zone-swing rate, the
raw-rate definition in `team_portrait.py:3441–3443`. In the dashboard,
`zone hunter` prefers the within-season rank of the difference between the
separately shrunk talent estimates. The raw-rate path is the fallback.
(`talent.py:279–281`, `talent.py:347–350`, `hitter_traits.py:228–233`,
`hitter_traits.py:325–330`.)

## Holding chase fixed largely erases the walk association

**Measured** on `statcast_2025.parquet` by `slice5_2025.py` using 2,428 local
regular-season games, with the Tokyo Series absent. The study gives each game
equal weight when finding the median game date. The first half runs through
June 27, 2025 inclusive (1,226 games), and the second half starts after that
date (1,202 games).

First-half rates pool all pitch types, use canonical swings, and exclude
missing Statcast zones. Second-half outcomes use completed plate appearances
(PA), meaning event-bearing rows excluding `truncated_pa`. K% includes
strikeout double plays. BB% counts unintentional walks and keeps intentional
walks in the PA denominator. Actual wOBA sums eligible `woba_value` and
divides by the recorded `woba_denom`.

Both cohorts require a positive second-half wOBA denominator for every
batter. The table gives each cohort's minimum early pitch count on each side
of the zone and its minimum late plate appearances.

| Cohort | Early pitches per zone side | Late completed PA per batter | n batters | n early in-zone / out-of-zone pitches | n late PA / wOBA denominator |
|---|---:|---:|---:|---:|---:|
| Primary | 150+ | 100+ | 291 | 140,927 / 138,678 | 70,500 / 69,884 |
| Lower floors | 50+ | 50+ | 379 | 158,338 / 155,699 | 80,259 / 79,565 |

The Pearson correlations give each batter equal weight. The partial
correlation removes the linear association with first-half chase rate from
both first-half discrimination and the second-half outcome.

| Cohort | Second-half outcome | vs first-half discrimination, raw r | vs first-half chase, raw r | vs first-half discrimination, partial r given chase |
|---|---|---:|---:|---:|
| Primary | wOBA | +0.0934 | −0.1313 | +0.0359 |
| Primary | K% | +0.1172 | +0.0198 | +0.1437 |
| Primary | BB% | +0.2533 | −0.5728 | −0.0245 |
| Lower floors | wOBA | +0.0709 | −0.1342 | +0.0010 |
| Lower floors | K% | +0.0722 | +0.0639 | +0.1240 |
| Lower floors | BB% | +0.1945 | −0.5064 | −0.0950 |

At fixed chase, higher discrimination means more swings at pitches in the
zone. The partial association with wOBA is close to zero in both cohorts.
The strikeout association stays positive under both sets of floors.

## A single split leaves the prediction question open

- The lower floors admit more batters from the same season and date split.
  In each cohort, the correlations apply to batters who met its late playing
  time requirement.
- The report provides no uncertainty intervals. The partial correlations
  leave the plausible size of the associations unresolved.
- The results describe observed first-half rates. Whether the talent-based
  dashboard version adds predictive value remains open.

## What would settle it

- Compare a chase-only forecast with a chase-plus-discrimination forecast on
  the same held-out batters and outcomes across seasons. Report the change
  in forecast error and a paired uncertainty interval.
- Evaluate both the raw difference and the talent-based version, using only
  information available at each prediction cutoff. Test next-season outcomes
  separately from second-half outcomes.
- Report how many early qualifiers fall below the late PA floor and how the
  comparison changes with that floor. Use the same evaluation cohort for
  both forecasts at each floor.

## Blockers

The report measures one season. Replication needs comparable pitch and PA
data from other seasons. Testing the dashboard version also needs talent
estimates and ranks built as of the prediction cutoff. The existing cohort
can supply a batter bootstrap for the reported correlations.

---

- [Reference index](../README.md) · [Home](../../HOME.md)
