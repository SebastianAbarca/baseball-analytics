# Baseball Construction Analytics

How a major-league roster is built, read from pitch-level Statcast: what each
team is made of, what each player actually does, and who resembles whom.

Twelve seasons (2015–2026), 30 teams, **16,936 player profiles** — one per
player per team per side, so a traded player has a profile on each club
(15,587 distinct player-season-sides) — and about 680,000 pitches a season.

```bash
pip install -r baseball_construction/requirements.txt
python baseball_construction/dashboard/app.py     # http://localhost:8050
```

---

## The idea

A team's identity is not its record, and a player's identity is not his slash
line. Both are collections of specific, checkable claims — this pitcher hides
his slider behind his fastball, this hitter never chases, this bullpen gets
outs by strikeout rather than by contact.

The unit of output is a **tag**: a claim that fired because a player cleared a
league-percentile gate, carrying the number that earned it.

```
Juan Soto · NYY 2024
  power bat           barrel + hard-hit 98th pct — elite contact quality (ISO 98th pct)
  walk machine        walk rate 100th pct
  patient             chase rate 1st pct — lays off pitches outside the zone

Luis Arráez · SD 2025
  weak contact        barrel + hard-hit composite 2nd pct
  rarely strikes out  strikeout rate 0th pct of the season — elite bat-to-ball

Julio Rodríguez · SEA 2025
  power bat           barrel + hard-hit 86th pct — elite contact quality (ISO 83rd pct)
  free swinger        chase rate 93rd pct — expands the zone
  aggressive          attacks first pitches and expands the zone (high FPS% + high chase%)
```

A selection of each player's tags, printed as the app prints them.

Eighty tags exist, and every one carries its evidence — incidence counts per
tag live in [TAGS.md](baseball_construction/TAGS.md). Apart from handedness,
which every profile with a recorded side carries, a league-average player
carries none — that is the point. There are no boxes and nobody is assigned an
archetype.

---

## Where to go

| | |
|---|---|
| **[baseball_construction/README.md](baseball_construction/README.md)** | the system in one page — the five views, the taxonomy, how it fits together |
| **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)** | how data flows, with diagrams |
| **[docs/OPERATIONS.md](docs/OPERATIONS.md)** | the runbook — refreshing, rebuilding, failure modes |
| **[docs/DECISIONS.md](docs/DECISIONS.md)** | why things are this way, and the traps behind them |
| **[docs/TODO.md](docs/TODO.md)** | every open item, with what has been verified since October |
| **[baseball_construction/TAGS.md](baseball_construction/TAGS.md)** | every tag, its gate, how often it fires |
| **[reference/](reference/README.md)** | what the metrics mean — the baseball reasoning the decisions rest on |
| **[HOME.md](HOME.md)** | the Obsidian vault index, if you are reading this as a vault |

New here? Read `baseball_construction/README.md`, then ARCHITECTURE. Most of
what looks odd in this repo is odd for a reason written down in DECISIONS.

---

## Layout

```
baseball_construction/
  modules/       ingest, aggregates, portrait build, tag gates, reliability
  scripts/       refresh.py (the build), publish.py (the only writer) + tools
  dashboard/     Dash app — reads the published tables, writes nothing
  data/raw/      Statcast parquet, one per season
  data/processed/  derived pools + portraits/
docs/            architecture, operations, decisions
Dockerfile       web tier
railway.json     deployment (Railway; the Dockerfile is host-agnostic)
```

Python 3.12. Supabase credentials go in `.env`: `SUPABASE_URL` and
`SUPABASE_ANON_KEY` to run the dashboard, which reads the published tables;
`SUPABASE_SERVICE_KEY` as well to build, seed and publish.
