---
type: metric
confidence: measured
updated: 2026-11-17
tags:
  - metric/ours
  - metric/pitching
depends_on:
  - "[[reference/metrics/borrowed/fastball-velocity]]"
implemented_in:
  - "[[baseball_construction/modules/pitch_mix.py]]"
  - "[[baseball_construction/modules/pitcher_traits.py]]"
---

# Whiffs above velocity

The project's own metric, and the second note in `metrics/ours/`. It asks how
many swings a pitcher misses **beyond what his fastball velocity would
predict** — an attempt to isolate deception from power.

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

**Measured**, 544 pitchers with 150+ fastballs and 300+ pitches:

```
swstr_rate = 0.00429 × fb_velo − 0.28283     r = +0.398,  R² = 0.158
```

Velocity explains **16%** of swinging-strike rate. For an ordinary least
squares residual that fixes the rest arithmetically:

| | |
|---|---|
| variance velocity removes | 15.8% |
| **corr(residual, raw whiff rate)** | **+0.918** |

So `whiffs above velo` ranks pitchers about 92% the same way a raw whiff
leaderboard would. **The name promises more separation from velocity than the
fit can deliver** — not because the method is wrong, but because the confound
it removes is weaker than it sounds.

That is a finding about baseball, not about the code: velocity matters much
less to missing bats than the folk model says.

## What is left in the residual

If 84% of whiff variance is not velocity, something else is. Candidates the
project already computes, against swinging-strike rate:

| | r |
|---|---|
| effective speed | +0.411 |
| fastball velocity | +0.398 |
| release extension | +0.156 |
| arm angle | +0.101 |

Extension holds up almost exactly when velocity is held fixed (+0.156 →
+0.154), so it is a small independent contribution rather than velocity under
another name. Everything else — movement, spin, sequencing, location — is
unmeasured here and is where the remaining variance has to live.

**A residual is not an explanation.** It is the part of a number that one named
cause does not account for, and calling it "deception" names a hypothesis, not
a measurement.

## Reliability is the real problem

The residual inherits the reliability of its noisy term, and swinging-strike
rate is the noisy term:

| per half | r |
|---|---|
| 25 pitches | +0.113 |
| 50 pitches | +0.234 |
| 150 pitches | +0.437 |

`k ≈ 190` pitches. Velocity contributes essentially nothing to the
uncertainty — it is measured at `k ≈ 0.1` — so **the residual is as unreliable
as the raw rate**, and at 150 pitches per half it is still below r = 0.5.

The project gates the tag at the 90th percentile of this. `reliability.py`
assigns `SwStr_pct` a stabilization sample of **150**, and a tag fires above
half of it. Measured here, 150 observations gives r = 0.437, so the published
threshold is **slightly optimistic** — though the table does not state its
unit, so 150 pitches and 150 plate appearances cannot be told apart from the
code. See the open question in [reliability](../../method/reliability.md).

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
