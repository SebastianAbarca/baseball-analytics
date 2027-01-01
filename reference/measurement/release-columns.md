---
type: measurement
confidence: measured
updated: 2026-12-29
tags:
  - measurement/statcast
  - measurement/pitching
review: ready-for-human
review_date: 2026-12-05
reviewed_by: gpt-6.2-sol
human_read: false
---

# Release columns

Three coordinates locate the ball as it leaves the hand. The arm angle gives
the release slot. These are the measurements behind
[release point](../knowledge/pitching/release-point.md) and
[extension](../knowledge/pitching/extension.md). Five fields, on essentially
every pitch, and two describe the same distance from different origins.

**Measured** on `statcast_2025.parquet`, 711,897 regular-season pitches
(`game_type == 'R'`, the two Tokyo Series games absent), by
`extension-release_measure.py`. Each field's distribution uses its own
non-null values.

| column | what it is | unit | non-null / 711,897 | min / median / max | class |
|---|---|---|---:|---:|---|
| `release_pos_x` | horizontal release position | ft | 709,340 (99.64%) | −5.14 / −1.55 / +4.67 | **recorded** |
| `release_pos_y` | release distance from the plate | ft | 709,340 (99.64%) | 50.88 / 54.06 / 57.72 | **recorded**, or derived from extension upstream — not knowable here |
| `release_pos_z` | release height | ft | 709,340 (99.64%) | 1.03 / 5.82 / 8.25 | **recorded** |
| `release_extension` | how far forward of the rubber the ball was let go | ft | 709,248 (99.63%) | 2.80 / 6.40 / 9.60 | **recorded**, or derived from Y upstream — not knowable here |
| `arm_angle` | the release slot | degrees | 708,271 (99.49%) | −67.4 / +38.4 / +87.1 | delivered per pitch; measured or modelled upstream is not knowable here |

What extension does to the speed a hitter sees is in
[velocity columns](velocity-columns.md), and how the project turns it into
a number is [release extension](../metrics/borrowed/release-extension.md).
This note gives its relation to Y, which is the part no other note covers.

## Y is nearly sixty and a half feet minus extension

`release_pos_y` is distance from the plate; `release_extension` is distance
from the rubber, which stands 60.5 ft from the plate. The two are near-exact
complements:

| `release_pos_y` against `60.5 − release_extension` | |
|---|---:|
| rows with both | 709,245 |
| exactly equal at stored precision | 71,221 |
| within 0.05 ft | 709,241 |
| maximum absolute difference | 0.06 ft |
| rows with Y only | 95 |
| rows with extension only | 3 |

**Measured** on `statcast_2025.parquet`, 711,897 regular-season pitches.

All but four rows agree within 0.05 ft, and the largest disagreement is
0.06 ft, under an inch. **The file cannot tell whether Statcast computes one
field from the other or rounds one shared measurement twice.** Both fields
measure the same distance along the mound-to-plate line from different
origins. A model that uses both counts the same quantity twice.

The project uses Y as the source when the column exists, and falls back to
the complement only when it does not
([`spin_efficiency.py:177–180`](../../baseball_construction/modules/spin_efficiency.py#L177)):

```python
if "release_pos_y" in df.columns:
    release_y = df["release_pos_y"]
elif "release_extension" in df.columns:
    release_y = 60.5 - df["release_extension"]
```

The fallback is per column, not per row. A row whose Y is null is filled with
a constant 54.0 ft on the next line
([`spin_efficiency.py:183`](../../baseball_construction/modules/spin_efficiency.py#L183)),
even when extension is present — so the 3 extension-only rows get 54.0 rather
than their own release distance. Harmless at that count; worth knowing if the
same pattern is copied to a season where Y is sparser.

Y also feeds the per-pitch-type trajectory means in
[`pitch_aggregates.py:1478–1479`](../../baseball_construction/modules/pitch_aggregates.py#L1478)
and
[`pitch_aggregates.py:1580`](../../baseball_construction/modules/pitch_aggregates.py#L1580).
The mechanics pool does not read it: it reads extension, X, Z and the angle
([`pitcher_traits.py:102–110`](../../baseball_construction/modules/pitcher_traits.py#L102)).

## X changes sign with the throwing hand

| `release_pos_x` | mean | non-null pitches |
|---|---:|---:|
| left-handers | **+2.0810 ft** | 192,908 |
| right-handers | **−1.8782 ft** | 516,432 |

**Measured** on `statcast_2025.parquet`, 711,897 regular-season pitches.

Positive is the side a left-hander releases on. The two hands sit on opposite
sides of zero, so the all-pitch median of −1.55 ft is mostly a statement that
right-handers threw 516,432 of the 709,340 pitches with an X. **A raw X means
nothing until it is read with `p_throws`**: −1.9 ft is a typical right-hander
and nothing like a typical left-hander.

The `wide release` tag takes the
absolute value of each pitcher's mean X and ranks it **within handedness**
([`pitcher_traits.py:115`](../../baseball_construction/modules/pitcher_traits.py#L115),
[`pitcher_traits.py:119–122`](../../baseball_construction/modules/pitcher_traits.py#L119)).
The reliability rows below go the other way and flip right-handers' sign,
which puts both hands on one axis with arm side positive.

Release height, `release_pos_z`, has no sign problem. It is pooled per pitcher
([`pitcher_traits.py:110`](../../baseball_construction/modules/pitcher_traits.py#L110))
and gates no tag.

## The arm angle is a per-pitch reading, and it moves

`arm_angle` is not a per-pitcher slot stamped on every row. It changes pitch
to pitch, and within a single game:

| | min | median | mean | max |
|---|---:|---:|---:|---:|
| within-pitcher SD, 873 pitchers with 2+ tracked angles | 0.737° | 3.455° | 3.804° | 22.780° |
| distinct angles per pitcher-game, 20,837 games with 1+ tracked pitch | 1 | 18 | — | 93 |
| distinct angles per pitcher-game, 20,771 games with 2+ tracked pitches | 1 | 18 | — | 93 |

**Measured** on `statcast_2025.parquet`, the 708,271 regular-season pitches
with an angle (708,205 for the 2+ games). No pitcher has an SD of zero. Of
the 20,837 pitcher-games, 68 show a single value; of the 20,771 with at least
two tracked pitches, only two do.

The typical pitcher's release slot has a pitch-to-pitch standard deviation of
about 3.5°. A season mean averages those individual readings.

**What the file cannot say is how the angle was produced.** It arrives as a
per-pitch number with no provenance field. It could be a direct reading of
the arm or a value modelled from the release and the body; nothing on disk
distinguishes the two, and this note does not assert which. It is not simply
release height restated — pitcher-mean angle and release Z correlate
**+0.818**, and angle and absolute mean X **−0.578** (**measured** on the 544
pitchers with 150+ fastballs and 300+ pitches, their fastballs) — but a
pitcher-mean correlation does not rule out a per-pitch function of X and Z.
[Velocity columns](velocity-columns.md) lists it as recorded; read that as
"recorded upstream", with the upstream method unknown.

The project's gate is on the season mean in degrees, over every pitch type
the pitcher threw — see [arm angle](../metrics/borrowed/arm-angle.md).
`pitcher_traits.py:51` and `team_portrait.py:3033` both say Statcast supplies
the field only from 2020. **Measured** on the local 2015–2026 files by
`arm_angle_seasons.py` (29 December 2026): no pitch carries it before 2020,
75.1% do in 2020, and 96.5–99.5% from 2021.

## Release-measurement reliability

**Measured** on `statcast_2025.parquet`, each pitcher's fastballs (`FF`, `SI`,
`FT`) with a measured release speed and the field in question, alternated into
two halves **in the order thrown** (game date, game, at-bat, pitch number), at
matched sample sizes: 709 pitchers at 25 per half, 620 at 50, 400 at 150 —
the convention in [reliability](../method/reliability.md). Pearson r of
pitcher means:

| per half | release Z | adjusted release X | arm angle | extension |
|---|---:|---:|---:|---:|
| 25 | +0.9992 | +0.9990 | +0.9984 | +0.9974 |
| 50 | +0.9996 | +0.9996 | +0.9993 | +0.9986 |
| 150 | +0.9998 | +0.9998 | +0.9997 | +0.9995 |

Adjusted X multiplies right-handers by −1. Extension over all pitch types
instead of fastballs gives +0.9967, +0.9981 and +0.9993 (782, 726 and 572
pitchers).

**Every release column measured here is known from a couple of dozen
pitches.** The arm angle's 3.5° of pitch-to-pitch wander does not dent that,
because pitchers differ by far more: fastball-mean angle runs −61.32° to
+72.70° across the 544 pitchers in [velocity columns](velocity-columns.md),
where its `k` of 0.03–0.05 pitches is also given. The release point is
measured almost perfectly; what it is worth is a separate question, and
belongs to the knowledge notes.

## Traps

- **X is signed by hand.** A league mean, a league percentile or a
  correlation on raw `release_pos_x` mixes two populations on opposite sides
  of zero. Take the absolute value and rank within `p_throws`, or flip one
  hand, before comparing pitchers.
- **Per pitch, not per pitcher.** All five columns are per-pitch readings. A
  pitcher's slot, height or extension is an average, and the mechanics pool
  averages over every pitch type together
  ([`pitcher_traits.py:105–111`](../../baseball_construction/modules/pitcher_traits.py#L105)),
  while the reliability above is on fastballs. How far the angle differs by
  pitch type is not measured here.
- **Y and extension are one number.** Putting both in a model, or treating
  agreement between them as a cross-check, double-counts a single quantity.
  The rare row with one and not the other (95 Y-only, 3 extension-only) is the
  only place the second field adds anything.
- **A null Y becomes 54.0 ft**, not `60.5 − extension`, in the spin-efficiency
  path (`spin_efficiency.py:183`).
- **`arm_angle` goes negative and past 80°.** −67.4° to +87.1° per pitch; the
  submarine gate is "below 10°", not "below 0°".

## Open questions

- Is `arm_angle` a per-pitch function of `release_pos_x` and `release_pos_z`
  alone? A per-pitch fit on the two, by hand, would settle whether it carries
  any information beyond the release point. Not run.
- Does Statcast derive Y from extension, extension from Y, or both from a
  shared estimate? The 0.06 ft ceiling suggests one source rounded twice; the
  file does not say which way, or whether.
- How much does the slot differ between a pitcher's fastball and breaking
  ball? If it differs by pitch type, an all-pitch mean angle shifts with
  pitch mix, and the slot tags would partly track arsenal.

---

- [Reference index](../README.md) · [Home](../../HOME.md)
