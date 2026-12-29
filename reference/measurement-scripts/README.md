---
type: index
status: living
updated: 2026-12-29
tags:
  - reference/index
review: ready-for-human
review_date: 2026-12-22
reviewed_by: claude-opus-5-5
human_read: false
---

# Measurement scripts

The scripts behind the vault's **Measured** figures, each with the output it
printed (`.out`) beside it. When a note says "measured by
`missing_bats_2025.py`", the script and its output are here. Every figure a
note attributes to a script is in its `.out` or follows directly from it; if
not, the note is wrong.

They are receipts, not a package. Each script was written to settle one
question, reads the data directly and prints its results without writing data
files.

## Running one

From the repository root:

    python reference/measurement-scripts/<script>.py

Most read `baseball_construction/data/raw/statcast_2025.parquet` — 711,897
regular-season pitches. That file is not in the repository (it is gitignored,
105 MB for 2025); `baseball_construction/scripts/refresh.py` downloads it.
That count is the file as the scripts read it. On 2026-12-22 a later pull
replaced it with 712,528 rows in 2,430 games from 2025-03-18
(`era_counts_method.out`), so a re-run now prints slightly different counts.
The README examples and the talent figures use the committed
`baseball_construction/data/era/` files. #68, merged 2026-12-29, rebuilt and
refroze those. The README examples re-run identically on the new files
(checked 2026-12-29); the other talent figures were not re-measured. Several
scripts import the project's own event sets from
`baseball_construction/modules/pitch_aggregates.py`, so a change there moves
their output.

## The scripts

| script | measures | figures used in |
|---|---|---|
| `missing_bats_2025.py` | whiff, swinging-strike and CSW rates; their denominators and split-halves | [missing bats](../knowledge/pitching/missing-bats.md), [whiff rate](../metrics/borrowed/whiff-rate.md), [swinging-strike rate](../metrics/borrowed/swinging-strike-rate.md), [CSW rate](../metrics/borrowed/csw-rate.md), [description column](../measurement/description-column.md), [denominator choice](../method/denominator-choice.md) |
| `movement_2025.py` | movement, tunneling, the retired spin formula's replay | [movement](../knowledge/pitching/movement.md), [tunneling](../knowledge/pitching/tunneling.md), [movement columns](../measurement/movement-columns.md), [tunnel score](../metrics/ours/tunnel-score.md), [what is it really measuring](../method/what-is-it-really-measuring.md) |
| `spin_2025.py` | spin coverage, reliability, whiff correlations, axis deviation | [spin rate](../knowledge/pitching/spin-rate.md), [spin efficiency](../knowledge/pitching/spin-efficiency.md), [spin columns](../measurement/spin-columns.md), [spin efficiency percentile](../metrics/ours/spin-efficiency-percentile.md), [seam-shifted wake](../questions/can-seam-shifted-wake-be-separated.md) |
| `extension-release_measure.py` | release geometry, extension, arm angle and their tags | [extension](../knowledge/pitching/extension.md), [release columns](../measurement/release-columns.md), [arm angle](../metrics/borrowed/arm-angle.md), [release extension](../metrics/borrowed/release-extension.md), [radar or perceived velocity](../questions/radar-or-perceived-velocity.md) |
| `slice5_2025.py` | talent estimate, framing, discrimination, survivorship | [talent estimate](../metrics/ours/talent-estimate.md), [framing](../metrics/ours/framing.md), [survivorship](../method/survivorship.md), [age curve](../questions/does-talent-need-an-age-curve.md), [discrimination](../questions/does-discrimination-predict-anything.md) |
| `velocity.py`, `velocity_chrono.py`, `velocity_chrono2.py` | fastball velocity, swinging strikes and zone samples, in stored and thrown order | [velocity](../knowledge/pitching/velocity.md), [velocity columns](../measurement/velocity-columns.md), [fastball velocity](../metrics/borrowed/fastball-velocity.md), [whiffs above velocity](../metrics/ours/whiffs-above-velocity.md), [zone columns](../measurement/zone-columns.md) |
| `swstr_split_design.py` | which split design produced velocity's fastball-only swinging-strike series | [velocity](../knowledge/pitching/velocity.md) |
| `swstr_bf_split.py` | swinging-strike split-half in batters faced, the gate's unit | [whiffs above velocity](../metrics/ours/whiffs-above-velocity.md), [reliability](../method/reliability.md), [CSW rate](../metrics/borrowed/csw-rate.md) |
| `csw_split_design.py` | CSW split-half by pitch against by plate appearance | [CSW rate](../metrics/borrowed/csw-rate.md), [missing bats](../knowledge/pitching/missing-bats.md) |
| `hitting-knowledge.py` | the five hitting-knowledge notes' tables | [bat speed](../knowledge/hitting/bat-speed.md), [attack angle](../knowledge/hitting/attack-angle.md), [contact](../knowledge/hitting/contact.md), [damage](../knowledge/hitting/damage.md), [swing frontier](../knowledge/hitting/swing-frontier.md), [barrel rate](../metrics/borrowed/barrel-rate.md) |
| `chrono_check.py` | thrown-order re-runs of the tables that did not reproduce in stored order | [bat speed](../knowledge/hitting/bat-speed.md), [damage](../knowledge/hitting/damage.md), [barrel rate](../metrics/borrowed/barrel-rate.md), [contact rate](../metrics/borrowed/contact-rate.md) |
| `batspeed_table_parity.py`, `split_convention_check.py` | the same tables under the odd/even `pitch_number` split | [bat speed](../knowledge/hitting/bat-speed.md), [barrel rate](../metrics/borrowed/barrel-rate.md), [contact rate](../metrics/borrowed/contact-rate.md) |
| `swing-metrics.py` | samples and split-halves for the swing metrics | [barrel rate](../metrics/borrowed/barrel-rate.md), [chase rate](../metrics/borrowed/chase-rate.md), [zone-swing rate](../metrics/borrowed/zone-swing-rate.md), [contact rate](../metrics/borrowed/contact-rate.md), [squared-up rate](../metrics/borrowed/squared-up-rate.md), [discrimination](../metrics/ours/discrimination.md), [swing decisions](../knowledge/hitting/swing-decisions.md), [bat-tracking leaderboard](../measurement/bat-tracking-leaderboard.md) |
| `H_measure.py` | intercept depth against whiff rate; intercept spread | [contact-point columns](../measurement/contact-point-columns.md), [swing columns](../measurement/swing-columns.md), [does contact stabilize early](../questions/does-contact-stabilize-early.md) |
| `reliability_measure.py` | the reliability cluster: `k` by metric, continuous against binary | [reliability](../method/reliability.md), [conditioning](../method/conditioning.md), [contact-point columns](../measurement/contact-point-columns.md), [swing columns](../measurement/swing-columns.md), [bat-tracking leaderboard](../measurement/bat-tracking-leaderboard.md), [does contact stabilize early](../questions/does-contact-stabilize-early.md), [does more bat speed stop paying](../questions/does-more-bat-speed-stop-paying.md) |
| `conflicts_2025.py` | three pairs of notes that disagreed, both sides re-run | [contact](../knowledge/hitting/contact.md), [contact rate](../metrics/borrowed/contact-rate.md), [zone-swing rate](../metrics/borrowed/zone-swing-rate.md), [denominator choice](../method/denominator-choice.md), [conditioning](../method/conditioning.md) |
| `contact_vs_ba.py` | contact rate against batting average, strikeouts and BABIP | [contact](../knowledge/hitting/contact.md) |
| `woba_weights.py` | 2025 single weight and league wOBA | [contact](../knowledge/hitting/contact.md) |
| `zone_geometry_nulls.py` | share of pitches missing strike-zone geometry | [the strike zone](../the-strike-zone.md), [zone columns](../measurement/zone-columns.md) |
| `pitch_counts.py` | 2025 pitch counts, swing-tracking coverage, extension | [velocity](../knowledge/pitching/velocity.md), [velocity columns](../measurement/velocity-columns.md), [fastball velocity](../metrics/borrowed/fastball-velocity.md), [swing columns](../measurement/swing-columns.md), [zone columns](../measurement/zone-columns.md) |
| `readme_examples.py` | the README's example tags, through the app's own tag code | [README](../../README.md) |
| `era_counts_stamp.py` | whether the frozen talent counts carry the method stamp #64 added; `.out` is 2026-12-22, `.after-68.out` the re-run after #68 | [talent estimate](../metrics/ours/talent-estimate.md) |
| `era_counts_method.py` | which whiff set built the frozen 2025 counts, by recomputing them; `.out` is 2026-12-22, `.after-68.out` the re-run after #68 | [talent estimate](../metrics/ours/talent-estimate.md) |
| `arm_angle_seasons.py` | which local Statcast seasons carry `arm_angle` | [arm angle](../metrics/borrowed/arm-angle.md), [release columns](../measurement/release-columns.md), [velocity columns](../measurement/velocity-columns.md) |

`reliability_measure.py` was `reliability.py` while it was being written; it
is renamed here so it cannot be mistaken for the project's
`modules/reliability.py`, which notes cite by line.

---

- [Reference index](../README.md) · [Home](../../HOME.md)
