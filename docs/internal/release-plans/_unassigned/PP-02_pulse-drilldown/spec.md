---
id: PP-02
title: "plab-project-pulse drilldown: linked sources, per-repository detail and a new-repository marker"
type: spec
status: draft
created: 2026-12-10
updated: 2026-12-10
linked-effort: "the maintainer's instruction of 2026-12-10 in session to spec a drilldown for the pulse dashboard, after a review found that its cards carry git counts only and its sources are plain text"
linked-plan: null
linked-release: null
ac-count: 11
source-count: 7
requires-human-review: true
target-release: null
priority: P2
---

# Spec: plab-project-pulse drilldown

## Task Summary

**Status:** draft
**Last updated:** 2026-12-10 by claude (Opus 5.5), written under the maintainer's instruction to spec the pulse drilldown
**Linked plan:** not yet planned
**Open questions:** 3 (D1 link scheme, D2 which log is "newest", D3 the first run with this feature)
**Revisions:** 0

### Acceptance Criteria Fulfillment

- [ ] **AC-1** - Every source on the dashboard's three ranked lists renders as a link to the file
- [ ] **AC-2** - A source recorded as missing renders as marked plain text, not a link
- [ ] **AC-3** - Each repository card holds a collapsed detail with the repository's status items
- [ ] **AC-4** - The card detail names the newest session log and the snapshot, each linked
- [ ] **AC-5** - Each repository record carries `newest_log`, `snapshot`, `first_seen` and `new`, and each item carries `source_exists`
- [ ] **AC-6** - A repository that no earlier run recorded is marked `new` in `pulse.json`
- [ ] **AC-7** - The state file records every repository a run finds, dormant ones included
- [ ] **AC-8** - The dashboard shows a "new" badge, a filter for it, and a count in the totals
- [ ] **AC-9** - The readout lists the repositories that are new this run
- [ ] **AC-10** - The checker proves each new rule can fail against its committed sample
- [ ] **AC-11** - The first run after upgrading marks no repository new and seeds the map

### Currently In Progress

None.

---

## Purpose

The pulse already answers "where is everything?" across every repository, but it stops one click short of the evidence. Its dashboard cards show git counts only, and every source path prints as plain text [S4, S5]. The skill hands depth to `/plab-current-status` [S6], and in a live week run no active repository had a fresh snapshot [S7]. This spec adds the drilldown inside the pulse itself: links to every source, the status detail per repository, and a marker for repositories the pulse has not seen before [S1].

## Scope

### In Scope

- Links from every `source` on the dashboard's What's Next, Waiting on You and readiness lists to the file it names.
- A collapsed detail section on each repository card with that repository's status items, conflicts, newest session log and snapshot.
- Three new keys on each repository record in `pulse.json`: `newest_log`, `snapshot` and `first_seen`, with a boolean `new`.
- A repository-level first-seen store in `state.json` that covers every repository a run finds.
- A "new" badge, a filter and a totals count on the dashboard, and a line in the readout.
- Checker rules for all of the above, each proved against the committed sample.

### Non-Goals

- No in-page Markdown reader. A link opens the file in the program the link scheme names, and the dashboard does not render file contents.
- No full-text search across the linked files.
- No change to how scouts, curation or readiness choose their items. Only how those items are shown changes.
- No writing of `/plab-current-status` snapshots. The pulse still reads them and never writes one [S6].
- No marker for a repository that disappeared or was renamed. A renamed repository shows as new under its new name.
- No change to `--quick` beyond what its existing data allows. A quick run shows the new keys but has no scouted items to list.

## Users / Actors

| Actor | Role | Interaction |
|-------|------|-------------|
| The owner | Reads the dashboard and opens the evidence behind an item | Opens `dashboard.html`, expands a card, follows a link |
| The main loop running the skill | Writes the readout | Reads `pulse.json`, lists new repositories in `readout.md` |

## Requirements

### Links

1. Every item on the dashboard's What's Next, Waiting on You and readiness lists already carries a non-empty `source`, relative to its repository's root [S3]. The dashboard joins that source to the repository's absolute `path` from `pulse.json` and renders the result as a link [S1, S3].
2. The link scheme is a setting, so an owner without the maintainer's editor still gets working links. The setting and its default are D1 (link scheme) [model-inference].
3. A source can name a file that has since moved or been deleted, because session logs and snapshots are renamed and archived. `build-pulse.py` records a boolean `source_exists` on every item when it joins the path, so the check runs against the real tree once. The renderer reads that field and never touches the disk, which keeps PP-01's labels-from-data rule intact [S2, model-inference]. An item with `source_exists: false` prints as plain text with a "missing" mark.
4. The dashboard still needs no network access, and it still takes every label and date from `pulse.json` [S2].

### Per-repository detail

5. Each repository card gains a detail section that is collapsed by default. It lists the repository's `status.whats_next`, `status.waiting_on_you` with each item's `age_days`, `status.pending_decisions`, `status.risks` and `conflicts`, all of which `pulse.json` already holds [S3]. Each item's source is linked under Requirement 1.
6. The detail section also names the repository's newest session log and its current-status snapshot. The snapshot line says whether the snapshot is fresh, using the existing freshness rule [S2, S3]. Which log counts as newest is D2 (newest log) [model-inference].
7. A repository with nothing to show, such as a `sweep-only` record, shows a one-line "no status recorded" in place of empty lists [S3].

### New repositories

8. `state.json` today holds a carry-forward entry only for repositories that have a status, so it cannot tell a new repository from an old dormant one [S3, S7]. The state file gains a repository-level `first_seen` map that records every repository a run finds, keyed by the same `group/name` the repository records use [model-inference].
9. A repository is `new` in a run when the previous state's repository-level `first_seen` map has no entry for it. Its `first_seen` is that run's window end [model-inference].
10. A run whose previous state has no repository-level map marks no repository new and seeds the map. Without this rule the first run after upgrading would mark every repository new. D3 (first run) records this choice [model-inference].
11. The dashboard shows a "new" badge on a new repository's card, a "New only" filter beside the existing filters, and a `new` count in the totals [S5, model-inference].
12. The readout lists each new repository by name, or says that there are none [S6, model-inference].

### Checking

13. `pulse-check.py` already proves each of its rules can fail against the committed sample [S2]. Each rule this spec adds gets the same proof.

## Acceptance Criteria

**AC-1:** In a dashboard rendered from the committed sample, every source with `source_exists: true` on the What's Next, Waiting on You and readiness lists is an `<a>` element. Its target is the repository's `path` joined with the item's `source`, in the configured link scheme. [S1, S3]

**AC-2:** A source with `source_exists: false` renders as plain text carrying a "missing" mark, and no `<a>` element points at it. [model-inference]
  Given: a sample item with `source_exists: false`
  When: `render.py` runs
  Then: the item's source has no link and carries the mark, and `render.py` reads no file but its inputs

**AC-3:** Each repository card holds a detail element that is collapsed when the page loads, and it lists every item in that repository's `status.whats_next`, `status.waiting_on_you`, `status.pending_decisions`, `status.risks` and `conflicts`. [S3]

**AC-4:** The card's detail element names the repository's `newest_log` and `snapshot`, each linked under AC-1, and states whether the snapshot is fresh, or says "none" for a null value. [S2, S3]

**AC-5:** Every repository record in `pulse.json` carries the keys `newest_log`, `snapshot`, `first_seen` and `new`, and every listed item carries a boolean `source_exists`. `pulse-check.py` fails a record or item that lacks any of them. [model-inference]

**AC-6:** A repository absent from the previous state's repository-level `first_seen` map has `new: true` and a `first_seen` equal to the window end. Every other repository has `new: false` and keeps its earlier `first_seen`. [model-inference]
  Given: a previous state that records repositories A and B
  When: a run finds A, B and C
  Then: only C has `new: true`, and the new state records A, B and C

**AC-7:** After a validated run, the state file's repository-level `first_seen` map holds every non-alias repository in `pulse.json`, dormant and `sweep-only` ones included. [S7, model-inference]

**AC-8:** A dashboard rendered from a sample with one new repository shows a "new" badge on exactly that card, a "New only" filter that hides every other card, and a totals count of 1. [S5, model-inference]

**AC-9:** The skill's step 6 instructs the readout to list each new repository by name, or to state that there are none. [S6, model-inference]

**AC-10:** For each checker rule added under AC-5 and AC-7, `pulse-check.py` has a canary that breaks the committed sample and shows the rule failing. [S2]

**AC-11:** A run whose previous state has no repository-level `first_seen` map writes the map with every repository, and marks no repository `new`. [model-inference]
  Given: a previous state written before this feature
  When: a run finds 40 repositories
  Then: all 40 have `new: false`, and the new state's map holds all 40

## Behavior / Examples

### Example 1: following a waiting item to its source (AC-1, AC-4)

The owner sees a Waiting on You item, "Sign off the import spec, 40 days", from repository `group/tools`. Its source is `docs/specs/import.md`, and the repository's `path` is `/abs/root/group/tools`. With D1 set to `file`, the source renders as a link to `file:///abs/root/group/tools/docs/specs/import.md`. The owner expands the `group/tools` card and sees the same item, its newest session log, and "snapshot: stale (2026-11-20)", each linked.

### Example 2: a new repository on its first week (AC-6, AC-8, AC-9)

The previous state records 40 repositories. This week the sweep finds 41. The 41st, `group/fresh`, gets `new: true` and `first_seen` equal to the window end. The dashboard shows its card with a "new" badge, the totals read "1 new", and the readout says "New this run: group/fresh". The next week's run finds the same 41, so `group/fresh` is no longer new.

### Example 3: the first run after upgrading (Requirement 10, D3)

The previous state has no repository-level map, because it was written before this feature. The run marks no repository new, writes the map with every repository, and the readout says that new-repository tracking started this run.

## Non-Functional Requirements

| Category | Requirement | Source |
|----------|-------------|--------|
| Offline | The dashboard still loads and links with no network access, as PP-01 requires | [S2] |
| Compatibility | PP-01 AC-21 (labels from data) and AC-22 (card count) still pass | [S2] |
| Size | The detail sections add no file contents to the page, only item text and paths | [model-inference] |
| Privacy | The output stays in the private run folder, and no link names a credential file | [S6] |

## Revisions

| Date | Author | Type | Description |
|------|--------|------|-------------|
| 2026-12-10 | claude (Opus 5.5) | added | Initial draft created |

## Sources & Evidence

- **[S1]** Effort request - the source named in `linked-effort` - class A
- **[S2]** PP-01 project pulse spec, Requirements 19 and 20 and AC-21, AC-22 and AC-24 - `docs/internal/release-plans/_unassigned/PP-01_project-pulse/spec.md` - class A
- **[S3]** Pulse data files: `pulse.json`, `pulse-facts.json` and `state.json` shapes and checker rules - `skills/plab-project-pulse/references/pulse-schema.md` - class A
- **[S4]** Dashboard renderer: `render_card` shows commits, tags, ahead/behind, dirty files and status source; list sources print through `esc()` as text - `skills/plab-project-pulse/scripts/render.py` - class A
- **[S5]** Dashboard template, with the existing filters and no links - `skills/plab-project-pulse/assets/dashboard.html` - class A
- **[S6]** Pulse skill workflow, including step 6 (readout) and the hand-off to `/plab-current-status` - `skills/plab-project-pulse/SKILL.md` - class A
- **[S7]** A maintainer-local week run of 2026-12-04: no active repository had a fresh snapshot, and the state file held entries for fewer than half the repositories the run found - observed by the author, not committed - class B

### Unverified Claims

- "The link scheme is a setting, so an owner without the maintainer's editor still gets working links." - appears in Requirements (2)
- "`build-pulse.py` records a boolean `source_exists` on every item when it joins the path ... The renderer reads that field and never touches the disk." - appears in Requirements (3), AC-2 and AC-5
- "Which log counts as newest is D2." - appears in Requirements (6)
- "The state file gains a repository-level `first_seen` map that records every repository a run finds." - appears in Requirements (8) and AC-7
- "A repository is `new` in a run when the previous state's repository-level `first_seen` map has no entry for it." - appears in Requirements (9) and AC-6
- "A run whose previous state has no repository-level map marks no repository new and seeds the map." - appears in Requirements (10) and AC-11
- "Every repository record in `pulse.json` carries the keys `newest_log`, `snapshot`, `first_seen` and `new`." - appears in AC-5
- "The dashboard shows a 'new' badge ..., a 'New only' filter ..., and a `new` count in the totals." - appears in Requirements (11) and AC-8
- "The readout lists each new repository by name, or says that there are none." - appears in Requirements (12) and AC-9
- "The detail sections add no file contents to the page." - appears in Non-Functional Requirements

### Credibility Classes (reminder)

- **A** - Authoritative (project docs, RFCs, formal specs)
- **B** - Credible secondary (maintainer blog, expert talk, well-cited issue)
- **C** - Community / informal (Stack Overflow, tutorials)

## Open Questions / Decisions

| ID | Title | Resolution | Status | Updated |
|----|-------|------------|--------|---------|
| D1 | Link scheme | (none) | Open | (none) |
| D2 | Newest log | (none) | Open | (none) |
| D3 | First run with this feature | (none) | Open | (none) |

### D1: Link scheme (Open)

**Summary.** Which URL scheme should a source link use?

**Context.** A `file:///` link opens in the browser, which shows Markdown as raw text. A `vscode://file/` link opens the file in VS Code at a line, but only where VS Code has registered its handler. The skill is public, so its default must work for an owner without VS Code.

**Desired outcome.** Every owner gets a link that opens, and the maintainer can get editor links.

**Options / approaches.**

* **Option A:** A settings key `link_scheme` with values `file` and `vscode`, defaulting to `file`. Costs one settings key.
* **Option B:** Always `file:///`. Simplest, but Markdown opens as raw text in the browser.
* **Option C:** Always `vscode://file/`. Best for the maintainer, but broken for owners without VS Code.

**Recommendation.** Option A. It keeps the public default safe and lets the maintainer set `vscode` in the local settings file.

---

> **Maintainer decision:** _(pending)_
>
> * **Status:** Open
> * **Choice:** (none)
> * **Reasoning:** (none)
> * **Decided by / date:** (none)

### D2: Newest log (Open)

**Summary.** Should a card's "newest session log" be the newest log in the focus window, or the newest log ever?

**Context.** `pulse-facts.json` carries `logs_in_window` only [S3]. A dormant repository therefore has no log in the window, which is exactly where the owner most needs to see where work stopped.

**Desired outcome.** A dormant repository's card points at the log where its work last stopped.

**Options / approaches.**

* **Option A:** The newest log ever. The facts script records the newest log path per repository even outside the window. It costs one more file listing per repository, which discovery already walks.
* **Option B:** The newest log in the window, else null. No new gathering, but dormant cards show "none".

**Recommendation.** Option A. The drilldown matters most for the dormant repositories that the window hides.

---

> **Maintainer decision:** _(pending)_
>
> * **Status:** Open
> * **Choice:** (none)
> * **Reasoning:** (none)
> * **Decided by / date:** (none)

### D3: First run with this feature (Open)

**Summary.** What should the first run after upgrading do about "new" repositories?

**Context.** No earlier state records repositories at the repository level, so every repository looks new on that run.

**Desired outcome.** The first run does not flood the dashboard with false "new" badges.

**Options / approaches.**

* **Option A:** Mark none new, seed the map, and say so in the readout. Requirement 10 is written this way.
* **Option B:** Seed the map from the existing carry-forward entries and mark the rest new. This shows real signal for some repositories, but it calls every old dormant repository new.

**Recommendation.** Option A. A false "new" badge on dozens of old repositories would teach the owner to ignore the badge.

---

> **Maintainer decision:** _(pending)_
>
> * **Status:** Open
> * **Choice:** (none)
> * **Reasoning:** (none)
> * **Decided by / date:** (none)
