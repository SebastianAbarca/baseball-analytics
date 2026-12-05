---
type: prompt
status: living
updated: 2026-12-05
tags:
  - project/prompt
---

# Fill out the baseball-analytics Obsidian vault

You are working in `obsidian_vault` on branch
`claude/obsidian-vault`. The repo is a Python Statcast analytics project whose
documentation is also an Obsidian vault. **The vault is the deliverable. You are
editing documentation, not code.**

The vault is already good and already opinionated. The failure mode here is not
too little output — it is output that does not sound like the rest of the vault,
or that asserts numbers nobody ran. Read the house rules before you write a word.

---

## 1. What is in the vault

49 markdown files, 7,256 lines, all outside `.venv/` and `planning/` and not
counting this file.

```
HOME.md                     vault index — how the vault is wired
README.md                   repo front page — the idea, the tag format
docs/ARCHITECTURE.md        421 lines — data flow, cache layers, fingerprint
docs/DECISIONS.md           603 lines — positions taken, and what breaks if undone
docs/OPERATIONS.md          319 lines — the runbook
docs/TODO.md                412 lines — every open item, with OPEN/CLOSED/unverified
docs/VAULT-EXPANSION-PROMPT.md    this file
docs/reviews/               3 dated snapshots from October 2026, not living docs
baseball_construction/README.md   the system in one page
baseball_construction/TAGS.md     GENERATED — do not hand-edit (see §6)
reference/                  4,532 lines — the five layers: 8 maps, 30 notes
```

`reference/` is the part that matters most and the part with the most room. It is
organised as five layers, and the dependency direction is strict:

```
question  ->  measurement · metrics · method  ->  knowledge  ->  prescription
```

| layer | holds | the test a note must pass |
|---|---|---|
| `knowledge/` | what the game does, one note per concept | names the metrics that measure it |
| `metrics/` | what we measure it with, one note per metric | names the columns it consumes and the concept it operationalises |
| `measurement/` | what the instrument gives — columns, units, coverage, provenance | says recorded, derived or adjudicated |
| `method/` | how not to fool yourself, one note per hazard | has a worked case, not just a warning |
| `questions/` | what we do not know, one note per open question | carries its stack trace and what would settle it |

`metrics/` splits `borrowed/` (needs a definition) from `ours/` (needs a
definition, a fitting procedure, a validation state and known limits).
`knowledge/` splits into six domains: hitting, pitching, defense, baserunning,
roles, environment. Prescriptions live in `planning/` and are out of scope.

Read these four files first, in this order, before planning anything:
`reference/README.md`, `reference/knowledge/README.md`, `docs/TODO.md`,
`HOME.md`. Between them they state the conventions, the coverage numbers, and
every gap the author has already identified.

---

## 2. The house style — non-negotiable

Breaking any of these is worse than writing nothing.

**Links.** Markdown links in prose (`[Decisions](docs/DECISIONS.md)`), never
wikilinks — the repo is public and `[[double brackets]]` render as literal
broken text on GitHub. Wikilinks appear in **frontmatter only**, quoted and
pathed from the vault root with no extension:
`- "[[reference/measurement/swing-columns]]"`. A code target keeps its
extension: `- "[[baseball_construction/modules/talent.py]]"`.

**No dead links. Ever.** A link to a note that does not exist yet renders broken
on GitHub. Unwritten neighbours are named as **plain text** under a *Concepts
this should link to, not yet written* heading, and linked only when they land.

**Every note ends with one footer line**, with the relative depth corrected per
note: `- [Reference index](../README.md) · [Home](../../HOME.md)`. Layered notes
put a `---` rule above it; the older subject essays do not, because there the
footer is the last item of a related-links list. Match whichever the note is.

**Prose wraps at 78–80 columns.** Tables, long URLs and code blocks may run
over. This is consistent across the whole vault — match it.

**Frontmatter.** Existing fields and their vocabularies:

```yaml
type: knowledge | metric | measurement | method | question | index | todo
confidence: hunch | measured | validated | settled
status: living | snapshot          # structural notes only; layered notes omit it
updated: 2026-12-05                # ISO, bump it whenever you touch the note
tags: [knowledge/hitting]          # list form, as in the existing files
depends_on: ["[[...]]"]            # the layer below
implemented_in: ["[[...py]]"]      # the code
```

Hand-write `depends_on`/`implemented_in` only in the stable direction: a concept
note saying it gates `zone hunter` survives a refactor; a module note saying it
uses a concept does not. The code-to-doc direction stays generated in `TAGS.md`.

**Every number carries its sample and its filter.** The house form is literally:
*"**Measured** on `statcast_2025.parquet`, 476 batters with 150+ swings and 50+
batted balls"*, then the table. A number without an n and a filter is not
publishable here. State whether it was measured in this repo or borrowed from a
source, and cite the source.

**`confidence:` is load-bearing.** It is what the vault knows about itself and
the field a reader checks before quoting a note. `measured` means someone ran it
and the note says on what. If you did not run it, it is a `hunch`, and the prose
must say so in words as well as in frontmatter.

**One concept per knowledge note.** "If it needs two nouns to name, it is two
notes." Knowledge notes explain; the moment a definition, a threshold or a
fitting procedure appears, that part belongs in `metrics/`.

**Voice.** Declarative, specific, unhedged about what is known and explicit
about what is not. Section headings are often full claims — *"But the adjustment
is small, and the tag is mostly raw whiff rate"*, *"Why it is thin, and why that
may be correct"*. Tables carry the evidence; prose carries the argument. No
filler, no "in conclusion", no restating the heading in the first sentence.

**Do not paper over the gaps.** The vault says things like *"Most of this is not
written yet"*, *"it is maintained by hand here and it will rot"*, *"Coverage is
not the goal"*. That honesty is the point of the thing. When you close a gap,
update the count; never delete an admission to make the vault look finished.

**A note earns its length.** Existing notes run 90–230 lines, and every
paragraph adds a checkable claim. "As extensively as possible" means more
*notes* and more *measured claims*, not longer paragraphs. Padding is a defect
and will be reverted.

**Commit messages are descriptive sentences, present tense, no prefixes.** Real
examples from the log: *"The five layers fill in; the swing and the fastball are
measured"*, *"An empty scan refuses; the tags stage still cannot report it"*,
*"The docs become a vault; reference/ names what the metrics mean"*.

---

## 3. Environment facts — check these, do not assume

- `baseball_construction/data/raw/statcast_2025.parquet` **is present** (105 MB,
  711,897 rows). Real measurements on the 2025 season are possible, and this is
  how the existing `measured` numbers were produced. `statcast_test.parquet`
  (3.5 MB) is there for fast iteration — develop against it, run final numbers
  against the full file.
- Only 2025 is local. The README's twelve seasons are **not** on this machine.
  Any multi-season claim is a `hunch` unless you pull the data.
- `baseball_construction/data/processed/portraits/` is **empty**. `TAGS.md`
  therefore cannot be regenerated here, the dashboard cannot run, and nothing
  about stored portraits can be verified. This is a known OPEN item in TODO.md.
- There is **no `.env`**, so no Supabase, no published tables, no dashboard.
- `pandas` 2.2.3 and `pyarrow` 19.0.1 are available.
- `planning/` is a **separate private git repo** nested inside this one and
  gitignored. Do not read it, write to it, or link to it.
- `.obsidian/app.json` is committed and shared; `workspace.json` is ignored.
  `useMarkdownLinks: true`, `alwaysUpdateLinks: true`.

---

## 4. Model and subagent policy

You have three CLIs: **antigravity** (Gemini), **claude**, **codex**. Pick per
task on this rule, and log every choice with its reason in your run log:

> Cheapest tool that can be *checked*. If the output is verifiable by a script
> or by its own numbers, use the cheap model. If the output is judged by taste
> or by a reader, use the strong one.

| work | tool | why |
|---|---|---|
| Link, footer, frontmatter, wrap-width and dead-link checks | **no model — a Python script** | a regex is free and never hallucinates. Write it in phase 0 |
| Whole-vault coherence: contradictions between notes, duplicate claims, stale counts | **antigravity / Gemini, long context** | the whole vault is one context window; cross-note contradictions need it read at once |
| Running measurements on the parquet | **codex** | write-run-debug data code, verified by its own output |
| Verifying TODO.md `unverified` items against current code | **codex**, fan out one agent per item | mechanical code reading at volume, each result independently checkable |
| Writing a new note, or rewriting one, in the house voice | **claude**, strongest tier | the voice is distinctive and this is where quality shows |
| Mechanical edits to existing notes (footers, frontmatter, link repair, count updates) | **claude**, mid tier | bounded diffs against a known rule |
| The English-language readability pass (phase 3) | **claude**, mid tier for the sweep; strongest tier to re-read the notes it changed most | volume with a quality gate |
| Web research with citations | **antigravity** or **claude** with search, then cross-check every number against a second independent source | one source is a hunch |
| Final gate: does this note meet the bar | **claude**, strongest tier, one single reviewer for the whole run | consistency of judgement matters more than throughput |

**Subagent rules.**

- One subagent per note for writing and for review. A bounded context produces
  better prose and costs less than one agent dragging all 49 files through every
  turn.
- **Never two agents on the same file.** Partition by file, always.
- **Every phase writes its findings to a file.** The next phase reads that file,
  not the vault. This is the single biggest cost saver in the run: without it
  each phase re-derives the last one's work. Put run artifacts in
  `.vaultwork/` and gitignore that directory — they are scaffolding, not vault
  content.
- Give each subagent the house-style section (§2) verbatim in its prompt. Do not
  summarise it; summarised conventions get violated.
- Do not fan out wider than ~6 concurrent agents, and do not fan out on anything
  that needs the whole vault in view.

---

## 5. The run

### Phase 0 — build the checker (do this first)

Write `.vaultwork/check_vault.py`, a dependency-free script that walks every
`.md` outside `.venv/` and `planning/` — 49 files once this one is excluded —
and reports, per file:

1. broken relative links (target does not exist on disk)
2. wikilinks appearing in prose rather than frontmatter
3. frontmatter wikilinks not in quoted root-relative no-extension form
4. missing or wrongly-depth-ed footer line
5. missing/unknown `type` or `updated` on any note, and missing/unknown
   `confidence` on the layered `reference/` notes specifically — `index`,
   `todo` and `prompt` types do not carry `confidence`, so do not flag them
6. prose lines over 80 columns, excluding tables, code fences and link-only lines
7. every heading, so the structure of the vault can be diffed between phases

Exclude this file, `docs/VAULT-EXPANSION-PROMPT.md`, from everything below. It
is scaffolding, not vault content: it is not reviewed, not rewritten and never
marked ready for human review.

It must exit non-zero on any finding. Run it before and after every phase, and
make the final run clean. This script is the difference between a review you can
trust and a review that is one model's opinion.

Also run it on the vault **as it stands now** and keep that output as the
baseline — some findings will be pre-existing and are phase 2's work.

### Phase 1 — review

Produce `.vaultwork/01-review.md`. Every finding carries file, line, what is
wrong, and what it should be. Cover:

- **Correctness.** Any claim that is checkable, checked. Numbers against the
  parquet. Code claims against the code (`modules/`, `scripts/`, `dashboard/`).
  Counts against reality — the vault repeatedly asserts "80 tags", "18 hitting
  tags", "10 of 80 covered", "20 unresolved placeholders against 34 real notes",
  "46.4% coverage". Verify each one and record the actual number.
- **Contradictions between notes.** The vault already documents several
  one-name-two-implementations cases (two contact rates, two `_in_zone`
  definitions, the `talent.py` whiff set). Look for the same shape in the prose:
  the same quantity given two values in two notes. TODO.md flags one already —
  ABS half-width written both 0.833 ft and 0.829 ft.
- **The `unverified` rows in TODO.md.** About fifteen rows across §1 and §2,
  asserted in October 2026 and unchecked since. Each is a specific checkable claim about
  current code. Resolving them to OPEN or CLOSED, with the file and line that
  settles it, is the highest-value single block of work in this phase. Fan out,
  one agent per item.
- **Layer violations.** A knowledge note that defines a threshold. A metric note
  with no named columns. A measurement note that does not say recorded vs derived
  vs adjudicated. A question with no stack trace.
- **Convention violations**, from the phase 0 baseline.
- **Staleness.** Every `updated:` date against the last real change to the note.
- **Orphans and missing backlinks.** Notes nothing links to; decisions that turn
  on a meaning that now has a note but does not link to it.

### Phase 2 — fix, rewrite, add

Work the phase 1 list. Rules:

- **Fix the documentation; do not change code.** When a doc-vs-code mismatch is
  the code's fault, the doc records the defect and TODO.md gets the row. Code
  changes are a separate decision the human makes.
- When you resolve a TODO item, follow the vault's own stated procedure: if it is
  fixed and the reasoning is worth keeping, write it into `docs/DECISIONS.md` in
  the house format — what was decided, why, what breaks if you change it back —
  and delete it from TODO.md. TODO.md holds only what is not yet done.
- Every number you correct or add gets its run recorded: the file, the filter,
  the n. Keep the scripts under `.vaultwork/measurements/` so the next person can
  re-run them.
- Rewrite rather than patch when a note's structure is wrong. Each note answers,
  in order: what it is, why it matters *here*, what the traps are, what is still
  open.
- `TAGS.md` is generated and cannot be regenerated on this machine. Leave it
  alone; its staleness is already a tracked OPEN item.
- Re-run the checker. Clean before you move on.

### Phase 3 — the English pass, then mark

Read every note as a reader, not as an author. You are looking for: sentences
that need two passes, a pronoun with no clear referent, a table that is not
introduced, a term used before it is defined, a heading that promises something
the section does not deliver, a paragraph that only restates the one above it.
Keep the voice — terse, declarative, specific. Do not soften claims and do not
add hedges the author did not want.

Then mark each note that passes, in frontmatter:

```yaml
review: ready-for-human
review_date: 2026-12-05
reviewed_by: <model that did the editorial pass>
```

`review:` is orthogonal to `confidence:` — confidence is how sure the vault is
of the content, `review:` is whether a machine pass is finished and a human
should now look. A note can be `confidence: hunch` and
`review: ready-for-human` at the same time, and often should be.

A note gets the marker only when all of these hold: the checker is clean on it,
every number in it carries its n and filter, no dead links, footer correct,
frontmatter complete, and the editorial pass found nothing left to fix. If
anything is unresolved, leave the marker off and record why in
`.vaultwork/not-ready.md`.

Generate `docs/REVIEW-STATUS.md` — a living index, one row per note, with
`type`, `confidence`, `review`, `updated`, and line count. Generate it from the
checker, so it cannot drift. Link it from `HOME.md`.

### Phase 4 — plan the expansion

Produce `.vaultwork/04-expansion-plan.md`. Do not write notes in this phase;
decide what to write and in what order.

The vault has already named most of its own gaps, in plain text, deliberately.
Start there rather than inventing a structure:

- **`knowledge/pitching/` is the big one: 35 tags and one written note.** Its
  README names the clusters — the pitch itself (spin rate, spin efficiency,
  movement and break, seam-shifted wake, release point and extension), the
  arsenal, sequencing, getting outs. It also singles out **extension** as the
  note to write first and says why: r = 0.997, moves effective speed by up to
  2.3 mph, contributes to whiffs independently of velocity at +0.154, and no tag
  uses it except as a percentile cutoff.
- **Three subject essays predate the layer split and are waiting to be atomised**
  — `spin-efficiency.md`, `pitch-movement-and-break.md`,
  `whiffs-swings-and-csw.md`. Each covers several concepts at once, which means
  nothing can link to one of them individually. *Plate discipline* was already
  broken up this way into five notes, and that precedent is the model to follow:
  the essay disappears and its content lands in the layers.
- **`defense/` (10 tags, 0 notes), `baserunning/` (7, 0), `roles/` (10, 0),
  `environment/` (no tags, 0 notes)** — each README names its clusters.
  `defense/` also states the right posture for the domain: *"the question is not
  what the number says, it is what the number could possibly know."*
- **`hitting/`** names four remaining clusters: approach, outcome quality,
  batted-ball direction, handedness and the platoon split. It flags batted-ball
  direction as the cheapest gap left in the domain because
  `compute_batter_spray_stats` already computes the inputs.
- **`metrics/ours/` has two notes against a project full of its own numbers** —
  the talent estimate, similarity, framing, leverage, tunnel adjacency. TODO.md
  §3 already states the interpretation limits of several of these in exactly the
  form a `metrics/ours/` note needs.
- **`questions/` has two notes**, and TODO.md §5 lists roughly twenty open
  questions the existing notes raised. Each is a candidate note with its stack
  trace already written.
- **`method/` has two notes.** Conditioning and reliability are there;
  survivorship, multiple comparisons, series breaks and denominator choice all
  recur in the vault's own arguments without a note to link to.

Rank candidates by: how many tags or decisions depend on it, whether it can be
*measured* here with the 2025 parquet rather than asserted, and whether writing
it unblocks links other notes already want. Prefer completing a slice top to
bottom — the vault's own pattern is a knowledge note plus its metrics plus its
measurement plus a method note plus a question, as the "first slice" and "the
swing" sections in `reference/README.md` show.

State a target count and defend it. A realistic extensive run is **25–40 new
notes**; be explicit if you plan more or fewer and why.

### Phase 5 — research and write

For each planned note, in dependency order (measurement before metric before
knowledge, so nothing has to link forward to an unwritten file):

1. **Measure what can be measured.** The 2025 parquet is right there. A note
   with a measured table in it is worth five notes of received wisdom, and it is
   the thing that makes this vault different from a textbook.
2. **Research what cannot.** Rulebook definitions, Statcast documentation, the
   public literature, how a borrowed metric is defined by whoever owns it. Cite
   sources. Cross-check every number against a second independent source before
   it goes in a note. Where sources disagree, say so in the note — that
   disagreement is content.
3. **Read the code that implements it.** A metric note names the columns it
   consumes and the module that computes it. Get those from the source, not from
   the other docs.
4. **Write it**, to §2, one subagent per note.
5. **Update the maps.** The domain README's written/not-written table, its
   counts, the `reference/README.md` slice tables, the coverage numbers in
   `knowledge/README.md`. These counts are asserted in several places and they
   all have to move together.
6. **Commit per slice, not per note.** One commit per completed slice, message
   in the house style.

Anything you cannot measure or source: write it as a `questions/` note with its
stack trace, or name it as plain text in the domain README. Do not write a
confident note on a thin basis — the vault's own standard is that *"an 'Open
questions' section with a real question in it is worth more than a confident
sentence that turns out to be wrong."*

### Phase 6 — loop

Run phases 1–3 over everything that does not yet carry `review:
ready-for-human`, which after phase 5 is every new note. Repeat until either
every note in the vault carries the marker, or you have run three full loops —
then stop and report what is left and why.

---

## 6. Hard rails

- **Never invent a number.** Not a correlation, not a sample size, not a
  percentile, not a coverage rate. Every figure is either measured here with its
  run recorded, or cited to a source, or absent. This vault's entire value is
  that its numbers are checkable.
- **No dead links**, in any phase, at any intermediate commit.
- **Do not edit Python under `baseball_construction/`.** Documentation only.
  Scripts you write for measurement go in `.vaultwork/`.
- **Do not hand-edit `baseball_construction/TAGS.md`.** Generated.
- **Do not touch `planning/`.** Private, separate repo.
- **Do not rewrite `docs/reviews/`.** Those are dated snapshots, not living
  documents. Correct them in TODO.md or in a note, never in place.
- **Do not delete the vault's admissions of its own gaps and weaknesses.**
- **Do not merge or push.** Commit to `claude/obsidian-vault` and stop.
- **Do not mark anything `review: ready-for-human` that you have not actually
  read end to end** in the phase 3 pass.

## 7. What to report when you stop

- counts: notes before and after, lines before and after, notes carrying
  `review: ready-for-human`, notes by `confidence:`
- the phase 1 findings and what became of each
- TODO.md: which `unverified` items are now OPEN, which CLOSED, with the file
  and line that settled each, and which are still unverified and why
- every number you added, with the script that produced it
- the model routing log: each task, the tool chosen, the reason
- what you decided not to write, and why
- what the human should look at first

## Related

- [TODO](TODO.md) · [Decisions](DECISIONS.md) · [Reference index](../reference/README.md)
- [Home](../HOME.md)
