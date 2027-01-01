---
type: measurement
confidence: measured
updated: 2026-12-05
tags:
  - measurement/statcast
  - measurement/zone
review: ready-for-human
review_date: 2026-12-05
reviewed_by: gpt-6.2-sol
human_read: false
---

# Zone columns

The project uses two definitions of whether a pitch crossed the strike zone.
Hitter metrics use Statcast's grid. Pitcher metrics use the ball's position
and the zone edges.

| column | what it is | provenance |
|---|---|---|
| `zone` | Statcast's grid: 1–9 inside the zone, 11–14 the outside quadrants | **derived** by Statcast |
| `plate_x`, `plate_z` | ball position at the front of the plate, feet | **recorded** |
| `sz_top`, `sz_bot` | that batter's vertical zone edges | **adjudicated** |

Statcast assigns each `zone` bucket from the same tracking that produces
`plate_x` and `plate_z`. The bucket embeds Statcast's choice of zone edges.

## The two definitions, in one file

Both paths in `pitch_aggregates.py` call their zone flag `_in_zone`:

| path | definition |
|---|---|
| `_batter_aggregates` | `zone` between 1 and 9 |
| the pitcher aggregate | `abs(plate_x) <= 0.833` and `sz_bot <= plate_z <= sz_top` |

`ZONE_HALF_WIDTH = 0.833` ft is a constant fitted to 2,350 ABS challenge
verdicts, not a published specification: the 17-inch plate has a half-width of
0.7083 ft, and the ball radius adds to it where a pitch is actually judged a
strike. Plate plus a nominal ball radius gives 0.829 ft, and a regulation ball
gives 0.8277 to 0.8310 ft, so 0.829 is a geometric estimate, not the ABS value.
The module records 0.833 as **99.8% agreement against the 2,350 verdicts**
(from the code and its docs; the verdicts are not on this machine, only the
2025 pitch cache is).

**That validation covers the pitcher path only.** The hitter path does not use
the constant, so chase rate and zone-swing rate inherit Statcast's `zone`
instead, and nothing here validates that choice.

## Agreement on pitches and the effect on hitter rates

**Measured** on `statcast_2025.parquet`, 711,897 regular-season pitches; the
agreement and in-zone rows use the 709,284 with a non-null `zone` and complete
`plate_x`, `plate_z`, `sz_top` and `sz_bot`, one denominator for both shares:

| | |
|---|---|
| `zone` null | 2,613 pitches, **0.37%** |
| geometry incomplete | the same 2,613 |
| the two agree on in/out | **95.91%** of the 709,284 with both |
| in-zone share, `zone` 1–9 | **50.59%** |
| in-zone share, 0.833 ft | **46.79%** |

Statcast's definition puts nearly four percentage points more pitches in the
zone. The two definitions disagree on about one pitch in 25.

Per batter, **measured** on the same file: 483 batters with 150+ in-zone and
150+ out-of-zone pitches under each definition (684,591 pitches, only those
with both definitions available), batters weighted equally:

| metric | r between definitions | mean, `zone` 1–9 | mean, 0.833 ft |
|---|---|---|---|
| [chase rate](../metrics/borrowed/chase-rate.md) | **0.992** | .284 | .305 |
| [zone-swing rate](../metrics/borrowed/zone-swing-rate.md) | **0.991** | .670 | .678 |
| [discrimination](../metrics/ours/discrimination.md) | **0.971** | .386 | .373 |

**The choice shifts the rates and largely preserves the rankings.** Chase
rate is 2.07 points lower under the wider zone. Chase and zone-swing rates
track closely across batters (r ≈ 0.99), so the choice matters less to tags,
which use percentile cutoffs. The plate discipline essay's question about
which zone edge to use remains open for the rates themselves.

The hitter and pitcher paths use different zone edges. That rules out
reading a hitter's zone-swing rate and a pitcher's zone rate as complements.

## Traps

- **A null `zone` is not a null pitch.** `_batter_aggregates` requires `zone` to
  be present and excludes the 0.37% from numerator and denominator alike, which
  is right — but code that treats missing as out-of-zone would inflate chase.
- **`zone` 10 does not exist.** Across the 709,284 pitches with a zone ID,
  only 1–9 and 11–14 occur. The outside buckets are 11–14, so
  `~between(1, 9)` and `> 9` are the same test only by accident of there being
  no 10.
- **The vertical edges are per batter.** Any aggregate across hitters averages
  over different zones, which is correct for rates and wrong for anything
  spatial.

## Open questions

- **Why is `zone` 1–9 larger than the 0.833 ft box?** The nominal plate is
  narrower than plate-plus-ball-radius, so the opposite was expected. The
  mechanism is unresolved and worth knowing before either definition is called
  the right one.
- Which path does the dashboard's displayed chase rate come from? Both exist in
  the pipeline.
- Does the 2026 `sz_top` redefinition move `zone` as well, or only the geometric
  path? If only one, the series break differs by metric — see
  [the strike zone](../the-strike-zone.md).

---

- [Reference index](../README.md) · [Home](../../HOME.md)
