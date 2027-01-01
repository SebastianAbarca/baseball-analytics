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

# Movement columns

Statcast supplies induced break, the coefficients of the flight fit, and
the location where the pitch crosses the plate. All are per-pitch fields.

| Column | What it gives | Unit | Class |
|---|---|---|---|
| `pfx_x` | Induced horizontal break, signed from the catcher's view | ft | **derived** from the flight fit |
| `pfx_z` | Induced vertical break with gravity removed, positive upward | ft | **derived** from the flight fit |
| `vx0`, `vy0`, `vz0` | Fitted horizontal, longitudinal and vertical velocity at the 50-ft reference plane | ft/s | **derived** fit coefficients |
| `ax`, `ay`, `az` | Fitted constant accelerations on the same axes, with gravity included in `az` | ft/s² | **derived** fit coefficients |
| `plate_x`, `plate_z` | Horizontal position from plate center and height above ground as the ball crosses the plate front | ft | **recorded** tracking estimates |

The longitudinal coordinate increases toward the mound, so `vy0` is
negative for a pitch traveling toward the plate. The project reads the
plate-crossing coordinates as recorded anchors. The local file contains
the delivered estimates. The tracking samples and the upstream procedure
for finding the crossing are unavailable here.
[Savant CSV glossary](https://baseballsavant.mlb.com/csv-docs) ·
[`tunneling.py:65–66`](../../baseball_construction/modules/tunneling.py#L65) ·
[`tunneling.py:126–132`](../../baseball_construction/modules/tunneling.py#L126)

## Coverage and distributions by pitch type

**Measured** on `statcast_2025.parquet`, 711,897 regular-season pitches
with the Tokyo Series absent, by `movement_2025.py`. Each row gives the
total for that pitch type. Each field gives its non-null count, median and
quartile range [lower, upper] using pitches with that field present. Plate
location is complete for every listed pitch type. Rows without a pitch type
have some fitted values and no plate-crossing coordinates.

Induced break:

| Pitch type | n total | pfx_x (ft) · non-null n | pfx_z (ft) · non-null n |
| --- | --- | --- | --- |
| CH | 73,239 | 73,215 · -1.040 [-1.310, 1.050] | 73,239 · 0.370 [0.100, 0.650] |
| CS | 450 | 450 · 0.640 [-0.500, 1.228] | 450 · -0.400 [-0.630, 1.177] |
| CU | 47,390 | 47,390 · 0.530 [-0.390, 0.920] | 47,390 · -0.885 [-1.170, -0.590] |
| EP | 935 | 935 · -0.200 [-0.490, 0.070] | 935 · 1.480 [1.260, 1.710] |
| FA | 901 | 901 · -0.710 [-1.010, -0.320] | 901 · 1.270 [1.020, 1.480] |
| FC | 53,606 | 53,592 · 0.110 [-0.100, 0.300] | 53,606 · 0.680 [0.470, 0.890] |
| FF | 226,130 | 226,084 · -0.490 [-0.780, 0.210] | 226,128 · 1.350 [1.180, 1.490] |
| FO | 735 | 735 · -0.730 [-0.915, -0.415] | 735 · -0.020 [-0.240, 0.170] |
| FS | 23,145 | 23,145 · -0.930 [-1.160, -0.620] | 23,145 · 0.250 [0.010, 0.540] |
| KC | 12,651 | 12,651 · 0.430 [0.100, 0.840] | 12,651 · -0.850 [-1.130, -0.550] |
| KN | 137 | 137 · -0.070 [-0.380, 0.270] | 137 · 0.020 [-0.210, 0.320] |
| PO | 54 | 54 · -0.625 [-0.830, -0.398] | 54 · 1.215 [1.070, 1.445] |
| SC | 7 | 7 · -1.030 [-1.235, -0.700] | 7 · 0.350 [-0.275, 0.690] |
| SI | 110,060 | 110,042 · -1.160 [-1.370, 1.010] | 110,059 · 0.640 [0.370, 0.900] |
| SL | 101,864 | 101,864 · 0.210 [-0.090, 0.430] | 101,864 · 0.160 [-0.060, 0.380] |
| ST | 54,426 | 54,392 · 1.010 [-0.320, 1.310] | 54,426 · 0.070 [-0.160, 0.320] |
| SV | 3,540 | 3,540 · 0.810 [-0.620, 1.212] | 3,540 · -0.400 [-0.620, -0.200] |
| UN | 14 | 13 · -0.480 [-0.730, 0.340] | 13 · 0.580 [0.410, 0.830] |
| (missing type) | 2,613 | 59 · -0.350 [-1.000, 0.455] | 59 · 0.800 [0.340, 1.375] |

Fitted acceleration:

| Pitch type | n total | ax (ft/s²) · non-null n | ay (ft/s²) · non-null n | az (ft/s²) · non-null n |
| --- | --- | --- | --- | --- |
| CH | 73,239 | 73,239 · -12.005 [-15.371, 11.471] | 73,239 · 25.335 [23.359, 27.306] | 73,239 · -27.771 [-30.700, -24.730] |
| CS | 450 | 450 · 3.379 [-3.121, 6.712] | 450 · 18.178 [12.700, 19.759] | 450 · -35.696 [-37.437, -28.921] |
| CU | 47,390 | 47,390 · 4.277 [-2.863, 7.824] | 47,390 · 23.171 [21.461, 24.858] | 47,390 · -40.223 [-42.725, -37.449] |
| EP | 935 | 935 · -0.736 [-2.100, 0.098] | 935 · 8.435 [6.364, 11.095] | 935 · -28.320 [-29.740, -26.475] |
| FA | 901 | 901 · -5.221 [-7.984, -2.158] | 901 · 16.153 [13.608, 19.291] | 901 · -24.121 [-26.493, -22.060] |
| FC | 53,606 | 53,606 · 0.687 [-1.440, 2.788] | 53,606 · 26.115 [24.402, 27.930] | 53,606 · -23.885 [-26.432, -21.133] |
| FF | 226,130 | 226,128 · -7.512 [-11.464, 3.156] | 226,128 · 30.971 [29.029, 32.947] | 226,128 · -14.212 [-16.667, -12.094] |
| FO | 735 | 735 · -8.139 [-10.048, -5.146] | 735 · 24.433 [22.759, 26.086] | 735 · -31.779 [-34.053, -29.902] |
| FS | 23,145 | 23,145 · -10.829 [-13.920, -7.331] | 23,145 · 25.279 [23.545, 27.025] | 23,145 · -28.858 [-31.600, -25.731] |
| KC | 12,651 | 12,651 · 3.485 [0.629, 7.316] | 12,651 · 24.390 [22.359, 26.450] | 12,651 · -40.293 [-42.977, -37.350] |
| KN | 137 | 137 · -1.060 [-3.490, 1.099] | 137 · 22.539 [15.788, 24.513] | 137 · -32.032 [-34.025, -30.426] |
| PO | 54 | 54 · -8.874 [-12.231, -5.209] | 54 · 29.567 [27.117, 32.433] | 54 · -17.258 [-19.854, -14.756] |
| SC | 7 | 7 · -11.916 [-14.903, -8.536] | 7 · 23.905 [23.431, 25.275] | 7 · -27.768 [-34.996, -24.443] |
| SI | 110,060 | 110,059 · -15.991 [-18.977, 13.739] | 110,059 · 30.352 [28.457, 32.231] | 110,059 · -23.435 [-26.994, -20.001] |
| SL | 101,864 | 101,864 · 1.457 [-0.970, 3.790] | 101,864 · 24.753 [23.087, 26.517] | 101,864 · -29.958 [-32.465, -27.494] |
| ST | 54,426 | 54,426 · 9.123 [-1.726, 11.951] | 54,426 · 24.785 [23.149, 26.447] | 54,426 · -31.417 [-33.677, -28.990] |
| SV | 3,540 | 3,540 · 6.959 [-4.868, 10.777] | 3,540 · 24.025 [22.276, 25.766] | 3,540 · -35.976 [-38.103, -34.101] |
| UN | 14 | 14 · -2.868 [-8.406, 1.963] | 14 · 19.052 [13.618, 21.248] | 14 · -28.784 [-30.045, -23.106] |
| (missing type) | 2,613 | 59 · -4.659 [-12.862, 5.454] | 59 · 27.460 [23.225, 29.782] | 59 · -25.043 [-28.587, -15.267] |

Fitted velocity:

| Pitch type | n total | vx0 (ft/s) · non-null n | vy0 (ft/s) · non-null n | vz0 (ft/s) · non-null n |
| --- | --- | --- | --- | --- |
| CH | 73,239 | 73,239 · 4.632 [-4.710, 7.046] | 73,239 · -125.479 [-128.472, -121.806] | 73,239 · -3.675 [-5.346, -2.011] |
| CS | 450 | 450 · 2.123 [-1.508, 4.169] | 450 · -104.536 [-107.461, -85.047] | 450 · 1.957 [0.634, 3.280] |
| CU | 47,390 | 47,390 · 1.371 [-1.308, 3.429] | 47,390 · -116.302 [-119.285, -112.908] | 47,390 · -0.549 [-2.284, 1.065] |
| EP | 935 | 935 · 1.845 [0.761, 2.880] | 935 · -71.659 [-81.586, -60.771] | 935 · 4.423 [1.818, 7.183] |
| FA | 901 | 901 · 4.060 [2.048, 5.843] | 901 · -98.491 [-107.322, -90.756] | 901 · -0.202 [-2.183, 1.771] |
| FC | 53,606 | 53,606 · 3.907 [-0.235, 6.057] | 53,606 · -130.444 [-133.133, -127.652] | 53,606 · -3.652 [-5.316, -2.002] |
| FF | 226,130 | 226,128 · 4.972 [-2.421, 7.332] | 226,128 · -137.420 [-139.839, -135.005] | 226,128 · -5.018 [-6.760, -3.218] |
| FO | 735 | 735 · 5.607 [4.199, 6.701] | 735 · -120.770 [-122.679, -119.168] | 735 · -3.905 [-5.482, -2.214] |
| FS | 23,145 | 23,145 · 5.383 [3.219, 7.299] | 23,145 · -125.482 [-128.602, -121.994] | 23,145 · -3.906 [-5.629, -2.213] |
| KC | 12,651 | 12,651 · 2.657 [-0.111, 4.681] | 12,651 · -120.813 [-124.707, -115.991] | 12,651 · -1.401 [-3.434, 0.471] |
| KN | 137 | 137 · 2.642 [0.841, 3.788] | 137 · -112.922 [-116.194, -91.157] | 137 · 0.356 [-1.521, 2.015] |
| PO | 54 | 54 · 3.344 [1.324, 9.655] | 54 · -132.933 [-136.765, -129.624] | 54 · -1.323 [-3.105, 0.700] |
| SC | 7 | 7 · 7.046 [5.691, 8.979] | 7 · -124.395 [-125.164, -124.172] | 7 · -1.266 [-4.781, -0.421] |
| SI | 110,060 | 110,059 · 5.952 [-4.613, 8.294] | 110,059 · -136.590 [-139.112, -133.900] | 110,059 · -4.181 [-5.878, -2.449] |
| SL | 101,864 | 101,864 · 3.385 [-1.873, 5.556] | 101,864 · -125.793 [-128.345, -123.140] | 101,864 · -3.391 [-5.091, -1.717] |
| ST | 54,426 | 54,426 · 2.566 [-0.884, 4.703] | 54,426 · -120.376 [-123.038, -117.608] | 54,426 · -1.571 [-3.135, -0.024] |
| SV | 3,540 | 3,540 · 2.329 [-2.087, 4.618] | 3,540 · -119.122 [-121.340, -116.662] | 3,540 · -0.961 [-2.474, 0.364] |
| UN | 14 | 14 · 6.528 [3.886, 8.853] | 14 · -107.604 [-116.085, -87.418] | 14 · -2.017 [-6.640, 2.929] |
| (missing type) | 2,613 | 59 · 4.498 [0.019, 6.575] | 59 · -129.406 [-136.372, -121.351] | 59 · -2.437 [-4.657, -0.100] |

Plate location:

| Pitch type | n total | plate_x (ft) · non-null n | plate_z (ft) · non-null n |
| --- | --- | --- | --- |
| CH | 73,239 | 73,239 · -0.076 [-0.651, 0.515] | 73,239 · 1.809 [1.253, 2.384] |
| CS | 450 | 450 · 0.130 [-0.411, 0.744] | 450 · 2.300 [1.548, 3.056] |
| CU | 47,390 | 47,390 · 0.031 [-0.512, 0.581] | 47,390 · 1.848 [1.187, 2.509] |
| EP | 935 | 935 · -0.048 [-0.698, 0.590] | 935 · 3.027 [2.252, 3.796] |
| FA | 901 | 901 · -0.047 [-0.751, 0.526] | 901 · 2.654 [2.124, 3.314] |
| FC | 53,606 | 53,606 · 0.181 [-0.386, 0.723] | 53,606 · 2.521 [1.953, 3.086] |
| FF | 226,130 | 226,130 · -0.007 [-0.500, 0.486] | 226,130 · 2.854 [2.311, 3.409] |
| FO | 735 | 735 · -0.319 [-0.777, 0.176] | 735 · 1.455 [0.700, 2.157] |
| FS | 23,145 | 23,145 · -0.198 [-0.703, 0.313] | 23,145 · 1.739 [1.124, 2.363] |
| KC | 12,651 | 12,651 · 0.111 [-0.407, 0.636] | 12,651 · 1.689 [1.015, 2.358] |
| KN | 137 | 137 · 0.104 [-0.719, 0.780] | 137 · 2.222 [1.375, 2.920] |
| PO | 54 | 54 · -0.513 [-2.275, 1.983] | 54 · 4.115 [3.544, 4.671] |
| SC | 7 | 7 · -0.316 [-0.550, 0.629] | 7 · 1.939 [1.264, 2.327] |
| SI | 110,060 | 110,060 · -0.088 [-0.624, 0.456] | 110,060 · 2.390 [1.900, 2.890] |
| SL | 101,864 | 101,864 · 0.216 [-0.357, 0.777] | 101,864 · 1.922 [1.330, 2.516] |
| ST | 54,426 | 54,426 · 0.284 [-0.381, 0.927] | 54,426 · 2.003 [1.450, 2.546] |
| SV | 3,540 | 3,540 · 0.162 [-0.492, 0.829] | 3,540 · 1.874 [1.261, 2.488] |
| UN | 14 | 14 · 0.832 [-0.514, 2.421] | 14 · 1.466 [-1.137, 3.594] |
| (missing type) | 2,613 | 0 · — | 0 · — |

## Induced break comes from the flight fit and is stored in feet

The nine-parameter fit represents position, velocity and constant
acceleration along each axis. Its acceleration term makes displacement
from the tangent quadratic in elapsed time. To reconstruct induced break,
the measurement script advances the fit to the plate front, subtracts the
crossing predicted by the tangent at a candidate start plane, and adds
back the vertical displacement due to gravity for `pfx_z`.
[`tunneling.py:134–156`](../../baseball_construction/modules/tunneling.py#L134)

**Measured** on `statcast_2025.parquet`, 709,206 regular-season pitches
with both delivered break fields, all fitted velocity and acceleration
components, and valid reconstructions at the listed start planes, by
`movement_2025.py`. The errors compare the reconstruction with the
delivered field at the plate front.

| Candidate start plane | Field (ft) | n complete pitches | Pearson r | Median abs. error (ft) | P95 abs. error (ft) |
|---|---|---:|---:|---:|---:|
| 50 ft | pfx_x | 709,206 | 0.999993 | 0.1079 | 0.2086 |
| 50 ft | pfx_z | 709,206 | 0.999968 | 0.1104 | 0.2301 |
| 54 ft | pfx_x | 709,206 | 0.999993 | 0.0038 | 0.0096 |
| 54 ft | pfx_z | 709,206 | 0.999985 | 0.0034 | 0.0093 |

The smaller absolute errors at the farther candidate plane support the
fit-derived interpretation. The similar correlations at both planes show
how little correlation says about agreement in feet. Savant's exact
derivation and rounding are unknown.

**Measured** on `statcast_2025.parquet`, 226,128 regular-season four-seamers
with `pfx_z`, by `movement_2025.py`. Their mean induced vertical break was
1.318409 ft, or 15.820909 in. The old tunnel calculation divided the
feet-valued fields by twelve, shrinking the movement term by that factor
at a fixed travel fraction.
[Decisions](../../docs/DECISIONS.md#pfx_x-and-pfx_z-are-in-feet) ·
[`tunneling.py:116–119`](../../baseball_construction/modules/tunneling.py#L116)

## The project averages break and reconstructs tunnel location

- The season ingest writes the supplied Statcast fields to parquet.
  [`ingest.py:419–420`](../../baseball_construction/modules/ingest.py#L419)
- The pitch-mix table averages `pfx_z` as `avg_ivb` and `pfx_x` as `avg_hb`
  by pitcher, season, throwing hand and pitch type.
  [`pitch_mix.py:165–175`](../../baseball_construction/modules/pitch_mix.py#L165)
- The spin-efficiency physics path uses the velocity and acceleration
  coefficients to estimate transverse acceleration at mid-flight. The
  spin profile carries the delivered break fields as optional group means.
  [`spin_efficiency.py:185–198`](../../baseball_construction/modules/spin_efficiency.py#L185) ·
  [`spin_efficiency.py:310–328`](../../baseball_construction/modules/spin_efficiency.py#L310)
- The team arsenal trajectories use the mean of each fitted velocity and
  acceleration component by pitcher and pitch name.
  [`pitch_aggregates.py:1542–1549`](../../baseball_construction/modules/pitch_aggregates.py#L1542) ·
  [`pitch_aggregates.py:1572–1581`](../../baseball_construction/modules/pitch_aggregates.py#L1572)
- The tunnel calculation solves for crossing times with `vy0` and `ay`.
  It uses the horizontal and vertical coefficients to project backward
  from `plate_x` and `plate_z`. The plate coordinates also give the end
  separation for each eligible pitch pair.
  [`tunneling.py:96–105`](../../baseball_construction/modules/tunneling.py#L96) ·
  [`tunneling.py:143–156`](../../baseball_construction/modules/tunneling.py#L143) ·
  [`tunneling.py:252–255`](../../baseball_construction/modules/tunneling.py#L252) ·
  [Tunnel score](../metrics/ours/tunnel-score.md)
- The pitcher aggregate uses plate coordinates for zone membership. The
  framing paths use them for edge distance and the called-strike baseline.
  [`pitch_aggregates.py:344–349`](../../baseball_construction/modules/pitch_aggregates.py#L344) ·
  [`pitch_aggregates.py:732–738`](../../baseball_construction/modules/pitch_aggregates.py#L732) ·
  [`pitch_aggregates.py:799–807`](../../baseball_construction/modules/pitch_aggregates.py#L799) ·
  [Zone columns](zone-columns.md)

## Induced-break reliability

**Measured** on `statcast_2025.parquet`, by `movement_2025.py`, using
regular-season pitches of the listed type or group with the field present.
Each pitcher's eligible pitches were alternated into two halves **in the
order thrown** (game date, game, at-bat, pitch number). Each row uses the
first pitches in each half up to the listed count and includes pitchers
who reached that count in both halves. The correlations compare pitcher
means, with throwing hands pooled. Differences between throwing hands
contribute to the repeatability of signed horizontal break.
[Reliability](../method/reliability.md)

| Filter and convention | N per half | n pitchers | n pitches used | Pearson r | Spearman–Brown |
| --- | --- | --- | --- | --- | --- |
| FF valid pfx_z, hands pooled, thrown-order odd/even | 25 | 597 | 29,850 | 0.989557 | 0.994751 |
| FF valid pfx_z, hands pooled, thrown-order odd/even | 50 | 499 | 49,900 | 0.994626 | 0.997306 |
| FF valid pfx_z, hands pooled, thrown-order odd/even | 150 | 273 | 81,900 | 0.998320 | 0.999159 |
| FF valid pfx_x, hands pooled, thrown-order odd/even | 25 | 597 | 29,850 | 0.998194 | 0.999096 |
| FF valid pfx_x, hands pooled, thrown-order odd/even | 50 | 499 | 49,900 | 0.999127 | 0.999563 |
| FF valid pfx_x, hands pooled, thrown-order odd/even | 150 | 273 | 81,900 | 0.999739 | 0.999870 |
| SL+ST valid pfx_z, hands pooled, thrown-order odd/even | 25 | 566 | 28,300 | 0.979227 | 0.989505 |
| SL+ST valid pfx_z, hands pooled, thrown-order odd/even | 50 | 439 | 43,900 | 0.988906 | 0.994422 |
| SL+ST valid pfx_z, hands pooled, thrown-order odd/even | 150 | 200 | 60,000 | 0.996187 | 0.998090 |
| SL+ST valid pfx_x, hands pooled, thrown-order odd/even | 25 | 566 | 28,300 | 0.995369 | 0.997679 |
| SL+ST valid pfx_x, hands pooled, thrown-order odd/even | 50 | 439 | 43,900 | 0.997692 | 0.998845 |
| SL+ST valid pfx_x, hands pooled, thrown-order odd/even | 150 | 200 | 60,000 | 0.999197 | 0.999598 |

All induced-break means tested were highly repeatable at the smallest
split. These results cover four-seamers and pooled sliders and sweepers.
[Movement](../knowledge/pitching/movement.md)

---

- [Reference index](../README.md) · [Home](../../HOME.md)
