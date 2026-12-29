---
type: knowledge
confidence: measured
updated: 2026-12-13
tags:
  - knowledge/hitting
depends_on:
  - "[[reference/metrics/borrowed/barrel-rate]]"
review: ready-for-human
review_date: 2026-12-13
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Damage

What happens after the collision. [Contact](contact.md) ends the moment the bat
meets the ball; damage is everything downstream of that, and it is a separate
skill measured on a separate denominator — **per batted ball**, not per swing
and not per plate appearance.

That denominator is the whole problem with the concept, and it is dealt with in
the conditioning section below.

## The three measures, and what each is worth

**Measured** on `statcast_2025.parquet`, 124,357 batted balls with exit
velocity, in mutually exclusive groups (code 6 first, then the rest of the
≥ 95 mph balls, then everything else). Mean xwOBA uses the non-null estimates:

| group | definition | share of BBE | BBE | xwOBA |
|---|---|---|---|---|
| [barrel](../../metrics/borrowed/barrel-rate.md) | Statcast code 6 | 8.6% | 10,732 | **1.181** |
| hard-hit, not a barrel | exit velocity ≥ 95 mph, [defined in barrel rate](../../metrics/borrowed/barrel-rate.md) | 32.4% | 40,319 | 0.442 |
| everything else | — | 58.9% | 73,306 | 0.208 |

An earlier version of this note printed hard-hit at 41.1% and everything else
at 50.3%, as though the three rows partitioned batted balls. They did not: 41.1%
is the *inclusive* hard-hit rate and contains the barrels. The xwOBA column was
already per exclusive group; only the shares change. The 72,751 non-null
estimates behind the last row are 555 fewer than its balls.

A barrel is worth **2.7 times** a hard-hit ball that is not a barrel
(1.181 / .442), and a hard-hit ball just over twice an ordinary one. The gap
between the top two rows is why hard-hit rate alone is not the damage gate —
`power bat` reads the mean of the barrel and hard-hit percentiles
([barrel rate](../../metrics/borrowed/barrel-rate.md)). Hard-hit on its own is
common enough to be only half-descriptive of anyone, at 41.1% of batted balls
counting the barrels.

Note that hard-hit's 95 mph and the barrel's 97.5 mph floor are close but the
metrics are not — the barrel also requires the angle, and that is nearly all of
the difference in value.

## Damage is the least repeatable thing about a hitter

**Measured** on `statcast_2025.parquet`, 389 batters with 50+ batted balls per
half (the xwOBAcon row requires a non-null estimate on each counted ball);
xwOBA per plate appearance, 215 batters with 200+ PA endings per half, standard
wOBA denominator in each half. Split halves are chronological (sorted by
`game_date`, `game_pk`, `at_bat_number`, `pitch_number`, then alternated; see
[reliability](../../method/reliability.md)), except that the
xwOBA per plate appearance row was not in that check:

| | split-half r | Spearman-Brown |
|---|---|---|
| exit velocity | +0.780 | +0.876 |
| barrel rate | +0.702 | +0.825 |
| xwOBA on contact | **+0.630** | +0.773 |
| xwOBA per plate appearance | **+0.611** | +0.759 |

The earlier exit velocity, barrel rate and xwOBA on contact figures (+0.794,
+0.766, +0.675) did not reproduce on 2025 and are replaced; the ordering — the
argument — is unchanged. The xwOBA per plate appearance figure
is the first-printed one and does not reproduce here: an odd/even
stored-row-order recomputation on the same 215 batters gives +0.615, and no
chronological run exists for it.

The chain is monotone from input to outcome — bat speed +0.974, contact rate
+0.857, barrel rate +0.702, xwOBAcon +0.630, xwOBA/PA +0.611 (the first two
from [bat speed](bat-speed.md), on 387 and 389 batters). **The further
downstream a quantity sits, the less of it is the hitter.**

[Bat speed](bat-speed.md), the tool, at +0.974 is far better measured than the
result it produces, and at a matched observation count the gap widens rather
than closing. **The implication is practical: to judge a hitter's power
early, read the swing, not the batted balls.**

Exit velocity is the most reliable of the three because it is an average of a
continuous quantity; barrel rate and xwOBAcon are rates over rare events, and
inherit that noise.

## The conditioning trap, which is the real content of this note

**xwOBA on contact cannot price the contact-for-damage trade, because it is
conditioned on contact.** **Measured**, 476 batters with 150+ swings and 50+
batted balls, split at the medians of bat speed and contact rate:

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

**Done, and the ordering reverses.** Same 2025 data on 458 batters (150+
swings, 50+ batted balls, 100+ PA in the wOBA denominator), xwOBA over the wOBA
denominator:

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
- **Fouls carry an exit velocity.** **Measured** on `statcast_2025.parquet`:
  111,178 exit-velocity rows in 2025 fall outside the batted-ball gate, 111,171
  of them fouls, weakly hit by nature. `bb_type` is the gate that keeps them
  out. Using all 235,535 pitches with exit velocity in place of the 124,357
  batted balls drags mean exit velocity from 88.80 to 83.09 mph (about 6) and
  halves barrel rate, 8.63% to 4.56%. Hard-hit rate falls from 41.05% to 25.49%
  — by about two-fifths, not by half.
- **A barrel is a value definition, not a geometry.** See [barrel
  rate](../../metrics/borrowed/barrel-rate.md) for the measured wedge and why
  the flat "95 mph, 8–32°" rule over-counts by 2.3× (24,217 balls against the
  10,732 barrels).
- **xwOBAcon is an estimate from speed and angle only.** It knows nothing about
  where the ball was hit or who was standing there, which is a feature for
  measuring the hitter and a defect for measuring the outcome.

## Open questions

- Does damage have a spray component the project should separate?
  `compute_batter_spray_stats` exists in `pitch_aggregates.py` and is not
  connected to any of this.
- [Attack angle](attack-angle.md) predicts barrel rate at +0.472 after bat speed
  is held constant (476 batters, 150+ swings and 50+ batted balls). Is damage
  better modelled as speed × geometry than as either one alone?

## Concepts this should link to, not yet written

exit velocity · expected statistics · the run value of an outcome

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
