---
type: index
status: living
updated: 2026-12-05
tags:
  - reference/index
review: ready-for-human
review_date: 2026-12-05
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Baseball reference

What the concepts mean, kept separately from what this project decided to do
about them.

The split is deliberate. [Decisions](../docs/DECISIONS.md) records *positions* —
what was chosen and what breaks if it is undone. These notes record
*meaning* — what a metric is, what it divides by, what it cannot tell you.
A decision that turns on meaning links here, so the meaning is written once and
backlinked from everywhere it mattered.

Public on purpose: this is the reasoning behind the project, not a scratchpad.

**The charter is wider than it was.** This folder used to hold only the meaning
the decisions already rested on, which left no home for baseball knowledge the
project has not had to take a position on yet. It now holds both. A note does
not need a Decisions entry to belong here; it needs to be true and to say how
sure it is.

## The five layers

Understanding gets built in a loop, and each layer depends on the one below it:

```
question  ->  measurement · metrics · method  ->  knowledge  ->  prescription
     ^                                                                |
     +----------------------------------------------------------------+
```

A prescription with no question beneath it is a hunch; a prescription that came
up through the loop is a conclusion. Prescriptions themselves live in
`planning/`, which is private.

| layer | holds | the test it must pass |
|---|---|---|
| `knowledge/` | what the game does — one note per concept | names the metrics that measure it |
| `metrics/` | what we measure it with — one note per metric | names the columns it consumes and the concept it operationalizes |
| `measurement/` | what the instrument gives — columns, units, coverage, provenance | says recorded, derived or adjudicated |
| `method/` | how not to fool yourself — one note per hazard | has a worked case, not just a warning |
| `questions/` | what we do not know — one note per open question | carries its stack trace and what would settle it |

`metrics/` splits into `borrowed/` and `ours/`. Barrel rate needs a definition;
the talent estimate needs a definition, a fitting procedure, a validation state
and known limits. Treating them as one species is how an unvalidated number
gets quoted like a settled one.

[`measurement-scripts/`](measurement-scripts/README.md) is not a layer. It
holds the scripts behind the **Measured** figures, each with the output it
printed, so a number in a note can be traced to the run that produced it.

`knowledge/` splits by domain, and **[its own map](knowledge/README.md) is the
place to start** — six domains, of which five partition the dashboard's 80-tag
vocabulary exactly and one (environment) deliberately sits outside it. Hitting
and pitching have notes in them; the other four name what they will hold as
plain text, because this repo is public and an unwritten note cannot be
linked.

### The first slice

One subject taken all the way down, as a test of whether the structure holds:

| | |
|---|---|
| [Contact](knowledge/hitting/contact.md) | what it trades against, and why it is worth more against good pitching |
| [Contact rate](metrics/borrowed/contact-rate.md) | 1 − whiffs/swings, and the two incompatible conventions in this repo |
| [Swing columns](measurement/swing-columns.md) | bat tracking, on 46.4% of pitches — 97.4% of swings, and the misses are not random |
| [Conditioning](method/conditioning.md) | a metric worth +0.002 pooled and +0.21 conditioned |
| [Does contact stabilize early?](questions/does-contact-stabilize-early.md) | the reliability curve nobody has run |

### Swing decisions

The second subject, and the first one atomized out of a subject essay:

| | |
|---|---|
| [Swing decisions](knowledge/hitting/swing-decisions.md) | why the gap between two rates is the skill, and what differencing costs |
| [Chase rate](metrics/borrowed/chase-rate.md) | O-Swing%, and why Savant's own column is discarded |
| [Zone-swing rate](metrics/borrowed/zone-swing-rate.md) | an aggression measure, useful only as an input |
| [Discrimination](metrics/ours/discrimination.md) | the project's own metric, and the first note in `metrics/ours/` |
| [Zone columns](measurement/zone-columns.md) | two in-zone definitions, one per side of the ball |

### The swing

The third subject. It finishes [contact](knowledge/hitting/contact.md) by
writing the four concepts that note could previously only name, and it is the
first slice built on data **no module in the project reads**:

| | |
|---|---|
| [The swing frontier](knowledge/hitting/swing-frontier.md) | the curve a hitter picks a point on, priced on a denominator that keeps the strikeouts |
| [Bat speed](knowledge/hitting/bat-speed.md) | the most reliably measured thing in the feed, and unused |
| [Attack angle](knowledge/hitting/attack-angle.md) | the second real axis, the one that survives controlling for speed |
| [Damage](knowledge/hitting/damage.md) | what happens after the collision, and the denominator problem |
| [Barrel rate](metrics/borrowed/barrel-rate.md) | a wedge, not a threshold — why the quoted rule over-counts 2.3× |
| [Squared-up rate](metrics/borrowed/squared-up-rate.md) | the third leg of the frontier, and why it is worth nothing alone |
| [Bat-tracking leaderboard](measurement/bat-tracking-leaderboard.md) | a second source for the same swings, 2.25 mph apart |
| [Contact-point columns](measurement/contact-point-columns.md) | where the bat met the ball, and the experiment they made possible |
| [Reliability](method/reliability.md) | why a stabilization point is computable, and what the project borrows instead |

### Velocity

The first pitching slice, and the first note in
[knowledge/pitching](knowledge/pitching/README.md) — 35 tags rest on that
domain and this opens it:

| | |
|---|---|
| [Velocity](knowledge/pitching/velocity.md) | known from one pitch, and 16% of the variance in swinging-strike rate |
| [Fastball velocity](metrics/borrowed/fastball-velocity.md) | why Savant's column is discarded, and what excluding cutters costs |
| [Whiffs above velocity](metrics/ours/whiffs-above-velocity.md) | the project conditioning correctly, on a confound too weak to matter |
| [Velocity columns](measurement/velocity-columns.md) | two speeds, 200 rank places apart |
| [Does more bat speed stop paying?](questions/does-more-bat-speed-stop-paying.md) | the basketball break-even question, which survivorship hides |

### Extension and the release

The second pitching slice, built on velocity's columns. It closes the gap the
pitching map named first: extension, measured and almost entirely ignored.

| | |
|---|---|
| [Extension](knowledge/pitching/extension.md) | as knowable as velocity; its whiffs are the perceived speed it buys |
| [Release point](knowledge/pitching/release-point.md) | slot, height and width — fixed, shaping the fastball, not missing bats |
| [Release extension](metrics/borrowed/release-extension.md) | an all-pitch mean, and two ungated percentile tags |
| [Arm angle](metrics/borrowed/arm-angle.md) | slot tags in degrees, and a width gate beside them |
| [Release columns](measurement/release-columns.md) | where the ball left the hand; Y is extension written backwards |
| [Should velocity be the radar reading or the perceived one?](questions/radar-or-perceived-velocity.md) | +0.017 out of sample, with no error bar yet |

### Spin

The third pitching slice, and the second subject essay atomized: spin
efficiency's essay is gone, its history kept in
[Decisions](../docs/DECISIONS.md).

| | |
|---|---|
| [Spin rate](knowledge/pitching/spin-rate.md) | near-perfectly knowable; worth some whiffs on four-seamers, none on sliders |
| [Spin efficiency](knowledge/pitching/spin-efficiency.md) | which spin moves the ball depends on the pitch, and wake confounds it |
| [Spin efficiency percentile](metrics/ours/spin-efficiency-percentile.md) | ranked within pitch type, because pooling once ranked slider share |
| [Spin columns](measurement/spin-columns.md) | rpm and axis, recorded on nearly every pitch; efficiency is derived |
| [Can seam-shifted wake be separated?](questions/can-seam-shifted-wake-be-separated.md) | not from the columns on disk |

### Movement and tunnelling

The fourth pitching slice, and the third essay atomized: pitch movement and
break is gone, its bug history kept in [Decisions](../docs/DECISIONS.md).

| | |
|---|---|
| [Movement](knowledge/pitching/movement.md) | break grows as t², so late break is a constant; ride alone does not miss bats |
| [Tunnelling](knowledge/pitching/tunneling.md) | a property of a pair of pitches, not of a pitch or a pitcher |
| [Tunnel score](metrics/ours/tunnel-score.md) | separation at fixed planes, shrunk and ranked; half-reliable at 25 pairs a half |
| [Movement columns](measurement/movement-columns.md) | `pfx` is in feet and derived from a constant-acceleration fit |
| [What is it really measuring?](method/what-is-it-really-measuring.md) | correlate a metric against its nuisances before believing its name |

### Missing bats

The fifth pitching slice, and the fourth essay atomized: whiffs, swings and
CSW is gone, its out-pitch history kept in [Decisions](../docs/DECISIONS.md).

| | |
|---|---|
| [Missing bats](knowledge/pitching/missing-bats.md) | velocity explains a sixth; measured fastball traits leave most unexplained |
| [Whiff rate](metrics/borrowed/whiff-rate.md) | per swing; foul tips count as whiffs, bunts too |
| [Swinging-strike rate](metrics/borrowed/swinging-strike-rate.md) | per pitch; the out-pitch floors' scale |
| [CSW rate](metrics/borrowed/csw-rate.md) | half of it is an umpire's verdict, and it barely splits reliably |
| [The description column](measurement/description-column.md) | every rate rests on it; some values are recorded, some adjudicated |
| [Denominator choice](method/denominator-choice.md) | the denominator is part of the claim; change it and rankings move |

### The project's own numbers

The questions [TODO](../docs/TODO.md) already wrote, given notes of their own,
and the project's two least-documented metrics.

| | |
|---|---|
| [Talent estimate](metrics/ours/talent-estimate.md) | decayed seasons regressed toward league, fitted for next-season correlation, with no age term |
| [Does talent need an age curve?](questions/does-talent-need-an-age-curve.md) | the ages are on disk; the test has not been run |
| [Does discrimination predict anything?](questions/does-discrimination-predict-anything.md) | its walk signal vanishes once chase is held fixed, on one split |
| [Framing](metrics/ours/framing.md) | adjusted for location, side and count; not for pitcher, batter or umpire |
| [Survivorship](method/survivorship.md) | the swing gate keeps faster bats; the gated pool is not the league |

## Subject essays

These predate the layer split. Each covers several concepts at once — the
strike zone alone carries ABS, the ball-radius buffer and the `sz_top`
redefinition — so nothing can link to one of them individually. They are
correct, and each will be broken into atoms as its subject gets worked on.

Four essays have already been broken up, and are gone. *Plate discipline* is
now the five notes under **Swing decisions**; *spin efficiency*, the five under
**Spin**; *pitch movement and break*, the five under **Movement and
tunnelling**; and *whiffs, swings and CSW*, the six under **Missing bats**.

| | |
|---|---|
| [Percentiles vs ranks](percentiles-vs-ranks.md) | a rank is not a rate, and mixing them silently fabricates tags |
| [The strike zone](the-strike-zone.md) | ABS, the ball-radius buffer, and the 2026 `sz_top` redefinition |
| [Service time](service-time.md) | how MLB counts it, and why it cannot be estimated from a debut date |

## Writing one of these

Each note answers, in order: what it is, why it matters *here*, what the traps
are, and what is still open. Anything taken from the project's own
investigation cites the section of [Decisions](../docs/DECISIONS.md) it came
from — so a reader can tell a measured finding from received wisdom.

Mark what you are unsure about. An "Open questions" section with a real
question in it is worth more than a confident sentence that turns out to be
wrong.

Four conventions for the layered notes:

- **`confidence:` in the frontmatter** — `hunch`, `measured`, `validated` or
  `settled`. This is what the vault knows about itself, and it is the field to
  check before quoting a note. `status:` stays what it was, living or snapshot.
- **`depends_on:` and `implemented_in:`** — the layer below, and the code.
  Hand-write only the direction that is stable: a concept note saying it gates
  `zone hunter` survives a refactor, a module note saying it uses a concept does
  not. The code-to-doc direction stays generated, in
  [TAGS.md](../baseball_construction/TAGS.md).

  **Written as quoted wikilinks** — the one place this vault uses them:
  `- "[[reference/measurement/swing-columns]]"`, path from the vault root, no
  `.md`. Obsidian counts a property as a link only in that form; a bare path is
  plain text, so the layer structure would be missing from graph view while the
  footer back-links showed up as real edges. A code target keeps its extension,
  `- "[[baseball_construction/modules/talent.py]]"`.

  **A code target is an unresolved link, not an attachment.** Obsidian indexes
  only the file types it can open, and `.py` is not one of them unless *Detect
  all file extensions* is turned on — which it is not here. So an
  `implemented_in` edge points at nothing Obsidian holds, and draws as a
  placeholder node because `hideUnresolved` is `false` in
  `.obsidian/graph.json`. `showAttachments` does not govern it.

  This used to say there were **20** such placeholders against 34 real notes,
  and that most of what looks like structure in graph view is the code
  boundary. Neither number was right even when written: counted on 5 December
  2026, and the same at `7f4fdec`, frontmatter held **7** distinct `.py`
  targets across 14 `implemented_in` edges, against 49 Markdown files; after
  the extension slice it is the same 7 targets across 18 edges, against 55;
  after the spin slice, 8 targets across 21 edges, against 60; after
  movement and tunnelling, 10 across 25, against 64; after missing bats,
  12 across 36, against 69.
  The code boundary is a small part of the graph, not most of it.
- **No dead links.** This repo is public, so a link to a note that does not
  exist yet renders broken on GitHub. Name the missing concepts as plain text
  under a "not yet written" heading instead, and link them when they land.
- **One footer, matching the subject essays.** The last line of every
  `reference/` note is `- [Reference index](...) · [Home](...)`, with the
  relative depth corrected per note. A layered note puts a `---` rule above it;
  the essays do not, because there the footer is the last item of a
  related-links list. Graph view filters `HOME.md` out, in
  `.obsidian/graph.json`, so these links navigate a reader on GitHub without
  drawing a hub that is only a convention.

- [Home](../HOME.md)
