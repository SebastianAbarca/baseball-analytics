---
type: measurement
confidence: measured
updated: 2026-12-29
tags:
  - measurement/statcast
  - measurement/pitching
review: ready-for-human
review_date: 2026-12-22
reviewed_by: claude-sonnet-5-5
human_read: false
---

# The `description` column records outcomes and umpire calls

Statcast delivers `description` as a categorical label with no physical unit,
one per pitch row, including rows for automatic count changes. The ingester
writes the regular-season Statcast download to parquet with its labels intact.
The local file provides the labels. How they were assigned upstream is
unverified here.
[`ingest.py:191–205`](../../baseball_construction/modules/ingest.py#L191) ·
[`ingest.py:419–420`](../../baseball_construction/modules/ingest.py#L419)

A called strike or ball on a taken pitch is **adjudicated** by the umpire.
`blocked_ball` combines a ball verdict with a **recorded** block by the catcher.
The call can disagree with the project's **derived** zone membership, which
uses plate location and zone bounds.
[`pitch_aggregates.py:344–352`](../../baseball_construction/modules/pitch_aggregates.py#L344) ·
[Zone columns](zone-columns.md)

## The shared event sets classify the labels

The table's Swing, Whiff and CSW (called strikes plus whiffs) columns show
membership in `SWING_EVENTS`, `WHIFF_EVENTS` and `CSW_EVENTS`. The aggregate
and pitch-mix paths **derive** these flags by applying the shared sets to
`description`.
[`pitch_aggregates.py:47–60`](../../baseball_construction/modules/pitch_aggregates.py#L47) ·
[`pitch_aggregates.py:82–84`](../../baseball_construction/modules/pitch_aggregates.py#L82) ·
[`pitch_aggregates.py:223–224`](../../baseball_construction/modules/pitch_aggregates.py#L223) ·
[`pitch_aggregates.py:323–324`](../../baseball_construction/modules/pitch_aggregates.py#L323) ·
[`pitch_aggregates.py:352`](../../baseball_construction/modules/pitch_aggregates.py#L352) ·
[`pitch_mix.py:156–159`](../../baseball_construction/modules/pitch_mix.py#L156)

**Measured** on `statcast_2025.parquet` by `missing_bats_2025.py`, all 711,897
local regular-season pitch rows across 873 pitchers, with the Tokyo Series
absent. Zero counts include checked but unobserved labels and missing values.

| `description` | What the label represents | n rows | Swing | Whiff | CSW |
|---|---|---:|:---:|:---:|:---:|
| `automatic_ball` | Adjudicated count change to add a ball | 2,342 | — | — | — |
| `automatic_strike` | Adjudicated count change to add a strike | 96 | — | — | — |
| `ball` | Adjudicated ball on a take | 237,986 | — | — | — |
| `blocked_ball` | Adjudicated ball with a recorded block | 15,122 | — | — | — |
| `bunt_foul_tip` | Recorded foul tip on a bunt attempt | 33 | Yes | Yes | Yes |
| `called_strike` | Adjudicated strike on a take | 115,487 | — | — | Yes |
| `foul` | Recorded foul ball | 127,268 | Yes | — | — |
| `foul_bunt` | Recorded bunt that went foul | 1,245 | Yes | — | — |
| `foul_pitchout` | Foul on a pitchout | 0 | — | — | — |
| `foul_tip` | Recorded contact that went directly to the catcher and was caught | 7,297 | Yes | Yes | Yes |
| `hit_by_pitch` | Recorded contact with the batter and an adjudicated hit-by-pitch | 1,927 | — | — | — |
| `hit_into_play` | Recorded ball put in play | 124,809 | Yes | — | — |
| `hit_into_play_no_out` | Ball hit into play with no out | 0 | Yes | — | — |
| `hit_into_play_score` | Ball hit into play with a run scored | 0 | Yes | — | — |
| `intent_ball` | Intentional ball | 0 | — | — | — |
| `missed_bunt` | Recorded bunt attempt that missed | 208 | Yes | Yes | Yes |
| `pitchout` | Recorded pitch thrown wide as part of a defensive play | 54 | — | — | — |
| `swinging_pitchout` | Swing on a pitchout | 0 | — | — | — |
| `swinging_strike` | Recorded swing and miss | 74,033 | Yes | Yes | Yes |
| `swinging_strike_blocked` | Recorded swing and miss with a block | 3,990 | Yes | Yes | Yes |
| (null) | Missing label | 0 | — | — | — |

## A foul tip involves contact and counts as a canonical whiff

`foul` and `foul_bunt` count as swings with contact. The shared sets count
`foul_tip`, `bunt_foul_tip` and `missed_bunt` as swings, whiffs and CSW events.
The legacy aggregate treated `foul_tip` as contact, and so did the talent
path's private sets until #64. Talent now uses the shared sets. Its frozen
counts were built before the change and counted both tip labels as contact
until #68 rebuilt them on 29 December 2026.
[Decisions](../../docs/DECISIONS.md#a-foul-tip-is-a-whiff-and-each-rate-says-what-it-divides-by) ·
[`talent.py:54`](../../baseball_construction/modules/talent.py#L54) ·
[`talent.py:84–101`](../../baseball_construction/modules/talent.py#L84) ·
[Talent estimate](../metrics/ours/talent-estimate.md) ·
[Contact rate](../metrics/borrowed/contact-rate.md)

## Automatic calls occupy pitch rows even without a pitch type

**Measured** on `statcast_2025.parquet` by `missing_bats_2025.py`, within the
same 711,897 local regular-season rows with the Tokyo Series absent, filtered
to each listed description. The table shows how often pitch type, release
speed and `events` are present for those labels.

| `description` filter | n rows | n missing `pitch_type` | n missing `release_speed` | n with `events` |
|---|---:|---:|---:|---:|
| `automatic_ball` | 2,342 | 2,342 | 2,282 | 584 |
| `automatic_strike` | 96 | 96 | 94 | 22 |
| `hit_by_pitch` | 1,927 | 0 | 0 | 1,927 |
| `pitchout` | 54 | 0 | 0 | 2 |

**Measured** on `statcast_2025.parquet` by `missing_bats_2025.py`, all 54
local regular-season rows with `pitch_type = PO` have `description = pitchout`.
The arsenal path excludes `PO` and rows without a pitch type before applying
its event flags.
[`pitch_mix.py:152–159`](../../baseball_construction/modules/pitch_mix.py#L152)

---

- [Reference index](../README.md) · [Home](../../HOME.md)
