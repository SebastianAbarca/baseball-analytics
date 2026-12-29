---
type: knowledge
confidence: measured
updated: 2026-12-05
tags:
  - knowledge/pitching
depends_on:
  - "[[reference/metrics/borrowed/release-extension]]"
review: ready-for-human
review_date: 2026-12-05
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Extension

How far in front of the rubber the pitcher lets go of the ball. A pitcher who
strides long and releases late shortens the distance the pitch has to travel,
so the hitter gets less time to see it than the radar reading implies. It is
the second note in [pitching](README.md), and it reads entirely against the
first: [velocity](velocity.md).

Measured with [release extension](../../metrics/borrowed/release-extension.md);
the column is `release_extension`, in feet, set out in
[release columns](../../measurement/release-columns.md). **Measured** on
`statcast_2025.parquet`, 709,248 regular-season pitches with a value: it runs
from 2.80 to 9.60 ft with a median of 6.40.

Every figure below that is not linked to another note was measured by
`extension-release_measure.py`.

## It is as knowable as velocity

**Measured** on `statcast_2025.parquet`, each pitcher's pitches alternated
into two halves in the order they were thrown (game date, game, at-bat, pitch
number), capped at the stated count per half, the convention in
[reliability](../../method/reliability.md). Fastballs are `FF`, `SI` and `FT`
with a recorded release speed and extension; Pearson r between the two
halves' pitcher means:

| per half | pitchers | extension, fastballs | release speed, same fastballs | swinging-strike rate, same fastballs |
|---|---|---|---|---|
| 25 | 709 | **+0.997** | +0.996 | +0.233 |
| 50 | 620 | +0.999 | +0.998 | +0.328 |
| 150 | 400 | +1.000 | +0.999 | +0.610 |

Over all pitch types instead of fastballs, extension splits at +0.997, +0.998
and +0.999 on 782, 726 and 572 pitchers. Its `k` — the pitches needed for
r = 0.5 — is 0.07 on fastballs, against 0.10 for velocity
([velocity columns](../../measurement/velocity-columns.md)).

**A pitcher's extension is known after a pitch or two**, exactly as his
velocity is, while the swinging-strike rate on the same fastballs needs 82 to
102 pitches to reach r = 0.5. Whatever extension is worth, the uncertainty in
a pitcher's value comes from the outcome side, never from this column.

## It is nearly independent of the rest of the delivery

**Measured** on `statcast_2025.parquet`, 544 pitchers with 150+ fastballs
(`FF`/`SI`/`FT` with recorded release speed) and 300+ total pitches, pitcher
mean fastball extension against the other fastball means:

| extension against | r |
|---|---|
| release speed | +0.036 |
| release height (`release_pos_z`) | −0.090 |
| arm angle | +0.052 |

Long extension is not a hard thrower's trait, a tall release, or a slot. It
is close to a separate axis of the pitcher. That is why it can move a
velocity ranking at all: if it tracked velocity, adding it would only stretch
the scale. Height and slot belong to
[release point](release-point.md), where they are strongly tied to each other;
extension is the one release coordinate that is not.

## Its whole measurable effect runs through perceived speed

The mechanism the folk model claims is simple: a foot closer means a faster
pitch as the hitter sees it. Statcast carries that as `effective_speed`, and
the gap between it and the radar reading is the extension effect in mph.

**Measured** on the same 544 pitchers, 317,140 fastballs with both speeds:
**each foot of mean extension is +1.69 mph of effective-minus-release gap**,
r = +0.970. At the pitch level the same gap correlates +0.869 with extension
([velocity columns](../../measurement/velocity-columns.md)); averaged within
pitcher it is almost a deterministic function of it. Across the 544 the
pitcher-mean gap runs from 1.80 mph below the radar reading to 2.42 above
([velocity](velocity.md)), and extension is nearly all of that spread.

Then the question is whether extension does anything to hitters beyond that.
Same 544 pitchers, Pearson and partial Pearson, with extension as the
pitcher's mean over measured fastballs:

| outcome | raw r | holding release speed | holding effective speed |
|---|---|---|---|
| swinging strikes, all pitches (660,351) | +0.156 | **+0.154** | **+0.031** |
| fastball whiffs per swing | +0.158 | +0.155 | +0.063 |
| fastball called strikes per pitch (317,244) | −0.058 | −0.049 | +0.043 |

Whiffs include foul tips, per the canonical `WHIFF_EVENTS`
(`pitch_aggregates.py:53–56`).

**Held at the radar reading, extension keeps almost all its association with
swinging strikes. Held at the perceived speed, it keeps almost none.** The
+0.154 that [velocity](velocity.md) and
[whiffs above velocity](../../metrics/ours/whiffs-above-velocity.md) report as
an independent contribution is independent of release speed, not of the speed
the hitter faces. Fastball whiffs per swing tell the same story at smaller
scale, and called strikes do not move with extension under any control.

This is [conditioning](../../method/conditioning.md) where the choice of
covariate *is* the finding. Condition on the wrong speed and extension looks
like a second skill; condition on the right one and it looks like velocity
measured from a different starting line.

## What that does and does not establish

It establishes that, across pitchers in 2025, extension's association with
missing bats is almost entirely shared with effective speed. A pitcher with
long extension and a modest radar reading misses bats about like a pitcher
whose radar reads what his effective speed reads.

It does not establish a causal pathway, for three reasons:

- **Effective speed contains extension.** Holding it fixed is holding fixed a
  quantity built partly from the predictor, so the shrinkage from +0.154 to
  +0.031 is what a pure perceived-speed mechanism would produce and also,
  partly, a property of the arithmetic. The comparison is consistent with the
  mechanism; it cannot isolate it.
- **One season, cross-sectional.** Pitchers who extend further differ from
  those who do not in ways not measured here. Nothing says what happens when
  one pitcher adds six inches of stride.
- **Small effects either way.** A raw r of +0.156 leaves almost all of the
  variance in swinging strikes to something else. The argument is about where
  a small effect lives, not about a large one.

The predictive version of the same comparison is the question
[radar or perceived velocity](../../questions/radar-or-perceived-velocity.md):
first-half effective speed forecasts second-half all-pitch swinging strikes at
+0.407 against +0.390 for release speed, on 474 matched pitchers — a
difference of +0.017.

## Two tags rank it; no module reads the speed it buys

`deep extension` and `short extension` fire on a pitcher's extension
percentile within the season's mechanics pool; the gate and its pool are in
[release extension](../../metrics/borrowed/release-extension.md). Among the
544 pitchers, ranked against the 679 season pitchers with 150+ non-null
extensions, `deep extension` fires for **59 (10.85%)** and `short extension`
for **52 (9.56%)**.

The tag's own text makes the claim this note measures. `deep extension` is
explained to the reader as *"perceived velo plays up"*, `short extension` as
*"ball travels farther to the plate"* (`pitcher_traits.py:171–177`). Both
statements are right, and nothing follows from them: no
`.py` file under `baseball_construction/` reads `effective_speed`. Velocity
tags gate on the radar reading
([fastball velocity](../../metrics/borrowed/fastball-velocity.md)), so a
deep-extension pitcher's velocity tag is ranked on a number that understates
what the hitter faces, and the tag that notices says so only in words.

## Traps

- **The tag and the measurement average different pitches.** The mechanics
  pool takes each pitcher's mean extension over **all** pitch types
  (`pitcher_traits.py:102–111`); every relationship above uses the mean over
  fastballs. Both are reliable; how far apart the two rankings are has not
  been measured.
- **Extension is not a correction to ignore because it averages out.** The
  league-mean gap is +0.145 mph and a single pitcher's is up to 2.42
  ([velocity columns](../../measurement/velocity-columns.md)). Ignorable in
  aggregate, worth 201 rank places to one pitcher.
- **"Independent of velocity" is a statement about release speed.**
  [Velocity](velocity.md) reads the +0.154 partial as extension contributing
  to whiffs on its own. Held at effective speed it is +0.031.
- **Not a whiff tag, and not a skill claim.** `deep extension` is filed as a
  mechanics attribute (`pitcher_traits.py:171`); it describes a delivery, and
  the evidence above says its value is already counted by effective speed.

## Open questions

- Should the velocity tags rank `effective_speed` instead of
  `release_speed`? It would make `deep extension` redundant as a value signal
  and leave it as a description. The forecasting edge is +0.017 on 474
  pitchers — see
  [radar or perceived velocity](../../questions/radar-or-perceived-velocity.md).
- Does fastball-only extension rank pitchers differently from the all-pitch
  mean the tags use?
- Is extension a skill a pitcher can add, or a consequence of build? It is
  stable within a season (+0.997 at 25 per half); only multi-season data,
  ideally with height, could say whether it moves.
- Does extension matter more on some pitch types than others? Everything here
  is measured on fastballs.

## Concepts this should link to, not yet written

deception · pitcher build

Written since: [missing bats](missing-bats.md)

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
