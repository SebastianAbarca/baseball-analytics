---
type: metric
confidence: measured
updated: 2026-12-05
tags:
  - metric/ours
  - metric/fielding
depends_on:
  - "[[reference/measurement/zone-columns]]"
  - "[[reference/measurement/description-column]]"
implemented_in:
  - "[[baseball_construction/modules/pitch_aggregates.py]]"
  - "[[baseball_construction/modules/team_portrait.py]]"
  - "[[baseball_construction/modules/hitter_traits.py]]"
  - "[[baseball_construction/modules/reliability.py]]"
review: ready-for-human
review_date: 2026-12-05
reviewed_by: gpt-6.2-sol
---

# Framing

Framing is called strikes above league expectation per 100 takes near a zone
edge, grouped by catcher. The observed strike comes from the official call.
The model estimates the chance of a called strike from pitch location,
batter side and count.
[The description column](../../measurement/description-column.md) ·
[Zone columns](../../measurement/zone-columns.md)

## The league expectation is fitted before the edge filter

`compute_catcher_framing` keeps `called_strike`, `ball` and `blocked_ball`
with usable location, a catcher ID (`fielder_2`) and a count. The horizontal
coordinate is `plate_x` in feet. The vertical coordinate is
`(plate_z - sz_bot) / (sz_top - sz_bot)`. The code uses each pitch's supplied
zone bounds. For each missing bound, it uses the median for that bound among
retained takes. It uses a fixed fallback if no take has that bound.
(`pitch_aggregates.py:128–135`, `pitch_aggregates.py:799–809`.)

The expectation uses all eligible takes. It bins location horizontally in
one-inch increments and vertically in steps of 5% of zone height. Each bin
is split by batter side, with missing side treated as right-handed. The bin
rate is smoothed toward an even chance of a strike and kept away from the
limits of the probability scale. The model then fits a separate log-odds
adjustment for each count.
(`pitch_aggregates.py:747–770`, `pitch_aggregates.py:799–809`.)

TODO §3 is out of date on framing. The current model replaced the unadjusted
shadow-band proxy and its single league rate. It adjusts for location, batter
side and count. Pitcher, batter identity, umpire and pitch type are still
omitted. (`pitch_aggregates.py:751–770`, `pitch_aggregates.py:776–788`.)
[TODO §3](../../../docs/TODO.md#3-methodology-and-interpretation-limits)

## Either a side edge or a vertical edge qualifies a take

The geometric zone uses a half-width of 0.833 ft from plate center and the
vertical bounds above. A take qualifies within 0.5 ft horizontally of either
side edge **or** within 20% of zone height vertically of the top or bottom.
Each test can qualify a pitch even if it falls outside the zone on the other
axis. For each retained take, the code subtracts the expected probability
from the actual called-strike indicator. It averages these residuals by
catcher and multiplies by 100.
(`pitch_aggregates.py:114`, `pitch_aggregates.py:720`,
`pitch_aggregates.py:745–746`, `pitch_aggregates.py:804–823`.)

**Measured** on `statcast_2025.parquet` by `slice5_2025.py`, using the local
regular season with the Tokyo Series games absent. The expectation used
368,515 eligible takes across all locations. The table gives residual called
strikes per 100 model-edge takes, with each catcher weighted equally within
the stated filter. Counts and catcher residual means matched production.

| Model-edge takes per catcher | n catchers | n takes | Mean | SD | Min | P10 | Q1 | Median | Q3 | P90 | Max |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1+ | 111 | 275,139 | −0.1672 | 3.2729 | −10.5346 | −1.8380 | −1.2738 | −0.3723 | +0.4844 | +1.6517 | +24.0073 |
| 500+ (production qualification) | 85 | 271,001 | −0.3210 | 1.2036 | −3.0885 | −1.7696 | −0.9738 | −0.3917 | +0.3257 | +1.1394 | +2.7617 |
| 1,000+ (configured stabilization sample) | 72 | 261,731 | −0.3091 | 1.1379 | −3.0292 | −1.6839 | −0.9368 | −0.3820 | +0.1613 | +1.0758 | +2.7617 |

## Catchers qualify for a season rank at 500 edge takes

The configured stabilization sample is 1,000 edge takes. Production ranks
`framing_above` among catchers with at least 500 model-edge takes, half the
configured sample, using ascending percentile ranks with average ranks for
ties. The portrait retains `framing_taken` below the floor. At the floor and
above, it also carries `framing_pct` and `framing_above`.
(`reliability.py:99`, `reliability.py:105–108`, `reliability.py:192–193`,
`pitch_aggregates.py:773–774`, `pitch_aggregates.py:825–827`,
`team_portrait.py:3908–3918`.)

The catcher tags read `framing_pct` and use `framing_above` in their evidence
text. `elite framer` fires at or above the 85th percentile and `poor framer`
at or below the 15th. (`hitter_traits.py:159–160`, `hitter_traits.py:449`,
`hitter_traits.py:488–515`.)

## Reliability

**Measured** on `statcast_2025.parquet` by `slice5_2025.py`, on the same
local regular-season model-edge takes. Each catcher's takes were alternated
into two halves **in the order thrown** (game date, game, at-bat, pitch number).
Each row uses the first N takes from each half for catchers who reached N in
both halves. Both halves use the same full-season league expectation.
[Reliability](../../method/reliability.md)

| Takes per half | n catchers | n takes used | Pearson r | Spearman–Brown |
|---:|---:|---:|---:|---:|
| 25 | 106 | 5,300 | +0.115286 | +0.206739 |
| 50 | 101 | 10,100 | +0.125696 | +0.223322 |
| 150 | 89 | 26,700 | +0.297999 | +0.459167 |
| 500 | 72 | 72,000 | +0.460920 | +0.630999 |
| 1,000 | 54 | 108,000 | +0.599204 | +0.749378 |

Each coefficient measures within-season repeatability for that row's sample
size and catcher pool. Raising the minimum leaves fewer eligible catchers.
Because both halves use the same league expectation, the split cannot test
how stable that expectation would be if fitted separately in each half.

## ABS changed both the stored call and the zone bounds in 2026

An overturned challenge is stored as the machine's verdict. Statcast also
switched `sz_top` and `sz_bot` from per-pitch stance estimates to fixed
fractions of listed batter height. The switch changes the observed calls and
the geometry used to estimate an expected call and decide edge eligibility.
(`charts.py:79–82`, `layout.py:367–379`, `layout.py:415–426`.)
[The strike zone](../../the-strike-zone.md#vertical-sz_top--sz_bot-changed-meaning-in-2026)

The dashboard documents compression for the older shadow-band proxy, using
an odd/even-game split. The current model's reliability above is measured
within the pre-ABS season. Cross-break comparability of its residuals remains
untested here. (`layout.py:415–426`.)
[Framing tags through ABS](../../../docs/DECISIONS.md#framing-tags-are-kept-through-abs-with-a-note)

## Traps

- **`shadow_taken` counts model-edge takes.** The battery study uses
  `frameable_mask`, a separate shadow mask extending 0.25 ft to either side
  of the geometric boundary. It also filters to `called_strike` and `ball`.
  (`pitch_aggregates.py:720–738`, `pitch_aggregates.py:799–817`,
  `battery_base.py:61–70`.)
- **A repeatable residual can include shared context.** Catchers can work
  with the same pitchers and see similar opponents across both halves.
  Attribution to the catcher alone needs a separate test of those roles.
  (`pitch_aggregates.py:751–770`, `pitch_aggregates.py:817–823`.)
- **The tags express a position within a season.** The same percentile can
  correspond to different residual rates as the qualified pool and the call
  environment change. (`pitch_aggregates.py:825–827`, `layout.py:419–426`.)

---

- [Reference index](../../README.md) · [Home](../../../HOME.md)
