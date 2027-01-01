---
type: question
confidence: measured
updated: 2026-12-13
tags:
  - questions/reliability
  - questions/hitting
review: ready-for-human
review_date: 2026-12-13
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Does contact stabilize earlier than outcome metrics?

**Open.** Partially measured; the comparison that would answer it has not been
run.

If bat-to-ball and swing-decision rates settle at far lower sample sizes than
damage and batted-ball outcomes, then a young hitter's contact and chase numbers
are informative long before his ISO is — which would change what you can say
about a player with 150 plate appearances.

## The stack beneath it

| layer | note |
|---|---|
| knowledge | [contact](../knowledge/hitting/contact.md) |
| metric | [contact rate](../metrics/borrowed/contact-rate.md) |
| measurement | [swing columns](../measurement/swing-columns.md), and `description` |
| method | split-half reliability, Spearman-Brown, [conditioning](../method/conditioning.md) |

## What is already known

**Measured** on `statcast_2025.parquet`, 387 batters with 150+ tracked swings
per half, uncapped, halves alternated in thrown order (game date, game, at-bat,
pitch). Contact rate counts swinging strike, blocked swinging strike and foul
tip as whiffs. The second row is history: it was first printed in commit
7f4fdec (17 November 2026) with no sample, plate-appearance split or pitcher
cohort recorded:

| quantity | split-half r | Spearman-Brown |
|---|---|---|
| contact rate | +0.852 | +0.920 |
| a hitter's wOBA gap vs hard minus soft pitching | +0.073 | +0.136 |

A thrown-order re-run gives +0.850 and +0.919 for contact rate, so the printed
figures stand. The second row **did not reproduce**: rebuilding it with pitcher
terciles by mean fastball velocity (1+, 50+, 100+ and 150+ fastballs for pitcher
eligibility) on the same 387 batters gave r between −0.057 and −0.007, so the
original plate-appearance split and pitcher cohort are unknown. The rebuilt gap
is still not repeatable, so the reading below survives; the +0.073 itself is
unverified.

So contact is highly repeatable at 150 swings per half, and the velocity gap is
not repeatable at all. The second row is what makes the first one useful: the
design detects real variation when there is real variation, so a flat result
from it means the thing is flat rather than the method being weak.

**Measured** 16 November 2026 on `statcast_2025.parquet`, a different design:
odd against even `pitch_number` within each plate appearance, 150+ per half,
using `pitch_aggregates`' canonical swing sets (n is batters):

| quantity | split-half r | Spearman-Brown | n |
|---|---|---|---|
| contact rate | +0.862 | +0.926 | 376 |
| [chase rate](../metrics/borrowed/chase-rate.md) | +0.796 | +0.887 | 368 |
| [zone-swing rate](../metrics/borrowed/zone-swing-rate.md) | +0.627 | +0.771 | 364 |
| [discrimination](../metrics/ours/discrimination.md) | +0.564 | +0.722 | 358 |

Contact re-measures at +0.862 against the +0.852 above under a different swing
filter — close enough to treat the design as stable.

**This partly answers the question and partly contradicts the hunch below.** The
expected ordering was that swing and chase rates stabilise fastest. They do not:
contact rate is the most repeatable of the four, chase is second, and
discrimination — the axis `zone hunter` gates on — is last. Differencing two
rates to remove a shared driver costs reliability, which the hunch did not
anticipate.

What is still **not** measured is the half of the comparison that gives the
question its point. ISO, BABIP and strikeout rate have not been through this
design, so whether the swing rates stabilise earlier than *outcome* metrics
remains open.

## What would settle it

A reliability curve rather than a single number: split-half r as a function of
the sample-size floor, run on the same hitters, for contact, chase, strikeout
rate, ISO and BABIP. The answer is the *ordering* of the curves and where each
one crosses a usable threshold.

Expected shape, and this is a **hunch**, not a result: swing and chase rates
stabilize fastest, strikeout rate close behind, ISO and BABIP slowest. If that
is what comes back, the question closes and becomes a line in
[Decisions](../../docs/DECISIONS.md) about what may be claimed at low PA.

## Blockers

- **One season is cached.** Split-half within 2025 is available; year-over-year
  is not, and year-over-year is the stronger test.
- **The as-of problem.** [TODO](../../docs/TODO.md) § 3 — historical profiles
  deliberately include later completed seasons, which is fine retrospectively
  and unusable for prediction unless frozen at the prediction date. Any use of
  this for young-player forecasting hits that wall first.
- **Survivorship**, again. Reliability measured on hitters who got enough
  swings says nothing about the ones who did not.

## The answer changes shape once the swing itself is measured

Every metric in the table above is an **outcome**. The bat-tracking columns
measure the **input**, and they are not in the same league.

**Measured** on `statcast_2025.parquet`, 150+ swings per half (batted-ball
rows also need 50+ batted balls), uncapped, halves alternated in thrown order,
the design the [damage](../knowledge/hitting/damage.md) note also uses. The
[bat-tracking columns](../measurement/contact-point-columns.md) are the
swing's own record; the outcome rows are what the swing produced:

| quantity | split-half r | Spearman-Brown | n |
|---|---|---|---|
| `swing_path_tilt` | +0.992 | +0.996 | 387 |
| `swing_length` | +0.988 | +0.994 | 387 |
| [attack angle](../knowledge/hitting/attack-angle.md) | +0.975 | +0.987 | 387 |
| [bat speed](../knowledge/hitting/bat-speed.md) | +0.974 | +0.987 | 387 |
| contact rate | +0.857 | +0.923 | 389 |
| exit velocity | +0.780 | +0.876 | 389 |
| [barrel rate](../metrics/borrowed/barrel-rate.md) | +0.702 | +0.825 | 389 |
| xwOBA on contact | +0.630 | +0.773 | 389 |
| xwOBA per plate appearance | **+0.611** | +0.759 | 215 |

The first four and contact rate re-run within 0.01 of the printed figures. The
exit-velocity, barrel and xwOBA-on-contact rows did not: an earlier version
printed +0.794, +0.766 and +0.675 (n 384 / 384 / 383), which do not reproduce
in thrown order, and the corrected values are lower. The per-PA row is at 200+
plate appearances per half; its split is described in
[damage](../knowledge/hitting/damage.md).

Contact rate re-measures at +0.857 here against +0.862 above — the design is
stable across the two runs.

**The gap is not a sample-size artifact**, which was the first thing to rule
out, since the outcome rates are computed over fewer events. Capped at an
identical 50 observations per half, same design, the ordering is unchanged:

| quantity | split-half r | n |
|---|---|---|
| attack angle | +0.861 | 525 |
| bat speed | +0.854 | 525 |
| contact rate | +0.530 | 530 |
| barrel rate | +0.444 | 389 |
| xwOBA on contact | +0.427 | 389 |

The xwOBA-on-contact figure was printed as +0.399 and did not reproduce in
thrown order; the other rows are within 0.01 of a re-run.

So the honest answer to the question as posed is: **the metrics that stabilize
early are the ones that describe what the hitter did, not what resulted.** Bat
speed after 25 swings (+0.776, 582 batters) is better known than barrel rate
after 100 batted balls (+0.664, 273 batters), capped halves in thrown order.

The ordering is monotone along the causal chain, and that is the shape of the
finding: **bat speed .974 → contact rate .857 → barrel rate .702 → xwOBAcon
.630 → xwOBA per PA .611.** Each step adds something that is not the hitter —
the pitch, the defence, the sequencing — and each step costs reliability. The
quantity the project most wants to know is the one it can measure least well.
The per-PA figure is at 200+ PA per half (215 batters); at 100+ it falls to
+0.550 (348 batters).

When this was first written it carried a caveat — that a reliable measure of
something irrelevant is still irrelevant, and nothing here connected the swing
columns to value. **Both halves of that caveat have since been measured, and the
answer went the other way.**

**Noise, not change.** Bat speed splits at +0.974 odd/even within a season
(387 batters, 150+ swings per half; +0.970 on a re-run) and +0.965 across the
two date halves of the same season (335 batters with 100+ competitive swings
per half, from Savant leaderboards not stored locally). A date split can admit
real mid-season change and an interleaved split cannot, so the 0.009 between
them bounds how much hitters actually move. They barely do. The instability of
the outcome metrics is therefore sampling noise, not players changing.

**And upstream wins on prediction.** First half of 2025 against second-half run
value, 335 batters (two Savant date pulls, 100+ competitive swings each; not
stored locally, so not re-run here):

| first-half predictor | second-half run value |
|---|---|
| bat speed | **+0.228** |
| blast rate | +0.226 |
| *run value itself* | **+0.119** |
| whiff rate | +0.072 |
| squared-up rate | −0.012 |

**A hitter's bat speed forecasts his next half-season's run value about twice as
well as his own run value does.** So the chain does not merely describe which
numbers are stable — the stable end of it is the useful end, because the
unstable end is too noisy to forecast even itself.

## Half the explanation was wrong

The chain was read here as causal depth: each step toward the outcome adds
something that is not the hitter. That is true and it is not the whole story,
because the upstream quantities in that table were also the *continuous* ones,
and a binary rate has a per-observation noise floor a continuous measurement
does not.

The two were separated by holding causal depth fixed. Intercept position and
whiff rate are properties of the **same swings**, recorded by the same system,
at the same point in the chain — one continuous, one binary. **Measured** on
`statcast_2025.parquet`, swings with both intercepts (see
[contact-point columns](../measurement/contact-point-columns.md)), capped
halves in thrown order, 582 / 525 / 387 batters at 25 / 50 / 150:

| per half | mean intercept depth | whiff rate |
|---|---|---|
| 25 | **+0.703** | +0.444 |
| 50 | **+0.830** | +0.529 |
| 150 | **+0.934** | +0.717 |

At equal sample size the continuous measure wins throughout, by about three
times the data at the low end and more than five at the high — whiff rate needs
150 swings to reach what intercept depth reaches in about 27. (The 27 is a
crossover: the smallest cap per half at which depth's split-half r reaches
whiff rate's at 150. In a thrown-order re-run on canonical swings with both
intercepts it is 28 swings for the y column on 579 batters and 26 for x on 581;
see [contact-point columns](../measurement/contact-point-columns.md).) So
measurement type is a separate lever from causal depth, and the original
ordering was right for partly the wrong reason. The arithmetic behind both is
in [reliability](../method/reliability.md), which also makes stabilization
points computable rather than borrowed — the thing this question has been
circling since it was written.

One caveat that applies to the whole table: these reliabilities are properties
of *averages*. Within a batter, single swings vary more than batters do — bat
speed's within-batter sd is 8.97 mph (668 batters with two or more tracked
swings) against a between-batter sd of 3.85 (672 batters). The +0.974 is what
averaging 150 swings buys.

## Why it matters beyond itself

- [TODO](../../docs/TODO.md) § 4, the talent estimate's missing age adjustment,
  needs to know which metrics carry signal early before an age curve can be
  fitted per metric.
- It is the measurable core of the broader "can young-player development be
  predicted" question, which in its original form is not answerable here at
  all — the dataset is MLB regular season only, so there are no prospects in it.
- `reliability.py` and the project's refusal to shrink already encode a position
  on this. A measured stabilization ordering would let that position cite a
  number.

## Open sub-questions

- Is discrimination — zone-swing minus chase — more or less repeatable than
  contact? It is the project's stated skill axis for `zone hunter`.
- Does the ordering differ for pitchers' equivalents?
- Does a metric's split-half reliability predict its year-over-year reliability,
  or do they diverge because of real year-to-year change in the player?

---

- [Reference index](../README.md) · [Home](../../HOME.md)
