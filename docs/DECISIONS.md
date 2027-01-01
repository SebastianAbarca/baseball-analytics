---
type: decisions
status: living
updated: 2026-12-29
review: ready-for-human
review_date: 2026-12-29
reviewed_by: claude-sonnet-5-5
human_read: false
tags:
  - project/decisions
---

# Decisions

Things that are not obvious from the code, each of which cost real debugging.
Written down so they do not get re-litigated or quietly undone.

Format: what was decided, why, and what breaks if you change it back.

Figures here are dated history. Each was measured when its decision was made.
Where a season or sample is named beside it, that is the population; where
none is named, it was not recorded and cannot be recovered here. A figure has
been re-measured only where the text says so (the −0.319 replay, the 2025 zone
nulls); several sections repeat the caveat at their head.

---

## What can and cannot be a tag

Caveat: the pitch counts, shares and correlations in this section were measured
when each tag was decided. Unless a season or sample is named, it was not
recorded.

### Late break is a constant, so it is not a tool

Across 708,559 pitches, the share of a pitch's total break that happens *after*
the hitter's commit point (23 ft) is **70.3%** — and it does not vary:

| curveball | sweeper | four-seam | sinker | cutter |
|---|---|---|---|---|
| 70.4% | 70.4% | 70.3% | 70.3% | 70.2% |

A 79.7 mph curveball and a 94.5 mph four-seam are identical to within
two-tenths of a point. Break accumulates as t², so the late share is (t₁/T)² —
a ratio of times, fixed by the constant 60.5 ft. A slow curve takes longer to
reach the plate and proportionally longer to reach the commit point, and it
cancels.

**A tool has to vary between players.** This varies by 0.2 points. What scouts
mean by "late break" decomposes into three things already in the taxonomy:
total movement (tool), velocity (tool), and separation from the previous pitch
(behavior — `tunneler`). Only the third is genuinely about lateness, and it is
a property of a *pair* of pitches, which is why it can never be a per-pitch
tool.

Caveat: Statcast fits a constant-acceleration model per pitch, so quadratic
break is partly baked in. Real mid-flight variation would need finer tracking
to detect. That does not change the conclusion — you cannot tag what you cannot
measure.

### A tunnel pair is two consecutive pitches of different families

`build_pitch_pairs` pairs a pitch with the one before it only when pitch
numbers differ by exactly 1, in the same pitcher, game and at-bat, both pitches
have type and location, and the two belong to different recognised families
(`tunneling.py:220`). Pitches 1 and 3 with an untracked pitch 2 yield no pair;
the review had found one, after refresh dropped the middle pitch. `tunneler`
fires at the 75th percentile of the league tunnel score, so every qualifying
pair adds an observation and frequency enters through repetition.

Whiffs have two rates with two names, both on one shared definition:
`swstr_pct` per pitch and `whiff_per_swing` per swing (`pitch_mix.py:37`,
`:193-194`), and the discipline loader reads the same sets.

Loosen the pair rule and the score measures pitches that never followed each
other; split the names and a per-pitch rate gets compared with a per-swing one.

### Spectrum was removed

A single power-versus-contact score is a ratio, and ratios normalise away the
thing you care about. Martín Maldonado came out at 66 on the power side;
Aaron Judge at 37. Both are "true" as ratios and neither is useful. **43% of
hitters above spectrum 80 had an xwOBA below the 40th percentile** — the score
was finding high-variance hitters, not good ones.

Replaced with a two-axis power/contact plane where both axes are absolute, and
results are colour (see [the swing
frontier](../reference/knowledge/hitting/swing-frontier.md) and
[conditioning](../reference/method/conditioning.md)). A hitter who is genuinely
both now sits in the corner instead of averaging to the middle.

### `zone hunter` is built on discrimination, not zone-swing rate

Raw [zone-swing rate](../reference/metrics/borrowed/zone-swing-rate.md)
correlates **+0.81** with first-pitch-strike rate, which means a tag built on
it would mostly restate `aggressive`. The tag fires on the
[discrimination](../reference/metrics/ours/discrimination.md) gap between
in-zone and out-of-zone swing rates — swinging at strikes more
than balls — which is the skill the name implies.

### Out-pitch tags need a top-20% whiff rate for their pitch type

The out pitch is chosen by `argmax(whiff_pct × usage_pct)` over a pitcher's
non-fastballs, so every pitcher with a secondary pitch has one. Ungated, the
tag fired on **82% of pitcher-seasons** (8,029 of 9,738) and answered "which of
his pitches is least bad?" rather than "is he notable for this?" — Chris
Bassitt's fired at 10% whiffs.

Now the pitch must reach the 80th percentile of whiffs per pitch **for its
type** — the bat-misser bar — among every pitcher-season with 100+ of that
pitch, 2015–2026 (`OUT_PITCH_WHIFF_FLOOR` in pitcher_traits). Per type, because
the types differ more than the gate does: the bars run from 16.2% (curveball)
to 22.8% (splitter), and a median splitter outwhiffs a good curveball. One table
for all seasons, because the bars barely move — the slider's stays within
19.8–22.2% from 2015 to 2026. Rare types (screwball, forkball, knuckleball,
slow curve) share the pooled non-fastball bar. The whiff rate also passes the
reliability gate as a swinging-strike rate.

Result: **20%** of pitcher-seasons (1,915), no other tag moved. Bassitt keeps
his sweeper in 2021, 2023 and 2024 and loses the 10%-whiff curveballs;
2025's tagged pitches include Skubal's changeup (28%) and Yesavage's and
Fernando Cruz's splitters (32%, 29%).

**Kind: still `behavior`, decided 2026-10-12.** The reasoning that made
`ride four-seam` a `tool` — it clears a threshold — applies here too, and the
threshold is a whiff rate, which reads like a result. Kept as `behavior`
anyway: the tag names which pitch he chooses to finish hitters with, beside
`sinker-baller` and `deep arsenal`, and the whiff bar decides only whether
that choice is notable enough to say. `result` would have moved it beside
`bat-misser` in every fingerprint.

---

## Unit traps that produced wrong tags

Caveat: the rates of bogus tags and the shares of pitches below were measured
when each trap was found. Unless a season is named, the season and sample were
not recorded.

Every one of these was found because a tag fired at an implausible rate.

### Savant's percentile columns are ranks, not rates

`exit_velocity` had a median of **49**. Not 88 mph — 49, because the column is a
percentile rank ([percentiles vs ranks](../reference/percentiles-vs-ranks.md)).
Same for `fb_velocity` (median 49, not ~94) and, worse, `sprint_speed`, which
was *mixed*: some rows rates, some ranks. That made **26.2% of `elite speed`
tags bogus**, including Jacob deGrom in four separate seasons.

Anything ranked against a uniform 1–100 pool by an absolute threshold will fire
on roughly the top N% no matter what the real distribution is. Derive rates
from Statcast; treat any Savant column named like a rate as suspect until
checked.

The sprint fix is at `ingest.py:475-487`: the rank is dropped and measured ft/s
is joined from the sprint leaderboard by MLBAM ID. A shared step,
`_attach_sc_rates` (`ingest.py:605-635`), does the same for the other known
rank columns (`ingest.py:549-565`), swapping in true rates from pitch
aggregates. It runs on every path: when pitch aggregation fails in a
non-strict merge, and on both Savant-only fallbacks, the rank columns are
still dropped, so a rate goes missing instead of a rank passing as one (#64;
V31 holds it). The database seed is strict and raises instead. Season
aggregates are stamped `agg_cache_version` on save, and an unstamped cache is
re-pulled rather than trusted (`ingest.py:803-822`) — which is also why the
frozen `data/era` roots, written before the stamp, had to be refrozen (#68;
[TODO](TODO.md) § 1).

### Foul balls carry `launch_speed`

A batted-ball event is a ball put **in play**; see
[damage](../reference/knowledge/hitting/damage.md). Statcast records
`launch_speed` on fouls too, and they are weakly hit by nature — counting them
drags average exit velocity about 6 mph below the published figure and roughly
halves hard-hit and barrel rate. Gate on `bb_type`, not on `launch_speed` being
present.

### `pfx_x` and `pfx_z` are in feet

See [movement columns](../reference/measurement/movement-columns.md). A
four-seam's `pfx_z` is 1.32 — that is 15.8 inches of induced vertical break,
in feet. `tunneling.py` divided by 12 as though the value were inches, a **12×
understatement** of the movement term.

### Break is quadratic in time, not linear in distance

At the commit point only **29.7%** of a pitch's
[break](../reference/knowledge/pitching/movement.md) has happened, not the
57.5% that linear interpolation along the path implies. Combined with the unit
bug above, the movement term at the tunnel point was understated **6.2×** —
0.45 inches against a typical 1.72 inches of release-point scatter.

The consequence: `tunnel_score` was not measuring tunnelling. Its tunnel
location correlated **0.998 with release height**. It was a release-consistency
metric wearing a tunnelling label, and 39% of pitchers changed `tunneler`
status when it was fixed.

No ODE solver is needed. Statcast's published kinematics *are* a
constant-acceleration fit, so solving that quadratic in closed form is not an
approximation of the data — it is the data.

### Percentile direction

For `patient`, a **5th** percentile chase rate is elite. For `elite velo`, a
95th percentile is elite. A tag's `pct` is a percentile in the metric's own
direction, and the display, the sort and the similarity vector all have to
invert the low-is-good ones.

Getting this backwards put the *least* patient hitters at the top of a search
for the most patient. It would have been worse in the similarity metric, where
there is no obviously right answer to check against.

### Spin efficiency was a clipped constant, not a measurement

([Spin efficiency](../reference/knowledge/pitching/spin-efficiency.md);
[spin efficiency percentile](../reference/metrics/ours/spin-efficiency-percentile.md).)

`theoretical_max = 0.00153 × rpm / mph × 12` left **90% of 2025 pitches at or
above 1.0** before the clip (median ratio 3.0): the constant had no traceable
source and was ~4× too small. Every fastball, sinker and changeup read 1.0, so
the pooled percentile measured one thing — how few sliders a pitcher throws
(Spearman −0.58 with slider share, on a population nobody recorded — the
retired formula replayed on 2025's 544 qualified pitchers gives −0.319, see
[What is it really measuring](../reference/method/what-is-it-really-measuring.md);
half of `high spin efficiency` pitchers threw none). Against Savant's
measured active spin it ranked four-seamers at Spearman 0.20.

Now:

- **2020+ is Savant's measured active spin** (the 3D spin vector, from the
  active-spin leaderboard). Anything inferred from movement credits
  seam-shifted wake to spin — changeups and splitters top out near 0.6–0.65
  for *any* movement method, Savant's own included.
- **Before 2020, a physics estimate**: Magnus acceleration from the
  9-parameter fit (gravity and drag removed), air density from park
  elevation, the Sawicki lift curve inverted. It ranks like Savant measured
  (FF 0.92, CU 0.93, SL 0.83) and level with Savant's own movement-inferred
  numbers. One level factor per pitch type, fitted on 2020–2025 and stable
  ±5% by season, puts its values on Savant's scale. The lift curve is least
  certain at slider/cutter spin factors, hence their 1.65 / 1.92 factors.
- **Percentiles are within pitch type.** Gyro spin is what makes a slider;
  pooling ranks pitch mix. A pitcher's percentile is the pitch-weighted mean
  of their within-type percentiles, re-ranked across pitchers.

V13 holds the physics estimate to per-type Spearman floors and a ±15% level
band against Savant, so it cannot drift silently again.

---

## The strike zone

### ABS judges at the front of the plate, with a ball-radius buffer

Measured against **2,350 ABS challenge verdicts**: the zone that reproduces
them is the front plane of home plate, with the plate's 17 inches grown by a
full ball radius on each side — half-width **0.833 ft**. Agreement **99.8%**.

The zone *drawn* on the 3D chart uses the plate's own edge (0.7083 ft), because
that is the rulebook zone. These are two different questions and the code keeps
two constants on purpose. See [the strike
zone](../reference/the-strike-zone.md).

The 0.833 is fitted, not a spec: the pitcher path in `pitch_aggregates.py` and
catcher framing both use it. 0.829 is only 0.7083 ft plus a nominal 1.45-inch
ball radius, and a regulation ball (9–9.25 inches around) gives 0.8277–0.8310
ft.

### The definition of `sz_top`/`sz_bot` changed in 2026

Through 2025 they were a per-pitch human estimate of the batter's stance. From
2026 they are computed as 53.5% and 27% of the batter's listed height. The
league mean top moved from **3.435 to 3.214 ft** — the zone lost 2.9 inches,
and that is a change in what the column *means*, not in how batters stand.

Inverting the 2026 formula recovers real listed heights (Judge 79.0 vs 79,
Altuve 65.6 vs 66), which is how the change was confirmed.

### Batter height does not belong in the portrait schema

It looks like it should: ABS is defined per batter, so a league-average zone is
the right average and the wrong individual. But `pitch_aggregates` already reads
the **per-pitch** `sz_top`/`sz_bot` ([zone
columns](../reference/measurement/zone-columns.md)) — which *is* that batter's
zone — for zone%, chase%, CSW% and framing, the metrics that feed tags. Statcast
omits them on 0.27% of pitches (the season was not recorded; on 2025 it is
0.37%, 2,613 of 711,897 pitches, the same rows missing `zone`, `plate_x` and
`plate_z` — see [zone columns](../reference/measurement/zone-columns.md)), and
those now fall back to the median of the same data rather than a constant, so
the fallback is era-correct without being told the era.

`charts.strike_zone()` has exactly two consumers, and both legitimately want a
league average: the era note, and the 3D arsenal chart, which draws one
pitcher's pitches against no particular batter.

### Framing tags are kept through ABS, with a note

Measured on qualified catchers (500+ taken pitches within 3 in of the edge),
2022–2026:

| | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|
| spread between catchers (SD, points) | 3.06 | 3.18 | 2.94 | 2.87 | 2.22 |
| elite framer bar (top 15%) | +3.4 | +3.4 | +2.7 | +2.6 | +2.3 |
| odd vs even games, full-season | 0.77 | 0.80 | 0.74 | 0.69 | 0.60 |

Year to year: 0.69, 0.44, 0.65, then 0.36 into 2026.

The skill is compressing, and it started before ABS: umpires have been closing
on the rule's zone for years (the 50% called-strike edge went 0.945 → 0.843 ft
against the ABS zone's fitted 0.833), which leaves less to steal. 2026 also
records an overturned challenge as the machine's call — at least 2,662
challenges, 47% overturned, counting only those visible on the pitch that ended
the PA.

Kept anyway, because the signal is still mostly real: 0.60 means most of the
2026 spread repeats within the season, and the poor end is stable (Pérez,
O'Hoppe, Garver, Langeliers, McCann were bottom-quarter or near it in 2025).
The elite end is shakier — Ruiz and Will Smith went from 10th/12th percentile
to elite. The tags rank within a season, so they fire at the same rate; what
moved is how far an outlier stands out. A dashboard data note says so, and
says not to compare framing across the 2026 line. Rejected: doubling the
sample floor for ABS seasons (more trustworthy, far fewer catchers) and
dropping the tags.

---

## Caching and staleness

Caveat: the row counts and rates here (the elite-velo rate, the stale
portraits, the double-counted home runs) are from the incidents that prompted
each decision. Where no run is named, the sample was not recorded.

### Finished seasons are frozen, and only the season in progress moves

The nightly job rebuilds one season, which needs the other 330 portraits not
to depend on it. Two things made every portrait depend on every season:

- the build fingerprint hashed every pool file of every season, so a night of
  2027 games would have moved 2015's fingerprint;
- the era pool behind display percentiles (and some pitcher gates) contained
  the season in progress, so new games genuinely re-ranked old seasons.

Now a season is either finished or in progress (`ingest.season_state`, read
from SEASON_DATES), a portrait's era pool is every finished season plus its
own, and its fingerprint hashed only the roots of that pool and its own tunnel
file when this was decided. Today the per-season build fingerprint also covers
all six league caches, selected database rows, cross-team rows and tokenized
code (`team_portrait.py:2497`, `:2627-2655`), and still omits raw Statcast and
some directly read caches and feeds; [Architecture](ARCHITECTURE.md) has the
inventory.
Finished seasons are frozen until the next one finishes and joins them —
a once-a-year re-rank, run by hand as the finalize.

The cost is a fixed era during a season: May 2027's portraits rank against
2015–2026 plus 2027-so-far, rather than updating 2015's percentiles as 2027
goes. A 12-season era barely moves in one season's games, and a frozen past is
what the "historical is fixed, current is live" model asked for anyway.

The era pool had also been arbitrary. It came from `query_seeded_seasons()`,
which read `player_batting` through the API's 1,000-row cap and returned
whichever seasons came back first: 2015–2025, with 2026 missing when it was
replaced. So
2026 portraits had ranked against a different era than every other season.

### The finished seasons' roots are committed

The nightly job runs on GitHub, which has none of this machine's data. The era
pool is built from 24 `fg_*` CSVs, and rebuilding them from source would mean a
full season of Statcast each for the pitch aggregates in them — about a
gigabyte, hours, and still not guaranteed byte-identical. So the finished
seasons' copies are committed in `data/era/` (7 MB), refreshed at finalize by
`freeze_era.py`. The runner ranks against exactly the pool this machine does,
and the fingerprints agree.

### "Season" means the regular season, for every input

Statcast was filtered to `game_type == "R"` only when a season was first
pulled, so whatever a cache already held was served as-is: 2024's carried
20,583 spring-training pitches. And the BRef season totals came from
pybaseball helpers that request March 1 to November 30, postseason included —
Soto 2022 had 716 PA and 165 G against MLB's 664 and 153, and from 2021 on
about a hundred hitters and a hundred pitchers per season carried October
plate appearances into workloads and rate denominators.

Now `pull_statcast_season` filters and rewrites a cache that held anything else,
the BRef pulls are bounded by `SEASON_DATES`, and V18 compares each season's
totals with the PA/BF regular-season Statcast counts — a leak shows up as
totals running ahead, without naming any player.

### The roster is everyone who appeared, and a team gets its stint

A team portrait used to select whole-season player rows by membership, so a
player traded mid-season was credited in full to every club: Soto 2022 had
716 PA and 5.47 WAR on both SD and WSH, Scherzer 2021 was a `workhorse` on
both LAD and WSH, and NYY 2025's hitters summed to 7,560 PA against the
team's 6,235.

Decided 2026-10-13:

- **The roster is everyone who appeared for the team**, sorted by work with
  the team. Under 30 PA / 20 BF with the team a player is listed under
  `players.also_appeared` — on the roster, no tags, no weight.
- **Workload, WAR and team weights are the team's stint**, counted from
  regular-season Statcast (PA/BF/G/GS) and BRef's per-team WAR. The season
  total sits beside it (`pa_total`, `bf_total`, `war_total`): the card reads
  "436 PA / 664 total".
- **Deployment tags are earned with the team** — `workhorse`,
  `everyday player`, `heavy usage`, leverage, `platoon specialist`,
  `super-utility` rank the stint against every player-team stint in the
  league.
- **Every other tag stays season-wide**, because it describes the player, and
  a traded player's card says so ("full season: WSH + SD"). Rejected:
  recomputing every rate per stint. 16–43% of a traded regular's stints are
  under 100 PA/BF, so most would fall under the reliability floors and
  traded players would systematically lose tags their season supports; and
  half the rates come from BRef season totals that have no per-team line.

Team weighting now reconciles: NYY 2025 is 6,210 qualified + 25 also-appeared
= 6,235 PA, exactly the team's plate appearances, and its pitchers' BF sum to
the team's 6,080. The cross-team rows (team HR, WAR concentration, tenure)
had the same double count — 2022's summed to 5,719 home runs against the
league's 5,215 — and are now built per season before any portrait, ranked
against the era pool, and frozen in `data/era/` with the fg roots.

### Steal-attempt ranks are league-wide, and a traded player keeps one rank

`high steal attempts` and `low steal attempts` fire at the 85th and 15th
percentile of attempts, `(SB + CS) / (OBP * PA)`. That rate is ranked across
the whole season's loaded hitters with 50+ estimated times on base, one row per
MLBAM ID, zero- and one-attempt hitters included (`team_portrait.py:1041`).
Ties take the average rank.

A traded player's percentile is looked up by ID and reused across his team
stints (`team_portrait.py:1081`), so both cards show the same rank. The rank
used to be taken inside each `team_bat`, which made it teammate-relative: the
reference population was a roster, not the league.

Change it back and the same hitter flips tags with his employer. The October
2026 review found exactly that
([Review — 14 October 2026](reviews/REVIEW-2026-10-14.md)).

### Purge every layer or none

Repairing the database is not enough. `team_portrait` ranks players against
pools cached on disk, and those files keep whatever units they were built with.
After the first unit repair the database held true mph while the pool still
held percentiles, so a 93 mph fastball was ranked against a uniform 1–100 pool
and came back as the 93rd percentile: `elite velo` fired on **89.8%** of
pitcher-seasons and `soft tosser` on none.

This trap was sprung twice before the lesson stuck. See the cache stack in
[ARCHITECTURE.md](ARCHITECTURE.md).

### Schema version cannot detect a content change

`PORTRAIT_SCHEMA_VERSION` detects a change of *shape*. Units and thresholds
changing is a change of *content* at the same shape, so a portrait built minutes
before a repair and one built after are indistinguishable to it. Thirty-one
portraits carrying the current version and pre-repair units were skipped as
cache hits.

Hence `build_fingerprint()`, which hashes the pools and every gate constant.

### The gate digest must cover every module that cuts tags

`pitch_aggregates` was missing from it, and it is not a bystander — it owns the
strike-zone geometry behind zone%, chase%, CSW% and framing. A change there
moved tag output while leaving the fingerprint identical. The constants were
also invisible to the digest: one pair was function-local and both were
underscore-prefixed. The digest skips names that start with an underscore.

### An in-progress season is not immutable

`pull_statcast_season` said it plainly: "Loads from cache on subsequent calls —
never re-pulls." Correct for a finished season, wrong for the one being played.
The 2026 file was written on 21 May holding games through 20 May, and every
read after that returned 49 games per team no matter how much of the season had
happened.

Top-ups target **yesterday**, not today — today's games are still being played,
and chasing them would make every read a network call forever.

### A run must verify it achieved its goal

`build_league_identity` catches per-team exceptions and carries on, so a season
reports "30/30 teams" having silently kept portraits it never rewrote. Three
workers opened Supabase connections at the same moment, all three got "Server
disconnected", and ATH 2015–2017 stayed on the previous build while the run
reported success.

Counting what is still stale *afterwards* is the only check that speaks to the
goal rather than the attempt.

### A generated file is never written from an empty scan

`tag_reference.py` generates two artifacts from the stored portraits: `TAGS.md`
and `dashboard/tag_reference.json`. `scan_portraits()` globs
`data/processed/portraits/*.json`, and a glob over an empty directory raises
nothing — it returns no paths, and every count comes back zero.

Nothing checked that. `build()` would then write a `TAGS.md` headed **"0 tags
across 0 player-seasons in 0 portraits"**, a discrepancy block declaring all 80
coded tags "has a kind but never fires", and no per-kind tables at all — then
`return 0`, reporting success. `write_json` blanked the dashboard footer in the
same pass.

The empty directory is not an edge case. Portraits are a regenerable cache and
gitignored, so **every fresh clone, and every machine that has not run a full
build, is in exactly that state** — and `refresh.py`'s `tags` stage calls
`build(False)` directly.

Now an empty scan refuses: nothing is written and the exit code is 2, on the
default path and `--check` alike. Zero portraits is not a vocabulary of zero
tags, it is no evidence, and the reasoning that makes `reliability` refuse
rather than shrink applies the same way to a generated file.

Change it back and the first `tags` stage run on a machine without portraits
silently replaces the tag vocabulary — in the repository and in the UI — with a
document stating the project has no tags.

The `tags` stage used to discard the return value, so it reported success.
Since #63 `stage_tags` returns it (`refresh.py:721-733`) and the runner counts
it (`refresh.py:838-839`): the refusal, exit code 2 (`tag_reference.py:193`),
now fails the run and blocks publish. The guard prevents the damage; the count
reports it.

### Publication is skipped after any failure and writes nothing unchecked

Publishing a build that half-failed puts two generations side by side in
production. The rules, each written where it applies:

- `refresh.py` skips `publish` when any earlier stage failed — "publishing its
  survivors beside last night's files would mix generations"
  (`refresh.py:840-847`). Every stage returns a failure count so that there is
  something to skip on (#63).
- `nightly.py` does the same before it writes: "last night's published season
  is better than tonight's partial one" (`nightly.py:238-241`). Another
  season's portrait going stale counts too (`nightly.py:160-174`).
- `publish.py` checks every input before the first write — all 30 portraits
  of each season in scope, each labelled with its own team and season, and
  League's identity, pitch mix and tunnel inputs (`publish.py:439-521`) — and
  checks the portraits it is about to send again, because inputs can change
  after preflight (`publish.py:107-122`). A refused portrait stops the run
  before League and Scout (`publish.py:552-555`).
- An empty or reversed season scope is an error everywhere, not "all
  seasons": whole-Scout mode deletes published rows its input lacks
  (`publish.py:245`, `:343`, `:370`, `:453`, `:596-601`).
- League may publish with an empty tunnel average. In Opening Week no arm has
  reached the minimum pitch count, and that is not an incomplete build
  (`publish.py:185-189`; `f92f6d4`, V32).

Change it back and a failed `sources` pull, a refused portrait or an empty
range publishes anyway, or deletes a season. What is still not covered is in
[TODO](TODO.md) § 1, P1 #2: nightly discards the results of its `seed` and
`rosters` steps, and publish is not one transaction.

---

## The dashboard

### It must never write

On a cache miss the dashboard used to load a full season of Statcast (~1.2 GB)
and build the portrait itself, then save it. Two things wrong with that. It
needs the whole ~977 MB of raw data on the web tier, when the artefact a reader
consumes is 239 KB. And it makes the dashboard a **writer** — which is how a
portrait built against half-regenerated pools got saved mid-rebuild and then
looked like a valid cache hit forever.

The first fix was a `BASEBALL_READ_ONLY` flag, with portraits baked into the
Docker image and a Storage bucket behind them. It worked, but as a stack of
workarounds: a mode to remember, copies of the data in three places, league
files with a fallback at one of four call sites, a pitch mix the image never
had, Scout reading a 13 MB file committed to git. And the baked copies made the
image reject every portrait, because the fingerprint hashed files the image
left out.

### It reads one database, with a key that cannot write

The dashboard reads published team, league and Scout data through the REST API
Supabase already serves for every table — no API service of our own to run. Its
credential is the anon key; Row Level Security limits that key to SELECT on the
serving tables, so "read-only" is what the credential can do, not a flag.
`publish.py`, with the service key, is the only writer. Local
development reads the same way, deliberately: one path, no modes, no fallbacks.

Chosen against our own API service (more control, but a second thing to deploy
and keep awake, with no second consumer to justify it yet) and against keeping
files as a fallback (a second code path is the problem being removed). The cost
is that the site depends on the database being awake. The free tier pauses a
project after about a week without activity, and reads do not count:
`keepalive.yml` read a row every two days and the project paused anyway, by
2026-12-15, after a write on 2026-12-07 and successful reads through
2026-12-14 (the workflow's own comment, `keepalive.yml:6-11`). It now writes
one row daily with the service key (`keepalive.yml:44-55`; the `keepalive`
table, `schema.sql:105-109`) and still reads one published row with the anon
key.

Published JSON is stored as `json`, not `jsonb`, because `jsonb` re-sorts
object keys and the dashboard reads meaning into key order.

### The store holds a key, not the portrait

Dash sends a `dcc.Store`'s contents back to the server on *every* callback that
reads it. With the portrait in the store, one team switch uploaded **5.41 MB**.
With a key it is **11 KB**.

Invisible on localhost, where upload is free, and punishing anywhere real,
since upload is the scarce direction on a home connection.

### `no_update` cannot be a `running=` off-value

Pointing a `running=` spinner and a callback's return at the same Output forces
`no_update` as the spinner's off-value, and Dash renders that sentinel straight
through to the component. React then reports *"Objects are not valid as a React
child (found: object with keys {_dash_no_update})"*. Use separate elements.

### A callback cannot tell a click from a programmatic set

A callback watching a dropdown's value fires when the user changes it *and*
when another callback sets it. In the arsenal chain that meant re-setting a
pitch list that was already correct, and that write re-triggered both figures —
the arsenal was drawn twice on every team switch. The fix is to compare against
what the component already holds and stand down when it matches.

---

## Similarity

### Attributes are excluded from the comp vector

Handedness fires on nearly everyone, so including it does not tilt a comp list
— it collapses it:

| | comps sharing handedness |
|---|---|
| attributes excluded | 3 of 6 |
| attributes included | **6 of 6** |

With them in, Mookie Betts occupies four of Judge's six slots and Votto and
Belt — genuinely similar hitters — drop out entirely. Excluded, the list is
chosen on how they play; you can see it working in that Judge's comps are
right-handed and Soto's are left-handed without either being sorted that way.

They are available as a **filter** instead, which is the honest way to ask for
the constraint. The table above was measured on the tag-era comp vector, before
dots-v1, and was not re-measured: handedness is still not a comparison row (it
enters only the sign of arm-side movement,
`scripts/team_similarity.py:226-242`), but release extension, an attribute in
this section's terms, is now scored — a user decision of 2026-11-14 recorded in
the comment above `PLAYER_SCALE`.

### A player matching himself is the validation

Other seasons of the same player stay in the candidate pool, but since
dots-v1 a comp list leaves them out unless the user switches on "include this
player's other seasons" (`p_own`, `schema_serving.sql:314`, `:349`; the switch
is `comp-own`, `dashboard/layout.py:1258`), because they crowd out everyone
else: the SQL comment records that Judge 2025's top eight held five Judge
seasons (`schema_serving.sql:301-302`). If a player's nearest neighbour is not
usually himself a year later, the similarity is not measuring anything stable.
The prototype measured that: a player's own next season lands in the top eight
comps for 79% of hitters and 74% of pitchers, against 72% and 58% for the
cosine it replaced, on 600 player-seasons per side at 300+ PA/BF, 2015–26 (the
comment above `PLAYER_SCALE`, `scripts/team_similarity.py:295-323`). The 0.873
this paragraph once quoted for Skubal was a cosine and has no counterpart
under the new score.

### Compare and Scout keys carry the side; comps skip the target's stints

A hitter and a pitcher can share `player_id|team|season` (Ohtani does), and
under a three-part key the later row won. The picker now appends the side
(`dashboard/charts.py:4967`), and both RPCs match the four-part key against a
row key ending in `side`. Comp candidates must share the target's side, and
exclude every row with the target's player ID and season, whatever the team
(`schema_serving.sql:348`) — a player's other stint is not his own comp.
Other seasons of him stay in, as above.

Legacy three-part keys still resolve, by descending row order, so a caller that
sends one can still get the later row. Change the new key back and a pitcher
opens as a hitter, or the reverse, with no error.

---

## Reliability

Caveat: the hitter-season share below and the others in this section were
measured when the gate was designed. The season was not recorded.

Tags are gated on sample size, and the gate refuses rather than hedges. A
metric below its stabilisation point does not produce a weaker claim — it
produces no claim. `limited_sample` marks the player instead, which is
honest about why nothing fired. See
[reliability](../reference/method/reliability.md).

**The code does not yet hold this line.** `reliability.py:119` sets
`RELIABILITY_FLOOR = 0.5`, so a tag fires at half the stabilisation sample.
`spin_efficiency.py:388` and `tunneling.py:342` shrink their inputs toward pool
means before ranking. (`talent.py` also shrinks toward the league by `k`,
deliberately.) [TODO](TODO.md) § 2 tracks it.

About 45% of hitter-seasons fall under 100 PA. That is not an error: a lot of
players get a cup of coffee. The marker sits on the player, not on the team, so
it does not imply the team's data is thin.

### A foul tip is a whiff, and each rate says what it divides by

`pitch_aggregates` counted a foul tip as contact; `pitch_mix` counted it as a
whiff, and called its per-PITCH rate `whiff_pct` — the name the other module
gave the per-SWING rate, which `team_portrait` then renamed `SwStr_pct`. Three
names, two rates, two definitions. Savant settles the definition: with foul
tips as whiffs, whiffs per swing match its arsenal whiff% within 0.04 points on
1,228 pitcher x pitch-type rows (2025); as contact, 2.1 points low on every row.

`pitch_aggregates.WHIFF_EVENTS / SWING_EVENTS / CSW_EVENTS` are the only
definitions everywhere, `talent.py` included since #64 (`talent.py:54`; V23
checks that the importers share the exact set objects). The talent counts
written before that still treat a foul tip as contact: they carry a
`method_version` now (`talent.py:133-141`). The frozen `data/era` copies
predated it until #68 rebuilt and refroze them ([TODO](TODO.md) § 1). See
[contact rate](../reference/metrics/borrowed/contact-rate.md) and
[the description column](../reference/measurement/description-column.md).
`foul_bunt` is in `SWING_EVENTS` only (it counts as contact, like a foul);
`missed_bunt` and `bunt_foul_tip` are in all three sets, like `foul_tip`
(`pitch_aggregates.py:47-60`). A per-swing rate is `whiff_per_swing` /
`Whiff_pct`; a per-pitch rate is `swstr_pct`. The out-pitch floors stay on the
per-pitch scale they were fitted on, so they did not move.

### A league cache knows which method built it

Each league cache only knew whether it existed: a change to how pitch mix,
plate discipline, sequencing or tunneling is computed kept serving the old
numbers until someone remembered `--force-league`. Each now stamps
`method_version`; bump the module's constant and every older cache rebuilds —
on its next load and in refresh's `league` stage. Spin already worked this way.
The same lesson reached two stores outside that stage: the talent counts stamp
`method_version` (`talent.py:133-158`) and the season aggregates stamp
`agg_cache_version` (`ingest.py:803-822`), and an unstamped file is rebuilt or
re-pulled rather than trusted.

### Service time is MLB's own number, checked against every roster day

([Service time](../reference/service-time.md).)

The estimate in `database.py` assumed a player was in the majors every day from
his debut and subtracted injured-list days — which earn service — so it was
wrong in both directions. `service_time.py` uses two independent sources:

- **MLB's published service lists** (`scripts/pull_mls.py`), one per January,
  2006–2025: career service in years.days for everyone under reserve. They
  carry pre-2006 careers in their totals, and they credit what a roster
  archive cannot see (suspended players keep accruing: A-Rod's 2014).
- **The 40-man roster ledger** (`scripts/pull_rosters.py`): every club's
  roster on every regular-season day from 2009 (MLB's archive is incomplete
  before that). Active, MLB injured list, bereavement, paternity, family
  emergency and suspended days count; 2020's 67 days count as a full season.
  From 2015 a game appearance fills a day the archive dropped (Figgins, 2009).

Service through a season is that season's list where the player is on it,
else his last list plus ledger days since; 2026 is the 2025 list plus the
ledger. The lists have names, not ids: matched through Chadwick with position,
playing years, nickname groups and typo tolerance, then same-named players are
separated by whether their totals chain (a total never falls, and grows at
most a season's worth). Lists and ledger agree within 10 days for 96–99% of
players in every season compared.

---

## Related

The baseball meaning behind these decisions:

- [Percentiles vs ranks](../reference/percentiles-vs-ranks.md) — the trap behind
  the bogus `elite speed` tags
- [Spin efficiency](../reference/knowledge/pitching/spin-efficiency.md) and
  [its percentile](../reference/metrics/ours/spin-efficiency-percentile.md) —
  measured active spin, and the clipped constant it replaced
- [The strike zone](../reference/the-strike-zone.md) — ABS, the ball-radius
  buffer, and the 2026 `sz_top` redefinition
- [Movement](../reference/knowledge/pitching/movement.md) and
  [tunnelling](../reference/knowledge/pitching/tunneling.md) — why
  late break is a constant and `pfx` is in feet
- [Whiff rate](../reference/metrics/borrowed/whiff-rate.md) and
  [denominator choice](../reference/method/denominator-choice.md) — foul tips,
  and what each rate divides by
- [Swing decisions](../reference/knowledge/hitting/swing-decisions.md) —
  discrimination versus raw zone-swing rate
- [Service time](../reference/service-time.md) — MLB's own number and the roster
  ledger

The system these decisions describe:

- [Architecture](ARCHITECTURE.md) — the structures the decisions constrain
- [Operations](OPERATIONS.md) — the runbook that respects them

What challenged them:

- [Review — 12 October 2026](reviews/REVIEW-2026-10-12.md)
- [Review — 14 October 2026](reviews/REVIEW-2026-10-14.md)
- [Conceptual review — 14 October 2026](reviews/CONCEPTUAL-REVIEW-2026-10-14.md)
- [Home](../HOME.md)
