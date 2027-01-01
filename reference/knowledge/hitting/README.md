---
type: index
updated: 2026-12-05
tags:
  - knowledge/hitting
review: ready-for-human
review_date: 2026-12-05
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Hitting

The hitting part of [knowledge](../README.md). Eighteen tags in the
vocabulary rest on this material: 3 attributes, 8 behaviors, 7 results.

## Written

| | |
|---|---|
| [The swing frontier](swing-frontier.md) | the curve a hitter picks a point on |
| [Bat speed](bat-speed.md) | among the most reliably measured things in the feed |
| [Attack angle](attack-angle.md) | the second axis, the one that survives controlling for speed |
| [Contact](contact.md) | bat on ball, conditioned on having swung |
| [Damage](damage.md) | what happens after the collision |
| [Swing decisions](swing-decisions.md) | the gap between two swing rates is the skill |

## Which tags have a written concept

Maintained by hand, and it will rot — nothing checks it. A tag counts as
**written** when a note above explains the quantity its gate reads
(`hitter_traits.py`), **partly** when the gate reads several things and only
some are explained. Read from the gates on 5 December 2026.

| tag | kind | gate reads | concept |
|---|---|---|---|
| `patient` | behavior | chase rate, low | **written** — [swing decisions](swing-decisions.md) |
| `free swinger` | behavior | chase rate, high | **written** — [swing decisions](swing-decisions.md) |
| `zone hunter` | behavior | discrimination | **written** — [swing decisions](swing-decisions.md) |
| `aggressive` | behavior | first-pitch swing% and chase% | partly — chase only |
| `pull-heavy` | behavior | spray | not yet |
| `oppo bat` | behavior | spray | not yet |
| `air-ball bat` | behavior | launch distribution | not yet |
| `ground-ball bat` | behavior | launch distribution | not yet |
| `power bat` | result | barrel + hard-hit composite | **written** — [damage](damage.md) |
| `plus power` | result | barrel + hard-hit composite | **written** — [damage](damage.md) |
| `weak contact` | result | contact-quality composite | **written** — [damage](damage.md) |
| `gap hitter` | result | extra-base rate, spray-confirmed, HR/FB ceiling | partly — damage, not spray |
| `high-K` | result | strikeout rate | **written** — [contact](contact.md) |
| `rarely strikes out` | result | strikeout rate | **written** — [contact](contact.md) |
| `walk machine` | result | walk rate | not yet |
| `left-handed hitter` | attribute | `stand` | not yet |
| `right-handed hitter` | attribute | `stand` | not yet |
| `switch hitter` | attribute | `stand` | not yet |

**Eight written, two partly, eight not.** The strikeout tags count as written
because [contact](contact.md) explains the bat-to-ball skill that drives them;
strikeout rate is still a result, and the two-strike approach behind it is not
written.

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
