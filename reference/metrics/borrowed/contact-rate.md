---
type: metric
confidence: measured
updated: 2026-12-22
tags:
  - metrics/hitting
  - metrics/borrowed
depends_on:
  - "[[reference/measurement/swing-columns]]"
implemented_in:
  - "[[baseball_construction/modules/talent.py]]"
  - "[[baseball_construction/modules/hitter_traits.py]]"
review: ready-for-human
review_date: 2026-12-22
reviewed_by: claude-sonnet-5-5
---

# Contact rate

The share of swings on which the bat met the ball.

```
contact rate = 1 − (whiffs / swings)
```

Borrowed, not invented here — but **both terms of it are project choices**, and
the talent counts the app serves still make them a different way from the
rest of the project. Operationalizes
[contact](../../knowledge/hitting/contact.md).

## The numerator: what counts as a whiff

[Decisions](../../../docs/DECISIONS.md) states the convention as "a foul tip is
a whiff, and each rate says what it divides by." A foul tip is a swing the
batter got a piece of but did not control, and the ball goes to the catcher's
mitt — functionally a swinging strike.

**`talent.py` implements it now; the counts it serves were built before it
did.** Until #64, merged 6 December 2026, its sets were:

```python
_SWING = {swinging_strike, swinging_strike_blocked, foul, foul_tip,
          hit_into_play, foul_bunt, missed_bunt, bunt_foul_tip}
_WHIFF = {swinging_strike, swinging_strike_blocked, missed_bunt}
```

`foul_tip` was in `_SWING` and absent from `_WHIFF`, so in the talent path a
foul tip counted as **contact**. #64 replaced both with the canonical
`SWING_EVENTS` and `WHIFF_EVENTS` (`talent.py:54`, `talent.py:85`). The talent
counts frozen in `data/era`, which the app ranks against, were all built with
the old sets and carry no method stamp, so the served talent contact rate
still counts a foul tip as contact until the era is rebuilt
([talent estimate](../ours/talent-estimate.md), [TODO](../../../docs/TODO.md)).

So two contact rates still exist in this project's output, and they are not
the same number. This note states the difference; the rebuild removes it.

Everything measured in this note and in
[contact](../../knowledge/hitting/contact.md) counts a foul tip as a whiff, per
the Decisions convention, with the three-event set `{swinging_strike,
swinging_strike_blocked, foul_tip}` (bunts not counted). The canonical
`WHIFF_EVENTS` (`pitch_aggregates.py:54-57`) add `missed_bunt` and
`bunt_foul_tip`. Either way **those figures are not the ones the frozen talent
counts produce.** Until the rebuild they are different metrics wearing one
name, which is the thing a metric register exists to catch.

## The denominator: what counts as a swing

Two filters are in use, and they do not cover the same seasons.

| filter | how | works for |
|---|---|---|
| description-based | `SWING_EVENTS` | every season |
| bat-tracking | `bat_speed` is non-null | bat-tracking seasons only |

**Measured** on `statcast_2025.parquet`, all 711,897 pitches: `bat_speed` is
populated on 330,146 (**46.4%**). That is not exactly the swings. The
description-based filter (the `description` column in `SWING_EVENTS`) finds
338,883 swings, and bat tracking catches 330,146 of them, **97.4%**. The old
`_SWING` gives the same count: the two codes it lacks have no 2025 rows
([talent estimate](../ours/talent-estimate.md)). The 8,737 untracked swings are
mostly balls in play ([swing columns](../../measurement/swing-columns.md)).
An earlier version of this note said bat tracking was exact and was wrong.
Bat tracking is also unavailable for older seasons.

The value results below (the +0.002 and the terciles) reproduce with the
tracked-swing filter and this note's whiff set; the reliability pair is given
under both filters.

## Reliability

**Measured** on `statcast_2025.parquet`, 150+ qualifying swings per half,
each batter's pitches alternated into two halves in the order thrown (game
date, game, at-bat, pitch number), as in
[bat speed](../../knowledge/hitting/bat-speed.md):

| filter and whiff set | n | split-half r | Spearman-Brown |
|---|---|---|---|
| `bat_speed` non-null, the three events above | 387 | **+0.850** | **+0.919** |
| `description` in `SWING_EVENTS`, canonical whiffs | 389 | +0.856 | +0.922 |

This note first printed +0.852 / +0.920, within 0.01 of both rows. The odd/even
`pitch_number` split gives +0.869 on 371 batters tracked and +0.864 on 376 by
description, both on this note's whiff set. The canonical `WHIFF_EVENTS`,
which also count `missed_bunt` and `bunt_foul_tip`, give +0.862 on the same
376 — the figure [zone-swing rate](zone-swing-rate.md) quotes. Whichever
design, the claim is unchanged: high.

That repeatability is why contact rate is usable as a *positive
control* when testing whether some other hitter property carries signal. In the
velocity-gap work it was the control that proved the design had power while the
gap itself came back at ~0. The linked question prints +0.073 / +0.136 (SB)
for that gap; the sample behind it was not recorded, so it is unverified. A
rebuild on the same 387 batters, with pitcher cohorts of 1+ to 150+ fastballs,
gives r between −0.057 and −0.007 on tracked swings: the gap is not
repeatable, which is the claim, but the +0.073 itself does not reproduce.

## What consumes it

Nothing gates a tag on it directly. The project's bat-to-ball tags —
`rarely strikes out` and `high-K` — gate on **strikeout rate**, which
`hitter_traits.py` notes "correlates −0.88 with contact rate — this is a
contact axis, not an approach one" (the −0.88 is a code comment at
`hitter_traits.py:112`, sample not recorded). The power–contact `spectrum`
survives as a continuous 0–100 field but no longer produces tags; see
"Spectrum was removed" in [Decisions](../../../docs/DECISIONS.md).

So contact reaches the dashboard only through a proxy, and the proxy's
justification is a measured correlation recorded in a code comment rather than
in [Decisions](../../../docs/DECISIONS.md).

## Traps

- **It conditions on the swing.** It cannot tell you anything about a hitter who
  does not swing, and it is not comparable across hitters with very different
  swing rates without saying so.
- **It is an outcome, not an approach.** See
  [contact](../../knowledge/hitting/contact.md).
- **Unconditioned it is worth nothing.** **Measured** on
  `statcast_2025.parquet`, 387 batters with 300+ tracked swings: +0.002
  against run value per 100 swings, and +0.21/+0.23/+0.13 within slow, middle
  and fast bat-speed terciles of 129 batters each. Filtering by `description`
  instead gives +0.008 and +0.21/+0.20/+0.15 on 389 batters. Both use this
  note's whiff set; the canonical set gives +0.007 and +0.21/+0.24/+0.13 on
  the tracked 387, as [contact](../../knowledge/hitting/contact.md) prints.
  [Conditioning](../../method/conditioning.md).

## Open questions

- When is the era rebuilt? #64 settled which convention wins: `talent.py`
  changed to the canonical sets. The frozen counts still predate it, and the
  rebuild has not been run ([TODO](../../../docs/TODO.md)).
- Is `missed_bunt` a whiff? It is one in the canonical `WHIFF_EVENTS`, which
  `talent.py` now shares, beside `bunt_foul_tip`
  (`pitch_aggregates.py:54-57`), but the stated convention does not mention
  bunts. See [the description column](../../measurement/description-column.md).
- At what swing count does the split-half figure stop improving? Measured only
  at the 150 floor.
- Does the −0.88 K-rate correlation hold per season, or was it measured once?

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
