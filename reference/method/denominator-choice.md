---
type: method
confidence: measured
updated: 2026-12-05
tags:
  - method/inference
review: ready-for-human
review_date: 2026-12-05
reviewed_by: claude-opus-5-5
human_read: false
---

# The denominator is part of the claim

A rate answers a question about the opportunities in its denominator. A
different denominator can change the ranking even when the counted events
stay the same. If the claim is about a tradeoff, start from an opportunity
that includes the outcomes on both sides of the trade.

## Swing rate changes who ranks higher for whiffs

Whiffs per swing ask how often the batter misses given a swing. Whiffs per
pitch ask how often a pitch produces a whiff, including pitches the batter
takes. The same whiffs count in both rates. Multiplying whiffs per swing by
swings per pitch gives whiffs per pitch. If every pitcher faced the same
swing rate, both rates would rank pitchers in the same order.
[Whiff rate](../metrics/borrowed/whiff-rate.md) ·
[Swinging-strike rate](../metrics/borrowed/swinging-strike-rate.md)

**Measured** on `statcast_2025.parquet` by `missing_bats_2025.py`, 544
pitchers with 300+ total pitches and 150+ FF, SI or FT with recorded release
speed. The rates use 660,351 regular-season pitch rows, including automatic
calls, and 314,985 swings from those rows. Both rankings use exact seasonal
rates in descending order and average ranks for ties.

| Absolute change in rank | Pitchers |
|---|---:|
| 0 | 7 |
| More than 0, less than 10 | 108 |
| 10 to less than 25 | 124 |
| 25 to less than 50 | 138 |
| 50 to less than 100 | 133 |
| 100 or more | **34** |

In this cohort, 537 of 544 pitchers moved. The median absolute move was 30
places and the largest was 235. A pitcher can move up on the per-pitch list
when more of the pitcher's opportunities turn into swings.

## At either bat speed, the contact ranking flips per plate appearance

Expected weighted on-base average (xwOBA) per batted ball measures the value
of balls put in play. To price the trade between contact and damage, use
xwOBA per plate appearance. It assigns strikeouts zero value and counts them
in the denominator. It also includes walks and other outcomes eligible for
wOBA.
[pitch_aggregates.py:159–167](../../baseball_construction/modules/pitch_aggregates.py#L159)

**Measured** on `statcast_2025.parquet` by `missing_bats_2025.py`, 458
batters with 150+ canonical swings, 50+ tracked batted-ball events (BBE),
recorded bat speed and 100+ plate appearances in the wOBA denominator. The
groups split at the medians of mean recorded bat speed on canonical swings
and canonical contact rate within this cohort. The per-BBE column averages
each batter's xwOBA over balls with a recorded batted-ball type, exit speed
and xwOBA estimate, then weights batters equally. The per-PA column pools
the expected numerator and wOBA denominator within each group, as
`pitch_aggregates.py:162–167` does: the 481 sacrifice bunts, which carry a
zero wOBA denominator, still add to the numerator.
[Conditioning](conditioning.md) leaves them out and prints .327 / .308 / .297
for the last three cells; both versions reproduce on the same 458 batters.

| Bat speed | Contact | Batters | BBE with xwOBA | wOBA PA | xwOBA per BBE | xwOBA per PA |
|---|---|---:|---:|---:|---:|---:|
| High | High | 70 | 23,476 | 32,886 | .373182 | **.335071** |
| High | Low | 159 | 39,547 | 62,122 | **.399801** | .327654 |
| Low | High | 159 | 43,351 | 59,075 | .326751 | **.309448** |
| Low | Low | 70 | 12,091 | 18,530 | **.353312** | .298715 |

At each speed level, the low-contact group gets more value from each batted
ball and the high-contact group gets more value from each plate appearance.
At either contact level, the high-speed group leads on both measures. The
contact reversal holds when both rates are pooled and when both are averaged
by batter. The batted-ball measure leaves out the strikeouts that come with
the lower-contact group's extra damage. The comparison is across groups of
hitters. [The swing frontier](../knowledge/hitting/swing-frontier.md)

## Check what counts as an opportunity

- [ ] Put the denominator in the metric's name and record the eligibility
  rules for both the events and the opportunities.
- [ ] Ask which outcomes the denominator leaves out. To measure a tradeoff,
  choose an opportunity that includes the failures the trade can produce.
- [ ] Compare both rates on the same cohort. Report how much the ranks or
  group order change, and check whether weighting affects the result.
- [ ] Keep a threshold on the denominator scale it was fitted on. Refit and
  check who qualifies if the scale changes.

---

- [Reference index](../README.md) · [Home](../../HOME.md)
