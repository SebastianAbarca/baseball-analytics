---
type: measurement
confidence: measured
updated: 2026-12-13
tags:
  - measurement/statcast
  - measurement/hitting
review: ready-for-human
review_date: 2026-12-13
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Swing columns

Hawk-Eye tracks the bat through the zone. The feed carries these **recorded**
bat-tracking fields:

| column | what it is |
|---|---|
| `bat_speed` | bat speed at the sweet spot, mph |
| `swing_length` | path length of the barrel to contact, feet |
| `attack_angle` | the barrel's vertical angle at contact |
| `attack_direction` | horizontal angle of the barrel at contact |
| `swing_path_tilt` | tilt of the swing plane |

## Coverage

**Measured** on `statcast_2025.parquet`: all five are populated on **46.4%** of
the 711,897 pitches in the file — 330,146 rows. That share counts swings with
tracking.

- **Zero** non-swings carry a `bat_speed`. Dropping rows with null `bat_speed`
  drops every take.
- A non-null `bat_speed` identifies 330,146 of the 338,883 swings — **97.4%**.
  The 8,737 remaining swings have no bat path recorded.

That 2.6% is **not** a bunt or checked-swing exclusion, which is what a
competitive-swing filter would look like. By `description`:

| missing tracking | n |
|---|---|
| `hit_into_play` | 5,382 |
| `foul` | 2,245 |
| `swinging_strike` | 859 |
| all bunt descriptions combined | 108 |
| `foul_tip`, blocked swings | 143 |

The bunt row is `foul_bunt` 92, `missed_bunt` 13 and `bunt_foul_tip` 3; the
five rows sum to the 8,737. An earlier version printed 197 for the bunt row,
which did not add up.

So it is tracking failure, concentrated on balls put in play, and it is
**not neutral with respect to the outcome.** Only 11.7% of the untracked swings
are whiffs against 25.2% of all swings, so using `bat_speed` as the swing
denominator moves the whiff rate from 25.25% to 25.61% — a contact rate of
.7439 where the full description-based filter gives **.7475**. A third of a
point, systematic, and in the direction of understating contact.

By swing kind, tracking is present on:

| | swings | tracked |
|---|---|---|
| whiffs | 85,561 | **98.8%** |
| fouls and other contact | 128,965 | 98.2% |
| batted balls | 124,357 | **95.7%** |

Observed range of per-hitter mean bat speed, 387 hitters with 300+ swings:
**60.4 to 79.0 mph** — reproduced 16 November 2026.

**That range is this file's, not Savant's.** Savant's published figures for the
same season run about **2.25 mph higher** (62.54 to 80.61, 524 batters on its
leaderboard — a source not stored locally), because its
leaderboard covers *competitive* swings and drops a further 10% that these
columns keep. The gap varies by hitter and re-ranks the ones who check and bunt.
Before quoting a bat speed anywhere, read
[the bat-tracking leaderboard](bat-tracking-leaderboard.md).

## Repeatability of hitter averages

**Measured** on `statcast_2025.parquet`, 387 batters with 150+ tracked swings
per half and 50+ batted balls, uncapped, halves alternated in thrown order
(game date, game, at-bat, pitch):

| column | split-half r | Spearman-Brown |
|---|---|---|
| `swing_path_tilt` | +0.992 | +0.996 |
| `swing_length` | +0.988 | +0.994 |
| `attack_angle` | +0.975 | +0.987 |
| `bat_speed` | +0.974 | +0.987 |

A thrown-order re-run on the same 387 batters gives +0.994, +0.986, +0.969 and
+0.970 (Spearman-Brown +0.997, +0.993, +0.984, +0.985); the table's figures
stand within 0.01.

Among hitter measures nothing else in this vault comes close. The pitch-side
columns split higher still: see [velocity](velocity-columns.md) and
[release](release-columns.md). The outcome metrics computed *from* these swings
sit lower.

**Measured** on `statcast_2025.parquet`, same thrown-order design, 389 batters
in each row. Contact rate counts canonical swings (`SWING_EVENTS`) and needs
150+ per half. The batted-ball rows count classified batted balls (`bb_type`
and `launch_speed` both present) and need 50+ per half:

| outcome metric | split-half r | Spearman-Brown |
|---|---|---|
| contact rate | +0.856 | +0.922 |
| exit velocity | +0.780 | +0.876 |
| barrel rate | +0.702 | +0.825 |
| xwOBA on contact | +0.630 | +0.773 |

An earlier version (commit 7f4fdec) printed +0.675 to +0.794 for the three
batted-ball rows from a stored-order split; the thrown-order figures are the
ones [bat speed](../knowledge/hitting/bat-speed.md) and
[damage](../knowledge/hitting/damage.md) use. The comparison and the
matched-sample control are in bat speed.

**The split-half correlations compare hitter averages.** Single swings vary
more within a hitter than hitter averages vary across hitters. **Measured**
on `statcast_2025.parquet`: the standard deviation (SD) of hitter means over
the 672 batters with a populated value, and the mean hitter SD over the 668
with two or more:

| column | between-batter sd | within-batter sd | ratio |
|---|---|---|---|
| `bat_speed` | 3.85 | 8.97 | 0.43 |
| `attack_angle` | 4.38 | 11.42 | 0.38 |
| `swing_length` | 0.51 | 0.95 | 0.54 |
| `swing_path_tilt` | 4.02 | 5.95 | 0.67 |

A single swing's bat speed is a poor estimate of the hitter. A hundred of them
is an excellent one. Any per-swing use of these columns — a leaderboard of
individual swings, a single-game readout — is reading mostly noise.

Three further fields describe *where* the bat met the ball rather than how it
got there — see [contact-point columns](contact-point-columns.md), which carry
the experiment that separates measurement type from causal depth.

## Recorded swing measurements and adjudicated outcomes

These are recorded. The column they are almost always used with — `description`
— is **adjudicated**: a human or the system decided that an event was
`swinging_strike` rather than `foul_tip`. Mixing a recorded field with an
adjudicated one in a single rate is fine, but the rate inherits the
adjudication, and that is where
[contact rate](../metrics/borrowed/contact-rate.md)'s two competing conventions
come from.

## Status in this project

**Unused.** Nothing in `baseball_construction/` reads any of the five — verified
by grep on 16 November 2026, zero matches outside `.venv`. In particular
[contact rate](../metrics/borrowed/contact-rate.md) does **not** use
`bat_speed` as its swing filter; its denominator is
`description.isin(_SWUNG)`. An earlier version of this note said otherwise and
was wrong.

Bat speed is the purest damage tool available in the feed, the direct
measurement of [the swing frontier](../knowledge/hitting/swing-frontier.md), and
more reliably measured than anything the project currently computes — so this is
an open opportunity rather than a deliberate exclusion.

## Open questions

- **Which seasons have these at all?** Bat tracking is recent, and only
  `statcast_2025.parquet` is cached on this machine, so the first season of
  coverage for each of the five is **unverified here**. This has to be settled
  before any multi-season swing analysis, because a missing column and a missing
  season look identical downstream.
- Are any of them park- or camera-calibration sensitive the way spin was?
- Why does tracking fail most often on balls put in play (4.3% of 124,357)
  and least on whiffs (1.2% of 85,561)? The bat is doing the same thing in both
  cases.

Two questions that sat here are answered:

- **`attack_angle` is populated on both contact swings and whiffs.**
  98.8% of whiffs carry it. Restricting these fields to contact would bias every
  average, because a hitter's missed swings are not his typical swings.
- **`swing_length` carries nothing after `bat_speed`.** (**Measured** on 476
  batters with 150+ swings and 50+ batted balls.) The two correlate +0.647, and
  holding bat speed fixed collapses swing length's relationships to near zero:
  −0.382 against contact becomes **−0.095**, +0.461 against barrel rate becomes
  **+0.008**. `attack_angle` survives the same test almost intact
  (−0.424 and +0.472), so the two real axes are speed and angle —
  see [attack angle](../knowledge/hitting/attack-angle.md).

---

- [Reference index](../README.md) · [Home](../../HOME.md)
