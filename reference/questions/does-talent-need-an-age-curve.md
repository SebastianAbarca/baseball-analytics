---
type: question
confidence: hunch
updated: 2026-12-05
depends_on:
  - "[[reference/method/reliability]]"
tags:
  - question/hitting
  - question/pitching
review: ready-for-human
review_date: 2026-12-05
reviewed_by: gpt-6.2-sol
human_read: false
---

# Does talent need an age curve?

**Open.** The hunch is that the estimate is systematically too high or too
low for young and old players. Would a player's age improve the estimate of
current ability or the forecast of next season? The project describes the
estimate in both ways
(`talent.py:2`, `fit_talent.py:5-11`).

## The estimate, methods and related questions

| layer | note |
|---|---|
| metric | [Talent estimate](../metrics/ours/talent-estimate.md) |
| method | [Reliability](../method/reliability.md), [Survivorship](../method/survivorship.md) |
| question | [Does contact stabilize early?](does-contact-stabilize-early.md), [TODO's age-adjustment entry](../../docs/TODO.md#4-the-talent-estimate-has-no-age-adjustment) |

## The estimator has no age term

`Spec` carries no age field (`talent.py:179-188`). `estimate_panel` uses
counts through the estimate season, discounts older seasons, and shrinks the
result toward that season's league rate (`talent.py:237-276`). For a given
metric, every player gets the same decay rule. Identical histories get the
same weights at any age. Velocity is outside
the talent specs (`talent.py:193-224`).

The fitter chooses decay and shrinkage by next-season Pearson correlation
after centering predictions and outcomes within each target season
(`fit_talent.py:46-63`, `fit_talent.py:66-83`). Age-specific errors can
change correlation by changing the ordering or spread of estimates.
Correlation alone cannot show whether estimates run high or low for an age
group, or by how much.

## Ages are local, but the measured pitches cover one season

**Measured** on `statcast_2025.parquet` by `slice5_2025.py`, 711,897
regular-season pitch rows with the Tokyo Series excluded. `age_bat` and
`age_bat_legacy` each cover all 711,897 rows and all 673 batters.
`age_pit` and `age_pit_legacy` each cover all those rows and all 873
pitchers. The pitch file has no birth-date column. The Chadwick crosswalk
supplies valid full birth dates for all 673 batters and 873 pitchers with
an MLBAM ID on those rows.

That single-season pitch sample supplies no consecutive-season pairs.
Comparing players of different ages within it cannot show whether the
estimate runs high or low for those players the following year. The same
script found separate frozen annual talent-count files that make a
longitudinal test feasible. The counts below include all rows on each side
in the 12 frozen `talent_counts_*.csv` files in `data/era` (2015–26).

| Side | Player-season rows | Distinct IDs | IDs in multiple seasons with a valid Chadwick birth date |
|---|---:|---:|---:|
| Hitters | 9,835 | 2,824 | 1,978 |
| Pitchers | 9,836 | 2,778 | 1,976 |

Repeated IDs can span nonconsecutive seasons, and the table applies no
playing-time minimum. The forecast test still needs a count of eligible
consecutive-season pairs.

## What would settle it

- For each spec, pair each player's absolute estimate in season `N` with
  the observed rate in `N+1`. Start with the fitter's next-season volume
  floor and report its regulars cohort separately. Use the rates from
  `estimate_panel` for the comparison. Portrait ranks answer cohort-relative
  questions (`fit_talent.py:34-63`, `fit_talent.py:66-83`,
  `talent.py:302-311`).
- Calculate `actual(N+1) − estimate(N)` and group it by the player's age at
  the end of June in season `N`, derived from the birth date. Report the
  signed mean, uncertainty, and number of eligible player-season pairs in
  each age bucket. Add a calibration measure alongside correlation.
- If the residuals for specs that feed tags are flat within uncertainty,
  record the omission as deliberate. If the youngest or oldest buckets
  show a reproducible bend, fit a per-spec `age_slope` and check whether it
  improves calibration on held-out seasons. State whether the adjustment
  is for current ability, next-season forecasting, or both.
  [Decisions](../../docs/DECISIONS.md)

## Blockers

- The processed cache had no `talent_counts_*.csv` matches in the script's
  inventory. The fitter calls `load_counts`, which reads `data/processed`
  (`fit_talent.py:66-71`, `talent.py:125-127`, `talent.py:164-172`). A
  read-only run can load the frozen tables directly. A checkout without
  those tables or the Chadwick crosswalk needs the missing inputs first.
- The portrait prefers Baseball Reference's season-specific age when
  available. Its Chadwick fallback computes age as of today. The test
  needs to derive age from the birth date at the chosen seasonal cutoff
  (`team_portrait.py:149-164`, `team_portrait.py:173-181`,
  `team_portrait.py:1134-1136`, `team_portrait.py:1414-1416`).
- Players need enough next-season playing time to enter the residual test.
  For each age group, report how many players fail to return or fall short
  of the playing-time minimum, so readers know whom the test follows.

---

- [Reference index](../README.md) · [Home](../../HOME.md)
