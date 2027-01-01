---
type: metric
confidence: measured
updated: 2026-12-13
tags:
  - metric/borrowed
  - metric/pitching
depends_on:
  - "[[reference/measurement/velocity-columns]]"
implemented_in:
  - "[[baseball_construction/modules/pitch_aggregates.py]]"
  - "[[baseball_construction/modules/pitcher_traits.py]]"
review: ready-for-human
review_date: 2026-12-13
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Fastball velocity

A pitcher's average fastball speed in mph, and the basis of `elite velo`,
`plus velo` and `soft tosser`. It operationalises
[velocity](../../knowledge/pitching/velocity.md).

```python
_FASTBALLS: frozenset[str] = frozenset({"FF", "SI", "FT"})
_is_fb = df["pitch_type"].isin(_FASTBALLS) & _rs.notna()
df["_fb_velo"] = _rs.where(_is_fb)
```

Two decisions are built into those three lines, and both move rankings more
than they look like they would.

## It is computed here because Savant's column is a percentile

`pitch_aggregates.py` says so outright: *"the Savant `fb_velocity` column is a
percentile rank, so `elite velo` / `soft tosser` had no honest unit to gate
on."*

**This is the third instance of the same trap** in the project, after
`chase_percent` ([chase rate](chase-rate.md)) and the leaderboard columns
generally. A Savant column whose name reads like a rate is often a 1–100 rank,
and a tag gated on it inherits a ranking rather than a measurement. The fix
each time has been to compute the real unit in-project, and each time it was
the right call.

The tag then gates on `avg_velo_pct`, a percentile — but one computed **from
the honest mph**, within an era pool. A percentile of a measurement is fine; a
percentile of someone else's percentile is not.

## Cutters are excluded on purpose

The module's own comment: cutters *"run several mph below a pitcher's true
fastball and would drag the average for anyone who throws one."*

That choice is larger than it sounds. **Measured** on `statcast_2025.parquet`,
544 pitchers with 150+ fastballs and 300+ pitches, fastball mean against the
mean over all measured release speeds:

| | |
|---|---|
| corr(fastball-only, all-pitch average) | +0.8919 |
| mean difference | +4.65 mph |
| **mean absolute rank change** | **57.5 of 544** |
| max rank change | 285 |

Averaging over everything a pitcher throws would move the typical pitcher 57.5
places and someone 285. Adding cutters alone, leaving the rest of the fastball
set, moves ranks 34.3 places on average, so cutters are only part of that
distance; the rest is every other pitch type. The fastball-only definition is
right — "velocity" in baseball means the fastball — but it is a definition, not
a reading, and nothing downstream records that it was chosen.

## It uses release speed, not effective speed

`_fb_velo` reads `release_speed`. The alternative, `effective_speed`, folds in
how far forward the pitcher released — and correlates +0.9573 with it across
the same 544 pitchers while **moving the typical one 36 rank places and the
extreme one 201** ([velocity columns](../../measurement/velocity-columns.md)).

So a pitcher who releases at 7.6 ft and reaches hitters like a 95.8 mph arm is
tagged on his 93.5 (his means over 215 fastballs, the largest rank move among
the 544). Whether that is wrong depends on what the tag is for: a
scouting claim about the arm, or a claim about what the hitter faces. The
project has not stated which, and the choice is invisible at the dashboard.

## What velocity is worth

**Measured** on `statcast_2025.parquet`, 544 pitchers with 150+ fastballs and
300+ pitches, league fit of all-pitch swinging-strike rate on fastball
velocity:

```
swstr_rate = 0.00429 × fb_velo − 0.28283      r = +0.398,  R² = 0.158
```

**One mph buys 0.43 points of swinging-strike rate, and velocity explains 16%
of it.** That is a real effect and a small one, and it is the fit the project
residualises against in
[whiffs above velocity](../ours/whiffs-above-velocity.md).

Nearby predictors, for scale, same 544 pitchers: effective speed +0.411,
extension +0.156, arm angle +0.101. Extension survives controlling for radar
velocity almost intact (+0.156 → +0.154) but not for effective speed (+0.031;
see [extension](../../knowledge/pitching/extension.md)): what it adds to the
radar reading is the perceived speed it buys.

## Reliability

Essentially perfect: **+0.996** at 25 fastballs per half, `k ≈ 0.1`
(**measured** on `statcast_2025.parquet`, each pitcher's fastballs alternated
in the order thrown, 709 pitchers with speed and extension recorded). Velocity
is the cheapest thing to know about a pitcher in this entire dataset, and the
gate that rests on it — a percentile within an era pool — is as solid as any
gate in the project.

## Traps

- **"Velocity" without a pitch-type qualifier is ambiguous** and the two
  readings disagree by 4.65 mph and 57.5 rank places on average (544 pitchers).
- **`FT` is in the fastball set.** Statcast retired the two-seam code years
  ago in favour of `SI`; keeping it is harmless for recent seasons and matters
  for old ones.
- **A season mean hides in-season decline.** Not measured here.
- **The era pool is doing work.** `avg_velo_pct` ranks within era, so a 95 mph
  fastball is a different percentile in 2015 and 2025. That is correct and it
  means the tag is not comparable across eras even though the mph is.

## Open questions

- Should the tag use `effective_speed`? The whiff correlation slightly favours
  it (+0.411 vs +0.398) and the rank differences are large.
- What does velocity predict out of sample, as opposed to within season? It is
  measured almost perfectly, which by the
  [reliability](../../method/reliability.md) argument makes it a strong
  forecasting candidate even at r = 0.398 against contemporaneous whiffs.
- Does the fastball-only rule misread the modern pitcher who throws a cutter as
  his primary?

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
