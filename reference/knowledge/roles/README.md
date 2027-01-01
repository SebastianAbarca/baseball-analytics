---
type: index
updated: 2026-12-05
tags:
  - knowledge/roles
review: ready-for-human
review_date: 2026-12-05
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Roles

Ten tags, **all ten of them `deployment`** — the whole of that kind and nothing
else. This domain is the only one in [knowledge](../README.md) that is not
about a player's ability at all. It is about what the organisation did with
them.

That makes it the boundary with the prescriptive layer, and the boundary needs
guarding: *how a club used a player* is knowledge, *how a club should use one*
is prescription and lives in the private planning space.

## Not yet written

**Leverage** — the leverage index · the high-leverage arm · when the best
reliever should pitch. Behind `high-leverage arm`, `mop-up duty`.
`compute_pitcher_leverage` is implemented.

**Workload** — usage · the workhorse · the multi-inning reliever · the opener
and the short start. Behind `heavy usage`, `workhorse`,
`multi-inning reliever`, `short-outing starter`, `swingman`, `everyday player`.
`compute_opener_usage` exists.

**The platoon** — the platoon split · the specialist · why the split is a
property of the pitcher as much as the hitter. Behind `platoon specialist`,
and shared with [hitting](../hitting/README.md), where the handedness
attributes live. `compute_platoon_optimization` is implemented.

**Flexibility** — positional versatility · the utility player. Behind
`super-utility`, which is gated on a count of positions rather than a rate and
is therefore deliberately ungated in `reliability.py`.

**Service time and control.** The existing [service
time](../../service-time.md) essay belongs here when it is atomized — it is the
rule that shapes every deployment decision a club makes, and it is the only
subject in this vault that is about the business of the sport rather than the
playing of it.

## A deployment tag is evidence about the club, not the player

`mop-up duty` says a pitcher threw in blowouts. It does not say he is bad —
it says his manager believed so, which is a different claim with a different
error rate. Every note written here should keep that distinction visible,
because the tags read like player descriptions and are not.

This is the same conditioning problem the rest of the vault keeps meeting, in
its organisational form: the sample a player gets is chosen by someone who has
already formed a view, so usage and quality are entangled at the source. See
[conditioning](../../method/conditioning.md), and the survivorship argument in
[does more bat speed stop paying](../../questions/does-more-bat-speed-stop-paying.md),
which is the same hazard seen from the other end.

## Where the code is

`philosophy.py`, `service_time.py`, `temporal.py`, and the leverage, opener and
platoon functions in `pitch_aggregates.py`. Roster construction itself lives in
`team_portrait.py`.

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
