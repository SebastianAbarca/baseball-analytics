---
type: metric
confidence: measured
updated: 2026-12-13
tags:
  - metrics/hitting
  - metrics/borrowed
depends_on:
  - "[[reference/measurement/zone-columns]]"
implemented_in:
  - "[[baseball_construction/modules/pitch_aggregates.py]]"
  - "[[baseball_construction/modules/hitter_traits.py]]"
review: ready-for-human
review_date: 2026-12-13
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Chase rate

Swings at pitches outside the strike zone, over outside pitches seen. Called
`OSwing_pct` in this project and O-Swing% most everywhere else.

```
chase rate = swings at out-of-zone pitches / out-of-zone pitches seen
```

Operationalizes half of [swing decisions](../../knowledge/hitting/swing-decisions.md).
Out-of-zone means `zone` is present and not 1–9 — the 11–14 buckets. Pitches
with a null `zone` are excluded from numerator and denominator both, which is
0.37% of them (**measured** on `statcast_2025.parquet`: 2,613 of 711,897
pitches); see [zone columns](../../measurement/zone-columns.md).

## It is computed here, not borrowed from Savant

This is the unusual part. Savant publishes `chase_percent`, and this project
**throws it away**:

- it is only **~34% populated** in the database, and
- it is a **percentile rank, 1–100**, not a rate — median ≈ 49 where a rate
  should sit near 0.28.

Both figures are **history**, taken from code comments
(`team_portrait.py:3402`, `:3411-3413`; `pitch_aggregates.py:227`;
`ingest.py:525-527`). They describe the project's database, which is not on
this machine, so neither has a recorded sample or season and neither can be
re-measured here. The 0.28 is measured: mean 2025 chase rate is .284 (483
batters, 150+ pitches on each side of Statcast zone 1-9; see Open questions).

`pitch_aggregates._batter_aggregates` derives the true rate from raw pitches
under the name `chase_sc_pct`, and ingest drops the Savant column so the honest
one takes the canonical name.

The episode behind that is worth keeping. Nulls were once filled from the
Statcast rate into the Savant column, mixing 1–100 with 0–1 in one field. The
downstream percentile then **sorted by data source rather than by behaviour** —
every player with a Savant value outranked every backfilled one, so
`free swinger` was really tagging "has a Savant value" and `patient` "was
backfilled". Correlation with the true chase rate: **+0.27**, history from the
`team_portrait.py:3420` comment, with no recorded population, season or filter.
The fix was to use the Statcast rate alone and let players without it stay null
and miss the zone-judgment tags.

## Reliability

**Measured** on `statcast_2025.parquet`, 368 batters with 150+ out-of-zone
pitches per half. Halves are odd vs even `pitch_number` within each plate
appearance; swings are canonical swing events; null `zone` is excluded:

| | |
|---|---|
| split-half r | **+0.796** |
| Spearman-Brown | **+0.887** |

High, and second only to contact rate among the swing metrics — see the ordering
in [swing decisions](../../knowledge/hitting/swing-decisions.md).

## What consumes it

| tag | gate |
|---|---|
| `patient` | chase percentile **≤ 16.5** |
| `free swinger` | chase percentile **≥ 85.0** |
| `aggressive` | chase ≥ 60th **and** first-pitch swing ≥ 65th |

`patient` and `free swinger` read **chase alone**. The earlier composite was 60%
walk rate, and walk rate is a result rather than a decision; mixing them made
`free swinger` fire on 30% of the league and 60% of high-K hitters, despite
chase and strikeout rate being uncorrelated at +0.02. Those three figures are
**history** from code comments (`hitter_traits.py:102-104`, `:299-301`) and
describe the retired composite; no sample or season was recorded and the
composite no longer exists to replay. It also feeds
[discrimination](../ours/discrimination.md) as the subtracted term.

## Traps

- **Low is good, so the percentile is inverted.** A **5th**-percentile chase
  rate is elite patience. The value is stored in the metric's own direction, so
  display, sorting and the similarity vector all have to invert it — getting
  that backwards once put the least patient hitters at the top of a search for
  the most patient. [Percentiles vs ranks](../../percentiles-vs-ranks.md).
- **The name collides with a percentile.** `chase_percent` from Savant and
  `chase_pct` in the schema are not the same kind of number, and only the second
  is a rate.
- **It looks like a containment violation, for a reason containment does not
  handle.** **Measured** on `statcast_2025.parquet`, chase correlates
  **+0.861** with overall swing rate across 484 batters with 150+ pitches on
  each side of Statcast zone 1-9 (canonical swings, null `zone` excluded). The
  [Decisions](../../../docs/DECISIONS.md) passage on `zone hunter` gives +0.81
  and no numeric rule. The code comment at `team_portrait.py:3434-3438` cites
  0.82 (`hard contact`) and 0.79 (`gyro-heavy`) as the containment that retired
  two tags, but those are conditional overlaps, not thresholds (see [zone-swing
  rate](zone-swing-rate.md)). The "above ~0.8" rule of thumb has no known
  source; those two figures are the nearest recorded ones. Whatever the cutoff,
  overall swing rate is *partly composed of* chase, so a containment test flags
  its own input and needs an exclusion for component metrics.
- **2026 breaks the series** if the zone redefinition moves `zone`,
  independently of any hitter changing.

## Open questions

- Is there a per-pitch-type chase rate? Chasing sliders and chasing fastballs
  are different mistakes.
- Does chase rate measured against the geometric zone change any tag
  assignment, or only the displayed number? **Measured** on
  `statcast_2025.parquet`, 483 batters with 150+ pitches on each side under both
  zone definitions: mean chase is .305 against the 0.833-ft geometric zone and
  .284 against Statcast zone 1-9, 2.1 points higher. Tag assignment is not
  tested.
- Is the ~34% population of the Savant column a coverage gap or a qualification
  threshold? It is treated as a gap.

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
