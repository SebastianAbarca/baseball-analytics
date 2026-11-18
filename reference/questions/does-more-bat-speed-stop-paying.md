---
type: question
confidence: measured
updated: 2026-11-16
depends_on:
  - "[[reference/knowledge/hitting/swing-frontier]]"
tags:
  - question/hitting
---

# Does more bat speed stop paying?

In basketball the three-point shot has a break-even: below roughly 34% it stops
being worth taking, and a team that keeps shooting past that point is overtuned
rather than optimised. [The swing frontier](../knowledge/hitting/swing-frontier.md)
has the same structure — speed buys damage and costs contact — so it should have
the same kind of limit. Where is it?

## What is measured

Through the top of the league, **it has not arrived yet.** By bat-speed decile,
2025, 476 batters:

| decile | bat speed | contact | barrel | xwOBAcon |
|---|---|---|---|---|
| 8 | 71.3 | .719 | .108 | .389 |
| 9 | 72.3 | .713 | .114 | .400 |
| 10 | 74.3 | .697 | **.140** | **.425** |

The last step is the largest gain in barrel rate anywhere on the curve, not a
flattening. Contact keeps falling at the same steady rate it falls everywhere
else. Nothing in this sample looks like a break-even.

## The honest denominator does not change the answer

The objection to the table above was that xwOBAcon cannot see the strikeouts, so
it was recomputed **per plate appearance** on 458 batters —
[the swing frontier](../knowledge/hitting/swing-frontier.md) carries the method.
The cost of bat speed is now visible and it is large: strikeout rate runs
**15.8% in the slowest decile to 25.9% in the fastest.** It is still not enough.

| decile | bat speed | K% | xwOBA/PA |
|---|---|---|---|
| 8 | 71.3 | 23.8% | .327 |
| 9 | 72.3 | 23.8% | .333 |
| 10 | 74.3 | **25.9%** | **.349** |

The last step is **+0.016**, one of the largest gains on the curve, against a
league value of .320. Ten points of strikeouts bought .055 of xwOBA and the
trade was still worth making at every rung.

Part of why: **walk rate rises with bat speed as well**, 7.4% to 9.5%. The
threat of damage is itself worth something, so the cost of selling out is not
purely the strikeouts.

## The one hint of a ceiling, on ten hitters

In one-mph bands the curve finally bends — and the bend is made of almost
nothing:

| bat speed | batters | xwOBA/PA | K% |
|---|---|---|---|
| 73 | 22 | .339 | 25.5% |
| 74 | 13 | **.373** | 25.9% |
| 75 | 5 | .366 | 23.5% |
| 76 | 5 | **.306** | 28.8% |

The drop at 76 mph is **five hitters**. So is the plateau at 75. This is the
same shape as the earlier 39-hitter flattening above 73 mph and it deserves the
same treatment: a hint, not a result. It is recorded here so that it is not
rediscovered as news.

## Why that answer should not be believed

**Survivorship removes exactly the hitters who would mark the cutoff.** The
sample is batters who took 150+ swings in the major leagues in 2025. A hitter
who swung at 78 mph and could not make enough contact to stay was optioned or
released, and is not in it. The cutoff, if it exists, is defined by the people
the filter removes.

An earlier run at the 300+ swing threshold found value per 100 swings flattening
above about 73 mph — and it rested on 39 hitters, which is a hint and not a
result. That flattening is the only trace of a limit found so far, and the
tighter the playing-time filter, the harder survivorship bites.

**It is also cross-sectional.** Stanton swinging at 79.0 mph tells us about
Stanton, not about what happens if a 70 mph hitter adds nine.

**The conditioning objection is now closed.** It used to be the first thing to
raise here — xwOBAcon cannot see strikeouts — and the per-PA recompute above
removes it. What it did not remove is survivorship or the cross-sectional
design, which are the two that actually matter. See
[conditioning](../method/conditioning.md).

## What would settle it

- ~~A per-plate-appearance denominator.~~ **Done** 16 November 2026. It was the
  cheapest step and it did not change the answer, which is itself worth knowing:
  the result was not an artifact of the denominator.
- **Within-hitter, across seasons.** The same hitter's bat speed and outcomes
  over several years is the only design that answers the prescriptive version of
  the question. Requires seasons that are not cached locally.
- **Minor-league or spring data**, where the hitters who failed are still in the
  sample. Without them the survivorship problem has no fix.

## Why it matters beyond hitting

This is the general shape of the overuse-of-analytics worry: a strategy is
correct on the margin, everyone adopts it, and the optimum moves. Baseball's
version shows up twice — here, in one hitter's swing, and in the regular-season
versus playoff mix where variance is priced differently. The frontier note
records the individual case; the team case is in the private planning space and
not in this vault.

---

- [Reference index](../README.md) · [Home](../../HOME.md)
