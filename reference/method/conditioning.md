---
type: method
confidence: measured
updated: 2026-12-29
review: ready-for-human
review_date: 2026-12-29
reviewed_by: claude-opus-5-5
human_read: false
tags:
  - method/inference
  - method/confounding
---

# Conditioning

A metric's apparent value can be destroyed, or reversed, by a covariate it
happens to correlate with. The number is not wrong; the comparison is.

This is the hazard that sits at the **data to metric** boundary: the arithmetic
is right and the conclusion is still false.

## The worked case

**Measured** on `statcast_2025.parquet`, 387 hitters with 300+ swings carrying
a bat speed, 129 per bat-speed tercile; contact is the legacy three-event whiff
definition, value is `delta_run_exp` per tracked swing. Correlation between
contact rate and run value per 100 swings (`conflicts_2025.py`; scripts and
outputs in [measurement scripts](../measurement-scripts/README.md)):

| | |
|---|---|
| across all hitters | **+0.002** |
| within the slow bat-speed tercile | +0.21 |
| within the mid tercile | +0.23 |
| within the fast tercile | +0.13 |

Unconditioned, contact looks worth exactly nothing. Conditioned, it is worth
something everywhere.

The confound is bat speed, which correlates **−0.545** with contact and
**+0.316** with value (`reliability_measure.py`). High-contact hitters are
slow-bat hitters, slow bats cost runs, and the two effects cancel almost
perfectly in the pooled number. Nothing
about the pooled correlation is miscalculated. It is simply answering a question
nobody asked: *are high-contact hitters more valuable than other hitters* —
rather than *is contact worth having*.

## The second form: ratios inherit their baseline

The same session produced a cleaner version of the trap. Retention percentages —
how much of a group's wOBA survives against better pitching — are confounded
with where the group started. A group that begins low has less to lose.

| contact tercile | vs softest third | vs hardest third | retained |
|---|---|---|---|
| low | .3379 | .3154 | 93.3% |
| mid | .3338 | .3095 | 92.7% |
| high | .3221 | .3206 | 99.5% |

**The sample for this table was not recorded, and it did not reproduce.** It
is kept as dated history, from the session that found the trap. A
rebuild on 2025 (387 hitters, 129 per contact tercile, 300+ tracked swings,
wOBA by fastball-velocity tercile of the opposing pitcher) matched no
combination of pitcher-eligibility floor tried, so the cells are kept as
printed and the pitcher cohort behind them is unknown.

The 99.5% is suggestive and, alone, not trustworthy. What makes the finding
stand up is the **crossing in absolute terms**: the high-contact group is last
against soft pitching and first against hard pitching. A ratio can be
manufactured by its own baseline. An inversion cannot.

**Rule: when a claim rests on a ratio, show the levels.**

## The third form: a ratio of two skills measures neither

The retired `spectrum` score is the project's own worked example. It placed
every hitter on a single power-versus-contact axis, which meant normalising away
the thing a reader wants to know: how much of either the hitter has.

Martín Maldonado scored **66** on the power side; Aaron Judge, **37**. Both are
correct as ratios and neither is useful, because Maldonado's small amount of
contact made his smaller amount of power look dominant. **43% of hitters above
spectrum 80 had an xwOBA below the 40th percentile** — the score was finding
high-variance hitters and reporting them as good ones. These figures are
dated history: a calculation on the retired score, recorded in
[Decisions](../../docs/DECISIONS.md). The cohort it was run on is not stored
locally, its size is not recorded, and the score no longer exists to re-run.

It was replaced by a two-axis plane with both axes absolute and the result
carried in colour, so a hitter who is genuinely both sits in a corner instead of
averaging to the middle. See *Spectrum was removed* in
[Decisions](../../docs/DECISIONS.md).

**Rule: keep axes absolute and let the reader see both.** A ratio is a summary
of two numbers that is not a substitute for either.

## What to do

- Report conditioned, or report both, and say which is which.
- Name the covariate you conditioned on. "Contact is worth +0.2" is incomplete;
  "within bat-speed tercile" is the claim.
- Prefer an inversion or a crossing to a ratio when one is available.
- If a metric is only ever meaningful conditioned, the display should not offer
  it unconditioned. [Contact rate](../metrics/borrowed/contact-rate.md) is in
  that position.

## Relation to the project's existing unit traps

[Decisions](../../docs/DECISIONS.md) already documents a family of these under
"Unit traps that produced wrong tags" — ranks treated as rates, `pfx` in feet
read as inches, spin efficiency that was a clipped constant. Those are failures
of *what the number is*. This one is a failure of *what the number is compared
against*, and it leaves no trace in the data: every value is correct and
in-range.

That makes it harder to catch than a unit bug, because no validation check on
the column can see it. It is visible only in the design of the comparison.

## The fourth form: a conditioned denominator cannot price its own condition

xwOBA on contact is computed over batted balls. So it cannot be used to ask
whether trading contact for damage is worth it — the plate appearances the trade
costs are not in the denominator.

**Measured** on `statcast_2025.parquet` by `hitting-knowledge.py`, 476 batters
with 150+ swings and 50+ batted balls, split at the medians of mean tracked bat
speed and contact rate:

| | n | xwOBAcon |
|---|---|---|
| high speed, low contact | 164 | **.398** |
| high speed, high contact | 74 | .371 |
| low speed, low contact | 74 | .348 |
| low speed, high contact | 164 | .326 |

Within each speed level, the **lower**-contact group does more damage per
batted ball. Read at face value this says selling out for power is free. It is
an artifact: the balls a sold-out hitter fails to hit have left the
denominator, and a strikeout appears nowhere in xwOBAcon.

This is the inverse of the contact-rate case above. There the problem was a
*pooled* comparison that needed stratifying; here the metric is already
conditioned, and the conditioning is on one of the two axes being compared. No
amount of stratification fixes it — the denominator has to change.

**This one was tested rather than argued.** The same four cells, recomputed
over plate appearances instead of batted balls. **Measured** on 458 batters with
150+ swings, 50+ batted balls and 100+ PA in the wOBA denominator (cells of
70 / 159 / 159 / 70 in table order; xwOBA per PA is the summed expected
numerator over the summed wOBA denominator; `reliability_measure.py`):

| | xwOBAcon | xwOBA/PA |
|---|---|---|
| high speed, high contact | .373 | **.335** |
| high speed, low contact | **.400** | .327 |
| low speed, high contact | .327 | .308 |
| low speed, low contact | .353 | .297 |

An earlier version of this table printed .328 / .309 / .299 for the last three
per-PA cells. Both versions reproduce on the same 458 batters: this table
leaves out the 481 sacrifice bunts, which carry a zero wOBA denominator, while
`pitch_aggregates.py:162–167` adds them to the numerator, as
[denominator choice](denominator-choice.md) does. The argument is unchanged.

Every pair swaps, in the predicted direction, for the predicted reason: the
strikeout gap between the top two rows is 26.4% against 19.1%. A diagnosis of
this kind is cheap to make and should be confirmed by changing the denominator
and watching the sign move — if it does not move, the diagnosis was wrong.

**Rule: when a metric's denominator is one of the quantities in the tradeoff,
it cannot measure the tradeoff.** Use a denominator upstream of the choice —
per plate appearance, or per swing. See
[the swing frontier](../knowledge/hitting/swing-frontier.md).

A second reading of the same data shows the first form and this one are the same
error seen from two sides. Measured per plate appearance, contact rate
correlates **+0.087** with value pooled and **+0.376** holding bat speed fixed;
bat speed correlates +0.413 pooled and **+0.531** holding contact fixed (same
458 batters, Pearson and partial Pearson on hitter xwOBA per PA;
`reliability_measure.py`). An earlier version printed +0.093 / +0.371 /
+0.396 / +0.516; those also reproduce, from `hitting-knowledge.py`, whose
contact and per-PA definitions differ slightly, and they are the figures
[the swing frontier](../knowledge/hitting/swing-frontier.md) prints. Pooling
hides both axes behind each other, and conditioning recovers both at once.

## The project already does this correctly, once

Every case above is a comparison going wrong. The counterexample is
`pitch_mix.py`:

```python
per["swstr_resid"] = per["swstr_rate"] - (slope * per["fb_velo"] + intercept)
```

Whiff rate and velocity are confounded — harder throwers miss more bats — so a
raw whiff leaderboard rewards arm strength and calls it deception. The module
fits the confound at league level, takes the residual per pitcher, ranks it,
and gates `whiffs above velo` on the rank. That is the right move, made for
the right reason, before this vault existed.

It also shows the limit of the technique. **Measured** on
`statcast_2025.parquet` by `missing_bats_2025.py`, 544 pitchers with 150+
fastballs (FF, SI, FT) and 300+
pitches: velocity explains only **15.8%** of swinging-strike rate, so the
residual correlates **+0.917** with the raw rate it was supposed to separate
from. Conditioning cannot remove more confounding than the confounder
contains, and a weak confound leaves the ranking almost unchanged —
[whiffs above velocity](../metrics/ours/whiffs-above-velocity.md).

**Rule: after residualising, report how much variance the confounder actually
held.** Without it a reader cannot tell a correction from a rename.

## What this does not cover

- **Causal identification.** Conditioning fixes a comparison; it does not earn a
  causal claim. The contact figures are cross-sectional across hitters, so they
  say nothing about one hitter changing.
- **Colliders.** Conditioning on the wrong variable manufactures associations
  rather than revealing them. Nothing here establishes which covariates are safe
  to condition on; that needs the causal structure, not more data.
- **Survivorship**, which is a different hazard — a conditioned comparison on a
  sample that excludes the failures is still wrong. See
  [does more bat speed stop paying](../questions/does-more-bat-speed-stop-paying.md),
  where survivorship removes the whole of the evidence, and
  [survivorship](survivorship.md) for the selection measured.

## Open questions

- Is there a cheap screen for this? Something that flags any metric whose pooled
  correlation with value is near zero while its within-stratum correlations are
  not.
- Which other displayed metrics are in contact rate's position — only meaningful
  conditioned, currently shown pooled?

---

- [Reference index](../README.md) · [Home](../../HOME.md)
