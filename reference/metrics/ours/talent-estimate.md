---
type: metric
confidence: measured
updated: 2026-12-29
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
review_date: 2026-12-22
reviewed_by: claude-opus-5-5
human_read: false
---

# Talent estimate

The talent estimate uses a player's career through the season being described
to estimate their rate for that season. It weights recent performance more
heavily when the metric calls for decay and pulls thin samples toward that
season's league rate. The fitter tests how well the estimate predicts the
next season's rate.
(`talent.py:237–246`, `talent.py:256–278`, `fit_talent.py:46–63`.)

## Each season contributes performance relative to its own league

The builder makes regular-season Statcast counts by batter and by pitcher.
Each metric specifies a numerator and denominator, such as strikeouts and
completed plate appearances. Completed plate appearances are rows with an
event other than `truncated_pa`. Strikeouts include double plays, and the
walk numerator uses `walk`. For each side and season, the league rate is
the sum of all player numerators divided by the sum of their denominators.
(`talent.py:64`, `talent.py:77–88`, `talent.py:96–101`,
`talent.py:113–122`, `talent.py:193–222`, `talent.py:268–271`.)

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
(`talent.py:179–188`, `talent.py:200–201`, `talent.py:256–278`.)

## Talent counts a foul tip as a whiff, and since #68 so do its frozen counts

Talent imports `SWING_EVENTS`, `WHIFF_EVENTS` and `CSW_EVENTS` from
`pitch_aggregates`, so a foul tip is a whiff and a CSW event here as it is
everywhere else. (`talent.py:54`, `talent.py:84–85`, `talent.py:101`,
`talent.py:200–201`, `talent.py:216–217`, `pitch_aggregates.py:47–60`.)
[The description column](../../measurement/description-column.md) ·
[Whiff rate](../borrowed/whiff-rate.md)

Until #64, merged 6 December 2026, talent kept private sets. Its whiffs
were `swinging_strike`, `swinging_strike_blocked` and `missed_bunt`, and
its swings left out `hit_into_play_no_out` and `hit_into_play_score`. Both
foul-tip codes stayed in the swing denominator as contact and were absent
from the CSW numerator.

A counts file now records the method that built it, and the league stage
rebuilds an older or unstamped one, but only for a season whose raw
Statcast is on the machine. The nightly job copies the frozen `data/era`
counts in and stages only the season in progress, and `load_counts` reads
them without checking the stamp. So the frozen files had to be rebuilt by
hand. On 2026-12-22 none of the twelve, 2015–2026, had a `method_version`
column (`era_counts_stamp.out`). #68, merged 2026-12-29, rebuilt every
season from raw Statcast and froze the era again; all twelve now carry the
column (`era_counts_stamp.after-68.out`). The rebuilt seasons were
published the same day (confirmed by the maintainer; not read from the
database here) ([TODO](../../../docs/TODO.md)).
(`talent.py:133–141`, `talent.py:150–158`, `talent.py:164–172`,
`refresh.py:515–527`, `nightly.py:119–138`, `nightly.py:222`.)

**Measured** by `era_counts_method.py`, which recomputes 2025 with the
current code in memory. Before #68 the frozen 2025 file was built with the
old sets: pitches, swings and plate appearances matched it exactly, and
whiffs and CSW events came out 7,336 higher, which is the 7,303 `foul_tip`
and 33 `bunt_foul_tip` rows of the Statcast file it read
(`era_counts_method.out`, 2026-12-22). Re-run on the refrozen file on
2026-12-29, every count matches, whiffs and CSW included
(`era_counts_method.after-68.out`). That file was replaced
on 2026-12-22 by a pull outside this review and now holds 712,528 rows in
2,430 games from 2025-03-18, the frozen counts' own total; the table below
was measured on the earlier 711,897-row, 2,428-game file.

**Measured** on `statcast_2025.parquet` by `slice5_2025.py`, across 711,897
local regular-season pitch rows with the Tokyo Series games absent. The
table counts rows by exact `description` where the canonical and the old
talent definitions differ.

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
(`talent.py:230–234`, `talent.py:282–283`, `talent.py:302–350`,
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
  `hitter_traits.py:483`, `talent.py:226–228`, `talent.py:279–281`,
  `talent.py:335–350`.) [Discrimination](discrimination.md)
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
  `team_similarity.py:275–286`, `team_similarity.py:334–347`,
  `team_similarity.py:403–419`.)

## Reliability

The fit script reports next-season correlation. Uniform offsets and positive
rescaling leave this correlation unchanged, so the report leaves calibration
open. Separate vault checks test the spec and rank contracts.
They check whether later seasons change earlier absolute estimates, whether
eligible portraits carry talent ranks, and whether those ranks agree in
direction with observed ranks of the same stat. The rank-contract check
also compares stored talent ranks with their paired absolute estimates.
(`fit_talent.py:46–63`,
`fit_talent.py:77–87`, `validation.py:2011–2027`,
`validation.py:2070–2095`, `validation.py:2342–2360`,
`validation.py:2362–2407`, `metric_contracts.py:240–244`.)

The estimate has no age term. Its weights depend on the distance between
seasons and the metric's fixed parameters. The age test would group signed
next-season errors by the player's age at the time of the estimate. The
local regular-season pitch sample cannot supply successive-season pairs on
its own. (`talent.py:179–188`, `talent.py:256–283`, `fit_talent.py:46–63`.)
[Does talent need an age curve?](../../questions/does-talent-need-an-age-curve.md)

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
