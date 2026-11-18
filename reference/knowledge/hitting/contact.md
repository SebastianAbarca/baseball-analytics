---
type: knowledge
confidence: measured
updated: 2026-11-15
tags:
  - knowledge/hitting
depends_on:
  - "[[reference/metrics/borrowed/contact-rate]]"
---

# Contact

Putting the bat on the ball, once you have already decided to swing. It sits
between two things it is often confused with: the decision to swing, which is
[swing decisions](swing-decisions.md), and what happens after the
collision, which is [damage](damage.md). Conditioning on the swing is what makes it a
separate skill — a hitter who never swings has no contact rate at all.

Measured with [contact rate](../../metrics/borrowed/contact-rate.md).

## What it trades against

[Bat speed](bat-speed.md), and the trade is steep. **Measured** on
`statcast_2025.parquet`, 387 hitters with 300+ swings:

| | |
|---|---|
| corr(bat speed, contact) | **−0.545** |
| corr(bat speed, extra-base hits per swing) | +0.417 |
| contact by bat-speed tercile | .806 → .737 → .699 |

Re-measured 16 November 2026 on 389 hitters at the same threshold: **−0.550**,
so the figure reproduces. [Attack angle](attack-angle.md) costs contact on its
own axis too, −0.424 after bat speed is held constant.

The curve those two trade along is [the swing frontier](swing-frontier.md),
which owns the synthesis and the league-level comparison.

## Where the value sits

Value per 100 swings rises monotonically with bat speed, −2.99 at the slow end
to −1.61 at the fast end, and then **flattens above ~73 mph** (−1.61 → −1.63).
All figures are negative because the average swing is a bad event for the
batter; only the comparison means anything.

That flattening rests on 39 hitters, and survivorship removes exactly the
hitters who would mark the limit. The question, its evidence and what would
settle it now live in
[does more bat speed stop paying](../../questions/does-more-bat-speed-stop-paying.md).

## Contact is worth more against better pitching

The ordering inverts, which is the most robust finding here. wOBA by contact
tercile against pitcher velocity terciles — velocity is used because it carries
no outcome information at all:

| contact tercile | vs softest third | vs hardest third | retained |
|---|---|---|---|
| low (.680) | .3379 | .3154 | 93.3% |
| mid (.747) | .3338 | .3095 | 92.7% |
| high (.816) | **.3221** (worst) | **.3206** (best) | **99.5%** |

High-contact hitters are the worst group against soft-tossers and the best
group against the hardest throwers, surrendering almost nothing. Minimum cell
11,434 PA. The same crossing appears on a strikeout-rate split.

The **inversion in absolute wOBA** is what makes this stand up. Retention
percentages on their own are confounded with starting level — see
[conditioning](../../method/conditioning.md) — but a crossing is not.

This is a property of the *trait*, not of individuals. Per hitter the effect is
noise: see [does contact stabilize early](../../questions/does-contact-stabilize-early.md)
and the velocity-gap result there.

## The ceiling on contact alone

A hitter whose only non-out outcome is the single needs **≈ .360** to reach
league-average offence — wOBA = 0.89 × (1B/PA) against a league wOBA of ≈ .320.
That is a .360 batting average with no walks and no extra bases. Arráez's best
is .354; Ichiro's was .372.

So the contact-only route to *average* runs along the outer edge of the best
contact seasons of the last 25 years. Contact is not underrated by wOBA — wOBA
is correct and batting average is the thing that flatters it. The surplus those
careers actually produced came from speed, defence and volume.

## Traps

- **Contact rate is an outcome, not an approach.** It says the bat met the ball,
  not that the hitter was trying to meet it. Two hitters with identical contact
  rates can be doing opposite things.
- **Never read it unconditioned.** Across 387 hitters, contact correlates
  **+0.002** with value. Within bat-speed terciles, +0.21 / +0.23 / +0.13. The
  confound is bat speed and it eats the entire signal —
  [conditioning](../../method/conditioning.md). Reproduced on a per-plate-
  appearance denominator, 458 hitters: **+0.093** pooled against **+0.371**
  holding bat speed fixed. The disappearance is not an artifact of one value
  measure.
- **No tag fires on contact rate.** The project gates the bat-to-ball axis on
  strikeout rate instead, which `hitter_traits.py` records as correlating
  −0.88 with contact rate. So "contact" reaches the dashboard only through a
  proxy.

## Open questions

- Does a single hitter adding bat speed lose contact at the cross-sectional
  rate, or a different one? Within-player, multi-season.
- The extreme corner is one player — .950 contact on 1,169 swings at the
  league's slowest bat, 60.4 mph. Is that a distinct skill or the tail of the
  same distribution?
- Contact is measured here as bat-to-ball. Is there a separable *quality* of
  contact that is not just damage?
- how corralative is contact rate to BA?
- Contact rate is measured far less reliably than the swing that produces it —
  +0.857 against bat speed's +0.974. Should the bat-to-ball axis be read off the
  swing instead of the outcome? See
  [does contact stabilize early](../../questions/does-contact-stabilize-early.md).

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
