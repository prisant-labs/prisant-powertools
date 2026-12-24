---
id: H-07
title: Close a private file when it is promoted into a tracked one
type: spec
status: draft
created: 2026-12-22
updated: 2026-12-24
linked-effort: "the maintainer's question and ruling of 2026-12-22 about promoting private notes, given in a working session and not recorded in a tracked file"
linked-plan: null
linked-release: null
ac-count: 9
source-count: 12
requires-human-review: true
target-release: null
priority: P3
---

# Spec: Close a private file when it is promoted into a tracked one

## Task Summary

**Status:** draft
**Last updated:** 2026-12-24 by claude, recording the maintainer's answers to D1 and D2
**Linked plan:** not yet planned
**Open questions:** none. D1 and D2 are decided (see Open Questions / Decisions)
**Revisions:** 2

### Acceptance Criteria Fulfillment

- [ ] AC-1: `plab-spec` marks a private source `promoted` and moves it into the archive
- [ ] AC-2: The move is recorded as one row in `_local/archive/MOVES.md`
- [ ] AC-3: The source's one backlog row is marked `promoted`
- [ ] AC-4: A run that writes no spec closes nothing
- [ ] AC-5: An ineligible source is left unchanged
- [ ] AC-6: An occupied archive path is never overwritten
- [ ] AC-7: The wrap facts list each private file that was left open
- [ ] AC-8: The wrap changes no file that it lists
- [ ] AC-9: The planning artifact model states which copy is current and when to promote

### Currently In Progress

None. This spec was written on 2026-12-22, and the build waits for its own go-ahead.

---

## Purpose

The maintainer asked: "how do I properly promote something from _local and tracked docs/internal/ without having to constantly resolve what is current and correct and not duplicated?" [S1]. The maintainer then chose to build the answer into the tools: `plab-spec` closes its source, and `plab-wrap-session` lists any promoted file left open [S1]. The rule is that promoting closes the old file and never copies it [S1].

A first run by hand on 2026-12-22 showed the gap [S2]. Two private briefs still said `status: draft`, although their specs, UA-01 (usage audit) and PP-01 (project pulse), had shipped on 2026-10-30 [S2, S12].

## Scope

### In Scope

1. `plab-spec` closes a private source in the same run that writes the spec.
2. `plab-wrap-session` reports private files that were left open.
3. A short written rule in `docs/internal/planning-artifact-model.md`.
4. The user documents, version numbers, `HISTORY.md` rows and CHANGELOG entry for the two changed skills.

### Non-Goals

1. **Decision records.** Nothing here promotes a decision into `docs/internal/decisions/` [S1].
2. **GitHub Issues.** Nothing here syncs with GitHub. ADR 0002 (repository authority) settles that [S1, S3].
3. **Reorganizing `_local/`.** Only the one closed file moves [S1].
4. **Continuous sync.** After promotion there is one current copy, so there is nothing to keep in step [S1].
5. **Old links.** Links to a moved file's old path are not rewritten. About ten other private notes link to the two files closed by hand, and the MOVES table translates those paths [S2].
6. **Later moves of the tracked spec.** A promotion that moves the spec into a release folder updates neither `promoted-to` nor the MOVES row [model-inference].
7. **Other ways of promoting.** A file promoted by hand, or by another skill, is not closed automatically [model-inference].

## Users / Actors

| Actor | Role | Interaction |
|---|---|---|
| Maintainer | Owns the private notes and the tracked documents | Reads what was closed, and what was left open |
| Running agent (Claude Code or Codex) | Runs `plab-spec` and `plab-wrap-session` | Closes the source, or reports why it did not |
| A later reader of a private note | Follows an old path | Looks the path up in `_local/archive/MOVES.md` |

## Requirements

### Which source is closed

1. `plab-spec` takes a source through `--from-brief <path>`, which seeds criteria and scope from a brief. It also takes one through `--effort <id-or-path>`, which is required and can resolve to a brief file [S4]. Both are sources for this feature, and each is judged separately [model-inference].
2. A source is eligible when it is a file that git does not track, and it sits under the `_local/` folder of the main checkout [S1, model-inference]. A linked worktree has no `_local/` of its own for this purpose, which matches how session logs already resolve [S5].
3. Three things under `_local/` are never closed: the backlog file `_local/ideas/backlog.md`, anything under `_local/archive/`, and anything under `_local/_session-logs/` [model-inference]. The first two are records that this feature writes, and the third is a store with its own rules.
4. A source outside `_local/` is left alone. This includes `_output/`, which is where `plab-strategy-brief` writes by default [S6]. See D1 (sources in `_output/`).

### When and how it is closed

5. The source is closed only after the spec file exists at its output path [S1]. That path must be outside `_local/` and not ignored by git, because a spec that git ignores is not a tracked copy [model-inference]. The skill leaves the spec uncommitted, so "tracked path" here means a path that git will accept [S4].
6. Closing sets `status: promoted` and `promoted-to: <spec path from the repository root>` in the source's frontmatter [S1]. A source with no frontmatter gains a block that holds those two fields [model-inference].
7. Closing then moves the file to `_local/archive/` at the same relative path, so `_local/ideas/x.md` becomes `_local/archive/ideas/x.md` [S1, S2].
8. Closing adds one row to `_local/archive/MOVES.md` with the old path, the new path, the replacing path and the date [S1, S2]. A missing archive folder or MOVES file is created [model-inference].
9. When exactly one row of `_local/ideas/backlog.md` names the old path, closing marks that row `promoted` with the spec path [S1, model-inference]. With no such row, or several, the backlog is unchanged and the run says so [model-inference].
10. `--revise` closes its source in the same way, after the revision is written. `--dry-run` closes nothing and names what a real run would close [S1, model-inference].
11. Closing never deletes a file and never changes a tracked source [S1]. The run ends by naming each source it closed or left, with the reason [model-inference].
12. When the archive path already holds a file, closing overwrites nothing. The source is marked `promoted` and stays where it was, with no MOVES row, so the wrap lists it. The run names both paths [model-inference].
13. The tracked spec keeps describing a private source in words, and never cites its private path or its archive path [S7].

### What the wrap reports

14. The wrap facts from `derive-log-facts.py` list each Markdown file under `_local/`, outside `_local/archive/`, that is marked `status: promoted` or whose `promoted-to` target does not exist [S1]. The target is resolved from the root of the project being wrapped [model-inference].
15. The hygiene sweep reports that list in deep and final modes. It raises no proposal to move a file, and it runs no automatic action on one [S1, S8].
16. CI cannot run this check, because `_local/` is gitignored and never reaches it [S9]. The wrap is the only place the check can live.

### The written rule

17. `docs/internal/planning-artifact-model.md` gains a short section that states which copy is current: tracked beats private, code beats a spec, and anything in the archive is history [S1].
18. The same section states when to promote: tracked work needs to cite the file, it limits future work, or someone without the maintainer's PC needs it [S1].
19. That document already says a strategy brief is "Discarded once committed", and nothing enforces it [S10]. The section says that `plab-spec` now closes a private brief it promotes, and that every other route is still by hand [model-inference].

### Records for the two changed skills

20. `plab-spec` and `plab-wrap-session` each bump their version and add a `HISTORY.md` row. Their user documents describe the new behaviour, and the CHANGELOG records it [S11].

## Acceptance Criteria

**AC-1:** After `plab-spec` writes a spec from an eligible source, the source is closed: it is at its archive path, marked `promoted`, and no longer at its old path. [S1, S2]

**AC-2:** After the same run, `_local/archive/MOVES.md` has exactly one new row holding the old path, the new path, the spec path and the run's date. [S1, S2]

**AC-3:** When exactly one row of `_local/ideas/backlog.md` named the old path, that row reads `promoted` with the spec path, and every other row is byte-identical. [S1, model-inference]

**AC-4:** A run that writes no spec, including `--dry-run` and a run stopped by a failed quality gate, leaves every file under `_local/` byte-identical. [S1]

**AC-5:** A source that is tracked, outside `_local/`, or one of the three exclusions in Requirement 3 is byte-identical after the run, and is at the same path. [S1, model-inference]

**AC-6:** When the archive path already holds a file, that file is byte-identical after the run. [model-inference]

**AC-7:** The wrap facts list every file that Requirement 14 describes, and no file under `_local/archive/`. [S1]
  Given (the worktree case is model-inference, after [S5]): a linked worktree whose main checkout holds one `_local/` note marked `promoted`
  When: the facts script runs in the worktree
  Then: the output names that note

**AC-8:** A wrap that finds such a file leaves it byte-identical and at the same path. [S1]

**AC-9:** `docs/internal/planning-artifact-model.md` has one section that states the three rules of Requirement 17, the three reasons of Requirement 18, and the limit in Requirement 19. [S1, S10]

## Behavior / Examples

### Example 1: A private brief becomes a spec

The maintainer runs `plab-spec` with `--from-brief` pointing at a note in `_local/ideas/`. The skill writes the spec, sets the note's two fields, moves the note to `_local/archive/ideas/`, and adds the MOVES row. It ends by naming the old path, the new path and the spec.

### Example 2: The source is outside `_local/`

The maintainer seeds a spec from a brief in `_output/plab-strategy-brief/`. The skill writes the spec, leaves the brief as it was, and says that the brief is outside `_local/`.

### Example 3: A repository with no `_local/`

No source can be eligible, so `plab-spec` behaves as it does today and creates no `_local/` folder. The wrap facts report an empty list.

### Example 4: A second spec from the same brief

The first run moved the brief into the archive. The second run is given the archive path, reads the brief, and leaves it and its `promoted-to` value unchanged.

## Non-Functional Requirements

| Category | Requirement | Source |
|---|---|---|
| Privacy | No private path or private content beyond the spec's own text reaches a tracked file. | [S7] |
| Testability | `plab-spec` is instructions with no script, so AC-1 to AC-6 are checked against real runs in a throwaway repository. | [S4] |
| Cost | The wrap gets the list from its existing facts run, with no extra tool call. | [S8] |

## Revisions

| Date | Author | Type | Description |
|------|--------|------|-------------|
| 2026-12-22 | claude | added | Initial spec, written on the maintainer's ruling of 2026-12-22. |
| 2026-12-24 | claude | changed | D1 and D2 decided: option A for both, by the maintainer's answer. No requirement or criterion changes. |

## Sources & Evidence

- **[S1]** The maintainer's question and ruling of 2026-12-22, including the close-do-not-copy rule, the steps, the exclusions and the two written rules. Given in a working session. Maintainer-local. Class A.
- **[S2]** The first hand run of 2026-12-22, which closed two shipped briefs with these steps. Its record is private and gitignored. Class A.
- **[S3]** `docs/internal/decisions/0002-repository-is-authoritative.md`, ADR 0002 (repository authority). Class A.
- **[S4]** `skills/plab-spec/SKILL.md`, the Input Contract, Output Contract and Phases 1 and 2. Class A.
- **[S5]** `lib/session-logs.py`, `store_root`, which sends a linked worktree to the main checkout's store. Class A.
- **[S6]** `skills/plab-strategy-brief/SKILL.md`, the default output path under `_output/`. Class A.
- **[S7]** `skills/plab-spec/references/frontmatter-schema.md`, the `linked-effort` rule that a tracked file never names a gitignored path. Class A.
- **[S8]** `skills/plab-wrap-session/scripts/derive-log-facts.py` and `skills/plab-wrap-session/references/hygiene-sweep.md`. Neither reads the status of a private file today. Class A.
- **[S9]** `.gitignore`, which ignores `_local/`. Class A.
- **[S10]** `docs/internal/planning-artifact-model.md`, section 1, the strategy brief's lifespan. Class A.
- **[S11]** `scripts/skill-drift-check.py`, which requires a changed skill to bump its version and record it. Class A.
- **[S12]** `CHANGELOG.md`, the 0.11.0 release of 2026-10-30, which added the usage audit and the project pulse. Class A.

### Unverified Claims

Each item below is this spec's own reading, marked `[model-inference]` above.

- "Both are sources for this feature, and each is judged separately" (Requirement 1).
- The definition of an eligible source, and the use of the main checkout's `_local/` (Requirement 2).
- The three exclusions (Requirement 3, AC-5).
- The spec path must be outside `_local/` and not ignored by git (Requirement 5).
- A source without frontmatter gains a block, and missing archive files are created (Requirements 6 and 8).
- The one-row rule for the backlog (Requirement 9, AC-3).
- The `--revise` and `--dry-run` behaviour, and the closing report (Requirements 10 and 11).
- The `promoted-to` target is resolved from the project being wrapped (Requirement 14).
- The wrap facts read the main checkout's `_local/` from a linked worktree (AC-7).
- The rule states that other routes are still by hand (Requirement 19).
- An occupied archive path overwrites nothing and leaves the source marked and in place (Requirement 12, AC-6).
- Later spec moves and other promotion routes are out of scope (Non-Goals 6 and 7).

## Open Questions / Decisions

| ID | Title | Resolution | Status | Updated |
|----|-------|------------|--------|---------|
| D1 | Whether a brief in `_output/` is closed too | A: close only sources under `_local/` | Decided | 2026-12-24 |
| D2 | What happens to a source file that holds more than the promoted item | A: close every eligible source | Decided | 2026-12-24 |

### D1: Whether a brief in `_output/` is closed too (Decided)

**Summary.** `plab-strategy-brief` writes to `_output/` by default, which is gitignored but is not `_local/` [S6].

**Context.** The ruling names `_local/` as the private side [S1]. A brief left in `_output/` can keep looking current after its spec ships, and the wrap check does not read that folder.

**Desired outcome.** A promoted brief does not pass for current, and the rule stays easy to remember.

**Options / approaches.**

* **Option A:** Close only sources under `_local/`. It is one rule for one folder, but a default strategy brief stays open.
* **Option B:** Also close a brief in `_output/`, moving it under `_local/archive/_output/`. It covers the default path, but it moves generated files between two ignored trees.

**Recommendation.** Option A. It matches the ruling as given, and the run says plainly that the brief was left.

---

> **Maintainer decision:** Decided 2026-12-24 by jprisant
>
> * **Status:** Decided
> * **Choice:** Option A. Close only sources under `_local/`.
> * **Reasoning:** The maintainer's words were "I approve the recommendation". The accepted cost is that a strategy brief in `_output/`, its default location, stays open after promotion.
> * **Follow-up:** None needed. Requirement 4 already says this.
> * **Decided by / date:** jprisant / 2026-12-24

### D2: What happens to a source file that holds more than the promoted item (Decided)

**Summary.** A source can be a shared list, or a brief that will seed a second spec, and closing moves the whole file.

**Context.** Requirement 3 protects only three places. Any other private file that is passed as a source is moved.

**Desired outcome.** Open material does not drop out of sight, and a normal promotion needs no extra step.

**Options / approaches.**

* **Option A:** Close every eligible source. The MOVES row makes a wrong move easy to undo, but the maintainer has to notice it.
* **Option B:** Add a `--keep-source` flag that skips closing. The maintainer must remember it, and the file then stays open with no mark.
* **Option C:** The skill asks before closing when the file appears to hold other open items. It protects shared files, but the test is a judgment.

**Recommendation.** Option A. It is the ruling as given, and the closing report names the move at the moment it happens.

---

> **Maintainer decision:** Decided 2026-12-24 by jprisant
>
> * **Status:** Decided
> * **Choice:** Option A. Close every eligible source.
> * **Reasoning:** The maintainer's words were "I approve the recommendation". The accepted cost is that a shared private file given as the source, including one given through the required `--effort` option, is archived whole. The wrap does not list archived files, so the closing report is where a wrong move shows.
> * **Follow-up:** The implementation plan considers whether other shared private files, such as a to-do list or a walk record, join the exclusions in Requirement 3.
> * **Decided by / date:** jprisant / 2026-12-24
