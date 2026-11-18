---
type: knowledge
confidence: measured
updated: 2026-11-16
tags:
  - knowledge/hitting
depends_on:
  - "[[reference/measurement/swing-columns]]"
---

# Attack angle

The vertical angle of the barrel at contact, in degrees. Positive is an upward
swing. **Recorded**, like [bat speed](bat-speed.md) — and it is the second real
axis of the swing, because it is the one descriptor that survives controlling
for speed.

Measured from [`attack_angle`](../../measurement/swing-columns.md).

## It is a separate axis, not a proxy

**Measured** on `statcast_2025.parquet`, 476 batters with 150+ swings:

| against | raw | holding bat speed fixed |
|---|---|---|
| [barrel rate](../../metrics/borrowed/barrel-rate.md) | +0.494 | **+0.472** |
| [contact rate](../../metrics/borrowed/contact-rate.md) | −0.477 | **−0.424** |
| xwOBA on contact | +0.367 | +0.285 |

Almost nothing is lost, because attack angle correlates only **+0.241** with bat
speed. Contrast `swing_length`, whose entire relationship to damage is bat speed
wearing a different name: +0.461 against barrel rate raw, **+0.008** once speed
is held constant.

So a hitter has two dials, not one — how hard and how steep — and they trade
against contact in the same direction for different reasons.

## The distribution and the bands

Per-swing, 330,146 tracked swings: p10 **−5.0°**, median **9.4°**, p90 **23.5°**.
Individual swings range far more widely than hitters do.

Per batter, mean attack angle:

| band | batters | mean | contact | barrel | xwOBAcon |
|---|---|---|---|---|---|
| below 2° | 17 | 1.2° | **.819** | .033 | .317 |
| 2–6° | 69 | 4.5° | .790 | .048 | .329 |
| 6–10° | 217 | 8.1° | .750 | .079 | .359 |
| 10–14° | 126 | 11.6° | .721 | .101 | .380 |
| above 14° | 47 | 15.5° | **.699** | **.114** | **.389** |

Monotone in both directions, and most of the league lives in one band: 343 of
476 batters sit between 6° and 14°.

Poles: Davis Schneider at **20.0°**, Kyle Isbel at **−0.4°**.

**The flat swing is not automatically the weak one.** Vladimir Guerrero Jr.
swings at **0.8°** — fourth flattest in the league — with a .123 barrel rate,
above the 10–14° band's average. Geometry is a tendency, not a constraint, and
the band table hides hitters like that.

## The swing is not the ball

Attack angle correlates **+0.514** with a batter's mean launch angle. That is a
real relationship and much weaker than the two being the same thing, which they
are often treated as. The pitch's own plane, where on the barrel the ball meets,
and which pitches a hitter chooses to swing at all sit in between.

`swing_path_tilt` is a third geometric field and correlates only +0.304 with
attack angle, so it is also not redundant. It is unexamined here.

## Reliability

**Measured**, odd-numbered swings against even, 150+ per half: **+0.975**,
Spearman-Brown **+0.987**, n = 385. At a matched 50 observations per half it is
**+0.861** — the single most repeatable thing measured anywhere in this vault,
marginally ahead of bat speed.

As with bat speed, this is a property of the average and not of the swing:
within-batter sd is **11.42°** against a between-batter sd of 4.38°. One swing's
attack angle tells you almost nothing about a hitter.

## Traps

- **A per-pitch mean is wrong.** The column exists on swings only, so dividing
  by pitches mixes a geometry with a swing rate.
- **Tracked on whiffs too.** Measured: present on 98.8% of whiffs, 98.2% of
  fouls and 95.7% of batted balls. Restricting to contact would bias the
  average, since the swings a hitter misses are not his typical swings.
- **Mean attack angle is not "his swing".** The spread within a hitter is more
  than twice the spread between hitters; hitters adjust by count, by pitch and
  by location. The mean is a summary of a distribution, and the distribution is
  wide.
- **Unused in the project.** No module reads it as of 16 November 2026.

## Open questions

- Does attack angle vary by pitch type and location within a hitter in a way
  that is itself a skill? The within-batter spread says there is a lot of room
  for that to be true.
- Is there an optimum, or does steeper simply trade contact for damage without
  limit? The bands are monotone to the edge of the data, same shape as
  [bat speed](bat-speed.md) — see
  [does more bat speed stop paying](../../questions/does-more-bat-speed-stop-paying.md).
- What is `swing_path_tilt` measuring that attack angle is not, given +0.304?
- Attack angle against **attack direction** — the horizontal pair — is not
  examined, and spray is the obvious place it would show up.

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
