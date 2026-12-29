---
type: knowledge
confidence: measured
updated: 2026-12-29
review: ready-for-human
review_date: 2026-12-29
reviewed_by: claude-opus-5-5
human_read: false
tags:
  - knowledge/hitting
depends_on:
  - "[[reference/metrics/borrowed/contact-rate]]"
  - "[[reference/metrics/borrowed/barrel-rate]]"
---

# The swing frontier

A hitter cannot maximise [contact](contact.md) and [damage](damage.md) at the
same time, so he picks a point on a curve. This is the closest thing baseball
has to basketball's shot-selection tradeoff, and unlike most analogies of that
shape **it is a real choice made by one person**, not an accounting identity
across a roster.

The two dials are [bat speed](bat-speed.md) and [attack angle](attack-angle.md),
and they are nearly independent of each other at +0.241.

## The trade, measured

**Measured** on `statcast_2025.parquet` by `hitting-knowledge.py`, as is every
table in this note not marked as Savant's ([measurement
scripts](../../measurement-scripts/README.md)). 476 batters with 150+ swings
and 50+ batted balls, by decile of mean tracked bat speed (47–48 batters per
decile):

| decile | bat speed | contact | barrel | hard-hit | xwOBAcon |
|---|---|---|---|---|---|
| 1 | 64.0 | .805 | .030 | .280 | .301 |
| 2 | 66.1 | .772 | .042 | .334 | .311 |
| 3 | 67.3 | .766 | .060 | .360 | .339 |
| 4 | 68.3 | .760 | .072 | .394 | .347 |
| 5 | 69.1 | .756 | .084 | .416 | .367 |
| 6 | 69.8 | .734 | .087 | .409 | .367 |
| 7 | 70.4 | .734 | .086 | .421 | .367 |
| 8 | 71.3 | .719 | .108 | .453 | .389 |
| 9 | 72.3 | .713 | .114 | .464 | .400 |
| 10 | 74.3 | .697 | .140 | .485 | .425 |

Ten mph of bat speed costs eleven points of contact and buys a barrel rate
nearly five times larger. [Attack angle](attack-angle.md) produces the same
shape on its own axis: contact .819 → .699 across its bands while barrel rate
goes .033 → .114.

## The frontier is a constraint, and it is measurable as one

If speed and contact were independent traits, a quarter of hitters would be
above the median in both. **Measured: 74 of 476, or 15.5%.** The corner is
thinner than chance — which is what it means for a tradeoff to be real rather
than merely observed.

It is not *empty*, and that matters. Seventy-four hitters are above median in
both, and the best of them are the best hitters in baseball. Five of them, with
swings and batted balls in the sample: Soto 1,055 and 446, Carroll 1,220 and
413, Rice 887 and 368, Alvarez 353 and 138, Suzuki 1,088 and 411:

| | bat speed | contact | barrel | xwOBAcon |
|---|---|---|---|---|
| Juan Soto | 70.9 | .776 | .182 | **.491** |
| Corbin Carroll | 73.0 | .752 | .145 | .455 |
| Ben Rice | 71.6 | .788 | .155 | .449 |
| Yordan Alvarez | 74.8 | .776 | .138 | .437 |
| Seiya Suzuki | 71.2 | .760 | .168 | .435 |

So the frontier is a budget, not a law. Hitters are distributed along it and a
few sit further out than the rest.

## Reading the frontier wrong

The obvious test — which quadrant has the best xwOBA on contact — gives the
wrong answer, and it is instructive:

| | n | xwOBAcon |
|---|---|---|
| high speed, low contact | 164 | **.398** |
| high speed, high contact | 74 | .371 |
| low speed, low contact | 74 | .348 |
| low speed, high contact | 164 | .326 |

The "best of both" corner comes **second**, behind the hitters who gave up
contact. That is not a finding about hitting; it is the denominator talking.
xwOBAcon is computed over batted balls, so the plate appearances a sold-out
hitter loses to strikeouts never enter it. Damage per contact must rise when you
make less contact on purpose.

**A frontier cannot be priced with a metric conditioned on one of its axes.**
Pricing it needs a denominator that keeps the failures. See
[conditioning](../../method/conditioning.md), where this is the fourth worked
instance of the same error.

## Priced on the right denominator

**Measured** 16 November 2026 — 458 batters with 150+ swings, 50+ batted balls
and 100+ plate appearances in the wOBA denominator, using the project's own
xwOBA construction from `_contact_quality_flags`: Statcast's estimate on batted
balls, the actual wOBA value on everything else. The sample pools to xwOBA
**.320**, wOBA .327, K% 21.8%, BB% 8.4%; the whole league, 181,167 plate
appearances in the wOBA denominator, pools to .316, .323, 22.2% and 8.4%. That
closeness is the check that the construction is sound. Eighteen batters from the
tables above are missing here because they clear 150 swings without clearing 100
plate appearances in the wOBA denominator, so the cell counts run 70/159 rather
than 74/164.

**The ordering reverses.**

| | n | xwOBAcon | **xwOBA/PA** | K% |
|---|---|---|---|---|
| high speed, high contact | 70 | .373 | **.335** | 19.1% |
| high speed, low contact | 159 | **.400** | .328 | 26.4% |
| low speed, high contact | 159 | .327 | .309 | 17.2% |
| low speed, low contact | 70 | .353 | .299 | 26.0% |

Within each speed level the order flips. The **higher**-contact group is worth
more per plate appearance and less per batted ball, because the sold-out
hitter's extra strikeouts are finally in the denominator — 26.4% against 19.1%
in the top two rows. The corner wins, as it should.

This is the conditioning prediction tested rather than asserted, and it held.

## Both axes carry value, and neither shows it alone

Correlation with xwOBA per plate appearance, on the per-PA sample above
(Pearson, and partial Pearson for the second column;
[conditioning](../../method/conditioning.md) prints a second measurement, from
`reliability_measure.py`, whose contact and per-PA definitions differ
slightly: +0.087 / +0.376 / +0.413 / +0.531):

| | raw | holding the other fixed |
|---|---|---|
| bat speed vs xwOBA/PA | +0.396 | **+0.516** |
| contact vs xwOBA/PA | **+0.093** | **+0.371** |

Contact's raw correlation with value is essentially zero, and conditioning on
bat speed recovers +0.371 — the same disappearance
[contact](contact.md) records at +0.007 against its own value measure. The
confound is bat speed and it eats the entire signal in both directions: bat
speed's own figure *rises* once contact is held fixed.

So the frontier is not a case of one axis mattering. **Both do, and a pooled
correlation hides each behind the other.**

## Does more speed keep paying per plate appearance?

Through the whole league, yes:

| decile | bat speed | contact | K% | BB% | barrel | xwOBA/PA |
|---|---|---|---|---|---|---|
| 1 | 64.0 | .807 | 15.8% | 7.4% | .029 | .294 |
| 3 | 67.3 | .760 | 21.3% | 8.4% | .068 | .309 |
| 5 | 69.1 | .752 | 21.0% | 8.2% | .085 | .321 |
| 7 | 70.5 | .736 | 22.9% | 8.3% | .095 | .321 |
| 8 | 71.3 | .716 | 23.8% | 8.6% | .110 | .327 |
| 9 | 72.3 | .716 | 23.8% | 8.7% | .111 | .333 |
| 10 | 74.3 | .695 | **25.9%** | **9.5%** | **.147** | **.349** |

Ten points of strikeout rate is the price, and it is paid: .294 to .349 is a
large spread in a metric whose league value is .316. The 9→10 step is
**+0.016**, among the largest on the curve, so there is still no turning point —
see [does more bat speed stop
paying](../../questions/does-more-bat-speed-stop-paying.md) for the one hint of
a ceiling and why it cannot be trusted.

An unexpected part of the mechanism: **walk rate rises with bat speed too**,
7.4% to 9.5%. The damage threat buys free passes, which partly offsets the
strikeouts rather than compounding them.

## Why the shape of the curve is still unknown

The decile table rises to the edge of the data with no turning point, which
would suggest more speed always pays. Two reasons not to believe that yet:

- **Survivorship removes exactly the evidence that would settle it.** These are
  hitters who got 150+ swings in the majors. Anyone whose contact collapsed when
  he sold out for damage was optioned or released, so the failures are absent by
  construction. The sample cannot see the cutoff it is being asked about.
- **It is cross-sectional.** Comparing different hitters at different bat speeds
  says nothing about what happens when *one* hitter swings harder. That needs
  multiple seasons. When this was measured only 2025 was on disk; tracked bat
  speed is now in the local 2023–2026 files too (checked 29 December 2026),
  and the within-hitter analysis has not been run.

The question has its own note: [does more bat speed stop
paying](../../questions/does-more-bat-speed-stop-paying.md).

## There is a third leg, and it answers the corner question

[Squared-up rate](../../metrics/borrowed/squared-up-rate.md) — how much of the
swing's energy reaches the ball — correlates **−0.434** with bat speed. It is
not an independent dial, it is a third leg of the same trade, and its corner is
thin in the same way: 90 of 524 batters above median on both speed and squaring
up, **17.2%** against 25%. **This section's figures are dated history:** they
are borrowed from Savant's 2025 regular-season leaderboard (100+ swings,
published competitive bat speed and squared-up rate per contact), pulled when
the squared-up note was written. The pulls were not stored, so none of them can
be re-measured here.

That resolves what this note could previously only ask. The corner is **a real
second route, not a lucky draw.** From Savant's run-value leaders:

| | bat speed | squared-up | blast/swing |
|---|---|---|---|
| Giancarlo Stanton | **80.6** | .299 | .165 |
| Aaron Judge | 76.9 | .344 | .170 |
| **Juan Soto** | **73.6** | **.398** | **.218** |
| Luis Arráez | 62.5 | .457 | **.021** |

Soto blasts more than Stanton while swinging **seven mph slower**, by squaring
up near the top of the league. That is the mechanism behind his .491 xwOBAcon at
merely above-median contact — he is not an outlier draw on two dials, he is
elite on a third. The four hitters' figures are from the same Savant 2025
leaderboard, not re-measured.

And Arráez is the control that keeps the story honest: he squares up *more* than
Soto and blasts at .021, because squaring up multiplies a bat speed he does not
have. **The legs are factors, not alternatives.** Being excellent at one of them
with nothing behind it produces nothing.

## Traps

- **Keep both axes absolute.** The project already retired a score that
  collapsed this plane into one ratio; it rated Martín Maldonado 66 and Aaron
  Judge 37 (as recorded in [Decisions](../../../docs/DECISIONS.md); the season
  and scored sample are not recorded). A ratio of two skills measures neither —
  [conditioning](../../method/conditioning.md).
- **The frontier is the league's, not a hitter's.** A cross-sectional curve is
  the envelope of many different people's constraints. One hitter's own tradeoff
  could be steeper or flatter, and nothing here measures it.
- **Independence does not transfer up a level — unverified.** An earlier version
  said that across the 30 clubs on-base and damage are uncorrelated at −0.01.
  The metrics, season and qualification behind it were not recorded, and no
  definition tried reproduces it: a 2025 trial (30 clubs, 183,092 PA-ending
  rows) gave club OBP against ISO +0.511, against barrel rate +0.303 and
  against hard-hit rate +0.438. Under common definitions the correlation is
  clearly positive, so the −0.01 is not a finding. The distinction it was
  meant to support, a team mix that is not a frontier against an individual
  swing that is, rests on the argument alone.

## Open questions

- The per-PA pricing above is still cross-sectional, so it says what *kind* of
  hitter is worth more, not what happens when one hitter swings harder.
- xwOBA per plate appearance is the least reliable link in the damage chain —
  **+0.611** split-half as first printed, which does not reproduce; an odd/even
  recomputation on the same 215 batters (200+ PA endings per half) gives
  +0.615 ([damage](damage.md) has the table and its split convention). The
  frontier is priced in the noisiest currency available, which is unavoidable
  and worth remembering before ranking individuals on it.
- Squaring up trades against bat speed *across* hitters. Does it within one?
  That is what decides whether a hitter picks a point on this leg or is born on
  it, and it is the same unanswered question as the main axis.
- Is there a club-level relationship between on-base and damage, and is it
  zero, as first claimed, or positive? The first claim (−0.01) is unrecorded
  and a common-definition trial contradicts it; it needs a recorded definition
  before anyone quotes it either way.
- Does the frontier move with the run environment, which is what would make it a
  prescriptive target rather than a description?

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
