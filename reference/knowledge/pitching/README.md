---
type: index
updated: 2026-12-05
tags:
  - knowledge/pitching
review: ready-for-human
review_date: 2026-12-05
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Pitching

**The largest gap in [knowledge](../README.md): 35 tags, fourteen with a written
concept.** Nearly half the vocabulary rests on this domain — 8 attributes,
5 tools, 13 behaviors, 9 results — and no un-atomized subject essay is left
waiting to be broken into it.

The handedness and velocity tags are the ones no cluster below names:
`left-handed pitcher` and `right-handed pitcher` (attributes), and
`elite velo`, `plus velo` and `soft tosser` (tools), which
[velocity](velocity.md) explains. With them, the thirty-five are all named
here.

## Written

| | |
|---|---|
| [Velocity](velocity.md) | the most knowable quantity in the dataset, and 16% of the variance in swinging-strike rate |
| [Extension](extension.md) | as knowable as velocity, and worth only the perceived speed it buys |
| [Release point](release-point.md) | slot, height and width: fixed per pitcher, shaping the pitch, not grading it |
| [Spin rate](spin-rate.md) | near-perfectly knowable, and modestly worth whiffs on four-seamers only |
| [Spin efficiency](spin-efficiency.md) | which spin moves the ball depends on the pitch, and wake confounds it |
| [Movement](movement.md) | break grows as t², so late break is a constant; ride alone does not miss bats |
| [Tunnelling](tunneling.md) | a property of a pair of pitches, and the old score was release height |
| [Missing bats](missing-bats.md) | velocity explains a sixth of it; measured fastball traits leave most unexplained |

Velocity explains `elite velo`, `plus velo` and `soft tosser`; extension
explains `deep extension` and `short extension`; release point explains
`over-the-top`, `sidearm`, `submarine` and `wide release`; spin efficiency
explains `high spin efficiency`; movement explains `ride four-seam`;
tunnelling explains `tunneler`; missing bats explains `bat-misser` and
`whiffs above velo`. Spin rate
fires no tag of its own.

Velocity was taken first for the same reason
[bat speed](../hitting/bat-speed.md) anchored hitting: it is the continuous
physical measurement upstream of everything else, so it sets the scale the rest
of the domain is read against.

## Not yet written

**The pitch itself** is written above. One part stays open: the seam-shifted
wake, [can it be separated?](../../questions/can-seam-shifted-wake-be-separated.md)

**The arsenal** — the pitch mix · pitch classification · the primary pitch ·
arsenal depth. Behind `deep arsenal`, `two-pitch`, `cutter-primary`,
`sinker-baller`, `knuckleballer`. `pitch_mix.py` computes the inputs.

**Sequencing** — the count · pattern and predictability · pace
([tunnelling](tunneling.md) is written). Behind `patterned`, `steady mix`,
`unpredictable`, `count-shifter`, `first-pitch attacker`, `quick pitcher`,
`slow pitcher`.

**Getting outs** — command versus control · contact management
([missing bats](missing-bats.md) is written, and called strikes are covered by
[CSW rate](../../metrics/borrowed/csw-rate.md)). Behind `elite control`,
`plus control`, `walk prone`, `ground-baller`, `fly-ball prone`,
`pitch-to-contact`, `contact suppressor`.

## The pitcher-side zone is not the hitter-side zone

`pitch_aggregates.py` defines `_in_zone` twice under one name, and only the
pitcher path — the 0.833 ft geometric box, a constant fitted to 2,350 ABS
challenge verdicts — carries the 99.8% validation against them. See
[zone columns](../../measurement/zone-columns.md). Any note written here about
the zone inherits that split and should say which side it means.

## Where the code is

`pitcher_traits.py`, `pitcher_archetypes.py`, `pitch_mix.py`,
`spin_efficiency.py`, `tunneling.py`, and the pitcher half of
`pitch_aggregates.py`. This is the best-developed half of the codebase and the
least-developed half of the vault.

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
