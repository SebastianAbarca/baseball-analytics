---
type: metric
confidence: measured
updated: 2026-12-29
tags:
  - metric/borrowed
  - metric/pitching
depends_on:
  - "[[reference/measurement/release-columns]]"
implemented_in:
  - "[[baseball_construction/modules/pitcher_traits.py]]"
  - "[[baseball_construction/modules/reliability.py]]"
review: ready-for-human
review_date: 2026-12-13
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Arm angle

A pitcher's mean `arm_angle` in degrees, and the basis of `submarine`,
`sidearm` and `over-the-top`. It operationalises
[release point](../../knowledge/pitching/release-point.md). The fourth
delivery-geometry gate, `wide release`, is not an angle at all and is
documented below because it is the other half of the slot.

```python
per = sc.groupby(["pitcher", "p_throws"]).agg(
    n_pitches=("release_extension", "count"),
    arm_angle=("arm_angle", "mean"),
    ...
per = per[(per["n_pitches"] >= MIN_MECHANICS_PITCHES)
          & per["extension"].notna()].copy()
```

That is `load_league_mechanics` (`pitcher_traits.py:105-114`), which the
portrait calls once per season on the league frame
(`team_portrait.py:3980`) and caches as `mechanics_league_{season}.parquet`
(`pitcher_traits.py:90`).

## It is a mean over every pitch type, qualified on extension

Unlike [fastball velocity](fastball-velocity.md), the slot is averaged over
**everything the pitcher throws** — the frame is grouped by pitcher and hand
with no pitch-type filter. The pool floor is
`MIN_MECHANICS_PITCHES = 150` (`pitcher_traits.py:47`), but the count it
compares against is `n_pitches`, the non-null **`release_extension`** readings,
not the angle readings. The angle mean skips its own nulls.

Qualifying on extension is deliberate. The comment at `pitcher_traits.py:51-54`
records that Statcast supplies `arm_angle` only from 2020, and that the pool
used to drop any pitcher without one, leaving 2015–19 with no mechanics pool at
all. Pitchers now qualify on release data, and the slot tags are simply blank
where the angle is missing.

Whether averaging over the whole arsenal moves the slot ranking the way it
moves the velocity ranking has not been measured.

## The slot tags gate on degrees, not on the percentile

```python
SUBMARINE_MAX_ANGLE    = 10.0   # below → submarine (angle can be negative)
SIDEARM_MAX_ANGLE      = 25.0   # 10–25° → sidearm (bottom ~15%)
OVER_THE_TOP_MIN_ANGLE = 55.0   # ≥ 55° → over-the-top (top ~5%)
```

Constants at `pitcher_traits.py:65-67`, applied at `:158-166` in this order:
`if a < SUBMARINE_MAX_ANGLE`, then `elif a < SIDEARM_MAX_ANGLE`, then
`elif a >= OVER_THE_TOP_MIN_ANGLE`. Because the branches are exclusive and
ordered, `sidearm` means 10° ≤ angle < 25° even though its constant names only
the upper edge, and a negative angle is `submarine`. No branch fires without a
non-null angle (`:156`).

The pool also computes a percentile, `arm_angle_pct`, ranked across both
hands together (`:117`), and publishes it as a metric contract labelled
*"higher arm slot"* (`metric_contracts.py:207-208`). The trait carries it as
its `pct` field (`:157`). **No branch compares it to anything.** The gate is in
degrees, and a dashboard showing "95th pct" beside `over-the-top` is showing a
description, not the threshold.

**Measured** on `statcast_2025.parquet`, 544 pitchers with 150+ `FF`/`SI`/`FT`
fastballs with recorded release speed and 300+ total pitches, mechanics means
over all their pitches as the pool computes them; ranked against the 679
season pitchers with 150+ non-null extensions, and separately against the 544
alone (measured by `extension-release_measure.py`):

| tag | gate | fires, season pool | fires, 544-only pool |
|---|---|---|---|
| `submarine` | < 10° | 11 / 544 (2.02%) | 11 / 544 (2.02%) |
| `sidearm` | 10° to < 25° | 59 / 544 (10.85%) | 59 / 544 (10.85%) |
| `over-the-top` | ≥ 55° | 33 / 544 (6.07%) | 33 / 544 (6.07%) |
| `wide release` | width ≥ 90th pct within hand | 51 / 544 (9.38%) | 56 / 544 (10.29%) |

**The slot counts do not move when the pool does, and the width count does.**
That is the whole difference between a gate in units and a gate in ranks: who
else qualified changes a percentile and cannot change a degree.

The thresholds were set from a 2023 distribution of 684 pitchers, according to
the comment at `pitcher_traits.py:58-63`, and the evidence strings still call
`sidearm` the *"bottom ~15% of slots"* and `over-the-top` the *"top ~5%"*
(`:163`, `:166`). Those shares were not re-derived for 2025; the 544 above are
the only local check, and they are a cohort, not the 2023 pool.

## The middle is not a tag, and it reports as absent

**Between 25° and 55° nothing fires.** There is no three-quarters tag, and the
comment at `pitcher_traits.py:63` says so on purpose: the broad middle is a
normal slot. The same comment calls that middle *"~25°–52°"*, three degrees
short of the actual gate — a pitcher at 53° is not `over-the-top`, whatever a
scout would call the delivery.

At the dashboard the gap is visible only as a family state. The portrait folds
the three slot tags into one family, `arm slot` (`team_portrait.py:2882`), and
`_family_state` (`:2959-2971`) reports it as:

| | family state |
|---|---|
| one of the three fired | `present` |
| angle recorded, none fired | `absent` |
| no angle in the pool row | `missing_data` (`:3031-3033`) |
| no pool row at all | `insufficient_sample` (`:3028-3030`) |

So `absent` here carries a claim — the season mean sits in [25°, 55°) — and
`missing_data` carries none. A pre-2020 pitcher and a three-quarters pitcher
both show no slot tag, and only the family state tells them apart.

## It describes the delivery; it does not grade it

**Measured** on `statcast_2025.parquet`, the same 544 pitchers, pitcher means
over measured fastballs (measured by `extension-release_measure.py`):

| arm angle against | r |
|---|---|
| mean release height, `release_pos_z` | **+0.818** |
| absolute mean release width, `release_pos_x` | −0.578 |
| all-pitch swinging-strike rate, raw | +0.101 |
| all-pitch swinging-strike rate, holding mean fastball speed | **+0.005** |

The angle is mostly release height, and partly the inverse of release width.
It also tracks ride: four-seam induced vertical break correlates +0.733 with
angle across the 463 of those pitchers with 100+ measured four-seamers
(210,546 complete four-seamers).

What it does not carry is whiffs. The raw +0.101 — also printed in
[fastball velocity](fastball-velocity.md) — falls to +0.005 once fastball speed
is held fixed: whatever the slot is associated with runs through how hard the
pitcher throws. That fits what the tags claim. None of the three evidence
strings says anything about outcomes (`pitcher_traits.py:160`, `:163`,
`:166`), unlike `deep extension`, whose string says *"perceived velo plays
up"* (`:173`). **A slot tag says where the ball comes from, not whether it
works.** These are one-season conditional associations, not effects.

## Wide release is a percentile of width, not an angle

`wide release` sits in the same pool, the same function and the same
ungated list, and it answers a geometric question next to the slot: how far
off centre the ball is let go. It does **not** read `arm_angle`.

```python
per["rel_x_abs"] = per["rel_x"].abs()
per["rel_x_abs_pct"] = (
    per.groupby("p_throws")["rel_x_abs"].rank(pct=True) * 100.0
)
```

The signed mean `release_pos_x` is made absolute (`pitcher_traits.py:115`),
ranked **within throwing hand** (`:120-122`), and the tag fires at
`WIDE_RELEASE_PCT = 90.0` or above (`:71`, `:179-183`). Ranking within hand is
needed because the column is signed: left-handers average +2.0810 ft over
192,908 pitches and right-handers −1.8782 ft over 516,432 (**measured** on
`statcast_2025.parquet`, all non-null regular-season pitches;
[release columns](../../measurement/release-columns.md) has the column).

Its evidence string ends *"cross-fire angle"* (`:183`). That is a scouting
gloss: nothing in the gate is an angle. Width and slot are related — −0.578
across the 544 — and not the same thing, so a pitcher can be `wide release`
from any slot. And because it is a rank, its firing rate depends on the pool:
51 of the 544 against the 679-pitcher season pool, 56 against the 544 alone.

## Reliability

**Measured** on `statcast_2025.parquet`, each pitcher's measured fastballs
(`FF`/`SI`/`FT` with recorded release speed and a tracked angle) alternated
into two halves in the order thrown (game date, game, at-bat, pitch number),
pitcher means correlated at a fixed count per half (measured by
`extension-release_measure.py`):

| per half | pitchers | arm angle r | Spearman–Brown |
|---|---|---|---|
| 25 | 709 | +0.998 | 0.999 |
| 50 | 620 | +0.999 | 1.000 |
| 150 | 400 | +1.000 | 1.000 |

Adjusted release X — right-handers multiplied by −1 — is the same on the same
pitchers: +0.999 at 25 per half, +1.000 at 50 and at 150. The
[velocity columns](../../measurement/velocity-columns.md) note puts arm
angle's `k`, the observations needed for r = 0.5, at 0.04, 0.03 and 0.05
fastballs at 25, 50 and 150 per half, solved from the unrounded r on the same
709, 620 and 400 pitchers.

Two consequences. The 150-pitch pool floor is not a reliability floor for the
slot; it is far more than the angle needs. And the gate exemption is honest:
all four tags are in `UNGATED_TAGS` with the reason
*"release geometry; the mechanics pool requires 150 pitches"*
(`reliability.py:179`, `:191-192`), so `filter_traits`
(`pitcher_traits.py:859`) passes them, since a tag absent from `TAG_EVIDENCE`
returns `True` (`reliability.py:275-281`).

The reliability above is on fastballs; the tag averages every pitch type. The
all-pitch angle was not split.

## Traps

- **The per-pitch angle is not a fixed property of the delivery.**
  **Measured** on `statcast_2025.parquet`, 873 pitchers with 2+ tracked angles
  (708,271 pitches): within-pitcher SD has a median of 3.455° and a maximum of
  22.780°, and no pitcher has SD 0. Across the 20,837 pitcher-games with a
  tracked angle, the median game has 18 distinct readings. The season
  mean is near-perfectly reliable; any one pitch's angle is not the pitcher's
  slot.
- **The middle is a gap, not a category.** 25° to 55° fires nothing, and
  52°–55° is untagged despite the code comment's "~25°–52°". A delivery a
  scout calls over-the-top can sit there.
- **Handedness is treated two ways.** The slot gate and `arm_angle_pct` pool
  both hands in degrees; `wide release` ranks within hand. Whether the angle
  reads the same for left- and right-handers has not been measured here. The
  pool keys on `(pitcher, p_throws)` and the tag uses the first matching row
  (`pitcher_traits.py:759-763`), so a pitcher who threw with both arms would
  be tagged on one; in 2025 there is one hand per pitcher.
- **A percentile sits beside a degree gate.** `arm_angle_pct` is computed and
  published but gates nothing; reading it as the threshold misreads the tag.
- **Before 2020 there is no angle.** The code comment says so
  (`pitcher_traits.py:51-54`), and the local 2015–2026 files agree: none
  before 2020, 75.1% of 2020 pitches, 96.5–99.5% from 2021
  (`arm_angle_seasons.py`, 29 December 2026).
  Any multi-season slot claim hits a hard start, and the family reports
  `missing_data`.

## Open questions

- Should the slot be averaged over fastballs only, as velocity is? The pool's
  all-pitch mean and the fastball mean measured here have not been compared
  pitcher by pitcher.
- Do the 2023-calibrated thresholds still cut where their evidence strings
  say, at roughly the bottom 15% and top 5% of the season pool?
- Should `wide release` rank against a pool fixed by something other than
  whatever the season ingest happened to contain, given that it moves from 51
  to 56 of the same 544 when the pool changes?
- Does the slot earn whiffs anywhere velocity does not reach — on a particular
  pitch type, or against same-hand hitters? The all-pitch partial says not in
  aggregate; nothing narrower has been run.

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
