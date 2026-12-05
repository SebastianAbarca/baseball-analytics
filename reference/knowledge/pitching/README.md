---
type: index
updated: 2026-12-05
tags:
  - knowledge/pitching
---

# Pitching

**The largest gap in [knowledge](../README.md): 35 tags, nine with a written
concept.** Nearly
half the vocabulary rests on this domain — 8 attributes, 5 tools, 13 behaviors,
9 results — and three of the six un-atomized subject essays are waiting to be
broken into it.

The handedness and velocity tags are the ones no cluster below names:
`left-handed pitcher` and `right-handed pitcher` (attributes), and
`elite velo`, `plus velo` and `soft tosser` (tools), which
[velocity](velocity.md) explains. With them, the thirty-five are all named
here.

## Written

| | |
|---|---|
| [Velocity](velocity.md) | the most knowable quantity in the dataset, and worth 16% of whiff rate |
| [Extension](extension.md) | as knowable as velocity, and worth only the perceived speed it buys |
| [Release point](release-point.md) | slot, height and width: fixed per pitcher, shaping the pitch, not grading it |

Velocity explains `elite velo`, `plus velo` and `soft tosser`; extension
explains `deep extension` and `short extension`; release point explains
`over-the-top`, `sidearm`, `submarine` and `wide release`.

Velocity was taken first for the same reason
[bat speed](../hitting/bat-speed.md) anchored hitting: it is the continuous
physical measurement upstream of everything else, so it sets the scale the rest
of the domain is read against.

## Not yet written

**The pitch itself** — spin rate · spin efficiency · movement and break · the
seam-shifted wake. Behind `high spin efficiency` and `ride four-seam`. Two
existing essays cover much of this already and are the obvious source:
[spin efficiency](../../spin-efficiency.md) and
[pitch movement and break](../../pitch-movement-and-break.md).

**The arsenal** — the pitch mix · pitch classification · the primary pitch ·
arsenal depth. Behind `deep arsenal`, `two-pitch`, `cutter-primary`,
`sinker-baller`, `knuckleballer`. `pitch_mix.py` computes the inputs.

**Sequencing** — tunneling · the count · pattern and predictability · pace.
Behind `tunneler`, `patterned`, `steady mix`, `unpredictable`, `count-shifter`,
`first-pitch attacker`, `quick pitcher`, `slow pitcher`. `tunneling.py` exists.

**Getting outs** — missing bats · called strikes and CSW · command versus
control · contact management. Behind `bat-misser`, `whiffs above velo`,
`elite control`, `plus control`, `walk prone`, `ground-baller`,
`fly-ball prone`, `pitch-to-contact`, `contact suppressor`. The
[whiffs, swings and CSW](../../whiffs-swings-and-csw.md) essay is the source for
the first two.

## The one thing already measured here

The **pitcher-side zone** is not the hitter-side zone. `pitch_aggregates.py`
defines `_in_zone` twice under one name, and only the pitcher path — the 0.833
ft geometric box, a constant fitted to 2,350 ABS challenge verdicts — carries
the 99.8% validation against them.
See [zone columns](../../measurement/zone-columns.md). Any note written here
about the zone inherits that split and should say which side it means.

## Where the code is

`pitcher_traits.py`, `pitcher_archetypes.py`, `pitch_mix.py`,
`spin_efficiency.py`, `tunneling.py`, and the pitcher half of
`pitch_aggregates.py`. This is the best-developed half of the codebase and the
least-developed half of the vault.

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
