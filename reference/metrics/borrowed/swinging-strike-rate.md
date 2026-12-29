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
  - "[[baseball_construction/modules/pitcher_traits.py]]"
  - "[[baseball_construction/modules/reliability.py]]"
review: ready-for-human
review_date: 2026-12-22
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Swinging-strike rate

Swinging-strike rate (SwStr%) divides the project's whiff count by pitch
rows. Its numerator uses the canonical event set, `WHIFF_EVENTS`, so
`swinging_strike`, `swinging_strike_blocked`, `foul_tip`, `bunt_foul_tip` and
`missed_bunt` all count (`pitch_aggregates.py:54–57`). Foul tips count even
though the bat makes contact.
[Description column](../../measurement/description-column.md)

## The same whiff flag feeds a pitch-type rate and an all-pitch rate

- `build_pitch_mix` computes `swstr_pct` as `n_whiff / n` within each
  pitcher-season, throwing hand and pitch type. It excludes missing and empty
  types and the `PO`, `EP` and `SC` codes, then applies pitch-count floors
  (`pitch_mix.py:153–172`, `:178–203`).
- `load_league_plate_discipline` computes `swstr_rate` as the mean of the
  whiff flag over all rows for each pitcher. It fits that rate on fastball
  velocity in its qualifying pool, subtracts the prediction from each
  observed rate and ranks the residual (`pitch_mix.py:287–306`, `:316–328`).
  `whiffs above velo` uses a configured cutoff at the 90th percentile of
  that pool's residuals (`pitcher_traits.py:376`, `:402–407`).
  [Whiffs above velocity](../ours/whiffs-above-velocity.md)

## An out pitch has to clear a floor for its type

The profile picks the eligible secondary pitch with the largest
`swstr_pct × usage_pct`. It prefers candidates that clear the usage cutoff
and falls back to all candidates if none do. The returned rate is rounded
before the trait compares it with the floor for that pitch type. If the
type has no floor, the trait uses the pooled floor
(`pitch_mix.py:419–424`, `:454–458`, `:549–575`,
`pitcher_traits.py:442–448`, `:484–497`). Knuckleball profiles take a separate
path (`pitcher_traits.py:464–469`).

The configured floors came from the historical per-pitch distribution by
type. The pooled fit predates this measurement. **Measured** on
`statcast_2025.parquet` by `missing_bats_2025.py`, the local comparison uses
pitcher × pitch-type groups with at least 100 pitches of the type. The
historical definition counts swinging strikes, blocked swinging strikes and
plain foul tips. For each pitch type, the table compares the local eightieth
percentile under both whiff definitions with the configured floor, a code
constant.
[Out-pitch decision](../../../docs/DECISIONS.md#out-pitch-tags-need-a-top-20-whiff-rate-for-their-pitch-type)

| Type | Groups | Pitches | Historical-definition P80 | Canonical P80 | Configured floor |
|---|---:|---:|---:|---:|---:|
| Curveball | 154 | 40,795 | 15.8880% | 15.8880% | 16.2% |
| Knuckle curve | 34 | 11,931 | 19.5340% | 19.5340% | 18.3% |
| Sweeper | 172 | 47,442 | 18.1180% | 18.1700% | 18.6% |
| Changeup | 226 | 63,038 | 20.0000% | 20.0000% | 19.7% |
| Slider | 299 | 90,920 | 20.2720% | 20.3480% | 20.7% |
| Splitter | 75 | 20,592 | 22.5940% | 22.8040% | 22.8% |
| Pooled non-fastballs | 974 | 278,741 | 19.3240% | 19.4120% | 19.6% |

**Measured** in the same season and script, the current-rule replay covers 679
pitch-mix profiles with at least 150 eligible typed pitches and at least one
type with 50 pitches, totaling 696,974 typed pitches. The selection yielded
645 candidates. The type floor left 173, and the batters-faced evidence gate
left 151. The replay estimates batters faced from distinct pitcher, game,
at-bat and batter combinations.

Both `<pitch> out pitch` and `whiffs above velo` use the `SwStr_pct`
evidence gate. The pitcher profile supplies batters faced, and the gate
opens at 75 batters faced, half the configured stabilization sample
(`pitcher_traits.py:855–859`, `reliability.py:72`, `:119`, `:164`, `:242–243`,
`:252–262`, `:267–288`). `bat-misser` uses the strikeout-rate percentile
(`pitcher_traits.py:583–587`).

## The league rate pools pitches and the distribution weights pitchers equally

**Measured** on `statcast_2025.parquet` by `missing_bats_2025.py`, all local
regular-season rows, with the Tokyo Series absent. Across 873 pitchers there
were 85,561 whiffs on 711,897 rows, a rate of 12.0187%. Excluding automatic
balls and strikes keeps the same pitchers and whiffs on 709,459 rows, for
12.0600%.

**Measured** in the same file and script, 544 pitchers with 300+ total
pitches and 150+ FF/SI/FT with recorded release speed. The distribution uses
all 660,351 pitch rows and weights pitchers equally.

| Min | P10 | Q1 | Median | Q3 | P90 | Max | Mean | SD (pp) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 6.6667% | 8.9986% | 10.2897% | 11.9046% | 13.6978% | 15.5393% | 22.3242% | 12.1471% | 2.5815 |

## Swing frequency can change the rankings

On the same rows, `whiffs/pitch = whiffs/swing × swings/pitch` whenever
there is a swing. A pitcher can move up the per-pitch leaderboard by drawing
more swings at the same miss rate per swing. [Whiff rate](whiff-rate.md)

**Measured** on `statcast_2025.parquet` by `missing_bats_2025.py`, the same
544 pitchers with 300+ total pitches and 150+ speed-tracked FF/SI/FT account
for 660,351 pitch rows and 314,985 swings. The two rates have Pearson
`r = 0.942102`. When ranked by exact rates with average ranks for ties, 34
pitchers move at least 100 places between denominators.

## Reliability

**Measured** on `statcast_2025.parquet` by `missing_bats_2025.py`, all local
regular-season pitch rows with no full-season floor. Each pitcher's pitch
rows alternate into halves in the order thrown (`game_date`, `game_pk`,
`at_bat_number`, `pitch_number`). Each row of the table takes the first `N`
per half for pitchers with at least `N` in each half. Pearson `r` correlates
the two half-rates across pitchers. Spearman–Brown, `2r/(1+r)`, estimates
reliability for the combined sample. `k = N(1−r)/r` uses the raw
half-correlation and is expressed in pitch rows.
[Reliability method](../../method/reliability.md)

| Pitch rows per half | Pitchers | Pitch rows used | Pearson r | Spearman–Brown | k (pitch rows) |
|---:|---:|---:|---:|---:|---:|
| 25 | 782 | 39,100 | 0.112714 | 0.202592 | 196.801 |
| 50 | 726 | 72,600 | 0.233624 | 0.378760 | 164.019 |
| 150 | 572 | 171,600 | 0.436516 | 0.607742 | 193.630 |

The estimate of `k` varies with half size and the pitchers who qualify.
Applying the all-pitch estimates to a specific pitch type would mix samples
with different workloads. The tag's evidence gate uses batters faced.

## Traps

- **Name the denominator.** Savant's arsenal whiff rate is per swing. Putting
  it against a per-pitch floor changes which pitches clear the gate.
- **Match the event definition.** The talent code has used the shared
  `WHIFF_EVENTS` since #64 (`talent.py:54`, `talent.py:85`). Its frozen
  counts excluded both foul-tip codes until #68 rebuilt them on 29 December
  2026 ([talent estimate](../ours/talent-estimate.md)).
- **Match pitch coverage.** A taken pitch stays in the all-pitch denominator.
  An automatic call changes the count and adds a row, while the arsenal rate
  drops rows without a pitch type.

## Open questions

- How would tag membership change if the floors were refit on swings, with
  an evidence threshold based on swings of the selected pitch type?

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
