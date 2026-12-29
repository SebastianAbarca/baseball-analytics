---
type: index
updated: 2026-12-05
tags:
  - knowledge
review: ready-for-human
review_date: 2026-12-05
reviewed_by: claude-opus-5-5
human_read: false
---

# Knowledge

What the game actually does, independent of how this project measures it. A
knowledge note explains a concept; the `metrics/` layer says how it is counted
and `measurement/` says which columns carry it. Those two have no map of their
own yet — [the reference index](../README.md) lists them.

This file is the map of the layer. **Most of it is not written yet**, and the
unwritten parts are named here as plain text rather than linked, because the
repository is public and a link to a note that does not exist renders broken.

## Domains

| domain | tags it backs | written |
|---|---|---|
| [Hitting](hitting/README.md) | 18 | **6** |
| [Pitching](pitching/README.md) | 35 | **8** |
| [Defense](defense/README.md) | 10 | 0 |
| [Baserunning](baserunning/README.md) | 7 | 0 |
| [Roles](roles/README.md) | 10 | 0 |
| [Environment](environment/README.md) | — | 0 |

## Why those domains

They are not invented. The dashboard's tag vocabulary is **80 tags**, and the
five domains above partition it exactly — every tag lands in one, none lands in
two, and nothing in the table is a tag that does not exist. That was checked
against `team_portrait.py` rather than assumed, and it is the test any new
domain has to pass.

**Environment is the exception and is included deliberately.** Parks, the
strike zone, the ball and the run environment carry no tags, because they are
not properties of a player. They are still things this project depends on
knowing — `park_effects.py` exists, the 2026 `sz_top` redefinition is an open
question in [zone columns](../measurement/zone-columns.md) — so the domain is
justified by the code and the questions rather than by the vocabulary.

## Folders are domains, not kinds

The project already classifies every tag on a second axis, in
`team_portrait.py`, ordered least controllable to most:

| kind | n | what it is |
|---|---|---|
| attribute | 11 | handedness, delivery geometry — not a season's choice |
| tool | 10 | speed, velocity, arm, spin |
| behavior | 24 | what the player chooses to do |
| result | 25 | what came of it |
| deployment | 10 | what the organisation did with them |

That axis is real and useful — it exists because without it a team fingerprint
could lead with "right-handed hitter", true and useless. But **a folder tree can
express only one hierarchy**, and domain is the one people navigate by. Kind
cuts across domains instead: pitching alone holds 8 attributes, 5 tools, 13
behaviors and 9 results.

Where a note's subject sits on that axis, it says so in its own text. It is not
a folder and it is not frontmatter.

## What a knowledge note is

- **One concept.** If it needs two nouns to name, it is two notes.
- **It explains, it does not count.** The moment a definition, a threshold or a
  fitting procedure appears, that part belongs in `metrics/`.
- **It names what it cannot link.** Unwritten neighbours go under a
  *Concepts this should link to, not yet written* heading as plain text.
- **It carries `confidence:`** — `hunch`, `measured`, `validated` or `settled` —
  and says what was measured to earn it.

## Coverage, and the honest version of it

Eight of the 18 hitting tags have a written concept behind them and two more
have one partly — [the hitting map](hitting/README.md) lists all eighteen.
Pitching adds fourteen: [velocity](pitching/velocity.md) is what `elite velo`,
`plus velo` and `soft tosser` read; [extension](pitching/extension.md) explains
the two extension tags; [release point](pitching/release-point.md) the four
slot and width tags; [spin efficiency](pitching/spin-efficiency.md) `high spin
efficiency`; [movement](pitching/movement.md) `ride four-seam`;
[tunnelling](pitching/tunneling.md) `tunneler`; and
[missing bats](pitching/missing-bats.md) `bat-misser` and `whiffs above velo`.
Across the whole vocabulary that is **22 of 80**, or 24 counting the partial
two.

This used to say 10 of 80, a hand count with no mapping behind it. The mapping
is now written down, which is the only way the number can be checked.

Two caveats on that number, because it will be quoted:

- **The tag-to-note mapping is a judgement, not a check.** Nothing in the repo
  verifies that [swing decisions](hitting/swing-decisions.md) is what explains
  `zone hunter`. It was read from the gates once, it is maintained by hand, and
  it will rot.
- **Coverage is not the goal.** A tag is a claim the dashboard makes; a
  knowledge note is a thing worth understanding. They overlap heavily and they
  are not the same set — nothing in the vocabulary corresponds to
  [the swing frontier](hitting/swing-frontier.md), which is the most useful note
  in the layer.

Pitching is still the largest gap: **35 tags and eight notes**, and 21 of
those tags have no written concept behind them. No subject essay is left
waiting to be atomized into it.

---

- [Reference index](../README.md) · [Home](../../HOME.md)
