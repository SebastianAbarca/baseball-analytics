---
type: knowledge
confidence: measured
updated: 2026-12-05
tags:
  - knowledge/pitching
depends_on:
  - "[[reference/metrics/borrowed/arm-angle]]"
  - "[[reference/metrics/borrowed/release-extension]]"
review: ready-for-human
review_date: 2026-12-05
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Release point

Where the ball leaves the hand: the arm slot (arm angle), how high the hand
is (release height) and how far off the rubber's centre line it is (release
width). The fourth coordinate, distance toward the plate, is
[extension](extension.md) and has its own note. Like
[velocity](velocity.md), the release point is something a pitcher *does*,
upstream of what happens to the ball.

Measured with [arm angle](../../metrics/borrowed/arm-angle.md) and
[release extension](../../metrics/borrowed/release-extension.md). The columns,
units and coverage are in
[release columns](../../measurement/release-columns.md).

## Three numbers, and mostly one

**Measured** on `statcast_2025.parquet`, 544 pitchers with 150+ fastballs
(`FF`/`SI`/`FT` with recorded release speed) and 300+ total pitches,
pitcher means over measured fastballs, width taken as the absolute value of
the mean `release_pos_x`:

| pitcher-mean comparison | r |
|---|---|
| arm angle vs release height | **+0.818** |
| arm angle vs release width | **−0.578** |

A higher slot is a higher hand and a narrower one; a lower slot is lower and
wider. Slot and height are close to the same fact told twice. Width is the
least redundant of the three.

Width has a sign problem the other two do not. `release_pos_x` is signed, and
positive is toward a left-hander's arm side: the mean is **+2.081 ft** over
192,908 left-handers' pitches and **−1.878 ft** over 516,432 right-handers'.
A pooled mean of signed X across both hands measures handedness, not width.

## Fixed per pitcher, though no two pitches share it

**Measured** on `statcast_2025.parquet`, measured fastballs, each pitcher's
pitches alternated into two halves **in the order thrown** (game date, game,
at-bat, pitch number), the first N in each half, Pearson r between the
halves' means. Width is signed X with right-handers multiplied by −1:

| per half | pitchers | arm angle | release height | release width | swinging-strike rate |
|---|---|---|---|---|---|
| 25 | 709 | **+0.9984** | +0.9992 | +0.9990 | +0.233 |
| 50 | 620 | +0.9993 | +0.9996 | +0.9996 | +0.328 |
| 150 | 400 | +0.9997 | +0.9998 | +0.9998 | +0.610 |

The swinging-strike column is the same pitchers' fastballs (those with a
recorded extension), for scale. Twenty-five fastballs fix a pitcher's slot;
they do not begin to fix whether those fastballs miss bats. This is the
[reliability](../../method/reliability.md) argument [velocity](velocity.md)
makes, and release geometry is if anything more extreme than velocity (+0.996
on the same 709).

The per-pitch reading is not fixed at all. **Measured** on the same file:
across 873 pitchers with 2+ tracked angles (708,271 pitches), the
within-pitcher standard deviation of arm angle has a median of **3.455°**, and
not one pitcher has a standard deviation of zero. Across 20,837 pitcher-games
with a tracked angle, the median number of **distinct** angle readings in a
game is **18** (maximum 93). The slot is a pitcher's mean, and a stable one;
any single pitch's angle is a draw around it.

## It shapes the fastball

**Measured** on `statcast_2025.parquet`, four-seam induced vertical break
(`12 × pfx_z`, inches) against the pitcher's mean geometry, on rows complete
for all three fields:

| comparison | 463 of the 544, 100+ measured `FF` (210,546 `FF`) | 499 season pitchers, 100+ measured `FF` (215,116 `FF`) |
|---|---|---|
| four-seam IVB vs arm angle | **+0.733** | +0.727 |
| four-seam IVB vs release height | +0.588 | +0.567 |

Higher slots throw four-seamers that carry more. And the slot predicts it
better than the height does, although the two are +0.818 with each other:
the movement tracks the angle of the arm more closely than the height of the
hand. This is the strongest thing the release point is measured to do.

## By itself it does not miss bats

**Measured** on `statcast_2025.parquet`, the 544 pitchers above, mean fastball
arm angle against all-pitch swinging-strike rate:

| | r |
|---|---|
| raw | +0.101 |
| holding mean fastball release speed fixed (partial r) | **+0.005** |

What little association there is, velocity carries. Once a pitcher's speed is
known, the slot adds nothing to a prediction of his whiff rate. This is
[conditioning](../../method/conditioning.md) working the opposite way from that
note's worked case: there a covariate hid a real effect; here it accounts for
an apparent one.

That does not make the slot worthless. The previous section says it decides
the shape of the fastball, and shape is where its value, if any, would show up.
So the release point is a **descriptive attribute that matters through the
pitch it makes, not a grade**. A slot is neither good nor bad; what it is worth
depends on what the pitcher throws from it.

## The tags describe; they do not grade

Four delivery-geometry tags read the release point: `over-the-top`,
`sidearm`, `submarine` and `wide release`. Two more, `deep extension` and
`short extension`, read [extension](extension.md). The gates are defined in
[arm angle](../../metrics/borrowed/arm-angle.md) and
[release extension](../../metrics/borrowed/release-extension.md) and are not
restated here. None of the six gates on a whiff measure.

**Measured** on `statcast_2025.parquet`, rates among the 544 pitchers,
mechanics means over all their pitches, ranked against the 679 locally
qualified season pitchers (150+ non-null extensions) and, as a sensitivity,
against the 544 alone:

| tag | 679-pitcher pool | 544-pitcher pool |
|---|---|---|
| `over-the-top` | 33/544 (6.07%) | 33/544 (6.07%) |
| `sidearm` | 59/544 (10.85%) | 59/544 (10.85%) |
| `submarine` | 11/544 (2.02%) | 11/544 (2.02%) |
| `wide release` | 51/544 (9.38%) | 56/544 (10.29%) |

The slot tags do not move with the pool because their gates are in degrees.
`wide release` moves because it is a percentile within throwing hand, so it
says where a pitcher sits among whoever else qualified, not how wide the
release is.

## Traps

- **One pitch's angle is not the slot.** A median 18 distinct readings per
  pitcher-game means a single reading can sit several degrees off the
  pitcher's mean. Read slot as a mean over pitches.
- **The tags use all pitches; the measurements here use fastballs.** The
  mechanics pool averages `arm_angle`, `release_pos_x` and `release_pos_z`
  over every pitch type (`pitcher_traits.py:105-111`), while every correlation
  in this note is on fastball means. Different pitch types may come from
  different readings; how far the two means differ has not been measured.
- **Width must be unsigned and ranked within hand.** The pool takes the
  absolute value of the signed mean (`pitcher_traits.py:115`) and ranks it
  within `p_throws` (`:120-122`). Anything that pools signed X across hands
  is measuring handedness.
- **Slot and height, and slot and ride, are not independent evidence.** At
  +0.818 and +0.733, `over-the-top` beside a high release or a carrying
  four-seamer is largely one fact counted twice.
- **Cross-sectional and one season.** These compare pitchers with different
  slots. They say nothing about what happens when one pitcher changes slot.

## Open questions

- **Does slot pay through shape?** Slot predicts four-seam ride at +0.733,
  and slot alone predicts nothing about whiffs once velocity is held. Whether
  ride *relative to what the slot predicts* misses bats is the natural next
  measurement, and it has not been run.
- **Does an unusual release point deceive?** The folk claim is that a rare
  slot or a wide release is harder to pick up, apart from the shape it gives
  the pitch. Nothing here measures that, and the +0.005 above is not evidence
  either way: it averages over all slots and does not test rarity. Whether
  pitches from one release point look alike to the hitter — tunnelling — is
  the province of `tunneling.py`, which this note has not examined.
- **What is the pitch-to-pitch variation?** A median within-pitcher standard
  deviation of 3.455° could be tracking noise, a different slot per pitch
  type, or fatigue within a game. The measurements do not separate them.
- **Does the slot hold across seasons?** Every figure here is 2025.

## Concepts this should link to, not yet written

Nothing outstanding. Written since: [movement](movement.md) ·
[spin rate](spin-rate.md) · [spin efficiency](spin-efficiency.md) ·
[tunnelling](tunneling.md) · [missing bats](missing-bats.md)

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
