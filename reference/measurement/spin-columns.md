---
type: measurement
confidence: measured
updated: 2026-12-05
tags:
  - measurement/statcast
  - measurement/pitching
review: ready-for-human
review_date: 2026-12-05
reviewed_by: gpt-6.2-sol
human_read: false
---

# Spin columns

`release_spin_rate` is total spin at release, in revolutions per minute (rpm).
`spin_axis` is the angle of the spin axis in the X–Z plane, in degrees. In
Savant's convention the scale starts at pure topspin, which produces downward
Magnus movement. Pure backspin, half a turn around the scale, produces upward
Magnus movement. [Savant CSV documentation](https://baseballsavant.mlb.com/csv-docs)

## Statcast supplies both fields on nearly every pitch

The regular-season ingest **records** both fields as Savant supplies them.
The local parquet file cannot verify how Savant produced the axis for an
individual pitch.
[`ingest.py:419–420`](../../baseball_construction/modules/ingest.py#L419)

Spin and axis describe the tracked ball. Outcome rates can also depend on
an **adjudicated** event such as the `description` used to count a whiff.
[Swing columns](swing-columns.md)

**Measured** on `statcast_2025.parquet`, 711,897 regular-season pitches with
the Tokyo Series absent, by `spin_2025.py`. Coverage counts non-null values
separately for each field. Ranges use that field's non-null pitches.

| Column | Non-null / all pitches | Coverage | Observed range |
|---|---:|---:|---:|
| `release_spin_rate` | 707,572 / 711,897 | 99.392468% | 42–3,547 rpm |
| `spin_axis` | 707,569 / 711,897 | 99.392047% | 0–360° inclusive |
| `spin_dir` (legacy) | 0 / 711,897 | 0.000000% | — |
| `spin_rate_deprecated` (legacy) | 0 / 711,897 | 0.000000% | — |

## Typical spin rate depends on pitch type

**Measured** on `statcast_2025.parquet`, 711,897 regular-season pitches with
the Tokyo Series absent, by `spin_2025.py`. The table reports the
median and middle half for pitches with `release_spin_rate` present. The
denominator includes every pitch of that type.

| Pitch type | Pitches with rpm / all pitches of type | Median rpm | Middle half (rpm) |
|---|---:|---:|---:|
| Four-seam (`FF`) | 225,550 / 226,130 | 2,324 | 2,219–2,428 |
| Sinker (`SI`) | 109,812 / 110,060 | 2,189 | 2,076–2,304 |
| Cutter (`FC`) | 53,505 / 53,606 | 2,407 | 2,275–2,551 |
| Slider (`SL`) | 101,556 / 101,864 | 2,432 | 2,276–2,589 |
| Sweeper (`ST`) | 54,321 / 54,426 | 2,601 | 2,432–2,774 |
| Curveball (`CU`) | 47,320 / 47,390 | 2,584 | 2,406–2,789 |
| Knuckle curve (`KC`) | 12,620 / 12,651 | 2,506 | 2,355.75–2,673 |
| Changeup (`CH`) | 73,061 / 73,239 | 1,792 | 1,569–2,018 |
| Splitter (`FS`) | 23,044 / 23,145 | 1,379 | 1,090–1,608 |

## Typical spin axis depends on pitch type and throwing hand

**Measured** on `statcast_2025.parquet`, by `spin_2025.py`, on regular-season
four-seamers and curveballs with a recorded axis and complete, nonzero
break. The axis medians describe that filtered sample. Axis missingness by
pitch type remains unmeasured in this report.

| Pitch type | Throwing hand | Pitches in sample | Median axis |
|---|---|---:|---:|
| Four-seam (`FF`) | Right | 165,094 | 214° |
| Four-seam (`FF`) | Left | 60,410 | 145° |
| Curveball (`CU`) | Right | 32,631 | 41° |
| Curveball (`CU`) | Left | 14,689 | 322° |

The projected axis describes the direction of movement implied by spin
under a Magnus-only model. The pitch file supplies both the
projected axis and the net induced break. The angle between their directions
can flag a mismatch. Separating
the forces would require more information about the ball's spin and flight.
[Can seam-shifted wake be separated?](../questions/can-seam-shifted-wake-be-separated.md)

## The project averages both columns and derives spin efficiency

- The pitch-mix table takes arithmetic means of rate and axis. An arithmetic
  mean of angles can be misleading when pitches cluster across the start of
  the scale. [`pitch_mix.py:176–177`](../../baseball_construction/modules/pitch_mix.py#L176)
- The pitcher aggregate sums and counts numeric spin rates to compute
  `avg_spin_rate`. [`pitch_aggregates.py:355–366`](../../baseball_construction/modules/pitch_aggregates.py#L355),
  [`pitch_aggregates.py:393`](../../baseball_construction/modules/pitch_aggregates.py#L393)
- The efficiency profile takes arithmetic means of rate and, when present,
  axis by pitcher and pitch type among pitches with a valid physics estimate.
  [`spin_efficiency.py:310–328`](../../baseball_construction/modules/spin_efficiency.py#L310)

**Spin efficiency is derived.** It is active spin, the component transverse
to the direction of travel, divided by total spin. The local pitch schema
lacks both active spin and spin efficiency. The physics estimate uses the
mid-flight trajectory, removes gravity and the acceleration along the flight
direction, and treats the remaining acceleration as Magnus lift. It estimates
air density from park elevation and inverts the Sawicki lift curve to infer
transverse spin. It divides the inferred
transverse spin by total spin from `release_spin_rate`, applies the
pitch-type scale factor and clips the fraction. `spin_axis` is a
summary field in this path.
[`spin_efficiency.py:130`](../../baseball_construction/modules/spin_efficiency.py#L130),
[`spin_efficiency.py:144–146`](../../baseball_construction/modules/spin_efficiency.py#L144),
[`spin_efficiency.py:185–219`](../../baseball_construction/modules/spin_efficiency.py#L185)

The project starts with the median valid physics estimate by pitcher and
pitch type. Where Savant's spin-based leaderboard supplies a matching
pitcher and pitch type, the project uses that measured active-spin share.
Other rows keep the physics estimate, including when the leaderboard lookup
fails. [Spin efficiency percentile](../metrics/ours/spin-efficiency-percentile.md)
[`spin_efficiency.py:310–315`](../../baseball_construction/modules/spin_efficiency.py#L310),
[`spin_efficiency.py:348–353`](../../baseball_construction/modules/spin_efficiency.py#L348),
[`spin_efficiency.py:502–513`](../../baseball_construction/modules/spin_efficiency.py#L502)

## Spin-rate and spin-axis reliability

**Measured** on `statcast_2025.parquet`, by `spin_2025.py`, using
regular-season pitches of the listed type or group with the field present.
Within pitcher, pitches were alternated into two halves **in the order thrown**
(game date, game, at-bat, pitch number). Each row uses the first valid
pitches in each half up to the listed count and includes pitchers who reach
that count in both halves. The four-seam axis was unwrapped around the
pure-backspin direction before averaging, with throwing hands pooled. The
table gives Pearson r across pitcher means and its Spearman–Brown correction.
[Reliability](../method/reliability.md)

| Field and pitch type | Pitches per half | Pitchers | Pitches used | Pearson r | Spearman–Brown |
|---|---:|---:|---:|---:|---:|
| Rate, `FF` | 25 | 596 | 29,800 | 0.991573 | 0.995768 |
| Rate, `FF` | 50 | 499 | 49,900 | 0.995898 | 0.997945 |
| Rate, `FF` | 150 | 273 | 81,900 | 0.998620 | 0.999309 |
| Rate, `SL` + `ST` | 25 | 566 | 28,300 | 0.995190 | 0.997589 |
| Rate, `SL` + `ST` | 50 | 439 | 43,900 | 0.997884 | 0.998941 |
| Rate, `SL` + `ST` | 150 | 200 | 60,000 | 0.999257 | 0.999629 |
| Axis, `FF` | 25 | 596 | 29,800 | 0.999310 | 0.999655 |
| Axis, `FF` | 50 | 499 | 49,900 | 0.999711 | 0.999855 |
| Axis, `FF` | 150 | 273 | 81,900 | 0.999906 | 0.999953 |

Pitcher means were highly repeatable at the smallest split tested. How spin
rate relates to whiffs belongs to [spin rate](../knowledge/pitching/spin-rate.md).

---

- [Reference index](../README.md) · [Home](../../HOME.md)
