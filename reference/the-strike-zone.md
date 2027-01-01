---
type: reference
status: living
review: ready-for-human
review_date: 2026-12-29
reviewed_by: claude-sonnet-5-5
human_read: false
updated: 2026-12-29
tags:
  - reference/rules
  - reference/umpiring
---

# The strike zone

> There are at least three zones in play: the rulebook zone, the zone ABS
> actually judges, and the zone umpires used to call. The project keeps
> separate constants for them on purpose.

Figures in this note that name no season or sample (the 2,350 verdicts, the
umpire edge, the league mean top, the 2.9 inches) were recorded in
[Decisions](../docs/DECISIONS.md) when the zone decisions were made. Their
seasons and filters were not recorded, and they are not re-measured here. The
0.833 constant and the 0.27% fallback also appear in code
(`baseball_construction/modules/pitch_aggregates.py:114`, `:118`).

## The rulebook zone

Home plate is 17 inches wide, so the plate's own half-width is **0.7083 ft**.
Vertically the zone is defined relative to the batter's stance, which is why its
top and bottom arrive per pitch rather than as constants.

This is the zone *drawn* on the 3D arsenal chart, because it is the zone the
rules describe.

## The zone ABS judges

Measured against **2,350 ABS challenge verdicts**, the zone that reproduces them
is:

- the **front plane** of home plate, not the middle or the back
- the plate's 17 inches grown by **a full ball radius on each side**
- half-width **0.833 ft**, with **99.8% agreement**

Both the front-plane detail and the ball-radius buffer materially change
borderline calls, and neither is guessable — they were recovered from the
verdicts rather than assumed.

**0.833 is a fitted constant, not a specification.** It is what the pitcher
path in `pitch_aggregates.py` and catcher framing both use. Adding a regulation
ball's radius to the plate's 0.7083 gives a narrower range: a 9 to 9.25 inch
circumference is a 1.43 to 1.47 inch radius, so **0.8277 to 0.8310 ft**, and
the often-quoted **0.829** is that arithmetic at a nominal 1.45 inches. The
fitted zone sits about a twentieth of an inch wider than any regulation ball
implies. Whether that is the tracking system's own tolerance or noise in the
fit is not known. The hitter path does not use a width at all — it reads
Statcast's `zone` 1–9; see [zone columns](measurement/zone-columns.md).

## Vertical: `sz_top` / `sz_bot` changed meaning in 2026

This is a change in what the *column* means, not in how batters stand:

| | through 2025 | 2026 onward |
|---|---|---|
| source | per-pitch human estimate of the stance | computed from listed height |
| formula | — | 53.5% and 27% of listed height |

League mean top moved from **3.435 ft to 3.214 ft** — the zone lost **2.9
inches** overnight. Inverting the 2026 formula recovers real listed heights
(Judge 79.0 against 79, Altuve 65.6 against 66), which is how the change was
confirmed rather than inferred.

Any season-over-season comparison of zone%, chase%, CSW% or framing crosses a
definitional break at 2026.

## Umpires were already converging on it

The 50% called-strike edge moved **0.945 → 0.843 ft**, against the ABS zone's
fitted 0.833. Umpires closed on the rule's zone for years before ABS arrived.
That is why framing skill was compressing *before* the system was introduced,
and the reason the project kept framing tags with a data note rather than
dropping them.

## Why batter height is not in the portrait schema

Batter height looks like it belongs — ABS is defined per batter, so a
league-average zone is the right average and the wrong individual. But
`pitch_aggregates` already reads the **per-pitch** `sz_top`/`sz_bot`, which
*is* that batter's zone, for zone%, chase%, CSW% and framing — the metrics that
feed tags. Statcast omits them on a fraction of a percent of pitches, and those
now fall back to the median of the same data, which makes the fallback
era-correct without being told the era.

How large a fraction depends on the season, and the figure first recorded here,
**0.27%**, did not say which season it covered. **Measured** by
`measurement-scripts/zone_geometry_nulls.py` on `statcast_2025.parquet`, all
711,897 pitches: `sz_top` and `sz_bot` are null on
**2,613, 0.37%** — the same rows that lack `plate_x`, `plate_z` and `zone`, so
a pitch either has its whole geometry or none of it.

The only two consumers of `charts.strike_zone()` legitimately want a league
average: the era note, and the 3D arsenal chart, which draws one pitcher's
pitches against no particular batter.

## Open questions

- Which season, or pool of seasons, gave the 0.27% missing-geometry figure?
  2025 alone is 0.37%.
- Does the 53.5% / 27% formula invert cleanly for every batter, or are there
  listed-height records where it fails?
- Framing has a dashboard data note for the 2026 line, and there is a general
  2026 zone note, but nothing specific to zone% and chase%, which cross the
  same break. Should there be? Pitcher zone% uses the geometric box with
  `sz_top`, so it moves; hitter chase% reads Statcast's `zone` 1–9, so whether
  it moved depends on how Statcast assigns `zone`, which this repo cannot see.

## Sources

- [Decisions](../docs/DECISIONS.md) § The strike zone — all four sub-decisions,
  and § Caching and staleness for how era-correct fallbacks are kept
- [Reference index](README.md) · [Home](../HOME.md)
