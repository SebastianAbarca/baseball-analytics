---
type: method
confidence: measured
updated: 2026-12-05
tags:
  - method/inference
review: ready-for-human
review_date: 2026-12-05
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Survivorship

A sample gate sets a minimum for the observations behind each estimate. A
150-swing minimum selects on swing volume itself, which depends on playing
time, swing frequency and tracking coverage. A 300-pitch minimum for a
pitcher selects on workload, which depends on role and continued opportunity
to pitch. Performance can affect who gets those opportunities. When it does,
the players who clear the gate can differ systematically from the population
the analysis aims to describe. [Reliability](reliability.md)

## Batters who clear the tracked-swing gate average higher bat speed

Savant counts competitive swings for its leaderboard qualification. That
count is unavailable locally, so the worked case counts all tracked swings
with recorded `bat_speed`.
[Bat-tracking leaderboard](../measurement/bat-tracking-leaderboard.md)

**Measured** on `statcast_2025.parquet` by `slice5_2025.py`, using local
regular-season swings with recorded bat speed. Each batter's mean uses
that batter's tracked swings, and each batter has equal weight in the
group means.

| Tracked swings per batter | Batters | Tracked swings | Mean bat speed (mph) |
|---|---:|---:|---:|
| 1–149 | 194 | 12,382 | 67.8108 |
| 150+ | 478 | 317,764 | 69.2801 |

The qualifying group averaged **1.4693 mph faster** than the below-gate
group in the table, and their distributions overlap substantially. Across
all 672 batters with any recorded bat speed (330,146 tracked swings in the
same sample), tracked-swing count and mean bat speed had Pearson
**r = +0.246601**, with one observation per batter.

## The gate changes who the estimates describe

The gate leaves each qualifying batter's mean over the same swings intact.
It changes the mix of batters behind a group average, the reference pool
for a percentile and potentially the association between speed and an
outcome. The measured gap establishes a difference in observed mean speed
between the groups. It does not identify why individual batters got more
swings or how the gate changes the speed–value relationship. Means based
on fewer swings can also be noisier, so the spread below the gate alone
cannot establish how much true bat speed varies there.

The contact and damage comparisons describe their qualifying cohorts.
Using value per plate appearance keeps strikeouts in the outcome while
retaining the playing-time gate. [Bat speed](../knowledge/hitting/bat-speed.md)

If fast swings paired with poor contact cost some hitters playing time,
the qualifying sample can underrepresent that combination. The tracked-swing
comparison measures selection on observed speed and leaves the existence
and location of a break-even open.
[The bat-speed break-even](../questions/does-more-bat-speed-stop-paying.md)

## Check who gets through the gate

- [ ] Name the target population, the observation counted and the gate.
  Ask what gives a player enough opportunities to qualify.
- [ ] Count players and observations above and below the gate. Compare
  their measured distributions and record who has no usable observations.
- [ ] Repeat the outcome comparison across feasible gates and report each
  cohort and the uncertainty of its estimates. Limit the claim to the
  observed population when excluded players' outcomes are unavailable.

---

- [Reference index](../README.md) · [Home](../../HOME.md)
