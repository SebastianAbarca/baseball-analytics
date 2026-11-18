---
type: knowledge
confidence: measured
updated: 2026-11-16
tags:
  - knowledge/hitting
depends_on:
  - "[[reference/metrics/borrowed/barrel-rate]]"
---

# Damage

What happens after the collision. [Contact](contact.md) ends the moment the bat
meets the ball; damage is everything downstream of that, and it is a separate
skill measured on a separate denominator — **per batted ball**, not per swing
and not per plate appearance.

That denominator is the whole problem with the concept, and it is dealt with at
the bottom of this note.

## The three measures, and what each is worth

**Measured** on `statcast_2025.parquet`, 124,357 batted balls:

| | definition | share of BBE | xwOBA |
|---|---|---|---|
| [barrel](../../metrics/borrowed/barrel-rate.md) | Statcast code 6 | 8.6% | **1.181** |
| hard-hit | exit velocity ≥ 95 mph | 41.1% | 0.442 |
| everything else | — | 50.3% | 0.208 |

A barrel is worth **2.7 times** a hard-hit ball that is not a barrel, and a
hard-hit ball just over twice an ordinary one. The gap between the top two rows
is why barrel rate rather than hard-hit rate is the damage gate: hard-hit is
common enough to be half-descriptive of anyone.

Note that hard-hit's 95 mph and the barrel's 97.5 mph floor are close but the
metrics are not — the barrel also requires the angle, and that is nearly all of
the difference in value.

## Damage is the least repeatable thing about a hitter

**Measured**, odd-numbered batted balls against even, 50+ per half:

| | split-half r | Spearman-Brown |
|---|---|---|
| exit velocity | +0.794 | +0.885 |
| barrel rate | +0.766 | +0.868 |
| xwOBA on contact | **+0.675** | +0.806 |
| xwOBA per plate appearance | **+0.611** | +0.759 |

The chain is monotone from input to outcome — bat speed +0.974, contact rate
+0.857, barrel rate +0.766, xwOBAcon +0.675, xwOBA/PA +0.611. **The further
downstream a quantity sits, the less of it is the hitter.**

Compare [bat speed](bat-speed.md) at +0.974. The tool is far better measured
than the result it produces, and at a matched observation count the gap widens
rather than closing. **The implication is practical: to judge a hitter's power
early, read the swing, not the batted balls.**

Exit velocity is the most reliable of the three because it is an average of a
continuous quantity; barrel rate and xwOBAcon are rates over rare events, and
inherit that noise.

## The conditioning trap, which is the real content of this note

**xwOBA on contact cannot price the contact-for-damage trade, because it is
conditioned on contact.** Measured, 476 batters split at the medians of bat
speed and contact rate:

| | n | xwOBAcon | barrel rate |
|---|---|---|---|
| high speed, low contact | 164 | **.398** | .116 |
| high speed, high contact | 74 | .371 | .088 |
| low speed, low contact | 74 | .348 | .072 |
| low speed, high contact | 164 | .326 | .051 |

Read naively this says the hitters who make *less* contact do more damage, and
that selling out is strictly better. It says nothing of the kind. Within each
bat-speed row, lower contact comes with higher xwOBAcon because the balls a
sold-out hitter does hit are the ones he hit well — the ones he missed
entirely have left the denominator. A strikeout is not in xwOBAcon at all.

So damage per batted ball flatters whoever swings hardest, by construction. Any
comparison across hitters of different contact rates has to use a denominator
that keeps the failures in it.

**Done, and the ordering reverses.** Same 2025 data on 458 batters, xwOBA over
the wOBA denominator:

| | xwOBAcon | xwOBA/PA | K% |
|---|---|---|---|
| high speed, high contact | .373 | **.335** | 19.1% |
| high speed, low contact | **.400** | .328 | 26.4% |
| low speed, high contact | .327 | .309 | 17.2% |
| low speed, low contact | .353 | .299 | 26.0% |

Every pair swaps. The hitters who looked better per batted ball are worse per
plate appearance, and the gap is the strikeouts — 26.4% against 19.1% in the top
row. This is the fourth worked form in
[conditioning](../../method/conditioning.md), and
[the swing frontier](swing-frontier.md) carries the full table.

The lesson generalises past this pair: **"damage" quoted per batted ball is a
statement about a hitter's good outcomes only.** It is the right denominator for
asking how hard someone hits a ball and the wrong one for asking whether he
should swing that way.

## Traps

- **Three denominators, one word.** "Damage" per batted ball, per swing and per
  plate appearance give different orderings of the same hitters. Always say
  which.
- **Fouls carry an exit velocity.** 111,178 of them in 2025, weakly hit by
  nature. `bb_type` is the gate that keeps them out, and omitting it drags
  average exit velocity about 6 mph and roughly halves hard-hit rate.
- **A barrel is a value definition, not a geometry.** See
  [barrel rate](../../metrics/borrowed/barrel-rate.md) for the measured wedge
  and why the flat "95 mph, 8–32°" rule over-counts by 2.3×.
- **xwOBAcon is an estimate from speed and angle only.** It knows nothing about
  where the ball was hit or who was standing there, which is a feature for
  measuring the hitter and a defect for measuring the outcome.

## Open questions

- Does damage have a spray component the project should separate?
  `compute_batter_spray_stats` exists in `pitch_aggregates.py` and is not
  connected to any of this.
- [Attack angle](attack-angle.md) predicts barrel rate at +0.472 after bat speed
  is held constant. Is damage better modelled as speed × geometry than as either
  one alone?

## Concepts this should link to, not yet written

exit velocity · expected statistics · the run value of an outcome

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
