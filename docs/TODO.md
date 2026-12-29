---
type: todo
status: living
updated: 2026-12-29
tags:
  - project/todo
review: ready-for-human
review_date: 2026-12-22
reviewed_by: claude-sonnet-5-5
human_read: false
---

# TODO

Every open item collected in one place: the October 2026 reviews, the questions
the reference notes raised, and anything found since.

> **Every October row has now been checked against the code**, on 5 December
> 2026, by reading it, and every citation was read again on 22 December. Before
> the merge described below, the last change to code that a row depends on was
> `070e534` on 15 November; then only the ordinal fix landed (`99bb69f`, 22
> December), which added eleven lines to `reliability.py`; its citations from
> line 50 on were moved.
> **None of it could be checked against stored portraits**,
> which are absent on the machine that checked: anything that depends on what
> a built portrait contains is still open to doubt, and the cell says so. The
> evidence for each row — file and line — is in the cell; the longer traces
> were working files and were not kept.
>
> **The rows describe the merged tree on `claude/obsidian-vault`.** Pull
> requests #62–#67 reached it in `799879f`, and on 22 December the rows they
> touch were read again against the merged code: #63 "Block publication after
> any build failure" and `f92f6d4` (P1 #2 and #3, the `tags` row, the publish
> rows of § 2), #64 "Fix talent foul-tip whiff sets and strip Savant rank
> columns on fallbacks" (P1 #1, the `talent.py` row, two new rows), and #62
> and #65 (the validation rows). Nothing was run: no build, no publish, no
> data pull.

Status in this file means:

| | |
|---|---|
| `OPEN` | checked and still true |
| `PARTIAL` | checked on 5 Dec 2026: part fixed, part still true — the cell says which |
| `CLOSED` | checked and fixed |
| `FIXED` | fixed in code and read there; stored or published output not yet rebuilt |
| `unverified` | asserted, not checked — the cell says why it cannot be |

The codebase carries **no `TODO` or `FIXME` comments at all** — the convention
here is that open work lives in prose, which is why this file exists.

---

## 1. Confirmed defects

From [Review — 14 October 2026](reviews/REVIEW-2026-10-14.md), the P1/P2
lists, each re-checked against the code on 5 December 2026.

### P1

| # | item | status |
|---|---|---|
| 1 | Savant rank columns can still pass through as rates — on the fallback paths | **FIXED** in code, read 22 December (#64): `_attach_sc_rates` (`ingest.py:605-635`) strips the rank columns on every path — the merged path, a non-strict merge whose pitch aggregation fails, and both Savant-only fallbacks (`ingest.py:740`, `:793`, `:857-860`, `:899-902`) — and the drop lists now also name `k_percent`, `bb_percent`, `xiso`, `xobp` and `xslg` (`ingest.py:549-553`, `:562-565`). A rate that cannot be computed is now missing, not a rank; `team_portrait.py:216` and `:272-274` still map those names, but nothing fills them. The seeds use `strict=True` (`seed.py:148`, `:183`), which raises instead (`ingest.py:625-630`). V31 holds it (`validation.py:2422`). **Rebuilt** by #68: season aggregates are stamped `agg_cache_version` on save and an unstamped file is re-pulled (`ingest.py:803-822`), and all 24 frozen `data/era/fg_*` files now carry the stamp (headers read 29 December; see the frozen-roots row below). The history files built from them are still not stamped at all (`ingest.py:925-928`, `:960-963`) |
| 2 | Build failure does not always prevent publication | **CLOSED** in code, read 22 December (#63, `f92f6d4`). Every refresh stage returns a failure count (`refresh.py:112`, `:308`, `:460`, `:554`, `:584`, `:721`), the runner adds them (`refresh.py:814-839`) and skips `publish` when any is non-zero (`refresh.py:840-847`); nightly counts the statcast, sources, league and portraits stages and `_stale_elsewhere` before it publishes (`nightly.py:205-241`). Preflight now reads League's identity, pitch mix and tunnel inputs and every portrait's team and season (`publish.py:439-521`), and a refusal after preflight stops before League and Scout (`publish.py:552-555`). **Residual:** nightly discards the results of its `seed` and `rosters` steps (`nightly.py:221`, `:232`), so only an exception there stops publication; and publish is three writes in sequence with no transaction (`publish.py:551-560`), so a League or Scout failure leaves the portraits already written |
| 3 | Scoped publishing can delete unrelated Scout seasons | **CLOSED** in code, read 22 December (#63, `f92f6d4`). An empty scope is refused in preflight and in the three Scout functions (`publish.py:453`, `:245`, `:343`, `:370`); a reversed `--seasons` range is refused by publish (`publish.py:596-601`) and by refresh (`refresh.py:785-796`); a portrait whose payload team or season differs from its filename is refused in preflight, in the portrait upsert and in the Scout flatten (`publish.py:476-480`, `:488-498`, `:112-118`, `:269-272`). Scout runs whole only when the scope covers every season in `SEASON_DATES` (`publish.py:559-560`). V32 holds the refused portrait, the empty scope and the reversed refresh range (`validation.py:2625-2688`) |
| 4 | Fingerprints let some stale inputs look current | **PARTIAL** — a missing build stamp is now refused (`team_portrait.py:2697`) and trait replay needs a matching data stamp (`rederive_traits.py:219`), but the build hash (`team_portrait.py:2497`) omits raw Statcast and several directly read caches and feeds |

Item 1 answers the question this section used to ask: the fix was systematic for
the known rank columns, not local to sprint speed — and since #64 it holds on
the fallback paths as well as the main one. Same family as
[Percentiles vs ranks](../reference/percentiles-vs-ranks.md).

### P2

| item | status |
|---|---|
| Legacy three-part compare keys still resolve by row order | **OPEN** — the side-qualified keys that replaced them are graduated to [Decisions](DECISIONS.md); the old form is still accepted |
| Service time still subtracts injured-list days | **CLOSED** |

Closed on 5 December 2026 and graduated to [Decisions](DECISIONS.md): pitch
outcomes and tunnel adjacency (shared event sets, consecutive-pitch pairs),
steal-attempt ranks (league-wide, one rank per player across stints), and
compare keys (side-qualified).

Service time: [Decisions](DECISIONS.md) § Reliability documents `service_time.py`
using MLB's published lists plus the 40-man roster ledger, and records that IL
days earn service. `scripts/pull_mls.py` and `scripts/pull_rosters.py` exist.
Background in [Service time](../reference/service-time.md).

### Found since

Not from the reviews — found by reading the code and the CI on 15 November 2026.

| item | status |
|---|---|
| `validation` did not run on PRs #58–#62 — the Actions account was billing-locked | **CLOSED** on GitHub — checked 22 December 2026: it ran and passed on #63, #64, #65, #66 and #67 (41–51s each). Nothing in the repository fixed it; the five merges #58–#62 stayed unvalidated |
| `validation.py` crashed on a Windows console — no encoding handling anywhere | **CLOSED** — checked 22 December 2026 after merging `main`: under `__main__` it reconfigures stdout and stderr to UTF-8 with `errors="replace"` (`validation.py:2765-2766`, `d7e80c3`, #65) |
| `validation.py`'s docstring indexes V1–V24; the suite runs V1–V32 | **OPEN** — eight short now, V31 and V32 added since (`validation.py:1-32`, `:2724-2725`) |
| Python 3.12 is documented, 3.13.2 is installed, nothing enforces either | **OPEN** |
| `refresh.py`'s `tags` stage cannot report failure — `stage_tags` is `-> None` | **CLOSED** — `stage_tags` returns `int(tag_reference.build(False))` (`refresh.py:721-733`) and the runner accumulates it (`refresh.py:838-839`), so the refusal on an empty scan, which returns 2 (`tag_reference.py:193`), now counts as failures and blocks publish (#63) |
| Whether `TAGS.md` is current cannot be checked on a fresh clone | **OPEN** — see below; the "88 against 80" reading was wrong |
| `talent.py` defined private `_SWING`/`_WHIFF` sets instead of importing `pitch_aggregates`' canonical ones, and its `_WHIFF` omitted `foul_tip` — so the talent path alone counted a foul tip as contact | **CLOSED** in code, read 22 December (`e90429e`, `9cbbeef`, #64): `talent.py` imports `CSW_EVENTS, SWING_EVENTS, WHIFF_EVENTS` (`talent.py:54`; the canonical sets are `pitch_aggregates.py:47-60`), counts with them (`talent.py:85`, `:101`), and defines no private set; V23 checks the importers share the exact set objects (`validation.py:1646-1654`). The counts written before the fix are the next row |
| The frozen `data/era/talent_counts_*.csv` predated the foul-tip fix, so the talent layer ranked against counts that treat a foul tip as contact | **CLOSED** by #68 (`77d2b8a`, committed 22 December 2026, merged 29 December), which rebuilt every season and refroze the era. Read 29 December: all twelve frozen files carry `method_version` (`era_counts_stamp.after-68.out`), and the frozen 2025 whiff and CSW totals now equal what the current code computes, a difference of 0 where it had been 7,336 (`era_counts_method.after-68.out`); `freeze_era.py --check` reports 0 files out of date. What the row said before: `COUNTS_METHOD_VERSION = 2` and `counts_current()` (`talent.py:133-141`) make the `league` stage rebuild an older or unstamped file (`refresh.py:515`), but only for a season whose raw Statcast parquet exists (`refresh.py:500-502`, `:559-565`), and the nightly job stages only the season in progress, after copying the frozen files in (`nightly.py:119-139`). All twelve `data/era/talent_counts_2015…2026.csv` have no `method_version` column (each header read 22 December 2026), and `load_counts` strips that column without testing it (`talent.py:164-173`). Closing it takes the `league` stage where the raw Statcast is, then `scripts/freeze_era.py`, then a commit of `data/era/`. #68 did all three |
| The frozen `data/era/fg_*` roots carried no `agg_cache_version`, and `pull_fg_batting` / `pull_fg_pitching` re-pull a cache that lacks it | **CLOSED** by #68, which refroze them: all 24 now carry `agg_cache_version` 1 (headers read 29 December 2026), and `freeze_era.py --check` reports 0 files out of date. What the row said before: all 24 `data/era/fg_{batting,pitching}_*.csv` lack the column (headers read 22 December 2026); the nightly job copies them into `data/processed` (`nightly.py:119-139`); `_cached_aggregate` returns `None` for an unstamped file (`ingest.py:806-815`); and the portrait build and the history loaders read through the two pullers (`team_portrait.py:790`, `:809`, `:3308-3309`, `:3464-3465`; `ingest.py:933`, `:968`). By the code, a runner would re-pull frozen finished-season roots from the network and overwrite them, which is what the freeze exists to prevent and what moves the fingerprint (`team_portrait.py:2410`). Nothing in this review ran it, but a run outside it did on 22 December 2026: all 24 `data/processed/fg_*` files were rewritten between 19:19 and 19:53 and stamped. That run was #68's rebuild, whose commit message describes it: every external feed re-pulled for 2015–2026 |
| An empty pull is saved with the stamp and then trusted, so nothing retries it | **FIXED** in code by #68 (`143d7fc`): `_save_aggregate` now raises on an empty frame (`ingest.py:819-820`), and an empty FanGraphs answer is treated as a failure, so the fallback chain runs (`ingest.py:845-847`, `:887-889`). An empty file already on disk is still accepted, since the check below is unchanged. Before the fix, `_save_aggregate` stamped whatever frame it was given, and `_cached_aggregate` accepts a file when every `agg_cache_version` equals the current version (`ingest.py:810-811`), which is true of zero rows. A zero-row frame saved that way is the 24-byte header `IDfg,agg_cache_version`, and it reads back as accepted (checked 29 December 2026 with pandas, in memory). Seen on 22 December 2026: during the re-pull in the row above, `fg_batting_2015…2017.csv` and `fg_pitching_2015…2017.csv` were written as that header at 19:20–19:21. They were at full size again by 19:53. `143d7fc`, committed at 19:53, gives the cause: FanGraphs had begun answering with an empty table instead of a 403 |
| The spin guard V13 never runs automatically: CI runs the suite `--offline`, which skips it, and no rebuild calls the suite | **OPEN** — `checks.yml:44-46`, `validation.py:53-56`, `:2738-2742`; `refresh.py` and `nightly.py` never invoke it |
| The local `statcast_2025.parquet` lacks both 2025 Tokyo Series games | **CLOSED on this machine** — the bound is March 18 (`ingest.py:72`), and the file was rewritten on 22 December at 19:10: read afterwards, it runs 2025-03-18 to 2025-09-28 and holds 2,430 games and 712,528 pitches (`game_date` and `game_pk` read with pandas; a corrected bound still does not refill an older cache). The 2,428-game file this row described held 711,897 pitches, and every 2025 measurement in `reference/`, and the 2025 figures in [Architecture](ARCHITECTURE.md), were taken on it; none has been re-measured |
| Tag evidence hard-coded the ordinal suffix `th`, so the app printed "1th", "2th", "83th" — on 27 lines of `hitter_traits.py` and 23 of `pitcher_traits.py`. Found 22 December 2026 while regenerating the README examples | **FIXED in code, not yet published** — `reliability.ordinal()` (a gate module, so the build fingerprint does not move) now formats all 50, plus the spin-efficiency bar label in `charts.py`. Stored portraits and `dashboard/tag_reference.json` keep the old strings (the JSON holds three: `42th`, `61th`, `83th`) until `rederive_traits.py`, `tag_reference.py` and a publish run; `TAGS.md` carries no ordinal examples and is unaffected. The Plotly hover templates in `charts.py` (`:837-839`, `:1487`, `:5132`) still print `th`: d3 formatting has no ordinals |

The first row is not a code defect, and nothing in the repository fixed it.
GitHub Actions refused the job outright: *"The job was not started because your
account is locked due to a billing issue."* As found on 15 November, with the
later runs added on 22 December:

| PR | `validation` |
|---|---|
| #57, opened 2026-11-02 | ran 41s — **passed** |
| #58, opened 2026-11-12 | never started — billing |
| #59, opened 2026-11-13 | never started — billing |
| #60, opened 2026-11-14 | never started — billing |
| #61, opened 2026-11-15 (`claude/obsidian-vault`) | never started — billing |
| #62, opened 2026-11-15 | failed in 2s |
| #63, opened 2026-12-06 | ran 43s — **passed** |
| #64, opened 2026-12-06 | ran 41s — **passed** |
| #65, opened 2026-12-06 | ran 47s — **passed** |
| #66, opened 2026-12-07 | ran 47s — **passed** |
| #67, opened 2026-12-22 | ran 51s — **passed** |

**#58 and #59 were merged to `main` anyway** — both are in the log as merge
commits — and so were #60, #61 and #62 (GitHub reports all three merged). So
the five changes that landed in that run, schema 29 among them, went in
without the validation suite running on them at all.

The lock went unnoticed because a never-started job reports as an ordinary check
failure. Red either way, 2 seconds either way; the only difference is in the run
annotation, which nobody reads on a check they expect to be red.

Worth recording the irony: `checks.yml` exists *because*
[Review — 12 Oct](reviews/REVIEW-2026-10-12.md) § 4 asked for a correctness suite
on pull requests. The workflow was written, ran once on #57, and then stopped
starting — so § 3's "the workflows still do not run an independent correctness
suite" is now true for a second and worse reason than when it was written. Not
*there is no gate*, but *the gate cannot start, and says so only in a place
nobody looks*.

Written on 15 November: *clear the billing lock, then re-run the checks on #60
and #61 before merging either.* Both were merged without it. The lock is
evidently clear now, since #63 onward ran, but nothing re-ran the checks on
#58–#62, and CI still runs the suite `--offline` (V13 row above).

**Partly answered since.** The offline suite was run by hand on this machine
against the #61 branch (main's code, plus the doc commits and the
`tag_reference` guard) and passed **20/20, exit 0**, with 10 checks skipped
offline. Two sessions ran it independently and agreed. So the offline subset now
covers everything merged since #57. What remains unrun on #58 and #59 is the 10
skipped checks — the ones needing the database, a full season of Statcast, or
this machine's portraits and league caches.

*Written 15 November; the crash is closed since — see the row above.*
`validation.py` prints a test's detail string (`:2412` then, `:2752` now)
(`print(f"      {detail}")`), and some details contain non-ASCII — an arrow, in
the case that surfaced this. On a Windows console that is cp1252, the print
raises `UnicodeEncodeError` and the run dies partway through. There is **no
encoding handling anywhere in the file**: no `PYTHONIOENCODING`, no
`sys.stdout.reconfigure`, no `encoding=`. Linux CI never hits it.

This matters more than a cosmetic bug because [Operations](OPERATIONS.md) tells
people to run the suite, and the crash reads like a test failure rather than a
console problem. Workaround then: `PYTHONIOENCODING=utf-8`. Fix: reconfigure
**both streams** once at module load, so the suite is runnable as documented
on the platform it is being developed on:

```python
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")
```

Both details earn their place. `errors="replace"` matters because reconfiguring
to utf-8 alone still raises if the console cannot represent a character, and a
test harness should degrade to a replacement glyph rather than die mid-run.
`stderr` matters because the crash seen was on stdout, but any traceback or
warning carrying non-ASCII fails the same way — one line each closes the class
rather than the path that happened to surface it.

The module docstring ends at line 32 and indexes **V1–V24**. The suite runs
**V1–V32** (`validation.py:2693-2725`), so eight checks are undocumented — and
they are the eight most recent. Six were short when this was found on 15
November; V31 and V32 have joined them since:

| | |
|---|---|
| V25 | Tag states and framing |
| V26 | Team comps from measurements |
| V27 | Percentile contracts |
| V28 | Player comp vectors |
| V29 | Philosophy input directions |
| V30 | Career-to-date talent |
| V31 | Savant rank fallback isolation |
| V32 | Publication gate |

An index that stops eight short is worse than no index, because it reads as
complete. Same failure mode as a generated file that cannot drift only until
someone stops regenerating it.

**Python version:** 3.12 is stated in `README.md:85`,
`baseball_construction/README.md:135` and `.github/workflows/checks.yml:28`.
This machine runs **3.13.2**, and the suite passes on it. Nothing enforces
either number — `requirements.txt` is a pip requirements file and has no
mechanism to pin the interpreter. So the project is developed on one version,
tested on another, and documented as the second.

Not urgent while both work, but it belongs with the 12 October review's
dependency-reproducibility finding rather than standing alone: broad minimum
versions, a pandas floor below what `include_groups=False` needs, and now an
interpreter that differs between the machine and CI. One decision covers all
three — pin a tested set, or say explicitly that a range is supported and test
the range.

The whiff-set row was worse than it looked, because the guard could not see
it. `pitch_aggregates` states that it holds *THE* pitch-outcome definitions,
validated against Savant's arsenal whiff% to within 0.04 points on 1,228
pitcher × pitch-type rows, and `validation.py` enforces that `foul_tip` is a
whiff, a swing and a CSW event. `pitch_mix` imported them; `talent.py` kept a
private copy, so the single divergent module was the one the guard could not
see. #64 made `talent.py` import the sets and extended V23 to the importers
(`validation.py:1646-1654`), which is the fix the row asked for. What it did
not do is rebuild the counts already written: see the frozen-counts row.

This is the third case of one name over two implementations, after the two
contact rates and the two `_in_zone` definitions inside `pitch_aggregates`
itself ([zone columns](../reference/measurement/zone-columns.md)). The shape is
the same every time: a module keeping its own copy of a shared definition.

The `tags` row, in code, as written on 15 November: `stage_tags` was annotated
`-> None` and called `tag_reference.build(False)` without capturing it, while
the runner accumulated its siblings' failures and let that count gate publish.
A failed tags stage therefore did not block publish, and could not reach the
exit code or the "N FAILED" summary. A stale `TAGS.md` served beside freshly
built portraits is exactly the mix of generations the gate's own comment
warns against: *"publishing its survivors beside last night's files would mix
generations."*

Closed by #63: `stage_tags` returns `int(tag_reference.build(False))`
(`refresh.py:721-733`) and the runner adds it to `failures`
(`refresh.py:838-839`), which gates publish (`:840-847`) and the exit code
(`:851`). With the empty-scan guard in place the stage fails by returning 2
(`tag_reference.py:193`) rather than by writing a blank vocabulary, so a
`tags` stage that finds no portraits now fails the run instead of reporting
success. That is the pipeline-behaviour change this row was held back for.

**This was the third instance of one pattern**, not a third bug:
[Review — 12 Oct](reviews/REVIEW-2026-10-12.md) § 12 "failed builds can still
publish and report success", the 14 October P1 #2 "build failure still does not
prevent publication", and this. All three are closed in one shape: every stage
returns a failure count and the runner accumulates all of them
(`refresh.py:814-851`; nightly does the same for its four counted stages,
`nightly.py:205-234`).

The committed `TAGS.md` reports **88** tags where the code declares **80**.
This was read on 15 November as staleness, and it is not: the 88 are the 80
keys of `TAG_KIND` plus **8 generated `<pitch> out pitch` labels**
(`changeup`, `curveball`, `forkball`, `knuckle-curve`, `slider`, `slurve`,
`splitter`, `sweeper`), which the code builds at run time and so never
declares. The three retired names in it — `wild`, `zone-filler`, `nibbler` —
sit under *Prospective tags* (`TAGS.md:141`), outside the count. Checked on
5 December 2026.

So the count proves nothing either way, and staleness is still possible:
`TAGS.md` is generated from the stored portraits, so it can only be
regenerated, or checked, on a machine that has them — not on a fresh clone,
where `data/processed/portraits/` is empty. And no check would notice, because
`tag_reference.py --check` compares tag *names* only (§ 2).

Resolved here on 15 November 2026: `tag_reference.py` used to overwrite
`TAGS.md` and the dashboard footer with a 0-tag document when that directory was
empty, and exit 0. It now refuses. Graduated to
[Decisions](DECISIONS.md) § Caching and staleness → *A generated file is never
written from an empty scan*.

---

## 2. Documentation that contradicts implementation

From [Review — 12 October 2026](reviews/REVIEW-2026-10-12.md) § Where
documentation differs from implementation. These are the cheapest items to
settle, because each is a specific checkable claim.

| claim in the docs | reality | status |
|---|---|---|
| "Archetype modules are no longer on the portrait path" | `team_portrait.py:128` imports `build_starter_profile` and `build_bullpen_profile`; called at `:1406` | **OPEN** |
| READMEs say 2.3 million pitches per season | both now say "about 680,000 pitches a season" | **CLOSED** |
| `OPERATIONS` calls `build_fingerprint()` without its season argument | `OPERATIONS.md:215` now passes a season | **CLOSED** |
| "Regular-season-only" | cached spring games and BRef postseason totals remain; date bounds omit legitimate regular-season games | **PARTIAL** — ingest now filters cached Statcast to `R` and the BRef pulls use regular-season dates (`ingest.py:402-419`, `:642-648`), but direct readers skip the filter (`team_portrait.py:1756-1765`, `seed.py:227-241`, `service_time.py:466-470`, `refresh.py:235-240`), and a corrected date bound does not refill an existing cache |
| "Every derived layer up to date" | only tunnel has raw-data-driven refresh orchestration; five league caches can go stale; refresh does not sync seeded DB totals | **PARTIAL** — all six league caches now rebuild when Statcast moves; the `league` stage checks method versions for five and leaves mechanics to its loader (`pitcher_traits.py:90-97`); DB totals sync only when the opt-in `seed` stage is chosen (`refresh.py:93-99`, `:460-482`) |
| "A run must verify it achieved its goal" | checks exist, but general refresh discards their return values and still returns success | **CLOSED** — every stage now returns a failure count and the run exits 1 on any (`refresh.py:814-851`), the `tags` stage included (`:838-839`); nightly's `seed` and `rosters` steps are the exception, P1 #2 |
| "Publish refuses stale portraits" | applies to the portrait branch only; League and Scout can still publish after refusal | **CLOSED** — preflight refuses all three branches on a missing, unreadable, mislabelled, stampless or stale portrait (`publish.py:462-487`) and exits 1 (`publish.py:541-547`, `:607`); a refusal after preflight re-checks every selected file before the first write (`publish.py:107-122`) and stops before League and Scout (`publish.py:552-555`) |
| "Fingerprints cover current data and current logic" | only a subset of inputs and selected public constants; missing fingerprints are accepted | **PARTIAL** — local checks and publish refuse a missing build stamp (`team_portrait.py:2697`, `publish.py:483`); the hash omits direct inputs (`team_portrait.py:2497`); the dashboard checks only the gate stamp and schema (`dashboard/store.py:141`). [Architecture](ARCHITECTURE.md) now says what the hash does not see |
| "Reliability refuses rather than shrinks" | spin and tunneling inputs still shrink; the floor is 0.5 of configured stabilization, not the full point | **OPEN** — `RELIABILITY_FLOOR = 0.5` (`reliability.py:119`); spin and tunnelling shrink toward pool means before ranking (`spin_efficiency.py:388`, `tunneling.py:342`) |
| "A league-average player carries no tags" | handedness attributes fire on essentially everyone — the claim only holds for non-attribute kinds | **CLOSED** — both READMEs now except handedness (`README.md:46`, `baseball_construction/README.md:46`); handedness fires on any qualifying profile with a recognised side (`hitter_traits.py:558-566`, `pitcher_traits.py:742-744`) |
| "Generated references cannot drift" | the check validates vocabulary coverage, not formulas, freshness or denominators | **OPEN** — `tag_reference.py:195-213` compares portrait tag names with the live vocabulary and nothing else; no CI job runs it |
| Player-season counts duplicate team stints | needs a stated policy for stints, side and cameo rows | **PARTIAL** — season-rate ranks use one observation per player-season, deployment ranks can use stints; the 16,936 "profiles" are qualifying team stints by side, which both READMEs now say (`README.md:6-8`: 15,587 distinct player-season-sides) but `TAGS.md:6` still calls them player-seasons. No doc states which ranks count stints |

The "reliability refuses rather than shrinks" row matters more than it looks:
it is the project's stated philosophy, and
[Decisions](DECISIONS.md) § Reliability leans on it. Spin and tunnelling do
still shrink, and the floor is half the stabilization point, so either the code
or the claim has to move. Until one does, § Reliability says the code does not
yet hold its own line. Background in
[reliability](../reference/method/reliability.md).

Three numbers in the docs that cannot be settled on a machine without the
portraits or the other seasons:

| claim | where | what is known |
|---|---|---|
| a portrait is 239 KB | `ARCHITECTURE.md`, `DECISIONS.md`, code README | `ARCHITECTURE.md` and `DECISIONS.md` also say 286 KB; probably two dates, not recorded |
| "about 680,000 pitches a season" | both READMEs | 2025 alone is 711,897 regular-season pitches; no filter reproduces 680,000; a multi-season mean is plausible and unchecked |
| Statcast omits `sz_top`/`sz_bot` on 0.27% of pitches | [the strike zone](../reference/the-strike-zone.md), `DECISIONS.md` | 2025 is 0.37% (2,613 of 711,897); the season behind 0.27% was not recorded |

Both 2025 counts above were taken on the earlier local file; the file now on
disk holds 712,528 pitches (§ 1, the Tokyo row), and neither was recomputed.

---

## 3. Methodology and interpretation limits

Not bugs. Places where a number is weaker than its name, from
[Review — 12 October 2026](reviews/REVIEW-2026-10-12.md) § Methodological limits
and [Review — 14 October 2026](reviews/REVIEW-2026-10-14.md) § Methodology and
documentation still needing attention.

- **Framing omits pitcher, batter, umpire and pitch type** — the expectation
  now adjusts for location, batter side and count (this item used to call it
  an unadjusted proxy; the code has moved on — see
  [framing](../reference/metrics/ours/framing.md)). Repeatability alone still
  cannot assign the effect to the catcher.
- **Leverage is realized impact, not opportunity** — mean absolute *realized*
  win-expectancy change, so a home run allowed enlarges it. Standard leverage is
  the potential change before the outcome. Either relabel it an impact proxy or
  use pre-event leverage for deployment tags.
- **Expected-stat residuals are not luck** — `wOBA − xwOBA` carries context and
  model residual. "Above/below expected" is supported; "lucky/unlucky" is not.
- **Similarity is a heuristic, not a validated distance** — thresholded sparse
  vectors discard sub-gate differences and jump at gate boundaries; correlated
  tags get repeated influence; zero can mean typical, unmeasured or unsupported.
  Self-neighbours are a sanity check, not validation. Since `9c3dea0` (the
  dots-v1 comps) player comps score the gap between percentiles on measured
  rows instead of a cosine over tag vectors (`team_similarity.py`,
  `schema_serving.sql:284-314`), which answers the sparse-vector part; the
  score's only check is that a player's own next season ranks high, a sanity
  check of the same kind.
- **Missingness needs its own state** — broad exception handling turns an
  unavailable feed into absent tags. Store per-metric availability, sample
  count, source, cutoff and fallback status. Absence of a tag is not evidence of
  absence.
- **The stored projection is retrospective** — `_compute_projected_profile`
  (`team_portrait.py:1860`, called at `:4057`, **OPEN**) uses the realized
  roster and current-year workloads, and calls `build_hitter_traits` without
  PA, which suppresses gated traits. Checked NYY/LAD 2025 projected densities
  contained only speed tags.
- **Season and era pools answer different questions** — hitter gates mostly use
  current-season ranks; several pitcher outcomes use a pooled era. Historical
  profiles deliberately include later completed seasons: fine retrospectively,
  unsuitable for as-of backtesting unless frozen at the prediction date.
- **Observed roster shape is not construction intent** — describing who played
  does not establish why a front office built it that way.
- **Dependency reproducibility** — the pandas floor is now `>=2.2`, which
  covers all three `include_groups=False` calls, so that half is fixed. All 12
  dependencies in `requirements.txt` are still open-ended `>=` and there is no
  lock file, so two installs a month apart need not agree. (The machine that
  checked this on 5 December ran pandas 3.0.5.)
- **Validation suite scope** — some checks replicate implementation logic (V8
  repeats the same foul-tip classification; V19 reconciles to the same event
  filter rather than an external ledger). Workflows still do not run an
  independent correctness suite on pull requests — and for #58–#62 the workflow
  that would could not start at all, § 1 *Found since*; it has run since #63.

---

## 4. The talent estimate has no age adjustment

Found 15 November 2026. **Status: OPEN, measurement pending.** Deliberately
left open rather than fixed — the decision needs a number nobody has yet. The
question now has its own note,
[does talent need an age curve?](../reference/questions/does-talent-need-an-age-curve.md),
and the estimator its metric note,
[talent estimate](../reference/metrics/ours/talent-estimate.md).

`talent.py` estimates what a player is from his decayed recent seasons,
regressed toward league by `k`. It carries **no age term**: `Spec` is
`(stem, num, den, decay, k, typical, complement, season_rank)`, and
`estimate_panel` never looks at age. Age data does exist in the project —
`team_portrait` derives it from Chadwick birth dates, and BRef supplies it — but
nothing in the talent path consumes it.

Why this is a real gap:

- **`decay` cannot absorb it.** `d` is fitted per *metric*, not per *player*. It
  discounts old seasons uniformly; it cannot shift one player because he is 37.
  At best it reproduces the population's average drift as a constant.
- **The fitting objective cannot see it.** `fit_talent.py` chooses `d` and `k`
  by maximising **correlation**, de-meaned per season. Correlation is shift- and
  scale-invariant, so it is structurally insensitive to the systematic bias an
  age curve corrects — it would register only a second-order variance
  reduction. Refitting will never surface this.
- **The purpose is stated two ways.** `talent.py` says "what a player **IS** as
  of a season"; `fit_talent.py` says it "**predicts** each player's NEXT
  season." An age curve is required for the second reading and arguable for the
  first. This should be settled in [Decisions](DECISIONS.md) either way.
- **"We do not invent numbers" is not available as a defence here.**
  `reliability.py` refuses shrinkage because it "invents a number that nobody
  observed" — but `talent.py` already shrinks toward league with `k`. That line
  is deliberately crossed in this module.

Two things limit the exposure: **velocity is already excluded** from the talent
specs ("the season is its best estimate"), and it is the most age-sensitive
attribute in baseball; and pitcher stuff decays at 0.3, leaning hard on the most
recent season.

**The measurement to run:** residual `actual(N+1) − estimate(N)`, bucketed by
seasonal age, per spec. Flat within noise on the specs that feed tags → record
the omission as deliberate in [Decisions](DECISIONS.md) and move on. Bends at
the tails (≤24, ≥35) → add an `age_slope` to `Spec`, which fits the existing
per-metric pattern.

Two snags for whoever runs it:

- `talent_counts_*.csv` in `data/processed` and `chadwick_crosswalk.csv` are
  gitignored caches and are **not present on every machine** — this needs a
  Statcast pull and a counts build first. The finished seasons' counts are
  also committed in `data/era`, rebuilt with the foul-tip fix by #68 (the
  frozen-counts row above).
- `team_portrait`'s age helper computes age **as of today**, not as of the
  season. It cannot be reused; an age curve needs seasonal age, and the
  convention should be fixed (the usual one is age as of 30 June).

**Also worth doing regardless:** have `fit_talent.py` report a calibration
measure alongside correlation. As written it cannot answer this question however
often it is refit.

---

## 5. Questions the reference notes raised

Each sits in its note's `## Open questions` section. Answering one usually means
either a line in [Decisions](DECISIONS.md) or a correction to the note.

**[The strike zone](../reference/the-strike-zone.md)**
- Does the 2026 `sz_top` formula (53.5% / 27% of listed height) invert cleanly
  for every batter?
- zone% and chase% cross the 2026 definitional line, and the dashboard carries
  a general 2026 zone note and a framing note but nothing on those two rates
  (`dashboard/layout.py:366-379`, `:413-428`). Should it? Hitter chase% reads
  Statcast's `zone` 1–9, so whether the height change moved it at all is a
  question about Statcast's `zone`, not about this code.
- Which season gave the 0.27% missing-geometry figure? 2025 alone is 0.37%.

**[Swing decisions](../reference/knowledge/hitting/swing-decisions.md)**
- Does discrimination predict anything downstream? It is validated only on
  being decorrelated from aggression. Now
  [a question note](../reference/questions/does-discrimination-predict-anything.md),
  with a first one-season split.
- Judgment against breaking balls is a different skill from judgment against
  fastballs, and **no pitch-type breakdown exists** — both the raw rates and
  the talent estimates pool all pitches (`pitch_aggregates.py:219-245`,
  `talent.py:85-101`). Worth building?

**[Can seam-shifted wake be separated?](../reference/questions/can-seam-shifted-wake-be-separated.md)**
- Is separating seam-shifted wake from spin possible at all, or is 0.6–0.65 the
  honest ceiling for off-speed pitches?

**[Percentiles vs ranks](../reference/percentiles-vs-ranks.md)**
- Could a rank-vs-rate check run at ingest — flag any column whose median lands
  in 45–55 with a 1–100 range? Cheap, and it would have caught `sprint_speed`.
- The list of Savant columns known to be ranks exists only in code
  (`ingest.py:549-565`) — a deny-list of ranks, not an allow-list of rates.
  Should it exist in `reference/` too?

**[Movement](../reference/knowledge/pitching/movement.md)**
- Statcast fits constant acceleration per pitch, so quadratic break is partly
  baked in. Does any public dataset support testing real mid-flight variation?

**[Service time](../reference/service-time.md)**
- The ledger starts 2009 and the lists 2006. What is the honest uncertainty on a
  career beginning before 2006?
- Are minor-league option days and the 20-day rule simply out of scope?

**Multi-season figures with no recorded sample** (22 December 2026)
- [Percentiles vs ranks](../reference/percentiles-vs-ranks.md),
  [service time](../reference/service-time.md),
  [the strike zone](../reference/the-strike-zone.md),
  [conditioning](../reference/method/conditioning.md),
  [the swing frontier](../reference/knowledge/hitting/swing-frontier.md) and
  [Decisions](DECISIONS.md) print figures spanning several seasons whose
  sample and filter were never recorded, so those notes stay unmarked in
  [review status](REVIEW-STATUS.md). Statcast pitch files for 2015–2026 are
  on disk (listed 22 December; the 2022–2026 files are dated that day), as are
  60 files under `data/era` covering 2015–2026; which figures can be
  re-measured from them?

### Answered on 5 December 2026, from the code

Each answer now lives in its note, which is where a reader will look for it.

| question | answer |
|---|---|
| ABS half-width: 0.833 or 0.829? | **0.833**, a constant fitted to ABS verdicts, in the pitcher path and in framing. 0.829 is only the plate plus a nominal ball radius. The hitter path uses Statcast's `zone` and no width |
| Which discrimination reaches the dashboard? | the **talent** difference, ranked within season (`talent.py:326-350`); the raw-rate difference is the fallback (`hitter_traits.py:228-233`, `:325-330`) |
| Are V13's spin floors checked on every build? | **never automatically** — now a defect in § 1 *Found since* |
| A neutral or unknown park for pre-2020 air density? | elevation is looked up by `home_team`, so a neutral site takes the listed home team's elevation; an unknown code takes **300 ft** (`spin_efficiency.py:98-108`, `:201-205`) |
| Is a foul bunt treated like a foul tip? | **no** — `foul_bunt` is a swing only, like a foul; `missed_bunt` and `bunt_foul_tip` are whiffs, like `foul_tip` (`pitch_aggregates.py:47-60`) |
| Are the per-pitch out-pitch floors noted where defined? | **yes**, in the comment above the table and at the read (`pitcher_traits.py:435-442`, `:484-487`) |
| How is the `tunneler` pair chosen? | **every** back-to-back pair of consecutive pitches from different pitch families; the tag fires at the league tunnel score's 75th percentile |
| Does anything show service time to a user? | **no** — it feeds team control tiers and tenure, but the chart helper is mounted nowhere in the current layout. It is a gate |

---

## 6. Ordered programmes

Three sequences already written down, kept here as pointers rather than
restated. They disagree in emphasis, which is itself worth resolving.

| source | shape |
|---|---|
| [Review — 12 Oct](reviews/REVIEW-2026-10-12.md) § Engineering direction and repair order | contract → fix numbers → reproducible releases → tests → statistical validation → refactor |
| [Review — 14 Oct](reviews/REVIEW-2026-10-14.md) § Suggested repair order | units → fail-before-write → provenance → shared outcomes → service time and proxies → rebuild and verify |
| [Conceptual review — 14 Oct](reviews/CONCEPTUAL-REVIEW-2026-10-14.md) § Recommended sequence | measurement contract → better comparisons → validate interpretation → only then expand vocabulary |

All three put **the measurement contract first** and **vocabulary expansion
last**. `metric_contracts.py` exists, which suggests step one is at least begun.

---

## Graduating an item

When something here is fixed and the reasoning is worth keeping, write it into
[Decisions](DECISIONS.md) in the house format — what was decided, why, and what
breaks if you change it back — then delete it from this file. If the answer is
"we looked and it does not matter", that is also worth recording there, as a
rejected option.

This file should only ever hold what is **not yet done**.

## Related

- [Decisions](DECISIONS.md) · [Architecture](ARCHITECTURE.md) · [Operations](OPERATIONS.md)
- [Reference index](../reference/README.md)
- [Home](../HOME.md)
