---
type: index
updated: 2026-12-05
tags:
  - knowledge/defense
review: ready-for-human
review_date: 2026-12-05
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Defense

Ten tags, and an unusual shape: **8 of the 10 are results and only 2 are
tools**. Defense is the domain where this project describes outcomes almost
exclusively and says least about the ability behind them — which is itself the
first thing a note here should address.

## Not yet written

**Catching** — framing · blocking · the throw and pop time. Behind `elite
framer`, `poor framer`, `good blocker`, `bad blocker`, `cannon arm`, `quick
pop`. Six of the ten tags are catcher tags, so this domain is mostly about one
position. A seventh, `controls runners`, is the other half of the same contest
and belongs here for that reason, but it is a **pitcher** tag —
`compute_runner_control` ranks pitchers, not catchers.

`compute_catcher_framing` and `load_catcher_poptime` are implemented, and
framing carries the highest stabilization threshold in the whole project at
**1000** — more than three times any other metric. The
[framing metric](../../metrics/ours/framing.md) is written; the knowledge note
behind `elite framer` and `poor framer` is not.

**Fielding everywhere else** — range · positioning and alignment · the error
and what it hides. Behind `elite defender`, `plus defender`,
`defensive liability`. The feed carries `if_fielding_alignment` and
`of_fielding_alignment`, and nothing in this vault has looked at them.

## Why it is thin, and why that may be correct

Defensive value is the hardest thing in the sport to measure from this feed.
Statcast gives where the ball went and who was standing there, not what the
fielder could have reached. The three non-catcher tags rest on external
metrics rather than on anything computed here.

A note written in this domain should therefore be honest about the gap between
the concept and the available measurement, in the way
[conditioning](../../method/conditioning.md) is about comparisons: **the
question is not what the number says, it is what the number could possibly
know.**

## Where the code is

The catcher work is in `pitch_aggregates.py` — `compute_catcher_framing`,
`frameable_mask`, `load_catcher_poptime`. There is no fielding module.

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
