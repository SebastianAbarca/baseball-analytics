---
type: measurement
confidence: measured
updated: 2026-12-13
tags:
  - measurement/savant
  - measurement/hitting
review: ready-for-human
review_date: 2026-12-13
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Bat-tracking leaderboard

Savant's season aggregate of the swing: a **second source** for the swings the
pitch-level feed carries in its [swing columns](swing-columns.md). The two
disagree on average bat speed, and that disagreement is why this note exists.

```
https://baseballsavant.mlb.com/leaderboard/bat-tracking
  ?seasonStart=2025&seasonEnd=2025&minSwings=100&type=batter&csv=true
```

Eighteen columns, 524 batters at 100+ swings in 2025. The leaderboard CSV is
not stored locally, so every Savant-side figure in this note comes from a pull
that cannot be re-run here; the pitch-file side can be. `dateStart` and
`dateEnd` narrow it, which is the only way to split a season from this source.

The CSV reports the swing population, swing measurements and outcomes.

| column | what it describes |
|---|---|
| `swings_competitive`, `percent_swings_competitive` | the population, and what share of swings it is |
| `avg_bat_speed`, `swing_length`, `hard_swing_rate` | the swing |
| `squared_up_per_bat_contact`, `squared_up_per_swing` | [squared-up rate](../metrics/borrowed/squared-up-rate.md) |
| `blast_per_bat_contact`, `blast_per_swing` | squared-up **and** fast, in one column |
| `contact`, `whiffs`, `whiff_per_swing` | bat-to-ball |
| `batted_ball_events`, `batted_ball_event_per_swing` | batted balls |
| `batter_run_value`, `swords` | outcome |

## Provenance: recorded, derived, adjudicated

The underlying swing measurements are **recorded** by the tracking system, the
same ones the [swing columns](swing-columns.md) carry per pitch. The
leaderboard's `avg_bat_speed`, `swing_length`, `hard_swing_rate` and the
per-swing and per-contact rates are **derived** upstream — Savant's arithmetic
on those records, not replicated here. What counts as a *competitive* swing is
**adjudicated**: Savant's own classifier decides, and the vault cannot see it.
`batter_run_value` and `swords` are derived upstream and undefined here (see
below).

## It measures a different population, and the gap is not constant

**Measured**, 524 batters on the Savant leaderboard (a source not stored
locally) matched to `statcast_2025.parquet`:

| parquet population | r | mean gap |
|---|---|---|
| all tracked swings | 0.9647 | **+2.25 mph** |
| excluding bunts | 0.9859 | +1.94 mph |

Savant keeps **89.9%** of the swings the parquet tracks. The dropped tenth is
the non-*competitive* swing — checked swings, emergency swings, bunts — and a
batter's gap correlates **+0.846** with the share Savant drops of his swings.

So the two numbers differ by population, not by calibration, and **the
difference re-ranks hitters** rather than shifting them together:

| | Savant | parquet | gap | Savant swings ÷ parquet tracked |
|---|---|---|---|---|
| Victor Scott II | 68.97 | 62.58 | **+6.39** | 658 / 784 = 84% |
| Jonatan Clase | 71.75 | 65.40 | +6.36 | 169 / 202 = 84% |
| David Hamilton | 70.51 | 64.93 | +5.57 | 281 / 327 = 86% |
| Michael A. Taylor | 72.35 | 67.17 | +5.18 | 549 / 638 = 86% |

Every one is a speed-and-contact hitter who bunts and checks often. A hitter who
never does either is barely moved.

At the top and bottom of the leaderboard, plus Judge and Soto, the swing
populations produce these speeds:

| | Savant | parquet | `percent_swings_competitive` |
|---|---|---|---|
| Giancarlo Stanton | **80.61** | 79.0 | 90.9% |
| Aaron Judge | 76.94 | 74.7 | 90.7% |
| Juan Soto | 73.59 | 70.9 | 89.9% |
| Luis Arráez | **62.54** | 60.4 | 90.7% |

Parquet speeds are the mean over every non-null bat speed in
`statcast_2025.parquet`: 495 swings for Stanton, 1,127 for Judge, 1,023 for
Soto and 1,169 for Arráez (the four hitters in the earlier table carry 784,
202, 327 and 638). Judge's parquet cell was blank in an earlier version; 74.7
is recovered from the pitch file, which puts his gap near +2.2 mph.

Savant's `percent_swings_competitive` uses Savant's count of all swings as its
denominator. The gap table divides Savant's swing count by the parquet's
tracked-swing count.

League (524 batters): min 62.54, p10 68.24, median 71.66, p90 74.64, max 80.61.

**Anything in this vault quoting a bat speed from the parquet is about two mph
below the published figure for that hitter, and more than that for the hitters
who check their swings.** The numbers are not wrong; they answer a different
question. State which population is meant.

This is another case of one name over two implementations here, and it has the
same shape as [`zone` 1–9](zone-columns.md): an upstream **derived verdict** —
someone else's classifier deciding what counts — that this project does not
replicate and cannot see.

## What splits reliably, and what does not

**Measured**, the two halves of 2025 as separate Savant pulls, 335 batters with
100+ competitive swings in each (leaderboard data not stored locally):

| | test-retest | Spearman-Brown |
|---|---|---|
| `avg_bat_speed` | +0.965 | +0.982 |
| `swing_length` | +0.956 | +0.978 |
| `hard_swing_rate` | +0.939 | +0.969 |
| `whiff_per_swing` | +0.798 | +0.888 |
| `blast_per_bat_contact` | +0.730 | +0.844 |
| `squared_up_per_swing` | +0.725 | +0.840 |
| `batted_ball_event_per_swing` | +0.721 | +0.838 |
| `squared_up_per_bat_contact` | +0.533 | +0.695 |
| `batter_run_value` | **+0.119** | +0.212 |

**Bat speed is the control that makes this table readable.** Its odd/even
split-half within the same season is +0.974 on `statcast_2025.parquet` (387
batters with 150+ tracked swings per half, uncapped, alternated in thrown
order; a re-run gives +0.970); across the two date halves it is
+0.965. A date split costs it **0.009**, so the design admits very little real
within-season change, and every other figure here can be read as reliability
rather than as drift.

Two consequences:

- **`batter_run_value` is barely a property of the hitter** at all — +0.119
  across half-seasons. Any correlation computed against it is severely
  attenuated: an observed r of 0.24 against a target this noisy is a floor, not
  an estimate. The 0.24 is a worked example, not a measurement and not tied to
  a sample; for scale, bat speed and blast rate reach +0.237 and +0.248 against
  `batter_run_value` in [squared-up
  rate](../metrics/borrowed/squared-up-rate.md) (whose complete-pair n is
  unverified).
- **The per-contact version of squared-up is the *less* reliable one** (+0.533
  against +0.725 per swing), because conditioning on contact strips out whiff
  avoidance, which is the reliable part. See
  [conditioning](../method/conditioning.md).

## Status in this project

**Not pulled.** Nothing reads this endpoint as of 16 November 2026 — but the
pattern is already in the codebase three times over: `active-spin` in
`spin_efficiency.py`, `catcher-blocking` and `pitch-tempo` in
`pitch_aggregates.py`, each a `requests.get` to a `csv=true` leaderboard URL
with a local cache. Adding this one is a copy of code that already exists.

`batter_run_value` and `swords` are **undefined here**. The leaderboard does not
document them and nothing in this vault has verified what they count. The mean
`batter_run_value` is −10.66 with a p90 of −0.46 (the 524-batter season pull,
not stored locally), so it is almost certainly the
value of the *swings* rather than of the hitter's whole season — which would
mean it cannot see walks. That inference is not a verification, and both
columns need verification before they can be quoted.

## Open questions

- What exactly makes a swing "competitive"? The 10% Savant drops is visible only
  as a count. Reconstructing the rule would let the parquet produce Savant's
  number instead of a near-miss.
- Does the gap behave the same way in earlier seasons, or has the classifier
  changed? Only 2025 is cached locally.
- Is `batter_run_value` the run value of swings, of plate appearances ending on
  a swing, or something else?
- The date split is the only way to halve a season from this source. Is there an
  event-level endpoint that would allow the within-player odd/even designs used
  elsewhere in this vault?

---

- [Reference index](../README.md) · [Home](../../HOME.md)
