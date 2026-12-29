---
type: architecture
status: living
updated: 2026-12-29
tags:
  - project/architecture
review: ready-for-human
review_date: 2026-12-22
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Architecture

How data gets from Baseball Savant to a chart on screen, and why it is shaped
this way. For the runbook see [OPERATIONS.md](OPERATIONS.md); for the reasoning
behind specific choices see [DECISIONS.md](DECISIONS.md).

---

## The one-sentence version

Raw pitch data is boiled down, once, into a 239 KB JSON **portrait** per
team-season; the dashboard only ever reads portraits.

That split is the whole design. Building a portrait loads a full season of
pitch-level Statcast — 712k pitches in 2025, 1.23 GB resident per worker.
Serving one costs 200 MB of RAM and no raw data at all.
Everything below follows from keeping those two jobs apart.

---

## The cache stack

Nine stores, five deep along the main chain — the raw sources (pybaseball's
HTTP cache, which is not ours, and raw Statcast), season roots, pooled
history, prior slices, portraits. The league layer branches off raw
Statcast; reference data and the serving tables hang off the portraits. Each
store is derived from the ones above it, which is why a stale store higher up
silently poisons everything below.

```mermaid
flowchart TD
    A["pybaseball HTTP cache<br/>~/.pybaseball/cache<br/><i>not ours — 5,577 files<br/>counted 2026-12-22</i>"]
    B["raw Statcast<br/>data/raw/statcast_YYYY.parquet<br/>2025: 105 MB · 711,897 pitches"]
    C["season roots<br/>fg_batting · fg_pitching<br/>bwar · fielding_oaa · def_runs · il"]
    D["pooled history<br/>*_history_*.csv<br/><i>cross-season</i>"]
    E["prior slices<br/>*_prior_*.parquet"]
    F["league layer<br/>tunnel · pitch_mix · spin<br/>plate_discipline · mechanics<br/>sequencing · cross_team"]
    G["portraits<br/>portraits/TEAM_SEASON.json<br/>360 files · 88 MB"]
    H["reference data<br/>tag_reference · TAGS.md<br/>strike_zones"]
    I["serving tables · Supabase<br/>portraits · league_seasons<br/>scout_players · scout_tags"]

    A --> C
    B --> C
    B --> F
    C --> D --> E --> G
    F --> G
    G --> H
    G -->|publish| I
    F -->|publish| I

    style A stroke-dasharray: 5 5
    style G stroke-width:3px
```

**The trap this causes.** Purging a middle layer rebuilds it from a stale root
and changes nothing. `repair_metric_units.py` sprang this twice before the
lesson stuck: repairing the database is not enough, because `team_portrait`
ranks players against pools cached on disk that keep whatever units they were
built with.

**The layer that is not ours.** `pybaseball` keeps its own HTTP cache, enabled
globally. Deleting our CSV and calling the puller again reaches only the layer
above it — pybaseball answers from its own store and writes back identical
numbers. A `sources` refresh once reported "6 refreshed, 0 failed" while
changing nothing. `refresh.py` now disables that cache for the duration of the
stage.

---

## Building a portrait

`team_portrait.build_team_portrait(team, season)` runs 18 steps, but they split
into two kinds of work with very different costs.

```mermaid
flowchart LR
    RAW["statcast_YYYY.parquet<br/>0.9s to load"]

    subgraph once["Once per season · about 10s"]
        direction TB
        L1["<b>compute_runner_control</b> · 4.7s<br/>866 pitchers"]
        L2["compute_batter_advancement · 1.6s"]
        L3["compute_pitch_aggregates · 1.5s"]
        L4["load_chadwick · 0.65s<br/>127,542 ID rows"]
        L5["framing · leverage · positions<br/>platoon · opener — under 0.15s each"]
    end

    subgraph per["Per team · about 3.7s × 30"]
        direction TB
        T1["slice Statcast to this roster"]
        T2["cut tags against league pools"]
        T3["philosophy · spray · arsenal"]
    end

    RAW --> once --> per --> OUT["30 portraits"]
```

Measured on 2025: first team 16.3s, every team after 3.6–4.4s; the diagram's
per-step times and counts come from the same build. (Today's Chadwick register
loads 137,578 rows, counted 2026-12-22.) The league-wide layer is memoised
**in-process only**, so a fresh process pays for it again — about 12s, the
gap between the cold 16.3s and the warm 3.6–4.4s. A full 12-season rebuild
with `--jobs 3` is ~18 minutes.

The team-specific work is irreducible. The league-wide work is a function of
that season's Statcast alone and, for a finished season, can never change.

---

## Staleness: the build fingerprint

A portrait is safe to serve only if it was built from the current data **and**
the current tag logic. Schema version alone cannot tell you that — it detects a
change of *shape*, and units or thresholds changing is a change of *content* at
the same shape. Thirty-one portraits once carried the current schema and
pre-repair units, and were served as valid cache hits.

```mermaid
flowchart TD
    P1["_pool_digest(season)<br/>sha256 of the allow-listed files that season reads<br/>fg roots + cross-team rows of its era pool<br/>its six league caches"]
    P3["_db_digest(season)<br/>player_batting / player_pitching rows<br/>for the season and the one before"]
    P4["_code_digest(feature code)<br/>every modules/*.py but the tag modules<br/>and validation.py<br/>+ build_league_identity.py"]
    DF["<b>data_fingerprint(season)</b><br/>stored on the portrait"]
    P2["_gate_digest()<br/>every public UPPERCASE constant of a<br/>plain type in hitter_traits ·<br/>pitcher_traits · pitch_aggregates<br/>· reliability, plus TAG_KIND ·<br/>TAG_POPULATION and six more<br/>from team_portrait"]
    P5["_code_digest(tag code)<br/>hitter_traits · pitcher_traits · reliability"]
    FP["<b>build_fingerprint(season)</b><br/>sha256(data + gates + tag code) first 16"]
    Q{"portrait_is_current()"}
    SERVE["current for builders<br/>and publish"]
    BUILD["rebuild it"]

    P1 --> DF
    P3 --> DF
    P4 --> DF
    DF --> FP
    P2 --> FP
    P5 --> FP
    FP --> Q
    Q -->|"schema matches AND<br/>fingerprint matches"| SERVE
    Q -->|"either differs"| BUILD
```

**Two halves, because only builders have the pools.** The pool files are
build-time data and exist only on the machine that builds portraits, so only
that machine can compute `build_fingerprint()`. Portraits therefore also carry
`gate_fingerprint`, the gate digest alone, which any machine with the code can
compute. The builders (`refresh.py`, `build_league_identity.py`) and
`publish.py` check the full fingerprint; `rederive_traits.py` compares only
`data_fingerprint` and writes new build and gate stamps
(`rederive_traits.py:197-199`). Publish's preflight refuses everything and
exits 1 when an expected portrait fails it (`publish.py:462-487`). The selected
portraits are checked once more before the first write, and a portrait refused
then stops the run before League and Scout, with exit 1 (`publish.py:107-122`,
`:552-555`). The dashboard checks only the gate half: it reads a published row
only when `schema_version` and `gate_fingerprint` match the code it is running,
so a gate constant changed over older portraits shows "being replaced" rather
than old tags under new rules. An edit to a function body moves the build
fingerprint and leaves that check unchanged.

**The database and the code are inputs too.** Until October 2026 only files
were hashed. A seed rewrote the season totals portraits read, and a code change
(paging past the API's 1,000-row cap) changed what they read; both times every
portrait still matched, and a plain rebuild built nothing. Code in the listed
files is hashed as tokens with comments and docstrings dropped, so rewording a
comment moves nothing; other scripts and external packages are outside it. The
code digest sits in `build_fingerprint` only, not in `gate_fingerprint`, so the
dashboard's check does not depend on its Python version matching the builder's.

**Feature and tag halves, for re-derives.** `data_fingerprint` covers the
tracked inputs the gate inputs were computed from. It does not cover the
mechanics and sequencing feature builders in `pitcher_traits.py`, so a change
confined to them can pass the replay guard while the league cache bytes stay
fixed (`team_portrait.py:2566`, `pitcher_traits.py:78-126`).
`rederive_traits.py` replays tags only on a portrait whose stored
`data_fingerprint` matches today's — a tag-code or threshold change — and
refuses the rest, which need
`refresh.py --stages portraits --force-portraits`. It used to re-stamp any
portrait current, making stale features look fresh. A portrait with no build
fingerprint is not current to the local build; replay requires a
`data_fingerprint` and serving requires a `gate_fingerprint` instead.

**Three earlier gaps, all now closed.** `tunnel_league_*.parquet` and
`spin_league_*.parquet` live in `modules/processed`, outside the fingerprint's
file glob, so tunnelling and spin changes could not move the fingerprint. And
`pitch_aggregates` was absent from the gate digest despite owning the
strike-zone geometry behind zone%, chase%, CSW% and framing — so a zone
constant could change tag output invisibly.

**What it still does not see.** A matching stamp does not prove the inputs are
current. Raw current-season Statcast feeds the portrait directly, spray metrics
included, and neither the frame nor the file is hashed
(`team_portrait.py:3341-3350`, `:3383-3395`). Catcher pop time, blocking and
pitcher tempo are read straight from their files (`team_portrait.py:3919-3922`),
as are BRef WAR, fielding OAA, defensive runs and the Savant active-spin
snapshot (`team_portrait.py:3324-3335`, `:3613-3616`, `:3711-3733`). The
projection prior and era history caches are preferred over the hashed database
rows, and their bytes are not hashed (`team_portrait.py:1891-1899`,
`:2052-2060`). The dashboard checks only the gate stamp and the schema
(`dashboard/store.py:141`), never the build stamp, and a row without a build
stamp is still served. These gaps are tracked in [TODO](TODO.md) § 1 and § 2.

**Per season, so a night of games re-ranks one season.** The fingerprint used
to hash every pool file of every season, so topping up 2026 marked all 360
portraits stale — 2015 included. Now each season hashes only its own inputs and
its era pool's: the `fg_batting`/`fg_pitching` roots of the seasons in its era
pool, and its own six league caches — tunnel, pitch mix, spin, plate discipline,
mechanics, sequencing. Tunnel and spin had stages of their own; pitch mix,
plate discipline, mechanics and sequencing had none and were not hashed, and
2026's sat 92.8 days behind the raw file while every portrait read as
current. One `league` stage now rebuilds all six (spin also on a method
change). The cross-team rows behind the team construction percentiles are
hashed per era-pool season, like the fg roots. The talent and service inputs
are hashed too, and the list is still not the whole inventory: "What it
still does not see", above, names what is left out.

The era pool is the part that genuinely spans seasons — display percentiles
and some pitcher gates rank against the whole Statcast era. It is defined as
**every finished season plus the portrait's own** (`ingest.era_pool_seasons`).
Finished seasons share one pool that does not move while the next season is
played, so an in-season top-up marks only the current season stale; a change
to the shared finished-season roots or to hashed code can still stale finished
seasons before the finalize. When a season ends it joins every pool, and
everything re-ranks once: the yearly finalize.

It used to be whatever `query_seeded_seasons()` returned, which read
`player_batting` through the API's 1,000-row cap — 2015–2025 without 2026 when
it was replaced, so 2026 portraits had been ranked against a different era
than every other season.

The derived history and prior pools are not hashed. History is a pure function
of the `fg` roots, prior comes from a finished season's database rows, but that
does not make the current roots or rows identify the values a build used: the
loaders prefer existing derived files (`ingest.py:925-928`, `:960-963`). Both
are written lazily during a build — hashing them is what used to move the
fingerprint under a running rebuild and force a second pass.

---

## The refresh pipeline

One command, stages in dependency order. Two are opt-in: `sources` because it
is slow and network-bound, `seed` because it writes production.

```mermaid
flowchart LR
    S1["<b>statcast</b><br/>top up in-progress season<br/>backfill games MLB lists<br/>that a cache lacks"]
    S2["<b>sources</b><br/>re-pull external feeds<br/><i>opt-in</i>"]
    S3["<b>league</b><br/>rebuild all six league caches<br/>where Statcast (or the spin<br/>method) moved"]
    S4["<b>portraits</b><br/>rebuild what the<br/>fingerprint marks stale"]
    S5["<b>tags</b><br/>TAGS.md · tag_reference"]
    S6["<b>publish</b><br/>portraits · league seasons<br/>Scout → serving tables"]

    S2b["<b>seed</b><br/>season totals →<br/>player tables<br/><i>opt-in</i>"]

    S1 --> S2 --> S2b --> S3 --> S4 --> S5 --> S6

    style S2 stroke-dasharray: 5 5
    style S2b stroke-dasharray: 5 5
```

Order is not optional — every stale-cache bug in this project came from running
it partially or out of sequence. `publish` comes last so nothing reaches the
dashboard until the build that produced it is complete; it skips any portrait
or league season whose content hash has not changed. A failure in any earlier
stage stops it: every stage returns a failure count, and the runner skips
`publish` unless the sum is zero (`refresh.py:814-847`). The nightly job has
the same gate over its own four counted steps (`nightly.py:205-241`).

---

## The tag taxonomy

Four independent axes. A tag is not a bucket a player sits in; it is a claim
about him that fired, carrying the evidence that earned it.

```mermaid
flowchart TD
    TAG["a tag firing<br/>{tag, family, value, pct, evidence}"]
    K["<b>kind</b><br/>how much control<br/>the player has over it"]
    F["<b>family</b><br/>what part of the<br/>game it describes"]
    S["<b>side</b><br/>hitter or pitcher"]
    P["<b>population</b><br/>who he was<br/>ranked against"]

    TAG --> K
    TAG --> F
    TAG --> S
    TAG --> P

    K --> K1["attribute · 11<br/><i>throws left · sidearm · deep extension</i>"]
    K --> K2["tool · 10<br/><i>elite velo · ride four-seam · elite speed</i>"]
    K --> K3["behavior · 24<br/><i>patient · sinker-baller · tunneler</i>"]
    K --> K4["result · 25<br/><i>bat-misser · walk prone · elite command</i>"]
    K --> K5["deployment · 10<br/><i>high-leverage arm · platoon specialist</i>"]
```

**Kind is ordered by control**, and that ordering is the point. An *attribute*
is a fact about the body — which side he throws from, how far down the mound he
gets before releasing. A *tool* is a physical capability that clears a bar:
97 mph, eighteen inches of induced vertical break. A *behavior* is a choice —
to sit on the first pitch, to lead with the sinker, to throw the slider out of
the same tunnel as the fastball. A *result* is what came of it: whiffs, walks,
weak contact. A *deployment* is the club's decision about him rather than his
about himself.

The ordering earns its keep when you read a roster. Three pitchers can all carry
`bat-misser` — a result — while one gets there on `elite velo` (a tool), one on
`tunneler` (a behavior), and one on nothing you can name, which is itself the
interesting case.

**Population is the denominator.** `elite framer` means nothing without "among
catchers with enough shadow-zone takes to measure". Twenty populations exist
so that a percentile can say which pool it came from.

Tag definitions, gates and incidence counts live in
[TAGS.md](../baseball_construction/TAGS.md), generated by
`scripts/tag_reference.py` from the live maps and the built portraits. The
committed copy is a snapshot, so regenerate it after any change to the tag
maps or gates — otherwise it drifts, as the counts above once did.

---

## Serving

The dashboard reads published tables through Supabase's REST API and nothing
else. It holds no data files, computes no aggregates, builds nothing and writes
nothing — not because of a mode it was started in, but because its credential
is the anon key and Row Level Security limits that key to SELECT on the serving
tables (`schema_serving.sql`). `scripts/publish.py`, with the service key, is
the only writer. Every read goes through `dashboard/store.py`.

```mermaid
flowchart TD
    U["user picks team and season"]
    CB1["build_portrait callback"]
    STORE["dcc.Store<br/><b>holds &quot;LAD|2025&quot;</b><br/>about 12 bytes"]
    LRU["store.py LRU<br/>8 portraits"]
    DB["Supabase · portraits table<br/>anon key, read-only"]
    CBS["15 callbacks<br/>each resolves the key"]
    FIG["figures"]

    U --> CB1 --> LRU
    CB1 --> STORE
    STORE -->|"key travels to<br/>browser and back"| CBS
    CBS --> LRU
    LRU -.->|"miss, or older than 10 min<br/>and built_at changed"| DB
    CBS --> FIG
```

**Why a key and not the portrait.** Dash sends a `dcc.Store`'s contents back to
the server on every callback that reads it. With the portrait in the store, one
team switch uploaded **5.41 MB**. With a key it is **11 KB**.

**Freshness without restarts.** A cached entry is reused for ten minutes; after
that one tiny `built_at` query decides whether to refetch. A publish therefore
appears within ten minutes without restarting anything and without
re-downloading rows that did not change. Concurrent misses for the same row
share one request — a page load fires a dozen callbacks at once.

**Measured** (no data on disk, anon key only): first portrait 1.3s including
the connection, a new team-season 0.4–0.6s, a repeat 0.00s.

**League-season data** — the identity file, the league tunnel average and the
pitch mix — is published per season to `league_seasons` and read per part, so
the year-over-year view, which needs identity for twelve seasons, does not pull
twelve seasons of pitch mix. The tunnel average used to be computed per request
by reading all 30 portraits of a season; it is now computed once at publish.

**Scout and Compare** query `scout_players` through SQL functions —
`scout_search`, `scout_name_search`, `scout_rows`, `scout_comps` — that mirror
the in-memory filters, scoring, five sorts and tie order they replaced, so the
database filters and only the drawn page travels. Comp profiles are computed
at publish by the same Python that defines them
(`team_similarity.player_vector`, dots-v1: a player's percentile on every
comparison row, plus the approach and results rows as scored); the gap scores
run in SQL (`scout_score`, `scout_comps`, `schema_serving.sql:284-314`), and
the stored `vec_norm` is 0, left over from the cosine they replaced
(`publish.py:393-394`). Only the 80-tag catalogue is cached in-process.

**JSON, not JSONB, for anything published as built.** JSONB re-sorts object
keys, and the dashboard reads meaning into key order: the identity card shows
the first two entries of a densest-first `trait_density`. Stored as JSONB,
HOU 2025's rotation read "swingman 30% · patterned 24%" instead of "deep
arsenal 61% · contact suppressor 53%". Only `tag_detail` and `vec`, which the
SQL functions query and whose key order means nothing, are JSONB.

---

## Deployment topology

The two jobs want different machines, and the database sits between them.

```mermaid
flowchart LR
    subgraph build["Build machine"]
        direction TB
        RAW2["data/raw<br/>one Statcast parquet per season"]
        REF["refresh.py<br/>1.23 GB peak per worker"]
        PROC["data/processed · 171 MB"]
        PUB["publish.py<br/>service key"]
        RAW2 --> REF --> PROC --> PUB
    end

    subgraph db["Supabase"]
        T["portraits · league_seasons<br/>scout_players · scout_tags<br/>+ scout_* functions"]
    end

    subgraph web["Web tier"]
        APP["Dash app<br/>anon key · no data files"]
    end

    PUB -->|"upsert"| T
    T -->|"REST, read-only"| APP
    KA["keepalive.yml<br/>daily: writes a row,<br/>reads one"] -.-> T
```

The image carries code only; `.dockerignore` excludes every data directory.
Nothing is baked in or fetched at build time, so an image is the same whatever
was published when it was built, and new data needs a publish, not a redeploy.

What the repo shows about hosting the web tier is `railway.json`: build from
the `Dockerfile`, one replica, a health check on `/` that waits up to 120
seconds, restart on failure up to five times (`railway.json:3-13`). The
Dockerfile binds gunicorn to `$PORT` and falls back to 8050 when it is unset
(`Dockerfile:33-38`), because Railway assigns the port at runtime. `render.yaml`
was deleted in the same change (`0beb441`, #66). It was the file that listed
the web service's variables — `SUPABASE_URL` and the anon key,
`SUPABASE_ANON_KEY` — and `railway.json` lists none, so nothing in the repo now
says where they are set. Nor does the repo show what is deployed, or that it
is running.

The free-tier project pauses after about a week without activity, which with
the dashboard reading straight from it would take the site down. Reads do not
count as activity. The weekly seed job was not enough on its own — it
succeeded on 2026-09-21 and the project had paused by the 2026-09-28 run — and
neither was a read every two days: the project paused by 2026-12-15, a week
after the seed's write on 2026-12-07, with every read through 2026-12-14
succeeding (`keepalive.yml:6-11`). So `keepalive.yml` now runs daily
(`keepalive.yml:18`), writes one row to the `keepalive` table with the service
key (`:44-55`; the table is in `schema.sql:105-109`, with row-level security
on and no policy, so the anon key can neither read nor write it), and still
reads one published row with the anon key, failing loudly if it cannot. The
repo does not show whether the table exists in the live project or whether the
daily write has kept it awake.

---

## Module map

Which file owns which concern:

| module | what it owns |
|---|---|
| `ingest.py` | every external pull, the season-date table, reliability weighting |
| `pitch_aggregates.py` | per-player Statcast aggregates, strike-zone geometry, framing |
| `team_portrait.py` | the 18-step build, the fingerprint, the tag vocabulary |
| `hitter_traits.py`, `pitcher_traits.py` | the gates that cut tags |
| `reliability.py` | stabilisation points, the refusal floor, limited-sample marking |
| `tunneling.py` | tunnel score from exact kinematics |
| `pitch_mix.py`, `spin_efficiency.py` | arsenal shape and spin |
| `philosophy.py`, `temporal.py`, `park_effects.py` | team-level context |
| `scripts/refresh.py` | the build: every derived layer, in order |
| `scripts/publish.py` | the only writer to the serving tables |
| `dashboard/store.py` | every read the dashboard makes, cached |
| `dashboard/` | presentation; reads through `store.py` with the anon key |

`hitter_archetypes.py` and `pitcher_archetypes.py` predate the tag taxonomy.
Their archetype labels are retired, but both are still on the portrait path:
`team_portrait` calls `pitcher_archetypes.build_starter_profile` and
`build_bullpen_profile` for each starter's profile and the bullpen collective,
and `hitter_traits` imports helpers from `hitter_archetypes` (the speed tier
among them). A change to either can move tags.

---

## Related

- [Operations](OPERATIONS.md) — how to run what this describes
- [Decisions](DECISIONS.md) — why these structures are shaped this way
- [Code README](../baseball_construction/README.md) — the five views and the taxonomy, from the top
- [Reference index](../reference/README.md) — what the metrics named here mean
- [Home](../HOME.md)
