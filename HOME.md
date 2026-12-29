---
type: index
status: living
updated: 2026-12-29
tags:
  - vault/home
review: ready-for-human
review_date: 2026-12-05
reviewed_by: claude-sonnet-5-5
human_read: false
---

# Home

The front door to this vault. Three kinds of writing live here, and they are
meant to link to each other.

For what the project *is* — the idea, the tag format, the numbers — start at
the [repo README](README.md). This note is about how the vault is wired.

## 1. Project docs — how this thing works

Canonical, committed, public. These describe the system as it actually is.

| | |
|---|---|
| [Architecture](docs/ARCHITECTURE.md) | how data flows — cache layers, the build, the fingerprint, serving, deployment |
| [Operations](docs/OPERATIONS.md) | the runbook — refreshing, rebuilding, timings, failure modes |
| [Decisions](docs/DECISIONS.md) | why things are the way they are, and the traps behind them |
| [TODO](docs/TODO.md) | every open item — defects, doc/code mismatches, open questions |
| [Review status](docs/REVIEW-STATUS.md) | one row per note — confidence, review marker, last update; generated |
| [Code README](baseball_construction/README.md) | what the project is, the five views, the taxonomy, layout |
| [Reading queue](READING-QUEUE.base) | every marked note as a live table; tick `human_read` in a note's properties when you finish it (opens in Obsidian) |
| [Vault map](MAP.canvas) | the layers as a canvas, colour-matched to the graph view (opens in Obsidian) |

Reviews — dated snapshots, not living documents:

- [Review — 12 October 2026](docs/reviews/REVIEW-2026-10-12.md) — the first
  full implementation and conceptual pass
- [Review — 14 October 2026](docs/reviews/REVIEW-2026-10-14.md) — follow-up,
  with closure against the above
- [Conceptual review — 14 October 2026](docs/reviews/CONCEPTUAL-REVIEW-2026-10-14.md)
  — mathematics, evidence, and baseball meaning

## 2. Baseball reference — what the concepts mean

[Reference index](reference/README.md) — the domain knowledge the decisions rest
on. Public, because it is the reasoning behind the project, not a scratchpad.

When a decision in [Decisions](docs/DECISIONS.md) turns on what a metric
*means*, the meaning belongs in `reference/` and the decision links to it. That
link is the point: one note on spin efficiency, backlinked from every place the
project had to take a position on it.

## 3. Planning — what to do next

`planning/` is private. It is a separate git repository nested inside this one
and ignored by it, so nothing there is published. It will not appear on GitHub
and it is not in this repo's history.

If you are reading this on GitHub, that is why there is no link here.

## How this vault is wired

- **Markdown links in prose, not wikilinks.** This repo is public, so links in
  note bodies are `[Decisions](docs/DECISIONS.md)` rather than `[[Decisions]]`.
  Obsidian builds backlinks and graph view from these identically; double
  brackets would render as broken literal text on GitHub.
- **Wikilinks in frontmatter, and only there.** Obsidian counts a property as a
  link only when the value is a quoted wikilink — a bare path is plain text,
  invisible to backlinks and to graph view. So `depends_on:` and
  `implemented_in:` are written `- "[[reference/measurement/swing-columns]]"`,
  path from the vault root, no `.md`. Frontmatter is not rendered as prose on
  GitHub, so the brackets cost nothing there.
- **Renames are safe.** `alwaysUpdateLinks` is on, so moving or renaming a note
  rewrites every link to it.
- **Settings are shared, window layout is not.** `.obsidian/app.json` is
  committed so both machines agree; `workspace.json` is ignored.
- **Sync is git.** Pull on whichever machine you sit down at. `planning/` syncs
  through its own private remote.
- **Colour is layer.** Graph view colours each note by folder: knowledge blue,
  metrics green, measurement yellow, method purple, questions orange, other
  reference notes teal, docs red, dated reviews grey, code brown. The vault
  map uses the same colours. The graph hides the three pages that link to
  nearly everything (Home, the reference index, the review status), because
  as hubs they pull every note toward them and hide the real structure. The
  colours and the filter live in `.obsidian/graph.json`.
