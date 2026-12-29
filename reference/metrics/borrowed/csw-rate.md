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
  - "[[baseball_construction/modules/talent.py]]"
  - "[[baseball_construction/modules/pitcher_archetypes.py]]"
  - "[[baseball_construction/modules/philosophy.py]]"
review: ready-for-human
review_date: 2026-12-22
reviewed_by: claude-sonnet-5-5
human_read: false
---

# CSW rate

Called strikes plus swinging strikes per pitch. The project counts any
`description` in `CSW_EVENTS` as a success. The called-strike component
records the umpire's verdict on a take, which can differ from a location
test. [Description column](../../measurement/description-column.md)

```python
CSW_EVENTS: frozenset[str] = WHIFF_EVENTS | {"called_strike"}
```

`WHIFF_EVENTS` includes blocked swinging strikes, caught foul tips, bunt
foul tips and missed bunts alongside ordinary swinging strikes. A foul bunt
is a swing with contact and stays outside the numerator. The foul-tip
convention makes CSW a count of coded outcomes that can include bat contact.
[`pitch_aggregates.py:47–60`](../../../baseball_construction/modules/pitch_aggregates.py#L47)
· [Decisions](../../../docs/DECISIONS.md#a-foul-tip-is-a-whiff-and-each-rate-says-what-it-divides-by)

## The season rate and the arsenal rate use different pitch pools

The season aggregate flags `CSW_EVENTS` by `description`, sums the flag by
pitcher and divides by the count of non-null `pitch_number` values. The
aggregate applies a minimum batters-faced filter.
[`pitch_aggregates.py:83`](../../../baseball_construction/modules/pitch_aggregates.py#L83)
· [`pitch_aggregates.py:352–364`](../../../baseball_construction/modules/pitch_aggregates.py#L352)
· [`pitch_aggregates.py:378–391`](../../../baseball_construction/modules/pitch_aggregates.py#L378)

The arsenal groups by pitcher, season, hand and pitch type. It divides the
same event count by the size of that group after excluding absent types and
`PO`, `EP` and `SC`, then applies pitch-type and pitcher volume filters.
[`pitch_mix.py:153–172`](../../../baseball_construction/modules/pitch_mix.py#L153)
· [`pitch_mix.py:180`](../../../baseball_construction/modules/pitch_mix.py#L180)
· [`pitch_mix.py:195–203`](../../../baseball_construction/modules/pitch_mix.py#L195)

## The percentile contributes to Power and the starter Ace modifier

The portrait maps raw `csw_pct` to `CSW_pct` and ranks it in the era pool as
`CSW_pct_pct`. Power uses the percentile in its score after a velocity gate.
The starter profile's `Ace` modifier can count it as elite evidence alongside
other metrics. The separate `ace` outcome trait is retired.
[`team_portrait.py:293`](../../../baseball_construction/modules/team_portrait.py#L293)
· [`team_portrait.py:908–924`](../../../baseball_construction/modules/team_portrait.py#L908)
· [`metric_contracts.py:186–187`](../../../baseball_construction/modules/metric_contracts.py#L186)
· [`pitcher_archetypes.py:58`](../../../baseball_construction/modules/pitcher_archetypes.py#L58)
· [`pitcher_archetypes.py:203–228`](../../../baseball_construction/modules/pitcher_archetypes.py#L203)
· [`pitcher_archetypes.py:111–117`](../../../baseball_construction/modules/pitcher_archetypes.py#L111)
· [`pitcher_archetypes.py:607–621`](../../../baseball_construction/modules/pitcher_archetypes.py#L607)
· [`pitcher_archetypes.py:709–710`](../../../baseball_construction/modules/pitcher_archetypes.py#L709)
· [`pitcher_traits.py:622–629`](../../../baseball_construction/modules/pitcher_traits.py#L622)

Arsenal Variety and Matchup Usage also scores the staff's CSW percentile.
When that percentile is absent, the team summary substitutes the staff's
whiff-per-swing percentile under the CSW key.
[`philosophy.py:124–134`](../../../baseball_construction/modules/philosophy.py#L124)
· [`team_portrait.py:1652–1665`](../../../baseball_construction/modules/team_portrait.py#L1652)
· [`metric_contracts.py:180–181`](../../../baseball_construction/modules/metric_contracts.py#L180)

The `first-pitch attacker` trait uses a first-pitch strike percentile built
from `CSW_EVENTS | SWING_EVENTS` on first pitches.
[`pitch_mix.py:236–237`](../../../baseball_construction/modules/pitch_mix.py#L236)
· [`pitch_mix.py:308–312`](../../../baseball_construction/modules/pitch_mix.py#L308)
· [`pitch_mix.py:329`](../../../baseball_construction/modules/pitch_mix.py#L329)
· [`pitcher_traits.py:358–363`](../../../baseball_construction/modules/pitcher_traits.py#L358)

## Called strikes account for more of the league rate than whiffs

**Measured** on `statcast_2025.parquet` by `missing_bats_2025.py`, using all
local regular-season rows with the Tokyo Series absent, across 873 pitchers.

| Filter | Pitch rows | Called strikes | Canonical whiffs | CSW events | CSW per pitch |
| --- | ---: | ---: | ---: | ---: | ---: |
| All local rows | 711,897 | 115,487 | 85,561 | 201,048 | 28.2412% |
| Exclude automatic balls and strikes | 709,459 | 115,487 | 85,561 | 201,048 | 28.3382% |

**Measured** on the same file by the same script, across 544 pitchers with
300+ pitch rows and 150+ FF/SI/FT with recorded release speed. The
distribution uses all 660,351 pitch rows for those pitchers, includes
automatic calls and weights each pitcher equally.

| Min | P10 | Q1 | Median | Q3 | P90 | Max | Mean | SD (percentage points) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 20.1354% | 25.0413% | 26.6832% | 28.2304% | 29.8544% | 31.7733% | 37.0744% | 28.3316% | 2.5648 |

## Reliability

**Measured** on `statcast_2025.parquet` by `missing_bats_2025.py`, on the
same local regular-season rows, including automatic calls. Each pitcher's
rows alternated into halves **in the order thrown** (game date, game,
at-bat, pitch number). Each row uses the first `N` rows from each half for
pitchers with at least `N` in both. The fastball-qualified cohort requires
300+ total pitch rows and 150+ FF/SI/FT with recorded release speed.

The Pearson correlation `r` compares pitcher rates across halves.
Spearman–Brown estimates repeatability at the combined sample size as
`2r/(1+r)`. The fitted constant `k = N(1−r)/r` is reported for positive
`r`. [Reliability method](../../method/reliability.md)

| Rate and cohort | Pitch rows per half | n pitchers | n pitch rows used | Pearson r | Spearman–Brown | k (pitch rows) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CSW, fastball-qualified | 25 | 544 | 27,200 | −0.051080 | −0.107659 | — |
| CSW, fastball-qualified | 50 | 544 | 54,400 | −0.036817 | −0.076448 | — |
| CSW, fastball-qualified | 150 | 544 | 163,200 | 0.136485 | 0.240188 | 949.021 |
| CSW, league without a full-season floor | 25 | 782 | 39,100 | −0.022134 | −0.045270 | — |
| CSW, league without a full-season floor | 50 | 726 | 72,600 | −0.011803 | −0.023887 | — |
| CSW, league without a full-season floor | 150 | 572 | 171,600 | 0.140064 | 0.245713 | 920.939 |
| SwStr, fastball-qualified | 150 | 544 | 163,200 | 0.427903 | 0.599345 | 200.547 |

**The negative estimates come from the design, not the pitchers.**
Alternating single pitches puts neighbours from the same plate appearance
in opposite halves, and CSW is negatively dependent within a plate
appearance. On the same 711,897 rows, `csw_split_design.py` measured
P(CSW) = 0.231657 after a CSW pitch (n = 160,336), 0.254524 after any other
pitch (n = 368,287) and 0.382853 on a plate appearance's first pitch
(n = 183,274). The same script reproduces the league rows above exactly.
It then alternates whole plate appearances instead, for all pitchers:

| Batters faced per half | n pitchers | Pitches per half per pitcher | Pearson r | Spearman–Brown |
| ---: | ---: | ---: | ---: | ---: |
| 7 | 788 | 27.5 | 0.146679 | 0.255832 |
| 13 | 729 | 51.0 | 0.184563 | 0.311613 |
| 38 | 572 | 148.2 | 0.237446 | 0.383768 |
| 75 | 445 | 291.9 | 0.470560 | 0.639974 |
| 150 | 187 | 579.7 | 0.525584 | 0.689027 |

At about the same pitch volume, keeping plate appearances whole turns
−0.022 into +0.147 at 25–28 pitches, −0.012 into +0.185 at about 50, and
+0.140 into +0.237 at about 150. CSW still repeats less than swinging-strike
rate: under the same design and the same 445 pitchers at 75 batters faced
per half, `swstr_bf_split.py` gives swinging-strike rate r = 0.664952.
The fitted `k` in the first table is specific to the pitch-alternation
design and understates CSW's repeatability.

## Traps

- **The sum hides how the strikes were earned.** On the full 660,351 pitch
  rows for the same 544 fastball-qualified pitchers in
  `statcast_2025.parquet`, `missing_bats_2025.py` measured Spearman
  `ρ = −0.420867` between called strikes per pitch and swinging strikes
  per pitch. Read the components alongside the sum.
  [Swinging-strike rate](swinging-strike-rate.md)
- **Automatic calls can change the denominator.** Both automatic call
  labels fall outside `CSW_EVENTS`. All-row measurements include them
  while a pitch-type filter drops them in this sample.
  [Description column](../../measurement/description-column.md)
- **The talent estimate's frozen counts used an older set.** `talent.py`
  now builds its CSW numerator from `CSW_EVENTS` (#64) and divides it by
  pitch rows. Until #68 refroze them on 29 December 2026, the frozen counts
  the app ranks against predated that: their numerator was a private whiff
  set plus called strikes, without either foul-tip code. [Talent estimate](../ours/talent-estimate.md)
  · [`talent.py:54`](../../../baseball_construction/modules/talent.py#L54)
  · [`talent.py:101`](../../../baseball_construction/modules/talent.py#L101)
  · [`talent.py:217`](../../../baseball_construction/modules/talent.py#L217)

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
