---
type: metric
confidence: measured
updated: 2026-12-29
tags:
  - metric/borrowed
  - metric/pitching
depends_on:
  - "[[reference/measurement/release-columns]]"
  - "[[reference/measurement/velocity-columns]]"
implemented_in:
  - "[[baseball_construction/modules/pitcher_traits.py]]"
  - "[[baseball_construction/modules/reliability.py]]"
review: ready-for-human
review_date: 2026-12-05
reviewed_by: gpt-6.2-sol
human_read: false
---

# Release extension

`release_extension` measures how far toward the plate the pitcher releases
the ball, in feet. The project ranks each pitcher's average
[extension](../../knowledge/pitching/extension.md) against the season's pool
for the `deep extension` and `short extension` tags.

```python
per = sc.groupby(["pitcher", "p_throws"]).agg(
    n_pitches=("release_extension", "count"),
    extension=("release_extension", "mean"), ...)
per = per[(per["n_pitches"] >= MIN_MECHANICS_PITCHES)
          & per["extension"].notna()].copy()
per["extension_pct"] = per["extension"].rank(pct=True) * 100.0
```

That is `load_league_mechanics` in `pitcher_traits.py:102–118`, trimmed to the
extension columns. Statcast recorded `release_extension` on 709,248
of 711,897 regular-season pitches (99.63%) in the local file. See
[release columns](../../measurement/release-columns.md).

## The season pool averages extension across pitch types

The pool averages recorded extension over fastballs, breaking balls and
changeups. [Fastball velocity](fastball-velocity.md) uses only fastballs
and excludes cutters.

Four details of the pool follow from the code:

- **The floor counts extensions, not pitches.** `n_pitches` is
  `("release_extension", "count")`, which skips nulls, so
  `MIN_MECHANICS_PITCHES = 150` (`pitcher_traits.py:47`) means 150 pitches
  *with an extension recorded*.
- **It is keyed on `(pitcher, p_throws)`.** A pitcher who threw from both
  sides would get two rows; the classifier takes the first
  (`row.iloc[0]`, `pitcher_traits.py:759–763`). One hand per pitcher in the
  2025 sample, so this has not bitten.
- **The frame is regular season only.** The portrait passes its league frame
  straight in (`team_portrait.py:3980`), and `pull_statcast_season` filters
  to `game_type == "R"` on every load (`ingest.py:396–402`).
- **It no longer needs an arm angle.** The pool used to drop any pitcher
  without one, and Statcast records `arm_angle` only from 2020, so 2015–19
  had no pool and extension "could never be tagged". Pitchers now qualify on
  release data alone (`MECHANICS_METHOD_VERSION = 2`,
  `pitcher_traits.py:51–55`).

## Two tags, a tenth of the pool at each end

```python
DEEP_EXTENSION_PCT  = 90.0
SHORT_EXTENSION_PCT = 10.0
```

`pitcher_traits.py:69–70`. The branch at `:168–177` fires `deep extension` at
or above the 90th percentile and, `elif`, `short extension` at or below the
10th — mutually exclusive, and silent across the middle 80%. Both thresholds
are percentiles, so by construction each tag goes to about a tenth of the pool
whatever the feet are. The module records, in a comment, the feet they
corresponded to in 2023 — 5.89 ft at the 10th percentile, 6.90 at the 90th,
from 684 pitchers (`pitcher_traits.py:58–60`). Only 2025 was on disk when
this note was written, so that was not re-measured; the 2023 file is local
now, and it still has not been.

**Measured** on `statcast_2025.parquet`, regular season without the two Tokyo
Series games, firing rate among the 544 pitchers with 150+ fastballs
(`FF`/`SI`/`FT` with recorded release speed) and 300+ pitches, their
extension averaged over all their pitches, ranked two ways (measured by
`extension-release_measure.py`):

| tag | ranked against the 679-pitcher season pool | ranked against the 544 alone |
|---|---|---|
| `deep extension` | **59 / 544** (10.85%) | 55 / 544 (10.11%) |
| `short extension` | **52 / 544** (9.56%) | 54 / 544 (9.93%) |

The first column is what the code does: the season pool is every pitcher with
150+ recorded extensions, 679 of them (178 left-handed, 501 right-handed). The
second is a sensitivity check. The 544 are a subset of the 679, so neither
column has to come out at exactly 10%, and the gap between them — four or two
pitchers in either direction — is what a pool change does to the same pitchers.

**The two Tokyo Series games are not in the local file.** Neither game's
pitches are present, so the rates with them included are not measured here; a
pool built from a frame that holds them could differ by a pitcher or two.

## Extension stabilizes before the pool's minimum pitch count

Neither tag passes through the reliability gate. Both sit in `UNGATED_TAGS`
(`reliability.py:188–192`) under the reason string
`"release geometry; the mechanics pool requires 150 pitches"`
(`reliability.py:179`). `build_pitcher_traits` still calls `filter_traits` on
them (`pitcher_traits.py:859`), but `tag_supported` returns `True` for any tag
with no `TAG_EVIDENCE` entry (`reliability.py:275–281`), so the
`RELIABILITY_FLOOR` of 0.5 (`reliability.py:119`) never applies. The pool's
own 150-extension floor is the only sample requirement.

**Measured** on `statcast_2025.parquet`, each pitcher's pitches alternated into
two halves **in the order thrown** (game date, game, at-bat, pitch number),
capped at the stated count per half (measured by
`extension-release_measure.py`). Extension splits use pitches with recorded
extension. Each cell gives Pearson r between half means, the Spearman–Brown
estimate and the number of pitchers in parentheses:

| per half | extension, all pitch types | extension, fastballs | swinging-strike rate, all pitches |
|---|---|---|---|
| 25 | +0.9967 / 0.9984 (782) | +0.9974 / 0.9987 (709) | +0.113 / 0.203 (782) |
| 50 | +0.9981 / 0.9991 (726) | +0.9986 / 0.9993 (620) | +0.234 / 0.379 (726) |
| 150 | +0.9993 / 0.9997 (572) | +0.9995 / 0.9998 (400) | +0.437 / 0.608 (572) |

The tags use the all-pitch-types column. The fastball column (`FF`/`SI`/`FT`
with recorded release speed) is the comparison that
[velocity columns](../../measurement/velocity-columns.md) prints. Both put
`k` near 0.1 pitches — [reliability](../../method/reliability.md) solves it at
0.1 for all pitches and 0.07 for fastballs.

**That is why the exemption is defensible.** At 25 pitches per half the
all-pitch mean already splits at +0.997 across 782 pitchers; the pool asks for
150 extensions, six times that, before a pitcher can be ranked at all. A
reliability gate keyed to batters faced would add nothing a 150-pitch floor
does not already exceed by orders of magnitude. The comparison column is the
point: the same pitchers' swinging-strike rate has not reached 0.5 at 150 per
half. Extension is a fact about the pitcher almost at once; whiff rate is not.

What reliability does not cover is the **percentile**. A mean known to three
decimals can still cross the 90th-percentile line when the pool around it
moves, as the four-pitcher swing between the two pools above shows.

## Extension and effective speed are one fact written twice

`effective_speed` is `release_speed` adjusted for extension
([velocity columns](../../measurement/velocity-columns.md)), so the two carry
the same information in different units.

**Measured** on `statcast_2025.parquet`, the same 544 pitchers, mean fastball
extension against the mean fastball gap `effective_speed − release_speed`
(317,140 fastballs with both speeds): **+1.69 mph per foot, r = +0.970.**
Pitch by pitch the gap correlates +0.869 with extension across 709,124
pitches with both speeds and extension recorded, per
[velocity columns](../../measurement/velocity-columns.md).

For the same 544 pitchers, the table compares mean fastball extension with
each outcome rate. It gives the raw correlation and the correlations after
holding either mean release speed or mean effective speed fixed:

| outcome | raw r | given release speed | given effective speed |
|---|---|---|---|
| swinging-strike rate, all 660,351 pitches | +0.156 | +0.154 | **+0.031** |
| whiffs per swing, measured fastballs | +0.158 | +0.155 | **+0.063** |
| called strikes per pitch, 317,244 fastballs | −0.058 | −0.049 | +0.043 |

Holding the radar reading fixed, extension keeps almost all of its small
association with whiffs. Holding the perceived reading fixed, it keeps almost
none. That is what "the same information" means in practice: a tag on
extension and a velocity tag on `effective_speed` would be double-counting one
thing, while a tag on extension beside a velocity tag on `release_speed` — the
project's actual arrangement — is not. These are one-season conditional
associations; they do not say which way anything flows.

Extension is also nearly independent of the rest of the delivery. Same 544,
fastball means: r = +0.036 with release speed, −0.090 with release height,
+0.052 with arm angle. The extension tags are not velocity or
[arm angle](arm-angle.md) in disguise.

## Traps

- **The percentile lives inside one season pool.** It moves when the pool
  moves — a different season, a frame topped up with new games, a different
  qualifying floor — even when the pitcher's feet do not. The same 544
  pitchers gain or lose a few tags between the two pools above. See
  [percentiles vs ranks](../../percentiles-vs-ranks.md) for the general case.
- **It includes off-speed pitches.** The tag reads the all-pitch mean, while
  every outcome correlation above is on the fastball mean. How far the two
  rankings differ has not been measured; the reliability rows agree to the
  third decimal, which says both are stable, not that they agree with each
  other.
- **Extension and effective speed are not two signals.** Any model or tag set
  that uses both is counting extension twice; see
  [velocity columns](../../measurement/velocity-columns.md).
- **`release_pos_y` is its near-complement**, not an independent column —
  see [release columns](../../measurement/release-columns.md). A tag on one
  and a feature on the other would be the same measurement again.
- **Exempt from the gate is not the same as validated.** The exemption rests
  on measurement stability. Whether `deep extension` is worth anything to a
  hitter facing it is a separate question, and the +0.031 above suggests very
  little beyond what effective speed already says.

## Open questions

- Should the pool average fastballs only, as velocity does? It would align the
  tag with the effective-speed arithmetic above, and the cost — how many
  pitchers change tag — is unmeasured.
- Does extension earn a tag at all once velocity is read as `effective_speed`?
  That is the comparison in
  [radar or perceived velocity](../../questions/radar-or-perceived-velocity.md).
- What do the 10th and 90th percentiles correspond to in feet in 2025, and how
  far have they moved from the 2023 values the module's comment records?

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
