---
type: metric
confidence: measured
updated: 2026-12-13
tags:
  - metric/ours
  - metric/pitching
depends_on:
  - "[[reference/measurement/spin-columns]]"
implemented_in:
  - "[[baseball_construction/modules/spin_efficiency.py]]"
  - "[[baseball_construction/modules/pitcher_traits.py]]"
  - "[[baseball_construction/modules/reliability.py]]"
review: ready-for-human
review_date: 2026-12-13
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Spin efficiency percentile

Spin efficiency is active spin divided by total spin. The percentile compares
each pitcher's active-spin share with peers who throw the same pitch type,
averages those ranks by pitch count, then ranks the averages across the season
pool. The resulting pitcher rank drives `high spin efficiency`.
[Spin columns](../../measurement/spin-columns.md)

## The leaderboard replaces the physics estimate where it has a match

The builder starts with a physics estimate in every season. It groups pitches
with a non-null estimate by pitcher and pitch type, takes the median and keeps
rows with at least 10 valid pitches of that type. The valid count stays with
the row through the rest of the calculation. `KN`, `EP`, `PO`, `IN` and `FO`
are excluded before aggregation. (`spin_efficiency.py:125–130`, `:221–223`,
`:310–333`, `:502–503`.)

From the 2020 season onward, the builder uses Savant's spin-based active-spin
leaderboard. It reads the reported percentage as a fraction and replaces the
median for each matching pitcher and pitch type. Unmatched rows keep the
physics estimate. If the lookup fails, every eligible row keeps that estimate.
(`spin_efficiency.py:67–73`, `:253–264`, `:348–353`, `:505–513`.)

The physics path evaluates velocity halfway in time from release to the front
of the plate. It removes gravity and the acceleration along the flight
direction and treats the remaining acceleration as Magnus lift. Park elevation
sets the air density used to convert that acceleration to a lift coefficient.
The inverse Sawicki lift curve gives the transverse spin factor. Dividing it
by the total spin factor from `release_spin_rate` gives the efficiency
estimate. The code scales it by pitch type using factors fitted as the ratio
of Savant's median to the physics median. It keeps positive total spin factors
and clips the resulting fraction to `[0, 1]`. (`spin_efficiency.py:110–121`,
`:130`, `:136–151`, `:177–219`.)

## The league rank starts with shrinkage within pitch type

1. Shrink each raw share toward the unweighted mean across eligible
   pitcher rows of the same type in the input pool. The weight on the raw
   share is the valid pitch count for that type divided by 200, capped at
   full weight. The same count applies when Savant supplies the share.
   (`spin_efficiency.py:380–395`, `ingest.py:1259–1282`, `reliability.py:95`.)
2. Rank those shrunken shares within pitch type. The code takes the ascending
   fractional rank with average ranks for ties and multiplies by 100.
   (`spin_efficiency.py:418–421`, `ingest.py:1289–1296`.)
3. For each pitcher, average the type percentiles using the valid pitch counts
   as weights. Rank those averages with the same percentile function across
   all pitchers in the pool. The separate display value averages shrunken
   active-spin shares across types. (`spin_efficiency.py:434–465`.)

The portrait builds a team profile from its own pitcher frame and loads a
separate league pool from the season frame for classification. The league
pool includes pitchers with any eligible type row. Its season cache checks
`SPIN_METHOD_VERSION` before reuse. (`team_portrait.py:3609–3617`,
`:3647–3656`, `:4027–4032`, `spin_efficiency.py:521–546`, `:559–564`.)

## The tag requires the 90th percentile and 100 batters faced

The classifier looks up the pitcher in `league_spin`. At or above
`HIGH_SPIN_EFF_PCT = 90.0`, a present `spin_efficiency_pct` can fire
`high spin efficiency` in the deception group. The final filter feeds season
batters faced to the evidence check, falling back to team batters faced when
the season total is unavailable. The code maps the tag to `spin_efficiency`
and requires half of its configured 200-sample threshold. That means 100
batters faced for the tag. The 10-valid-pitch type minimum admits rows to the
pool, and 200 valid pitches per type gives full weight in shrinkage.
(`pitcher_traits.py:377`, `:409–417`, `:813–817`, `:855–859`,
`reliability.py:95`, `:116–119`, `:166`, `:252–288`.)

## Reliability

**Measured** on `statcast_2025.parquet`, by `spin_2025.py`, using
regular-season pitches of the indicated type or group with the field present.
Each pitcher's pitches were alternated into two halves **in the order thrown**
(game date, game, at-bat, pitch number). The table uses the first 25 valid
pitches per half for pitchers who reach that count in both halves. The
four-seam axis was unwrapped around pure backspin, with throwing hands pooled.
[Reliability](../../method/reliability.md)

| Field and pitch type | Pitchers | Pitches used | Pearson r across pitcher means | Spearman–Brown |
|---|---:|---:|---:|---:|
| Spin rate, `FF` | 596 | 29,800 | 0.991573 | 0.995768 |
| Spin rate, `SL` + `ST` | 566 | 28,300 | 0.995190 | 0.997589 |
| Spin axis, `FF` | 596 | 29,800 | 0.999310 | 0.999655 |

These splits establish repeatability for the recorded fields. The report has
no split-half estimate for the active-spin share or the final pitcher rank.
The pitch file lacks active spin, and the report had neither the Savant
leaderboard cache nor the computed league ranks. The pitch-count shrinkage
setting remains a code rule. [Spin columns](../../measurement/spin-columns.md)

## V13 checks the physics ranks and levels against Savant

V13 pairs raw physics medians with Savant shares for the configured 2025
season. It requires at least 50 valid physics pitches per pitcher and pitch
type and at least 30 matched pitcher rows for each tested type. Each type has
its own Spearman floor. The ratio of the physics median to the Savant median
must fall within the inclusive band `[0.85, 1.15]`. These are test settings.
The report could not verify the matched counts or the result without the
Savant cache. The suite skips V13 with `--offline`, the mode used in CI, and
neither `refresh.py` nor `nightly.py` calls the suite, so drift is caught only
when someone runs it by hand.
(`validation.py:53–56`, `:959–962`, `:983–1009`, `:2706`, `:2737–2744`.)
[CI configuration](../../../.github/workflows/checks.yml#L44)

## The old pooled rank tracked slider share

The old estimate piled up at the ceiling before the project ranked pitchers
across pitch types. Pitchers who threw fewer sliders tended to rank higher.
Ranking within pitch type addresses that failure, and mostly fixes it.
**Measured** on `statcast_2025.parquet` by `movement_2025.py`, on the 544
pitchers with 300+ regular-season pitches and 150+ `FF`/`SI`/`FT` with
recorded release speed (the default cohort; 660,351 pitches, of which 143,132
were sliders or sweepers): the current physics-fallback rank, on 654,982
pitches with a valid spin estimate, has Spearman −0.111 with
slider-plus-sweeper share. A replay of the retired clipped, pooled formula on
the same pitchers (654,849 valid-estimate pitches) gives −0.319. That is
not the −0.58 Decisions records, whose population is undocumented, and the
current figure uses the physics fallback because Savant's measured active spin
is not stored locally. See
[what is it really measuring?](../../method/what-is-it-really-measuring.md)
[Decisions](../../../docs/DECISIONS.md#spin-efficiency-was-a-clipped-constant-not-a-measurement)

## Traps

- **A percentile describes a comparison pool.** The league rank can move with
  the eligible pitchers and a pitcher's mix of strengths across types. A type
  percentile can also move with sample size as shrinkage changes.
- **The physics path attributes transverse acceleration to spin.**
  Seam-shifted wake can change the movement it uses to infer active spin.
  Slider and cutter estimates depend on the lift curve at small transverse
  spin factors, where the code describes it as least certain. Clipping can
  hide a pileup at the ceiling. (`spin_efficiency.py:110–121`, `:193–219`.)
  [Can seam-shifted wake be separated?](../../questions/can-seam-shifted-wake-be-separated.md)
- **The elevation proxy follows the listed home team.** At a neutral venue,
  a recognized team code selects that team's elevation. An unknown or missing
  code, or an absent `home_team` column, takes the configured default of 300
  feet. (`spin_efficiency.py:98–108`, `:201–205`.)
- **High efficiency describes shape.** A gyro-heavy slider can be doing what
  the pitcher wants.
  [Spin efficiency](../../knowledge/pitching/spin-efficiency.md)

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
