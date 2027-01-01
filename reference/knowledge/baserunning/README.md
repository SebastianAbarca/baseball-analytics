---
type: index
updated: 2026-11-17
tags:
  - knowledge/baserunning
review: ready-for-human
review_date: 2026-12-05
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Baserunning

Seven tags, and the cleanest separation of **tool from behavior from result**
anywhere in the vocabulary: 3 tools, 3 behaviors, 1 result. Running fast,
choosing to run, and succeeding are three different things, and this domain is
the one place the project already keeps them apart by construction.

## Not yet written

**Speed** — sprint speed · the difference between top speed and first-step
quickness. Behind `elite speed`, `fast`, `station-to-station`. `sprint_speed`
carries a stabilization threshold of **50**, the lowest of any rate metric in
the project, which is what a physical measurement looks like beside a rate —
the same pattern as [bat speed](../hitting/bat-speed.md) and for the same
reason, set out in [reliability](../../method/reliability.md).

**The decision to run** — stolen base attempts · the break-even success rate ·
taking the extra base. Behind `high steal attempts`, `low steal attempts`,
`extra base taker`, and the `SB_attempts` threshold of **8**, by far the
smallest number in `STABILIZATION`.

**Succeeding** — stolen base rate and what it costs to be caught. Behind
`high steal rate`.

## The break-even is the interesting part

A caught stealing costs more than a stolen base gains, so the decision has a
break-even success rate in exactly the way a three-point shot does. Unlike
[the swing frontier](../hitting/swing-frontier.md), that threshold is
**arithmetic rather than empirical**: both outcomes have run values, so the
answer follows from them rather than from a regression. The two run values are
deliberately not quoted here — nothing in this project computes them, and the
figures that circulate are the kind this vault has already been burned by
twice.

That makes baserunning the easiest place in the vault to write a *prescriptive*
note that is actually defensible, and it needs the run-value note that
[damage](../hitting/damage.md) is also waiting on.

It is also the domain where the attempt rate and the success rate must never be
read together without conditioning: a runner with a 100% success rate who went
twice has told you nothing, and `SB_attempts: 8` is the project's existing
answer to that.

## Where the code is

`hitter_traits.py` holds the steal tags; sprint speed comes in through
`ingest.py` from a Savant leaderboard. There is no baserunning module.

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
