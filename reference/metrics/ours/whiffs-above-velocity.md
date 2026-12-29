---
type: metric
confidence: measured
updated: 2026-12-13
tags:
  - metric/ours
  - metric/pitching
depends_on:
  - "[[reference/metrics/borrowed/fastball-velocity]]"
implemented_in:
  - "[[baseball_construction/modules/pitch_mix.py]]"
  - "[[baseball_construction/modules/pitcher_traits.py]]"
review: ready-for-human
review_date: 2026-12-13
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Whiffs above velocity

The project's own metric, and the second note in `metrics/ours/`. It asks how
many swings a pitcher misses **beyond what his fastball velocity would
predict** — an attempt to isolate deception from power. It operationalises
[velocity](../../knowledge/pitching/velocity.md); the measurement behind it is
in [velocity columns](../../measurement/velocity-columns.md).

```python
per["swstr_resid"] = per["swstr_rate"] - (slope * per["fb_velo"] + intercept)
per["swstr_per_velo_pct"] = per["swstr_resid"].rank(pct=True) * 100.0
```

A league linear fit of swinging-strike rate on
[fastball velocity](../borrowed/fastball-velocity.md), the residual taken per
pitcher, then ranked. `whiffs above velo` fires at the 90th percentile of the
residual.

## This is the project conditioning correctly

Everything in [conditioning](../../method/conditioning.md) is a case of a
comparison going wrong. **This is the counterexample.** Whiff rate and velocity
are confounded — harder throwers miss more bats — so a raw whiff leaderboard
rewards arm strength and calls it deception. Residualising on the confound is
exactly the right move, it is done at the league level rather than per
subgroup, and the result is ranked rather than quoted as a rate.

It is worth saying plainly because the vault has so far only recorded the
project getting this wrong.

## But the adjustment is small, and the tag is mostly raw whiff rate

**Measured** on `statcast_2025.parquet`, 544 pitchers with 150+ fastballs
(`FF`/`SI`/`FT` with recorded speed) and 300+ pitches; speed is the pitcher's
mean fastball release speed, swinging-strike rate uses all pitches, one equal
weight per pitcher:

```
swstr_rate = 0.00429 × fb_velo − 0.28283     r = +0.398,  R² = 0.158
```

Velocity explains **16%** of the variance in swinging-strike rate. For an
ordinary least squares residual that fixes the rest arithmetically:

| | |
|---|---|
| variance velocity removes | 15.8% |
| **corr(residual, raw whiff rate)**, Pearson | **+0.917** |
| same, Spearman | +0.900 |

So `whiffs above velo` ranks pitchers very nearly the way a raw whiff
leaderboard would: 44 of the 55 pitchers in the raw top decile are also in the
residual's. An earlier version of this note said "92% the same", which was
wrong: the figure is a Pearson r, not a share of matching ranks. **The name
promises more separation from velocity than the fit can deliver** — not because
the method is wrong, but because the confound it removes is weaker than it
sounds.

That is a finding about baseball, not about the code: velocity matters much
less to missing bats than the folk model says.

## What is left in the residual

If 84% of whiff variance is not velocity, something else is. Candidates the
project already computes, against all-pitch swinging-strike rate (same 544
pitchers, Pearson):

| | r |
|---|---|
| effective speed | +0.411 |
| fastball velocity | +0.398 |
| release extension | +0.156 |
| arm angle | +0.101 |

Extension holds up almost exactly when radar velocity is held fixed (+0.156 →
+0.154, partial correlation) — but not when perceived velocity is: +0.031. Its
contribution is the effective speed it buys, which this residual, built on
`release_speed`, does not see; see
[extension](../../knowledge/pitching/extension.md). Everything else —
movement, spin, sequencing, location — is unmeasured here and is where the
remaining variance has to live.

**A residual is not an explanation.** It is the part of a number that one named
cause does not account for, and calling it "deception" names a hypothesis, not
a measurement.

## Reliability is the real problem

The residual inherits the reliability of its noisy term, and swinging-strike
rate is the noisy term. **Measured** on `statcast_2025.parquet`, all-pitch
swinging-strike rate, each pitcher's pitches alternated into two halves in the
order they were thrown (game date, game, at-bat, pitch number), up to the
stated count per half:

| per half | pitchers | r |
|---|---|---|
| 25 pitches | 782 | +0.113 |
| 50 pitches | 726 | +0.234 |
| 150 pitches | 572 | +0.437 |

`k` is 196.8, 164.0 and 193.6 pitches at the three sizes — roughly 190.
Alternating in stored row order instead gives +0.233, +0.339 and +0.504 on the
same 782, 726 and 572 pitchers and the same pitches; the thrown order is the
honest one, because it keeps each half spread across the season rather than
relying on how the file happens to be sorted. See
[reliability](../../method/reliability.md).

Velocity contributes essentially nothing to the uncertainty. Its `k` is about
0.1 fastballs (**measured** on the same file, each pitcher's fastballs with
speed and extension recorded, alternated in thrown order: r = +0.996 on 709
pitchers at 25 per half, +0.998 on 620 at 50, +0.999 on 400 at 150). So **the
residual is nearly as unreliable as the raw rate, and a little worse**. On the
400 pitchers with 150 pitches and 150 fastballs per half, using half-specific
fastball speed and the full-season slope, the residual's r is +0.417 against
the raw rate's +0.476. Neither reaches r = 0.5 at 150 pitches per half.

The project gates the tag at the 90th percentile of this. `reliability.py`
assigns `SwStr_pct` a stabilization sample of **150**, and a tag fires above
half of it. The gate is handed batters faced (`pitcher_traits.py:859`), so
the floor is 75 batters faced. Counted in pitches, 150 per half gives
r = +0.437 on all pitches (+0.417 for the residual), which once read as an
optimistic threshold. Counted in the gate's own unit it is **conservative**:
**measured** on `statcast_2025.parquet`, each pitcher's plate appearances
alternated into halves in thrown order, swinging-strike rate on canonical
whiffs gives r = +0.665 at 75 batters faced per half (445 pitchers) and
+0.752 at 150 (187 pitchers). See [reliability](../../method/reliability.md).

## Traps

- **It is a residual, so it is signed and centred on zero.** A pitcher at the
  50th percentile is not average at missing bats; he is average *given his
  velocity*.
- **The fit is refit per season pool.** A pitcher's residual can move because
  the league threw harder, with nothing about him changing.
- **Linear.** Nothing checks whether whiff rate is linear in velocity, and the
  top of the velocity range is thin.
- **It conditions on velocity and nothing else**, so a pitcher with elite
  movement is credited with deception he may be getting from shape.

## Open questions

- Does residualising on effective speed instead change the tag's membership?
  It correlates slightly better with whiffs.
- What happens to the residual if extension is added to the fit? It is the one
  other measured term that survives controlling for velocity.
- Is the relationship linear? A quadratic or a spline would be one line of
  code and has never been tried.

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
