---
type: metric
confidence: measured
updated: 2026-12-05
tags:
  - metric/ours
  - metric/hitting
  - metric/pitching
depends_on:
  - "[[reference/measurement/description-column]]"
implemented_in:
  - "[[baseball_construction/modules/talent.py]]"
  - "[[baseball_construction/scripts/fit_talent.py]]"
  - "[[baseball_construction/modules/hitter_traits.py]]"
  - "[[baseball_construction/modules/pitcher_traits.py]]"
  - "[[baseball_construction/modules/team_portrait.py]]"
review: ready-for-human
review_date: 2026-12-05
reviewed_by: gpt-6.2-sol
---

# Talent estimate

The talent estimate uses a player's career through the season being described
to estimate their rate for that season. It weights recent performance more
heavily when the metric calls for decay and pulls thin samples toward that
season's league rate. The fitter tests how well the estimate predicts the
next season's rate.
(`talent.py:218–227`, `talent.py:237–259`, `fit_talent.py:46–63`.)

## Each season contributes performance relative to its own league

The builder makes regular-season Statcast counts by batter and by pitcher.
Each metric specifies a numerator and denominator, such as strikeouts and
completed plate appearances. Completed plate appearances are rows with an
event other than `truncated_pa`. Strikeouts include double plays, and the
walk numerator uses `walk`. For each side and season, the league rate is
the sum of all player numerators divided by the sum of their denominators.
(`talent.py:57–60`, `talent.py:73–84`, `talent.py:92–97`,
`talent.py:109–118`, `talent.py:174–203`, `talent.py:249–252`.)

For each season `s` through season `N`, subtract the expected numerator
(`league_rate_s * denominator_s`) from the player's numerator. Weight that
difference and the player's denominator by `decay ** (N - s)`. Divide the
sum of weighted differences by the sum of weighted denominators plus
`k * typical`, then add the league rate for `N`. `typical` is the metric's
configured full-season denominator for a regular, so `k` adds league
weight in the metric's own units. A larger `k` pulls the rate closer to the
league, especially when the weighted denominator is small. A zero `decay`
uses the current season alone. An estimate requires a positive weighted
denominator. Hitter contact takes the complement of estimated whiff rate.
(`talent.py:160–169`, `talent.py:181–182`, `talent.py:237–259`.)

## Talent counts foul tips as swings and as contact

Talent's private swing set omits `hit_into_play_no_out` and
`hit_into_play_score` from the canonical set. Its whiffs are
`swinging_strike`, `swinging_strike_blocked` and `missed_bunt`. Both foul-tip
codes stay in the swing denominator. Talent CSW adds called strikes to its
private whiffs, so both foul-tip codes are also absent from its CSW
numerator. (`talent.py:57–59`, `talent.py:80–97`, `talent.py:181–182`,
`talent.py:197–198`, `pitch_aggregates.py:47–60`.)
[The description column](../../measurement/description-column.md) ·
[Whiff rate](../borrowed/whiff-rate.md)

**Measured** on `statcast_2025.parquet` by `slice5_2025.py`, across 711,897
local regular-season pitch rows with the Tokyo Series games absent. The
table counts rows by exact `description` where the canonical and talent
swing or whiff definitions differ.

| Event counted only by the canonical definition | Counts that differ | n pitch rows |
|---|---|---:|
| `hit_into_play_no_out` | Swings | 0 |
| `hit_into_play_score` | Swings | 0 |
| `foul_tip` | Whiffs and CSW | 7,297 |
| `bunt_foul_tip` | Whiffs and CSW | 33 |

## The fitter chooses parameters for next-season correlation

`fit_talent.py` searches a grid of `decay` and `k` and selects a pair per
metric and side by the highest pooled Pearson correlation on the training
target seasons. Each pair of observations requires an estimate in `N` and
an observed rate in the next season with a denominator that clears the
metric's floor, set as a fraction of `typical`. The script centers estimates
and observed rates separately within each target season before pooling.
The holdout compares the chosen fit with an unshrunk season-only rate and
a league-adjusted career estimate with no decay and the chosen `k`. The
regulars columns rescore the season-only and fitted models with the same
denominator floor also applied to `N`. The script prints the selected pairs
for manual transfer into the specs. (`fit_talent.py:13–14`,
`fit_talent.py:29–31`, `fit_talent.py:34–63`, `fit_talent.py:66–87`.)

## Portraits use the estimates for tag gates, hover text and comps

`talent_metrics` ranks as-of estimates across eligible player-seasons in
the era pool, which can include seasons later than the one on the portrait.
`talent_season_metrics` ranks selected hitter estimates within that season.
Both comparison pools admit player-seasons that meet the applicable PA or BF
floor in that player-season. Players below that floor can still receive a
percentile against the qualified pool. Portraits store the estimates
beside their ranks and carry `talent_n`, a separate decayed PA or BF count.
(`talent.py:211–215`, `talent.py:263–264`, `talent.py:283–331`,
`ingest.py:103–112`, `team_portrait.py:1201–1205`,
`team_portrait.py:1454–1463`, `team_portrait.py:1552–1561`.)

- For these hitter gates, the order of preference is season-ranked talent,
  observed season rank, era-ranked talent, then observed era rank.
  Gates that can read talent include `power bat`, `gap hitter`, `plus power`,
  `weak contact`, `walk machine`, `patient`, `free swinger`, `zone hunter`,
  `high-K`, `rarely strikes out`, `aggressive`, `pull-heavy`, `oppo bat`,
  `air-ball bat` and `ground-ball bat`. `zone hunter` uses the season rank
  of estimated zone-swing rate minus estimated chase rate when available.
  The final evidence filter uses observed PA. (`hitter_traits.py:228–233`,
  `hitter_traits.py:245–348`, `hitter_traits.py:407–425`,
  `hitter_traits.py:483`, `talent.py:207–209`, `talent.py:260–262`,
  `talent.py:316–331`.) [Discrimination](discrimination.md)
- Pitcher outcome gates prefer era-ranked talent to the observed era
  rank when available. Those gates drive `bat-misser`, `pitch-to-contact`,
  `ground-baller`, `fly-ball prone`, `contact suppressor`, `elite control`,
  `plus control` and `walk prone`. The final evidence filter uses observed
  BF. (`pitcher_traits.py:583–620`, `pitcher_traits.py:819–825`,
  `pitcher_traits.py:855–859`.)
- Hitter radar and bar charts plot the season figure and add a
  `Career-to-date` percentile in the hover when available. Player and team
  comps prefer era-ranked talent for their matching percentile inputs and
  fall back to the observed era percentile. (`charts.py:36–43`,
  `charts.py:1381–1406`, `charts.py:1475–1487`,
  `team_similarity.py:300–311`, `team_similarity.py:341–351`,
  `team_similarity.py:387–403`.)

## Reliability

The fit script reports next-season correlation. Uniform offsets and positive
rescaling leave this correlation unchanged, so the report leaves calibration
open. Separate vault checks test the spec and rank contracts.
They check whether later seasons change earlier absolute estimates, whether
eligible portraits carry talent ranks, and whether those ranks agree in
direction with observed ranks of the same stat. The rank-contract check
also compares stored talent ranks with their paired absolute estimates.
(`fit_talent.py:46–63`,
`fit_talent.py:77–87`, `validation.py:1984–2000`,
`validation.py:2043–2068`, `validation.py:2275–2293`,
`validation.py:2295–2340`, `metric_contracts.py:240–244`.)

The estimate has no age term. Its weights depend on the distance between
seasons and the metric's fixed parameters. The age test would group signed
next-season errors by the player's age at the time of the estimate. The
local regular-season pitch sample cannot supply successive-season pairs on
its own. (`talent.py:160–169`, `talent.py:237–264`, `fit_talent.py:46–63`.)
[Does talent need an age curve?](../../questions/does-talent-need-an-age-curve.md)

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
