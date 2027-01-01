---
type: knowledge
confidence: measured
updated: 2026-12-05
tags:
  - knowledge/hitting
depends_on:
  - "[[reference/metrics/ours/discrimination]]"
review: ready-for-human
review_date: 2026-12-05
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Swing decisions

Whether to swing at all. It sits one step before
[contact](contact.md), which conditions on the swing having happened, and it is
a different skill: a hitter can be excellent at choosing and poor at executing.

**Swinging less is not discipline. Swinging at strikes and not at balls is.**
That distinction is the whole reason the project has a `zone hunter` tag rather
than a low-swing-rate tag.

## The skill is the gap, not either rate

Zone-swing rate and chase rate both mostly measure aggression. The difference
between them measures judgment. **Measured** on `statcast_2025.parquet`, 484
batters with 150+ pitches on each side of Statcast zone 1-9, using canonical
swing events and excluding null `zone` from every rate:

| | vs first-pitch swing% | vs overall swing% |
|---|---|---|
| [zone-swing rate](../../metrics/borrowed/zone-swing-rate.md) | +0.816 | +0.868 |
| [chase rate](../../metrics/borrowed/chase-rate.md) | +0.505 | +0.861 |
| [discrimination](../../metrics/ours/discrimination.md) | +0.290 | **−0.037** |

The −0.037 is the finding. Both components are substantially aggression; their
difference is almost purely not. A hitter who swings at everything and a hitter
who swings at nothing can have the same discrimination, which is what makes it
a judgment measure rather than a temperament one.

This generalises: **when two rates share a driver, the difference often carries
the signal and each rate alone carries the driver.**

## It is independent of bat-to-ball

Chase rate and strikeout rate correlate **+0.02** (a code comment at
`hitter_traits.py:103`; season and sample not recorded), so approach and
contact are genuinely separate axes. That is unusual, because the contact axis
has to be gated through strikeout rate: strikeout rate and contact rate
correlate −0.88 (a code comment at `hitter_traits.py:112`, sample not
recorded), so the strikeout gate stands in for contact. Chase rate needs no
such stand-in, because it is not a proxy for anything else.

A consequence for reading a player: `patient` and `rarely strikes out` carry
independent information, while `high-K` and a low contact rate are close to the
same claim twice.

## What the gap costs

Differencing two rates compounds the noise in both. **Measured** on
`statcast_2025.parquet`, odd against even `pitch_number` within each plate
appearance, canonical swing and whiff events, null `zone` excluded. Contact:
376 batters with 150+ swings per half. Chase: 368 with 150+ out-of-zone
pitches per half. Zone swing: 364 with 150+ in-zone pitches per half.
Discrimination: 358 with 150+ on each side per half:

| | split-half r | Spearman-Brown |
|---|---|---|
| contact rate | +0.862 | +0.926 |
| chase rate | +0.796 | +0.887 |
| zone-swing rate | +0.627 | +0.771 |
| discrimination | **+0.564** | **+0.722** |

So the axis `zone hunter` gates on is the least repeatable of the four. The
gate reads the within-season percentile of the **talent** difference
(`talent.py:326-350`, stored as `SwingDiscrim_pct`) when it exists, and falls
back to the raw-rate difference (`hitter_traits.py:228-233`, `:325-330`). The
project bought independence from aggression and paid for it in reliability, and
nothing in the docs states the second half of that trade.

## Traps

- **Low swing rate is not discipline.** It is temperament, and it correlates
  with both chase and zone-swing at about +0.86.
- **Raw zone-swing rate restates `aggressive`.** At +0.816 against first-pitch
  swing rate it is above the containment threshold that retired other tags.
- **A difference of two noisy rates is noisier than either.** Read a single
  season's discrimination as a weak signal, not a settled trait.
- **The zone is a choice.** Chase and zone-swing both depend on where the edge
  is drawn, and this project draws it two different ways — see
  [zone columns](../../measurement/zone-columns.md).

## Open questions

- Is discrimination separable by pitch type? Judgment against breaking balls is
  plausibly a different skill from judgment against fastballs. Nothing tests
  that, and no code computes it: both paths pool all pitches
  (`pitch_aggregates.py:219-245`, `talent.py:96-115`). Should one exist?
- Does discrimination predict anything beyond its components — walk rate,
  wOBA, or next-season performance? See
  [the question](../../questions/does-discrimination-predict-anything.md).
- Is there a count-state version? Swing decisions in 0-2 and 3-0 are different
  problems, and a season rate averages over both.

## Concepts this should link to, not yet written

aggression · two-strike approach · pitch recognition · the walk

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
