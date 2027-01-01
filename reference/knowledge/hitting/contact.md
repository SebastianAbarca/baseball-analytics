---
type: knowledge
confidence: measured
updated: 2026-12-05
tags:
  - knowledge/hitting
depends_on:
  - "[[reference/metrics/borrowed/contact-rate]]"
review: ready-for-human
review_date: 2026-12-22
reviewed_by: claude-opus-5-5
human_read: false
---

# Contact

Putting the bat on the ball, once you have already decided to swing. It sits
between two things it is often confused with: the decision to swing, which is
[swing decisions](swing-decisions.md), and what happens after the collision,
which is [damage](damage.md). Conditioning on the swing is what makes it a
separate skill — a hitter who never swings has no contact rate at all.

Measured with [contact rate](../../metrics/borrowed/contact-rate.md).

## What it trades against

[Bat speed](bat-speed.md), and the trade is steep. **Measured** on
`statcast_2025.parquet`, 387 hitters with 300+ tracked swings:

| | |
|---|---|
| corr(bat speed, contact) | **−0.537** |
| corr(bat speed, extra-base hits per swing) | +0.417 |
| contact by bat-speed tercile | .782 → .746 → .712 |

The figures above are a re-measurement. An earlier version printed −0.545 and
terciles .806 → .737 → .699 from a run whose exact aggregation could not be
reproduced; the steep, monotone cost is unchanged. The +0.417 reproduces as
printed. Re-measured 16 November 2026 on 389 hitters at the same 300+ swing
threshold, the correlation is **−0.550**, so that figure reproduces too.
[Attack angle](attack-angle.md) costs contact on its own axis as well, −0.424
after bat speed is held constant.

The curve those two trade along is [the swing frontier](swing-frontier.md),
which owns the synthesis and the league-level comparison.

## Where the value sits

**Measured** on `statcast_2025.parquet`, 389 hitters with 300+ swings, by
decile of mean tracked bat speed (39 per cited decile, unweighted batter means):
value per 100 swings, as 100 × the mean batting run-expectancy change on swings,
rises with bat speed from −2.89 in decile 1 to −1.61 in decile 9 and −1.49 in
decile 10. All figures are negative because the average swing is a bad event for
the batter; only the comparison means anything.

An earlier version printed −2.99 and −1.63 and read the last step as a
**flattening above ~73 mph** (−1.61 → −1.63). That aggregation could not be
reproduced, and on the one that can the last step still rises, so no flattening
is shown here; the open question is whether it exists.

Either reading rests on 39 hitters per decile, and survivorship removes exactly
the hitters who would mark the limit. The question, its evidence and what would
settle it now live in [does more bat speed stop
paying](../../questions/does-more-bat-speed-stop-paying.md).

## Contact is worth more against better pitching

The ordering inverts, which is the most robust finding here. wOBA by contact
tercile against pitcher velocity terciles — velocity is used because it carries
no outcome information at all. **The original sample for this table was not
recorded.** A reconstruction on 2025 (407 batters with 250+ tracked swings and
250+ PA faced; 291 pitchers; pitcher velocity averaged over all measured
pitches) recovers the same crossing, with contact-tercile means .680 / .748 /
.816, but not the cell values below, which are as first printed. "Retained" is
the wOBA against the hardest third as a share of the wOBA against the
softest:

| contact tercile | vs softest third | vs hardest third | retained |
|---|---|---|---|
| low (.680) | .3379 | .3154 | 93.3% |
| mid (.747) | .3338 | .3095 | 92.7% |
| high (.816) | **.3221** (worst) | **.3206** (best) | **99.5%** |

High-contact hitters are the worst group against soft-tossers and the best group
against the hardest throwers, surrendering almost nothing. Minimum cell 11,434
PA as printed (11,387 in the reconstruction, where wOBA runs .3367 to .3127 in
the low tercile, .3318 to .3093 in the mid and .3238 to .3210 in the high, so
high-contact hitters again are worst against the softest third and best against
the hardest). The same crossing appears on a strikeout-rate split.

The **inversion in absolute wOBA** is what makes this stand up. Retention
percentages on their own are confounded with starting level — see
[conditioning](../../method/conditioning.md) — but a crossing is not.

This is a property of the *trait*, not of individuals. Per hitter the effect is
noise: see [does contact stabilize
early](../../questions/does-contact-stabilize-early.md) and the velocity-gap
result there.

## The ceiling on contact alone

A hitter whose only non-out outcome is the single needs **≈ .360** to reach
league-average offence — wOBA = 0.90 × (1B/PA) against a league wOBA of .325.
**Measured** on `statcast_2025.parquet` with Statcast's own weights: every
one of 26,101 singles carries 0.90, and the league is .325 over the 181,167
plate appearances with a wOBA denominator (an earlier version printed 0.89 and
≈ .320, source not recorded). .325 / .90 = .361: a .360 batting average with
no walks and no extra bases. Arráez's best
is .354 (2023, 203 hits in 574 at-bats, `fg_batting_2023.csv`); Ichiro's was
.372, from his 2004 season — public record, not measured here: the local
files begin in 2015.

So the contact-only route to *average* runs along the outer edge of the best
contact seasons of the last 25 years. Contact is not underrated by wOBA — wOBA
is correct and batting average is the thing that flatters it. The surplus those
careers actually produced came from speed, defence and volume.

## Traps

- **Contact rate is an outcome, not an approach.** It says the bat met the ball,
  not that the hitter was trying to meet it. Two hitters with identical contact
  rates can be doing opposite things.
- **Never read it unconditioned.** Across 387 hitters (300+ tracked swings),
  contact correlates **+0.007** with value. Within bat-speed terciles, +0.21 /
  +0.24 / +0.13. The confound is bat speed and it eats the entire signal —
  [conditioning](../../method/conditioning.md). These use the canonical
  `WHIFF_EVENTS`. An earlier version printed +0.002 and +0.21 / +0.23 / +0.13,
  and those reproduce too, on the same 387, with the whiff set
  [contact rate](../../metrics/borrowed/contact-rate.md) uses — the canonical
  set also counts `missed_bunt` and `bunt_foul_tip`, which moves 176 swings.
  The reading (nothing pooled, positive within terciles) is the same on both.
  Reproduced on a per-plate-appearance denominator, **measured** on 458
  hitters with 150+ swings, 50+ batted balls and 100+ PA in the wOBA
  denominator: **+0.093**
  pooled against **+0.371** holding bat speed fixed. The disappearance is not an
  artifact of one value measure.
- **No tag fires on contact rate.** The project gates the bat-to-ball axis on
  strikeout rate instead, which a code comment in `hitter_traits.py` (line 112)
  records as correlating −0.88 with contact rate; the season and sample behind
  that figure are not recorded. It reproduces: on `statcast_2025.parquet`,
  `contact_vs_ba.py` measures −0.884 across 461 batters with 100+ PA (−0.892
  at 300+ PA on 277, −0.883 at 502+ on 146). So "contact" reaches the
  dashboard only through a proxy, but a close one.

## Open questions

- Does a single hitter adding bat speed lose contact at the cross-sectional
  rate, or a different one? Within-player, multi-season.
- Does value per swing flatten at the fastest bat speeds? The first printed
  figures said so (−1.61 → −1.63); the reproducible aggregation does not
  (−1.61 → −1.49, 39 hitters per decile), and the original aggregation is not
  recorded.
- The extreme corner is one player — Luis Arráez, .945 contact on 1,169 tracked
  swings at the league's slowest bat, 60.4 mph (2025). Is that a distinct skill
  or the tail of the same distribution?
- Contact is measured here as bat-to-ball. Is there a separable *quality* of
  contact that is not just damage?
- How closely does contact rate track batting average? Answered: loosely.
  **Measured** on `statcast_2025.parquet` by `contact_vs_ba.py` (contact = 1 −
  canonical whiffs / canonical swings; BA = hits / at-bats from `events`):
  r = **+0.366** across 461 batters with 100+ PA, +0.333 across 277 with 300+
  and +0.356 across 146 with 502+. The link runs through strikeouts. Contact
  against strikeout rate is −0.884 / −0.892 / −0.883, against BABIP −0.058 /
  −0.117 / −0.089, and BABIP against BA +0.773 / +0.724 / +0.673. Contact
  decides how often the ball is put in play, not what happens to it after.
- Contact rate is measured far less reliably than the swing that produces it —
  +0.857 against bat speed's +0.974 (chronological split; see [bat
  speed](bat-speed.md)). Should the bat-to-ball axis be read off the swing
  instead of the outcome? See [does contact stabilize
  early](../../questions/does-contact-stabilize-early.md).

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
