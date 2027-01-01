---
type: index
updated: 2026-12-05
tags:
  - knowledge/environment
review: ready-for-human
review_date: 2026-12-05
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Environment

**No tags.** The other five domains in [knowledge](../README.md) partition the
80-tag vocabulary exactly; this one sits outside it, because a park is not a
property of a player and cannot be a tag.

It is here anyway, because every measurement in this vault is taken inside
conditions that move, and three of them already have open questions pointed at
them.

## Not yet written

**The strike zone** — the rulebook zone · the called zone · the ABS zone · the
2026 redefinition. The existing [strike zone](../../the-strike-zone.md) essay is
the source.
[Zone columns](../../measurement/zone-columns.md) carries the live question:
whether the 2026 `sz_top` change moves Statcast's `zone` field as well as the
geometric path, because if it moves only one, **the series break differs by
metric** and every zone-based trend crosses it at a different place.

**The park** — park factors · elevation and air density · dimensions versus
altitude. `park_effects.py` exists, and `spin_efficiency.py` already carries a
per-park elevation table and thins air density by it — Coors is about 18%
thinner — so the project models this for pitch movement and nowhere else.

**The ball** — the drag coefficient · why a season's home run rate can move
without anyone changing. The one environmental factor with no column at all,
which is exactly why it needs a note: it is invisible in the data and shows up
as unexplained drift in everything else.

**The era** — the run environment · rule changes as series breaks. Behind the
recurring problem that [barrel rate](../../metrics/borrowed/barrel-rate.md) is
a *value* definition, so the wedge should drift as scoring drifts, and nothing
checks whether it has.

## Why this domain earns its place

A measurement taken in two environments is two measurements. Most of this
vault's method notes are about comparisons that go wrong inside one season —
[conditioning](../../method/conditioning.md) and
[reliability](../../method/reliability.md) both assume the conditions hold
still. This domain is where the assumption itself gets examined, and it is the
first place to look when a metric moves and no player did.

## Where the code is

`park_effects.py`, the elevation table in `spin_efficiency.py`, and the zone
constants in `pitch_aggregates.py`. `temporal.py` handles season boundaries.

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
