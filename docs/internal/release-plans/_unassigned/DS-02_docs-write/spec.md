---
id: DS-02
title: "Docs write: create or expand one documentation page of one kind, with real examples and a cold reader"
type: spec
status: fulfilled
created: 2026-11-24
updated: 2026-12-16
linked-effort: "the maintainer's request in session on 2026-11-21 for skills that create, expand, curate and update documentation, and his request on 2026-11-24 for their initial specs, approach and questions"
linked-plan: implementation-plan.md
linked-release: null
linked-strategy-brief: docs/internal/ideas/2026-11-24_docs-skills-approach.md
ac-count: 16
source-count: 6
requires-human-review: true
spec-dependencies: [DS-01, DS-03]
target-release: v0.18.0
priority: P2
---

# Spec: docs write, one page of one kind

## Task Summary

**Status:** fulfilled. Built as `plab-docs-write` 1.0.0, released in v0.18.0: every phase of the plan is done, and all 16 criteria are met
**Last updated:** 2026-12-16 by claude (Opus 5.5), the tutorial, the three pages for every skill, and criteria AC-15 and AC-16 met
**Linked plan:** [implementation-plan.md](implementation-plan.md), eleven phases, built third, after DS-03 (docs refresh) and DS-01 (docs plan)
**Open questions:** 0. DS-01 D1 (packaging), which this spec inherits, was decided on 2026-12-14 as three skills; this one is `plab-docs-write`
**Revisions:** 9

### Acceptance Criteria Fulfillment

- [x] AC-1: A run takes either a plan file plus a gap id from it, or an explicit cell, kind and path, re-checks the gap's evidence before writing, and refuses with neither
- [x] AC-2: The run lists every page before writing, stops above five, and changes only those pages and their links, each of one kind
- [x] AC-3: Expanding a page keeps its kind; content of another kind goes to a listed, linked page, and never from another gap
- [x] AC-4: The checker rejects a page that mixes kinds, naming the offending headings
- [x] AC-5: Every command in the page was run with its exit status and expected result checked and its real output shown, or it is marked as not run with the reason; a failed command blocks the page
- [x] AC-6: Every path, flag and skill name the page cites exists in the repository
- [x] AC-7: The new page is reachable from the repository's discovery surface, or the run says why not
- [x] AC-8: The cold reader from the documentation standard runs on human-layer pages, follows the page's quick start as well as answering the five questions, and each gap it finds is fixed or recorded
- [x] AC-9: Pages are committed one by one on a non-default branch behind a credential and personal-data screen, and the run never pushes, merges or tags
- [x] AC-10: The checker proves every rule can fail against a committed sample, and CI runs it
- [x] AC-11: A sweep reports only the drift the run introduced, and the run edits no page outside its list
- [x] AC-12: The report drafts one CHANGELOG line per reader-facing page change, and the run never edits CHANGELOG.md
- [x] AC-13: An explanation page on the cold reader ships with the first release, linked from the documentation standard
- [x] AC-14: The skill ships a guide, a reference page and worked examples, and writes pages to the shared documentation guide and templates
- [x] AC-15: A tutorial takes a newcomer through all three docs skills on a sample repository, and works as written
- [x] AC-16: Every skill in this repository has the three pages, and the documentation guide names this repository's best page of each type

### Currently In Progress

Nothing. The results, and where the build differs from its steps, are in phases 9 to 11 of the plan.

---

## Purpose

The maintainer asked for skills that create and expand documentation [S1]. The docs plan (DS-01) finds what is missing; this spec defines the mode that fills one gap at a time. It writes to the standard `plab-ship` already holds, whose bar is "best in class, not adequate" and whose rule is that examples are real [S3], and it keeps Diátaxis's rule that one page does one job [S4]. The decision page recommended deciding on a writer only after a real plan run shows which gaps are worth filling [S6]; this spec is written now so that decision has something concrete to accept or reject.

## Scope

### In Scope

- Writing a new page, or expanding an existing one, for one cell and one kind.
- Agentic-layer pages, including `AGENTS.md` sections and skill reference files, which no outside skill covers [S2].
- Running every command the page shows.
- The cold reader for human-layer pages.

### Non-Goals

- Deciding what to write. That is DS-01 (docs plan), or the maintainer naming the cell, kind and path.
- Rewriting a page that is out of date. That is DS-03 (docs refresh).
- Specs, implementation plans, release plans and idea notes, which are not documentation here (DS-01 D8).
- Guide bundles in four formats, which `plab-guide` produces [S5].
- Merging, tagging or releasing, which `plab-ship` does [S5].

## Users / Actors

| Actor | Role | Interaction |
|---|---|---|
| Maintainer | Picks the gap and approves the page | Invokes `/plab-docs-write` with a gap id or an explicit target |
| Cold reader | A Sonnet subagent in a fresh context | Reads only the changed human-layer page and answers the standard's five questions |
| `plab-ship` | Downstream | Ships the branch the page was written on, filling its documentation block as usual |

## Requirements

### Input and output

1. A run has exactly one target: a gap id from a docs plan, or a cell, a kind and a path given explicitly [S2].
2. A run fills one target, which may need up to five pages, and each page is of one kind, because a page that does two jobs does neither well [S4].
3. Expanding a page never changes its kind. Content of another kind is written to its own page and linked [S4]. [model-inference]

### Quality

4. Examples are real: "an example that has not been run is a claim, not documentation" [S3].
5. Names are exact: every path, flag and skill name in the page exists, because a reader searches for the word they were given [S3].
6. A page nobody can find has not filled a Discover gap; each page is linked from a discovery surface, such as a docs index, the README or an `AGENTS.md` entry [S3].
7. The cold reader tests whether someone new can use the page, as the standard defines it [S3].
8. The repository's house rules hold: no hard-wrapped prose and no em-dashes or en-dashes [S5].

### Conduct

9. Work happens on a branch, and the main branch is protected; merging belongs to `plab-ship` and the merge check [S5].
10. The mode follows the checker pattern: a committed sample, a canary proven to fail, and a CI self-test [S5].

## Acceptance Criteria

AC-1: A run given a plan file and `--gap gap-NN` writes the page that gap names, but only after it re-reads the gap's evidence and confirms the gap's cell and proposed path still hold in the repository as it stands; a run given an explicit cell, kind and path writes that page; a run given neither, a bare gap id with no plan file, a gap id absent from the named plan, or a gap whose evidence no longer holds, writes nothing and says which input is missing or which check failed. A gap id is never resolved against "the newest plan". [S2]
  Given: two plan files that both contain `gap-01`, naming different pages
  When: the run is given the first plan file and `--gap gap-01`
  Then: it writes the first plan's page, and given `--gap gap-01` with no plan file it writes nothing

AC-2: Before writing anything, the run lists every page it will create or change for its one target, with each page's kind. If the list has more than five pages, the run writes nothing and proposes a split. After a run, the changed documentation files are exactly the listed pages plus the links AC-7 allows, and the checker classifies each listed page as a single kind. [S4] [model-inference]
  Given: a request whose content needs six pages
  When: the run starts
  Then: it lists the six pages, writes none, and proposes a split

AC-3: When a run expands an existing page, the page's kind before and after the run is the same; content of another kind goes to its own page in the listed set, linked from the expanded page. Extra pages come only from splitting the one target's content by kind, never from another gap. [S4] [model-inference]

AC-4: The checker fails a page whose headings carry two kinds, and its message names each heading and the kind it carries. [S4]
  Given: a how-to page to which a run has added a full flag table
  When: the checker runs on it
  Then: it fails, naming the flag table's heading as reference

AC-5: Every fenced command in the page is followed by one of two things. The first is the output the run captured from executing it in a throwaway copy, with the exit status, and a stated expected result that the output matched. The second is a line saying it was not run and why. A command that changes anything outside a throwaway folder, such as a push, a merge, a tag or a publish, is never run, and the page says so. A command that exits nonzero or whose output does not match its expected result is marked failed, and the page is not ready until the command is fixed or marked unverified with a reason. [S3] [model-inference]
  Given: a page whose quick start shows a command that exits 1
  When: the checker runs on it
  Then: it fails, naming the command and its exit status, and a page that shows `git push` with a not-run line passes

AC-6: The checker fails a page that cites a path, a command-line flag or a `plab-` skill name that does not exist in the repository at the branch's head. [S3]

AC-7: The run adds one link to the new page from a discovery surface named by the documentation map, or reports why no link is needed; a page that already had an inbound link needs none. [S3]

AC-8: For a human-layer page, the run sends only that page to a Sonnet cold reader with the standard's five questions and the instruction to follow the page's quick start as written, except where a step would change something outside a throwaway folder, which the reader names and does not run. The run's report lists every question the reader could not answer and every quick-start step that did not behave as written, each marked fixed on the branch or recorded as unfixed with a reason. [S3]

AC-9: A run on the default branch writes nothing and says to create a branch. On any other branch, each page is committed on its own after a screen passes. The screen holds a page that carries a credential shape `skills/plab-ship/scripts/screen-branch.py` detects, a `_local/` path, an email address outside a reserved example domain such as `example.com`, or a home-folder path such as `C:\Users\<name>`. A held page and any link to it stay uncommitted, and the report names the rule that held it. The run never runs `git push`, `git merge`, `gh pr merge` or `git tag`. [S5] [model-inference]
  Given: one of three listed pages quotes a real email address
  When: the run finishes
  Then: that page and its link are uncommitted, the report names the email rule, and the other two pages are committed

AC-10: The checker's self-test runs in CI against a committed sample page, and removing any one of its rules (single kind, real commands, existing names) makes its canary fail. [S5]

AC-11: After writing, the run compares the findings of `lib/docs-check.py` before and after its own commits and reports only the findings that are new, such as a link to a heading it renamed, a count it changed, or an index page the documentation map names that has no entry for a new page. It edits no page outside its listed set; the report offers those pages for a `/plab-docs-refresh` run. [S3] [model-inference]
  Given: a run that renames a heading another page links to
  When: the sweep runs
  Then: the report names the linking page and line, and that page is unchanged

AC-12: When a run adds a page outside `docs/internal/`, rewrites one, or corrects a false statement in one, its report drafts one `CHANGELOG.md` line under Added for a new page, Changed for a rewrite or Fixed for a correction. The run does not edit `CHANGELOG.md`. [S3] [model-inference]

AC-13: The skill's first release includes an explanation page about the cold reader, saying what it is, which pages get it and why, what it costs and how to read its report, and `skills/plab-ship/references/documentation-standard.md` links to it rather than restating it. [S3]

AC-14: `docs/skills/plab-docs-write/` holds `README.md`, `reference.md` and `examples.md`, and passes `scripts/skill-docs-check.py` (DS-03 AC-14, three documentation pages per skill). The skill writes each page from the outline for its kind in `references/documentation-templates.md`, and does not carry a second copy of the outlines. [S3] [model-inference]

AC-15: `docs/tutorials/document-a-repository.md` is a tutorial that takes a reader who has never used the docs skills through `/plab-docs-plan`, `/plab-docs-write` and `/plab-docs-refresh` on a small sample repository committed under `docs/tutorials/`. The page checker classifies it as a tutorial, and a Sonnet cold reader who follows it as written reaches the stated end, or each step that did not work is fixed before it ships. [S3, S4] [model-inference]

AC-16: The list of older skills in `scripts/skill-docs-check.py` is empty, so that every skill in this repository has the three pages, and `references/documentation-guide.md` names one page in this repository for each of the eight types as its example. Each named page passes the page checker's one-kind rule, and a test fails when a named page is missing. [S3] [model-inference]

## Behavior / Examples

### Example 1: filling a gap from the plan (AC-1, AC-7)

The plan's `gap-01` asks for an explanation page at `docs/internal/architecture.md`. The write mode reads the gap, gathers its facts from the repository, writes the page as an explanation (what the plugin is made of and why), adds a link to it from `AGENTS.md`'s Build and validate section, and runs the checker. It does not run the cold reader, because the page is technical-layer.

### Example 2: refusing to mix (AC-3, AC-4)

The maintainer asks to expand a skill's how-to page with every flag. The mode writes the flags to the skill's reference page instead, and adds one line to the how-to page linking there. The how-to page stays a how-to page.

## Non-Functional Requirements

| Category | Requirement | Source |
|---|---|---|
| Safety | A command the page shows that would change anything outside a throwaway folder is not run; the page says so | [S3] |
| Cost | The cold reader runs on Sonnet with an explicit model, never inheriting the session model | [S5] |

## Revisions

| Date | Author | Type | Description |
|---|---|---|---|
| 2026-11-24 | claude (Opus 5.5) | added | Initial draft created |
| 2026-11-25 | claude (Opus 5.5) | added | D3 (how an expansion that needs a second page is handled), from the Codex adversarial review of 2026-11-25; no acceptance criterion changed |
| 2026-12-12 | claude (Sonnet 5.5) | revised | Three acceptance criteria tightened after the maintainer approved decision card CODEX-FIXES, option A, on 2026-12-12, from Codex review findings F1 and F3 (the finding ids are in `docs/internal/ideas/2026-11-25_docs-skills-codex-review.md`). The source citations are unchanged, and AC-5 gains `[model-inference]` because the rule that a push, merge, tag or publish is never run is this spec's reading of the standard. **AC-1 old text:** "A run given `--gap gap-NN` writes the page that gap names; a run given an explicit cell, kind and path writes that page; a run given neither, or a gap id absent from the newest plan, writes nothing and says which input is missing." Reason: a bare id resolved against the newest plan can name a different page than the one the maintainer picked, because DS-01 AC-5 only keeps ids unique within one plan. **AC-5 old text:** "Every fenced command in the page is followed by output the run captured from executing it, or by a line saying it was not run and why, such as that it changes something outside a throwaway folder." Reason: captured output with no exit status or expected result passes when the command failed, and the old wording did not say which commands are never run. **AC-8 old text:** "For a human-layer page, the run sends only that page to a Sonnet cold reader with the standard's five questions, and the run's report lists every question the reader could not answer, each marked fixed on the branch or recorded as unfixed with a reason." Reason: the standard's cold reader also follows the quick start and reports each step that did not behave as written, which the old text left out. No criterion was added, so `ac-count` stays 10 |
| 2026-12-12 | claude (Opus 5.5) | added | D1 gains option D (commit automatically behind a personal-data screen), and D3 gains options E and F (any number of pages of one request, and a sweep after writing), from the maintainer's answers in the walk of 2026-12-12. No criterion changed |
| 2026-12-14 | claude (Opus 5.5) | revised | Criteria owed by D1, D2 and D3 and by DS-01 D1 and D6, written before the implementation plan as its template requires. **AC-2 old text:** "AC-2: After a run, exactly one documentation file is new or changed, apart from the one link AC-7 allows, and the checker classifies it as a single kind. [S4]" Reason: D3 option F allows up to five pages of one target, listed before the first write. **AC-3 old text:** "AC-3: When a run expands an existing page, the page's kind before and after the run is the same; any content of another kind appears in a separate page that the expanded page links to. [S4] [model-inference]" Reason: the extra pages must come from the one target, never another gap. **AC-9 old text:** "AC-9: A run on the default branch writes nothing and says to create a branch; a run on any other branch never runs `git merge`, `gh pr merge` or `git push` to the default branch. [S5]" Reason: D1 option D commits each page behind a screen. **Requirement 2 old text:** "2. A run writes or expands one page, and that page is of one kind, because a page that does two jobs does neither well [S4]." **AC-11 added** for D3 option F's report-only sweep, **AC-12** for DS-01 D6 option E's drafted changelog line, and **AC-13** for D2's explanation page. `spec-dependencies` gains DS-03, whose check script the sweep runs. `ac-count` goes from 10 to 13 |
| 2026-12-15 | claude (Opus 5.5) | added | A Non-Goals line for DS-01 D8 (planning files are not documentation). No criterion changed |
| 2026-12-15 | claude (Opus 5.5) | revised | Committed, with no question open. **AC-14, AC-15 and AC-16 added**, so `ac-count` goes from 13 to 16. Reason: the maintainer asked on 2026-12-15: "Create properly robust documentation, references, and examples for each skill... Ideally this repo will also leverage / embody the best in class example. Also create a reference documentation about the types, structure, best practices, etc". The new reference is `references/documentation-guide.md`, with `references/documentation-templates.md` |
| 2026-12-16 | claude (Opus 5.5) | revised | AC-1 to AC-14 marked met, with the skill built. No criterion changed. The plan records where the build differs from its steps |
| 2026-12-16 | claude (Opus 5.5) | revised | AC-15 and AC-16 marked met. No criterion changed. AC-16 says that the list of older skills is empty; the list was deleted, which has the same effect |

## Sources & Evidence

- **[S1]** The maintainer's request in session on 2026-11-21: "a couple skills for creating, expanding, curating, and updating docs" - private session transcript, summarized in [S2] - class A
- **[S2]** Approach and open questions for the docs skills - `docs/internal/ideas/2026-11-24_docs-skills-approach.md` - class A
- **[S3]** The documentation standard: twelve cells, "What good looks like", and the cold reader - `skills/plab-ship/references/documentation-standard.md` - class A
- **[S4]** Diátaxis, the four kinds of documentation and the one-page-one-job rule - https://diataxis.fr/ - class A
- **[S5]** The repository's conventions, engineering discipline and skill list - `AGENTS.md` - class A
- **[S6]** The Toolchain Decision Sitting page of 2026-11-22, item DOC-2 (a skill that writes the documents), recommending a writer only for gaps a real run shows - the maintainer's private decision page, summarized in [S2] - class B

### Unverified Claims

- "Content of another kind is written to its own page and linked" - appears in Requirements and AC-3, as a reading of Diátaxis's one-page-one-job rule

## Open Questions / Decisions

| ID | Title | Resolution | Status | Updated |
|----|-------|------------|--------|---------|
| D1 | Whether the write mode commits | Option D | Decided | 2026-12-12 |
| D2 | Which pages get the cold reader | Option B | Decided | 2026-12-12 |
| D3 | How an expansion that needs a second page is handled | Option F | Decided | 2026-12-12 |

### D1: Whether the write mode commits (Decided)

**Summary.** The mode can leave its page in the working tree, commit it, or open a pull request.

**Context.** `plab-ship` carries finished branches over the line, so the write mode need not [S5]. Leaving changes uncommitted is safest but makes a series of pages harder to review one at a time.

**Desired outcome.** Each page lands as a reviewable unit, and nothing reaches the default branch without the merge check.

**Options / approaches.**

* **Option A:** write to the working tree on a branch, and commit only on the maintainer's yes. Never push or open a pull request.
* **Option B:** commit each page on the branch automatically, with a conventional message; never push.
* **Option C:** commit, push and open a pull request, leaving the merge to `plab-ship`.
* **Option D (added 2026-12-12):** option B, plus a screen before each commit. The screen holds a page that carries a credential, which `plab-ship`'s `scripts/screen-branch.py` already detects, a `_local/` path, an email address, or a home-folder path such as `C:\Users\<name>`. A held page stays uncommitted, any link to it is held with it, and the report says why.

**Recommendation.** Option A for the first version. It matches how the maintainer reviews today, and option B is a small change once the pages prove trustworthy.

---

> **Maintainer decision:** Decided 2026-12-12 by jprisant
>
> * **Status:** Decided
> * **Choice:** Option D
> * **Reasoning:** In the maintainer's words, first "b, but it should be conscious of pii", then "b+" for the option that adds the screen. `plab-ship`'s screen catches credentials and tracked `_local/` files but not personal data, which a page written from session context can carry.
> * **Follow-up:** Build the screen by reusing `plab-ship`'s `scripts/screen-branch.py` and adding email addresses and home-folder paths. Rewrite AC-9 for automatic commits behind the screen, in the spec revision that accompanies the implementation plan.
> * **Decided by / date:** jprisant / 2026-12-12

### D2: Which pages get the cold reader (Decided)

**Summary.** The cold reader costs one Sonnet agent per page; it could run on every human page or only some.

**Context.** The standard runs the cold reader for a feature or a behaviour change [S3]. Its five questions (what is it for, when not to use it, what do I run first, what should I see, what do I do when it fails) fit Discover and Use pages best.

**Desired outcome.** Every page a newcomer depends on is cold-read, and no agent runs on a page its questions do not fit.

**Options / approaches.**

* **Option A:** every human-layer page.
* **Option B:** human-layer Discover and Use pages always; Understand and Trust pages only on request.
* **Option C:** only on request.

**Recommendation.** Option B. The five questions are a quick start's test, and an explanation page cannot answer "what do I run first".

---

> **Maintainer decision:** Decided 2026-12-12 by jprisant
>
> * **Status:** Decided
> * **Choice:** Option B
> * **Reasoning:** In the maintainer's words: "b, I love this. Make sure there is great documentation about this".
> * **Follow-up:** Write an explanation page on the cold reader with the skill's first release: what it is, which pages get it and why, what it costs, and how to read its report. Link it from `skills/plab-ship/references/documentation-standard.md` rather than repeating the standard.
> * **Decided by / date:** jprisant / 2026-12-12

### D3: How an expansion that needs a second page is handled (Decided)

**Summary.** AC-2 allows one changed page plus one link, but AC-3 sends content of another kind to a separate page, which makes two changed pages.

**Context.** The Codex adversarial review of 2026-11-25 (F6 in `docs/internal/ideas/2026-11-25_docs-skills-codex-review.md`) found the conflict. A request such as "add the new flags and a how-to for them" carries content of two kinds. Example 2 avoids the conflict only by leaving the how-to page unexpanded.

**Desired outcome.** Each run stays small enough to review, and a request with two kinds of content is not left half done.

**Options / approaches.**

* **Option A:** a split is one run that may change exactly two pages, the expanded page and the page of the other kind, plus their links. The report names both pages.
* **Option B:** a split is two runs. The first run writes its own kind and records the other kind as a follow-up gap.
* **Option C:** the run refuses a request that carries two kinds, and says how to split it.
* **Option E (added 2026-12-12):** a run changes as many pages as its one request needs, each page of one kind. Above five pages, the run stops and proposes a split. The report names every page. (The letters E and F match the walk of 2026-12-12, which did not use D.)
* **Option F (added 2026-12-12):** option E, made exact, plus a sweep after writing. A run still has one target, as AC-1 says, and extra pages come only from splitting that request's content by kind, never from other gaps. Before writing anything, the run lists every page it will create or change, with each page's kind; above five, it stops before the first write, so a set is never half written. After writing, the run compares the refresh mode's script checks before and after, and reports only the findings it introduced: links or anchors to headings it moved or renamed, counts and paths that changed, and index pages the documentation map names that may need an entry. Those pages are offered as a follow-up batch and are never edited by the write run. Disagreement in meaning between two pages stays with the refresh mode's judge.

**Recommendation.** Option A. The two pages belong to one request and are reviewed together, and the checker still holds each page to one kind.

---

> **Maintainer decision:** Decided 2026-12-12 by jprisant
>
> * **Status:** Decided
> * **Choice:** Option F
> * **Reasoning:** In the maintainer's words, first "a, but why only 2 pages? What if more are needed? What about related pages that might need to be updated?", then "f use advisor to further solidify this". Option F as written carries that review's refinements: one target per run, the full page list before the first write, a sweep that reports only what the run introduced, and no edit to a related page by the write run. A related page the sweep reports is fixed by a refresh run, under DS-03 D2, so the two modes never disagree about what may change without asking.
> * **Follow-up:** Rewrite AC-2 and AC-3 for a run of up to five pages, in the spec revision that accompanies the implementation plan. The write mode now depends on the refresh mode's check script, so build that script before the write mode, which reverses the order these specs were written in.
> * **Decided by / date:** jprisant / 2026-12-12
