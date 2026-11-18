---
type: index
updated: 2026-11-17
tags:
  - knowledge/hitting
---

# Hitting

The only domain in [knowledge](../README.md) with notes in it. Eighteen tags in
the vocabulary rest on this material: 3 attributes, 8 behaviors, 7 results.

## Written

| | |
|---|---|
| [The swing frontier](swing-frontier.md) | the curve a hitter picks a point on |
| [Bat speed](bat-speed.md) | the most reliably measured thing in the feed |
| [Attack angle](attack-angle.md) | the second axis, the one that survives controlling for speed |
| [Contact](contact.md) | bat on ball, conditioned on having swung |
| [Damage](damage.md) | what happens after the collision |
| [Swing decisions](swing-decisions.md) | the gap between two swing rates is the skill |

## Not yet written

**Approach** — aggression · two-strike approach · pitch recognition · the walk.
The first three sit behind `patient`, `free swinger` and `aggressive`; the
fourth is the only outcome in this domain the hitter and the pitcher both
author, and `walk machine` currently rests on nothing written.

**Outcome quality** — exit velocity · expected statistics · the run value of an
outcome. Named by [damage](damage.md), which cannot finish its argument without
the third: every denominator question in this vault ends at what a plate
appearance is worth.

**Batted-ball direction** — pull and oppo · launch distribution · the shift and
its ban. Four tags (`pull-heavy`, `oppo bat`, `air-ball bat`, `ground-ball bat`)
rest here and `compute_batter_spray_stats` already computes the inputs, so this
is the cheapest gap in the domain to close.

**Handedness and the platoon split.** Three attribute tags, and the concept is
shared with [roles](../roles/README.md), where the deployment side lives.

## Where the code is

`hitter_traits.py`, `hitter_archetypes.py`, and the batter half of
`pitch_aggregates.py`. The bat-tracking columns that
[bat speed](bat-speed.md) and [attack angle](attack-angle.md) rest on are read
by **none** of them.

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
