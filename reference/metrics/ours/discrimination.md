---
type: metric
confidence: measured
updated: 2026-12-13
tags:
  - metrics/hitting
  - metrics/ours
depends_on:
  - "[[reference/metrics/borrowed/zone-swing-rate]]"
  - "[[reference/metrics/borrowed/chase-rate]]"
implemented_in:
  - "[[baseball_construction/modules/team_portrait.py]]"
  - "[[baseball_construction/modules/talent.py]]"
  - "[[baseball_construction/modules/hitter_traits.py]]"
review: ready-for-human
review_date: 2026-12-13
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Swing discrimination

The project's own metric, not a borrowed one. `SwingDiscrim`.

```
discrimination = zone-swing rate − chase rate
```

Strikes attacked minus balls chased. It operationalizes
[swing decisions](../../knowledge/hitting/swing-decisions.md), and it exists
because neither component measures judgment on its own.

## Definition and fitting

There is no fitting — it is a difference of two rates, with one firm rule about
*which* rates. From `team_portrait.py`:

> it has to be differenced from the RAW rates here rather than from their
> percentiles downstream: a percentile of a difference is not the difference of
> two percentiles.

Inputs: Statcast `zone` (1–9 is in-zone), and `description` in `SWING_EVENTS`
to count swings. The stored rates are `ZSwing_pct` and `OSwing_pct`
(`chase_pct`); the talent path uses the `ZSwing_pct` and `OSwing_pct`
estimates. Both paths pool all pitches: no pitch-type breakdown exists
anywhere in the code (`pitch_aggregates.py:219-245`, `talent.py:96-115`).

**Two computation sites exist, and they do not produce the same number:**

| site | differenced from |
|---|---|
| `team_portrait.py` | the raw season rates |
| `talent.py` `DERIVED_H` | the two **talent estimates** |

Both respect the rule above — neither differences percentiles — but one
subtracts observed rates and the other subtracts shrunk estimates. The
within-season percentile of the **talent** difference (`talent.py:326-350`,
stored as `SwingDiscrim_pct`) takes precedence for `zone hunter`; the
raw-rate difference (`team_portrait.py:3441-3443`) is the fallback
(`hitter_traits.py:228-233`, `:325-330`).

## Validation state

**Validated on the thing it was built for: decorrelation from aggression.**

| | vs first-pitch swing rate |
|---|---|
| zone-swing rate alone | +0.81 |
| discrimination | **+0.26** |

Project figures, 2,040 qualified batter-seasons 2021–25 (as reported in
`team_portrait.py:3434-3438`; floor not recorded). **Reproduced here**,
measured on `statcast_2025.parquet`, 484 batters with 150+ pitches on each side
of Statcast zone 1–9, canonical swings, null `zone` excluded from every rate:
**+0.816 → +0.290**, and against overall swing rate **+0.868 → −0.037**.

That second pair is the stronger result. Both components correlate about +0.86
with how often the hitter swings; the difference correlates −0.04. The
differencing removes the shared driver almost exactly, which is the clearest
evidence that what remains is judgment.

**Not validated** against anything downstream. Nothing here shows discrimination
predicts walk rate, wOBA, or next season's performance. It is a clean measure of
a real thing whose consequences are unmeasured, beyond one preliminary split:
[does discrimination predict anything?](../../questions/does-discrimination-predict-anything.md)

## Known limits

**It is the least reliable of the four swing metrics.** **Measured** on
`statcast_2025.parquet`, odd against even `pitch_number` (the pitch's number
within its plate appearance), canonical swings, null `zone` excluded, 358
batters with 150+ in-zone pitches and 150+ out-of-zone pitches in each half:

| | split-half r | Spearman-Brown |
|---|---|---|
| discrimination | **+0.564** | **+0.722** |

Compare contact rate's +0.862 (376 batters with 150+ canonical swings in each
half) and chase rate's +0.796 (368 batters with 150+ out-of-zone pitches in
each half), same split. Differencing buys independence from aggression and pays
for it in noise, because the errors of both terms survive the subtraction. A
single season's value is a weak signal.

It also inherits the zone question. **Measured** on `statcast_2025.parquet`,
483 batters with complete zone data and geometry and 150+ pitches on each side
under both definitions: against the 0.833-ft geometric zone it reads .373
rather than .386, with the batter ordering preserved at r = 0.971 — [zone
columns](../../measurement/zone-columns.md).

## What consumes it

`zone hunter` fires at the **83.5th percentile** or above, moved down from 85
when the gates were rejudged against the following season's actual rates.
Evidence string: *"attacks strikes and lays off balls"*.

Distinct from `patient`, which is chase alone and says nothing about whether the
hitter does damage on the strikes he does swing at.

Hitters who clear the gate repeatedly, per `hitter_traits.py:321-322` (seasons
and source sample not recorded): **Corey Seager**
in three separate seasons, **Kyle Tucker** and **Brandon Belt** in two, with
**Javier Báez** at the bottom twice.

## Traps

- **It is a difference, so its percentile is not its components'.** Ranking the
  difference and differencing the ranks give different answers, and only the
  first is meaningful.
- **A middling value is ambiguous.** Zero discrimination can mean indifference
  to the zone or a wild hitter who happens to balance; the metric cannot
  separate those without the levels.
- **Reliability is low enough to matter at the gate.** At r = 0.564 a hitter
  near the 83.5th percentile is plausibly a coin flip between tagged and
  untagged. The tag agreement probability is not measured: the gate is a
  constant (`hitter_traits.py:110`) and the correlation alone does not supply
  it.

## Open questions

- **Do the two paths ever disagree about a `zone hunter`?** The talent
  difference takes precedence, but how often the raw fallback would have
  tagged differently is unmeasured. This is another instance of one name over
  two implementations, like the whiff sets in
  [TODO](../../../docs/TODO.md) § 1 *Found since*.
- Does discrimination predict anything? Walk rate is the obvious first test —
  [now a question note](../../questions/does-discrimination-predict-anything.md).
- Per pitch type, and per count state. Both are plausibly different skills, and
  no pitch-type version exists in the code.
- Would a ratio or a log-odds form be more reliable than the raw difference?

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
