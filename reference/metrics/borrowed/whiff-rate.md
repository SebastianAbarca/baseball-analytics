---
type: metric
confidence: measured
updated: 2026-12-29
tags:
  - metric/borrowed
  - metric/pitching
depends_on:
  - "[[reference/measurement/description-column]]"
implemented_in:
  - "[[baseball_construction/modules/pitch_aggregates.py]]"
  - "[[baseball_construction/modules/pitch_mix.py]]"
review: ready-for-human
review_date: 2026-12-22
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Whiff rate

Whiff rate is the fraction of swings scored as whiffs. Divide the number of
pitches whose `description` is in `WHIFF_EVENTS` by the number whose
`description` is in `SWING_EVENTS`. The project counts caught foul tips as
whiffs.
[Description column](../../measurement/description-column.md) ·
[Missing bats](../../knowledge/pitching/missing-bats.md)

These codes define the numerator and denominator:

| Count | Statcast `description` values |
| --- | --- |
| Whiffs (`WHIFF_EVENTS`) | `swinging_strike`, `swinging_strike_blocked`, `foul_tip`, `bunt_foul_tip`, `missed_bunt` |
| Swings (`SWING_EVENTS`) | All the whiff codes, plus `foul`, `foul_bunt`, `hit_into_play`, `hit_into_play_no_out`, `hit_into_play_score` |

A foul bunt counts as a swing with contact. Missed bunts and bunt foul tips
count as both swings and whiffs. Taken pitches and automatic calls count in
neither set.
[`pitch_aggregates.py:47–57`](../../../baseball_construction/modules/pitch_aggregates.py#L47)

## The same swing denominator feeds season lines and arsenals

- The batter and pitcher aggregates flag swings and whiffs using the shared
  sets. They divide whiffs by swings to compute `whiff_sc_pct` and leave the
  rate missing when there are no swings.
  [`pitch_aggregates.py:223–224`](../../../baseball_construction/modules/pitch_aggregates.py#L223) ·
  [`pitch_aggregates.py:278`](../../../baseball_construction/modules/pitch_aggregates.py#L278) ·
  [`pitch_aggregates.py:323–324`](../../../baseball_construction/modules/pitch_aggregates.py#L323) ·
  [`pitch_aggregates.py:398`](../../../baseball_construction/modules/pitch_aggregates.py#L398)
- Ingest maps the raw statistic to `whiff_pct`. The portrait maps it to
  `Whiff_pct` for hitters and `Whiff_pct_pitch` for pitchers. The suffix
  `_pitch` identifies the pitching side. `Whiff_pct_pitch_pct` ranks that
  per-swing rate within an era pool.
  [`ingest.py:541`](../../../baseball_construction/modules/ingest.py#L541) ·
  [`ingest.py:558`](../../../baseball_construction/modules/ingest.py#L558) ·
  [`team_portrait.py:242`](../../../baseball_construction/modules/team_portrait.py#L242) ·
  [`team_portrait.py:285`](../../../baseball_construction/modules/team_portrait.py#L285) ·
  [`metric_contracts.py:180–181`](../../../baseball_construction/modules/metric_contracts.py#L180)
- The arsenal computes `whiff_per_swing` by pitcher, season, throwing hand
  and pitch type, dropping `PO`, `EP`, `SC` and missing types. It reports
  `swstr_pct` alongside it, using the same numerator over pitches.
  [`pitch_mix.py:153–165`](../../../baseball_construction/modules/pitch_mix.py#L153) ·
  [`pitch_mix.py:193–194`](../../../baseball_construction/modules/pitch_mix.py#L193)

## Craft Strikeout uses the per-swing percentile

Craft Strikeout uses `Whiff_pct_pitch_pct`, stored locally as `swstr_val`.
A recorded percentile below the floor can block the archetype. A high
enough strikeout percentile overrides that floor. The same
whiff percentile contributes to the Power score and can count as an elite
trait toward the starter profile's Ace tier.
[`pitcher_archetypes.py:63–65`](../../../baseball_construction/modules/pitcher_archetypes.py#L63) ·
[`pitcher_archetypes.py:203–209`](../../../baseball_construction/modules/pitcher_archetypes.py#L203) ·
[`pitcher_archetypes.py:266–275`](../../../baseball_construction/modules/pitcher_archetypes.py#L266) ·
[`pitcher_archetypes.py:110–116`](../../../baseball_construction/modules/pitcher_archetypes.py#L110) ·
[`pitcher_archetypes.py:610–620`](../../../baseball_construction/modules/pitcher_archetypes.py#L610) ·
[`pitcher_archetypes.py:710`](../../../baseball_construction/modules/pitcher_archetypes.py#L710)

The `bat-misser` trait gates on the strikeout percentile. The `out pitch`
trait gates on per-type `swstr_pct`, and `whiffs above velo` uses the
percentile of a velocity-adjusted per-pitch residual. The separate `ace`
trait was retired from the trait list.
[`pitcher_traits.py:583–587`](../../../baseball_construction/modules/pitcher_traits.py#L583) ·
[`pitcher_traits.py:484–487`](../../../baseball_construction/modules/pitcher_traits.py#L484) ·
[`pitcher_traits.py:402–405`](../../../baseball_construction/modules/pitcher_traits.py#L402) ·
[`pitch_mix.py:287–296`](../../../baseball_construction/modules/pitch_mix.py#L287) ·
[`pitch_mix.py:316–328`](../../../baseball_construction/modules/pitch_mix.py#L316) ·
[`pitcher_traits.py:622–629`](../../../baseball_construction/modules/pitcher_traits.py#L622)

## The league misses on about a quarter of swings

**Measured** on `statcast_2025.parquet` by `missing_bats_2025.py`, across all
711,897 local regular-season pitch rows from 873 pitchers, with the Tokyo
Series absent. The pooled rate was **25.2479%** on 85,561 whiffs and 338,883
canonical swings.

**Measured** on `statcast_2025.parquet` by the same script, 544 pitchers
with 300+ total pitches and 150+ `FF`/`SI`/`FT` with recorded release speed.
Across their 660,351 pitch rows, 79,669 whiffs on 314,985 canonical swings
give a pooled rate of 25.2930%. The distribution weights each qualifying
pitcher equally.

| Min | P10 | Q1 | Median | Q3 | P90 | Max | Mean | SD (pp) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 15.4762% | 19.6635% | 22.1394% | 25.1314% | 28.6326% | 31.4475% | 46.4706% | 25.5509% | 4.8851 |

## Reliability

**Measured** on `statcast_2025.parquet` by `missing_bats_2025.py`, using
canonical swings from the local regular season. The workload cohort uses the
same 300+ total pitches and 150+ speed-tracked `FF`/`SI`/`FT` filter. The
league cohort has no full-season workload floor. Each pitcher's eligible
swings were alternated into two halves **in the order thrown** (game date,
game, at-bat, pitch number). Each row uses the first `N` swings from each
half and keeps pitchers with at least `N` swings in both. Pearson `r`
compares the rates from the two halves across pitchers. Spearman–Brown is
`2r/(1+r)` for the combined halves. The fitted `k` uses raw `r`, as
`N(1−r)/r`, in swings.
[Reliability method](../../method/reliability.md)

| Cohort | Swings per half | n pitchers | n swings used | Pearson r | Spearman–Brown | k (swings) |
| --- | --- | --- | --- | --- | --- | --- |
| Workload cohort | 25 | 544 | 27,200 | 0.192721 | 0.323161 | 104.721 |
| Workload cohort | 50 | 544 | 54,400 | 0.315562 | 0.479737 | 108.448 |
| Workload cohort | 150 | 404 | 121,200 | 0.609530 | 0.757401 | 96.091 |
| League | 25 | 718 | 35,900 | 0.206826 | 0.342760 | 95.875 |
| League | 50 | 626 | 62,600 | 0.331371 | 0.497790 | 100.888 |
| League | 150 | 413 | 123,900 | 0.608691 | 0.756753 | 96.430 |

The larger splits select pitchers who drew more swings. These splits
estimate within-season repeatability over interleaved samples of play.

## Savant parity was reported on a separate arsenal join

Savant's arsenal “whiff%” is the per-swing figure. The historical comparison
was **not measured here**. The Savant leaderboard and joined rows are absent
locally. The reported result was that “counting foul tips as whiffs, whiffs
per swing match Savant's arsenal whiff% **within 0.04 points** across 1,228
pitcher × pitch-type rows (2025)” and “counting them as contact, the figure is
**2.1 points low on every row**”.
[Decisions](../../../docs/DECISIONS.md#a-foul-tip-is-a-whiff-and-each-rate-says-what-it-divides-by)

**Measured** on `statcast_2025.parquet` by `missing_bats_2025.py`, reclassifying
7,297 plain `foul_tip` rows as contact while keeping all 338,883 local
regular-season canonical swings. The league rate falls from 25.2479% to
23.0947%, a drop of 2.1533 percentage points. Among 1,150 local pitcher ×
pitch-type groups with 100+ swings each (254,322 swings), the drop ranges
from 0 to 8.4848 points. An external row-by-row comparison would also need
the same pitch-type and sample filters as the Savant join.

## Traps

- **Name the denominator.** Multiply whiffs per swing by swings per pitch
  to get [swinging-strike rate](swinging-strike-rate.md). Two pitchers with
  the same whiff rate can get different numbers of misses per pitch if they
  draw swings at different rates.
- **Check which counts supplied a whiff rate.** The talent code has used
  these sets since #64. The frozen counts the app ranks against were built
  before it, with private sets that put both foul-tip codes in the swing
  denominator and left them out of the whiff numerator, until #68 rebuilt
  them on 29 December 2026. A talent whiff rate or its complement,
  [contact rate](contact-rate.md), from before that follows the old sets.
  [Talent estimate](../ours/talent-estimate.md) ·
  [`talent.py:54`](../../../baseball_construction/modules/talent.py#L54) ·
  [`talent.py:85`](../../../baseball_construction/modules/talent.py#L85) ·
  [`talent.py:200–201`](../../../baseball_construction/modules/talent.py#L200) ·
  [`talent.py:216`](../../../baseball_construction/modules/talent.py#L216)

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
