---
type: metric
confidence: measured
updated: 2026-11-15
tags:
  - metrics/hitting
  - metrics/borrowed
depends_on:
  - "[[reference/measurement/swing-columns]]"
implemented_in:
  - "[[baseball_construction/modules/talent.py]]"
  - "[[baseball_construction/modules/hitter_traits.py]]"
---

# Contact rate

The share of swings on which the bat met the ball.

```
contact rate = 1 − (whiffs / swings)
```

Borrowed, not invented here — but **both terms of it are project choices**, and
this project currently makes them two different ways. Operationalizes
[contact](../../knowledge/hitting/contact.md).

## The numerator: what counts as a whiff

[Decisions](../../../docs/DECISIONS.md) states the convention as "a foul tip is
a whiff, and each rate says what it divides by." A foul tip is a swing the
batter got a piece of but did not control, and the ball goes to the catcher's
mitt — functionally a swinging strike.

**`talent.py` does not implement that.** Its sets are:

```python
_SWING = {swinging_strike, swinging_strike_blocked, foul, foul_tip,
          hit_into_play, foul_bunt, missed_bunt, bunt_foul_tip}
_WHIFF = {swinging_strike, swinging_strike_blocked, missed_bunt}
```

`foul_tip` is in `_SWING` and absent from `_WHIFF`, so in the talent path a foul
tip counts as **contact**. `missed_bunt` is a whiff there, which the stated
convention does not mention either way.

So two contact rates exist in this project and they are not the same number.
Everything measured in this note and in [contact](../../knowledge/hitting/contact.md)
uses the Decisions convention — `{swinging_strike, swinging_strike_blocked,
foul_tip}` — which means **those figures are not the ones `talent.py` would
produce.** Neither is wrong; they are different metrics wearing one name, which
is the thing a metric register exists to catch.

## The denominator: what counts as a swing

Two filters are in use, and they do not cover the same seasons.

| filter | how | works for |
|---|---|---|
| description-based | the `_SWING` set above | every season |
| bat-tracking | `bat_speed` is non-null | bat-tracking seasons only |

The second is what every measurement in this note used, because it is exact: in
2025 `bat_speed` is populated on 330,146 of 711,897 pitches, **46.4%**, which is
precisely the swings. It is also unavailable for older seasons —
see [swing columns](../../measurement/swing-columns.md).

## Reliability

**Measured**, 2025, odd-numbered swings against even, minimum 150 per half:

| | |
|---|---|
| split-half r | **+0.852** |
| Spearman-Brown | **+0.920** |

That is high, and it is the reason contact rate is usable as a *positive
control* when testing whether some other hitter property carries signal. In the
velocity-gap work it was the control that proved the design had power while the
gap itself came back at ~0.

## What consumes it

Nothing gates a tag on it directly. The project's bat-to-ball tags —
`rarely strikes out` and `high-K` — gate on **strikeout rate**, which
`hitter_traits.py` notes "correlates −0.88 with contact rate — this is a contact
axis, not an approach one." The power–contact `spectrum` survives as a
continuous 0–100 field but no longer produces tags; see "Spectrum was removed"
in [Decisions](../../../docs/DECISIONS.md).

So contact reaches the dashboard only through a proxy, and the proxy's
justification is a measured correlation recorded in a code comment rather than
in [Decisions](../../../docs/DECISIONS.md).

## Traps

- **It conditions on the swing.** It cannot tell you anything about a hitter who
  does not swing, and it is not comparable across hitters with very different
  swing rates without saying so.
- **It is an outcome, not an approach.** See
  [contact](../../knowledge/hitting/contact.md).
- **Unconditioned it is worth nothing** — +0.002 against value across 387
  hitters, +0.21/+0.23/+0.13 within bat-speed terciles.
  [Conditioning](../../method/conditioning.md).

## Open questions

- Which convention should win, and should `talent.py` change or should
  [Decisions](../../../docs/DECISIONS.md) record two named rates? This belongs
  in [TODO](../../../docs/TODO.md) § 2, documentation that contradicts
  implementation.
- Is `missed_bunt` a whiff? It is one in `talent.py` and unaddressed in the
  stated convention.
- At what swing count does the split-half figure stop improving? Measured only
  at the 150 floor.
- Does the −0.88 K-rate correlation hold per season, or was it measured once?

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
