---
type: metric
confidence: measured
updated: 2026-11-16
tags:
  - metrics/hitting
  - metrics/borrowed
depends_on:
  - "[[reference/measurement/zone-columns]]"
implemented_in:
  - "[[baseball_construction/modules/pitch_aggregates.py]]"
  - "[[baseball_construction/modules/hitter_traits.py]]"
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
0.37% of them; see [zone columns](../../measurement/zone-columns.md).

## It is computed here, not borrowed from Savant

This is the unusual part. Savant publishes `chase_percent`, and this project
**throws it away**:

- it is only **~34% populated** in the database, and
- it is a **percentile rank, 1–100**, not a rate — median ≈ 49 where a rate
  should sit near 0.28.

`pitch_aggregates._batter_aggregates` derives the true rate from raw pitches
under the name `chase_sc_pct`, and ingest drops the Savant column so the honest
one takes the canonical name.

The episode behind that is worth keeping. Nulls were once filled from the
Statcast rate into the Savant column, mixing 1–100 with 0–1 in one field. The
downstream percentile then **sorted by data source rather than by behaviour** —
every player with a Savant value outranked every backfilled one, so
`free swinger` was really tagging "has a Savant value" and `patient` "was
backfilled". Correlation with the true chase rate: **+0.27**. The fix was to use
the Statcast rate alone and let players without it stay null and miss the
zone-judgment tags.

## Reliability

**Measured**, 2025, odd-numbered pitches against even, 150+ out-of-zone pitches
per half, 368 batters:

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

Both of the first two read **chase alone**. The earlier composite was 60% walk
rate, and walk rate is a result rather than a decision; mixing them made
`free swinger` fire on 30% of the league and 60% of high-K hitters, despite
chase and strikeout rate being uncorrelated at +0.02. It also feeds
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
- **It fails the project's own containment rule, for a reason the rule does not
  handle.** [Decisions](../../../docs/DECISIONS.md) says to reject a discipline
  metric correlating above ~0.8 with overall swing rate; chase rate is at
  **+0.861**. But overall swing rate is *partly composed of* chase, so the rule
  flags its own input. The rule needs an exclusion for component metrics, and
  until it has one, chase rate looks like a violation of it.
- **2026 breaks the series** if the zone redefinition moves `zone`, independently
  of any hitter changing.

## Open questions

- Is there a per-pitch-type chase rate? Chasing sliders and chasing fastballs
  are different mistakes.
- Does chase rate measured against the geometric zone (0.305, two points higher)
  change any tag assignment, or only the displayed number?
- Is the ~34% population of the Savant column a coverage gap or a qualification
  threshold? It is treated as a gap.

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
