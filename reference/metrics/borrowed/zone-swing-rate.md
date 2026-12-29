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
review: ready-for-human
review_date: 2026-12-13
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Zone-swing rate

Swings at pitches inside the strike zone, over in-zone pitches seen.
`ZSwing_pct` here, Z-Swing% elsewhere. Operationalizes half of
[swing decisions](../../knowledge/hitting/swing-decisions.md).

```
zone-swing rate = swings at in-zone pitches / in-zone pitches seen
```

In-zone means `zone` between 1 and 9 — Statcast's verdict, not this project's
0.833 ft box, which is the pitcher side only. See
[zone columns](../../measurement/zone-columns.md).

Computed in `pitch_aggregates._batter_aggregates` from raw pitches. Unlike
[chase rate](chase-rate.md) there is no competing Savant column to discard.

## It is not worth a tag on its own

This is the note's main content, because it is the reason the metric exists here
only as an input.

Zone-swing rate is **mostly a measure of aggression**, not judgment. A hitter
who swings at everything has a high one. The project measured it at **+0.81
against first-pitch swing rate** on 2,040 qualified batter-seasons, 2021–25,
as reported in `team_portrait.py:3434-3438` (qualification floor not
recorded). That is close to the 0.82 and 0.79 the same code cites beside it,
but those are not thresholds: they are historical conditional overlaps from
comments (82% of `hard contact` tags also `power bat`, `hitter_traits.py:251`;
P(slider out pitch given `gyro-heavy`) = 0.79, `pitcher_traits.py:418`). A tag
built on zone swing would still have restated `aggressive`.

**Measured** independently on `statcast_2025.parquet`, 484 batters with 150+
pitches on each side of Statcast zone 1-9, canonical swing events, null `zone`
excluded from every rate: **+0.816** against first-pitch swing rate and
**+0.868** against overall swing rate. That reproduces the documented figure
closely and extends it — the overall-swing correlation is the higher of the two
and is not recorded anywhere in the project.

What it becomes instead: the positive term in
[discrimination](../ours/discrimination.md), where differencing against chase
drops the aggression correlation to +0.26. That figure is history, from the
`team_portrait.py:3434-3438` comment: the same 2,040 qualified batter-seasons,
2021–25, correlation with first-pitch swing rate, floor not recorded. On
`statcast_2025.parquet`, 484 batters with 150+ pitches on each side of Statcast
zone 1-9, canonical swings, null `zone` excluded, discrimination correlates
**+0.290** with first-pitch swing rate.

## Reliability

**Measured** on `statcast_2025.parquet`, 364 batters with 150+ Statcast
in-zone pitches per half, canonical swings, odd vs even `pitch_number` within
each plate appearance:

| | |
|---|---|
| split-half r | **+0.627** |
| Spearman-Brown | **+0.771** |

**The weakest of the swing metrics**, below chase rate's +0.796 (368 batters)
and contact rate's +0.862 (376, canonical whiffs), same split. Contact rate's
whiff set matters at the third decimal: the legacy three-event set gives +0.864
on the same 376 batters, as [contact rate](contact-rate.md) prints. Part of why
discrimination is noisy is that this term is.

## What consumes it

Nothing gates on it directly. It appears in `philosophy.py` with a weight of
0.20, is displayed on the dashboard as "Zone Swing%", and is the first argument
to `DERIVED_H`'s discrimination pair. `metric_contracts` registers its direction
as "more zone swings", so higher reads as more.

## Traps

- **High is not good.** It is not low-is-good either. Taken alone it is close to
  a temperament reading, and the sign of its relationship with value depends
  entirely on what else is held fixed.
- **It is bounded above by the hitter's own zone.** A batter with a small
  `sz_top`–`sz_bot` span sees fewer in-zone pitches, so the denominator is
  itself a function of the batter.
- **Do not difference its percentile.** Discrimination has to be differenced
  from the raw rates; a percentile of a difference is not the difference of two
  percentiles.

## Open questions

- Is the +0.868 against overall swing rate close to definitional? In-zone
  pitches are about half of all pitches, so zone-swing is roughly half of
  swing rate by construction. The containment rule does not account for that.
- Would zone-swing rate against the geometric zone be more reliable?
  **Measured** on `statcast_2025.parquet`, 709,284 pitches with complete zone
  and geometry: Statcast zone 1-9 holds 50.59% and the 0.833-ft box 46.79%, so
  the denominator would be 3.80 points smaller and arguably cleaner.
- Does it stabilise earlier within the strike zone's upper third, where swing
  decisions are most contested?

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
