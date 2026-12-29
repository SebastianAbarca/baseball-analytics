---
type: metric
confidence: measured
updated: 2026-12-29
review: ready-for-human
review_date: 2026-12-29
reviewed_by: claude-opus-5-5
human_read: false
tags:
  - metric/borrowed
  - metric/hitting
depends_on:
  - "[[reference/measurement/bat-tracking-leaderboard]]"
---

# Squared-up rate

How much of the energy a swing brought actually reached the ball. Bat speed is
what the hitter supplied; exit velocity is what arrived; **squaring up is the
ratio**, and it is the missing middle term in a chain this vault had been
treating as going straight from swing to ball.

Published by Savant on the
[bat-tracking leaderboard](../../measurement/bat-tracking-leaderboard.md) in two
forms, `squared_up_per_bat_contact` and `squared_up_per_swing`. **Blast rate**
sits beside it and combines squaring up with a fast swing in a single column.

**The rule behind it is not in the feed and is not quoted here.** After
[barrel rate](barrel-rate.md) — where the version that circulates over-counts
by 2.3× (**measured** on `statcast_2025.parquet` by `swing-metrics.py`: 24,217
batted balls against 10,732 coded 6, of 124,357 with `bb_type` and
`launch_speed`) — a definition
reconstructed from memory is worth less than nothing. What follows is what the
published numbers do, not what the classifier does.

**Every leaderboard figure in this note is dated history.** It comes from
Savant pulls made while the note was written. The pulls were not stored, so
none of them can be re-run here, and where a cutoff, window or pair count was
not recorded the note says so beside the figure.

League shape, from the 2025 Savant bat-tracking leaderboard, 524 full-season
batters with 100+ competitive swings (not measured on the local parquet; the
half-season figures below use 335 batters in matched date windows):

| | mean | p10 | p90 |
|---|---|---|---|
| squared-up per contact | .328 | .267 | .386 |
| squared-up per swing | .249 | .186 | .309 |
| blast per contact | .142 | .085 | .195 |
| blast per swing | .107 | .065 | .150 |

## It is not an independent axis — this was predicted and the prediction failed

Before measuring, the written prediction was that squaring up would be *roughly
independent* of bat speed, making it a genuine second dial. It is not:

| against | r |
|---|---|
| `avg_bat_speed` | **−0.434** (per contact), **−0.535** (per swing) |
| `whiff_per_swing` | −0.505 |
| `swing_length` | −0.297 |

Squaring up **trades against** swinging hard. It is a third leg of
[the swing frontier](../../knowledge/hitting/swing-frontier.md), not an escape
from it, and the corner is thin again: 90 of 524 batters are above median on
both, **17.2%** against 25% under independence.

The leaders make the trade obvious. Which of the two squared-up columns the
first figure is, per contact or per swing, was not recorded:

| | squared-up | bat speed | blast/swing |
|---|---|---|---|
| Mookie Betts | **.469** | 68.9 | .119 |
| Masataka Yoshida | .466 | 71.9 | .175 |
| Luis Arráez | .457 | **62.5** | **.021** |
| Jhonkensy Noel | .214 | 77.8 | .097 |

Arráez squares up more than almost anyone alive and blasts at **.021**, because
squaring up multiplies a bat speed he does not have. The two are factors, not
alternatives.

## On its own it is worth nothing

From the same 2025 leaderboard, full-season batters with 100+ competitive
swings (524 by the section context; complete-pair n not verified):

| against `batter_run_value` | r |
|---|---|
| bat speed | +0.237 |
| blast rate per swing | +0.248 |
| **squared-up per contact** | **−0.010** |

Holding bat speed fixed, squared-up rises only to **+0.106**. Out of sample —
first half of 2025 predicting second-half run value, 335 batters with 100+
competitive swings in each matched window (exact cutoff dates not recorded) —
it is **−0.012**, against +0.228 for bat speed and +0.226 for blast rate.

So the intuitive quantity, the one that sounds like the essence of hitting,
carries no value signal by itself. **It matters only multiplied by bat speed,
which is what blast rate already is.** If one of the two columns is ever wired
into this project, it should be blast rate.

One correction to that reading: `batter_run_value` is itself only +0.119
reliable across half-seasons, so every figure in this section is **attenuated**
and should be read as a floor rather than an estimate. What survives the caveat
is the *ordering*, since all three predictors face the same noisy target.

## Per contact or per swing — they are different metrics

`squared_up_per_bat_contact` conditions on having made contact.
`squared_up_per_swing` does not, so it is partly a measure of whiff avoidance.
That shows up in reliability, in the direction that is easy to get backwards
(same 335 batters and matched windows, from the leaderboard):

| | test-retest | Spearman-Brown |
|---|---|---|
| per swing | **+0.725** | +0.840 |
| per contact | +0.533 | +0.695 |

**The conditioned version is the noisier one**, because conditioning removes the
reliable component. The same shape as every other case in
[conditioning](../../method/conditioning.md): a denominator that answers a
narrower question than the one being asked.

Per swing is the better default. Per contact is the right choice only when the
question really is "given that he hit it, how well did he hit it."

## Traps

- **Not in the pitch-level feed.** `pybaseball.statcast()` returns 119 columns
  and none of them is this (**measured** on `statcast_2025.parquet`, 711,897
  pitches, by `swing-metrics.py`; the upstream schema beyond that snapshot is
  unverified). It exists
  only as a season aggregate, so it cannot be split odd/even like everything
  else in this vault, and it cannot be computed per pitch, per count or per
  pitch type from what is cached locally.
- **The bat speed on this leaderboard is not the parquet's bat speed.** It
  runs about 2.25 mph higher (leaderboard against the mean over all tracked
  parquet swings; 524 matched batters as reported) because it covers
  competitive swings only — see the [leaderboard
  note](../../measurement/bat-tracking-leaderboard.md). Mixing the two sources
  in one table silently mixes two populations.
- **Blast is a conjunction.** Squared-up *and* fast, so it is rarer than
  either and inherits the noise of a rare binary — though blast per contact
  measures at +0.730 on the same 335 batters, better than squared-up per
  contact does.
- **Nothing in the project reads any of this.** It is one `requests.get` away,
  using a pattern the codebase already contains three times: the
  catcher-blocking and pitch-tempo leaderboards
  (`pitch_aggregates.py:1248-1251`, `:1284-1288`) and active spin
  (`spin_efficiency.py:71`, `:247`).

## Open questions

- What is the threshold? Reconstructing it would let the metric be computed
  per pitch from `bat_speed`, `release_speed` and `launch_speed`, which would
  unlock per-count and per-pitch-type versions and an odd/even reliability
  figure.
- Does squaring up decline with bat speed *within* a hitter, as it does across
  them? That is the question that decides whether a hitter can choose a point
  on this leg of the frontier or is simply born on one.
- `miss_distance` ([contact-point
  columns](../../measurement/contact-point-columns.md)) is in the pitch-level
  feed and is a continuous measure of the same barrel control that squared-up
  measures on contact. Does it agree?
- Does blast rate add anything over bat speed alone, given they correlate
  **+0.624** (leaderboard; window and blast denominator not specified) and
  predict next-window value at +0.226 against +0.228?

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
