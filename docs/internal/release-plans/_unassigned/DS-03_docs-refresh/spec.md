---
id: DS-03
title: "Docs refresh: find the documentation that is no longer true, and propose each fix"
type: spec
status: fulfilled
created: 2026-11-24
updated: 2026-12-16
linked-effort: "the maintainer's request in session on 2026-11-21 for skills that create, expand, curate and update documentation, and his request on 2026-11-24 for their initial specs, approach and questions"
linked-plan: implementation-plan.md
linked-release: null
linked-strategy-brief: docs/internal/ideas/2026-11-24_docs-skills-approach.md
ac-count: 14
source-count: 6
requires-human-review: true
spec-dependencies: [DS-01]
target-release: v0.18.0
priority: P2
---

# Spec: docs refresh, finding documentation that is no longer true

## Task Summary

**Status:** fulfilled. Built as `plab-docs-refresh` 1.0.0, released in v0.18.0; the evidence is under Phase 9 of the plan
**Last updated:** 2026-12-15 by claude (Opus 5.5), all fourteen criteria shown
**Linked plan:** [implementation-plan.md](implementation-plan.md), nine phases, built first, because the other two docs skills use its scripts
**Open questions:** 0. DS-01 D1 (packaging), which this spec inherits, was decided on 2026-12-14 as three skills; this one is `plab-docs-refresh`
**Revisions:** 9

### Acceptance Criteria Fulfillment

- [x] AC-1: Every path a document asserts as a current fact that does not exist is reported, and a path inside a fenced example or an example sentence is not
- [x] AC-2: Every flag or skill name a document asserts as a current fact that the code does not define is reported, and an example is not
- [x] AC-3: Every count a document states about the present that disagrees with the repository is reported, and a dated historical count is not
- [x] AC-4: A tracked document that cites a gitignored file is reported
- [x] AC-5: A document that promises something about itself and does not deliver it is reported, marked as judged by a model
- [x] AC-6: Every finding names its file and line, the claim, the evidence it is false, and a proposed fix
- [x] AC-7: A finding a deterministic gate should have caught is reported as a gate gap, not only as a document fix
- [x] AC-8: The mechanical checks cover every mapped document on every run; the judge covers documents changed since the latest tag, or all with --all
- [x] AC-9: Only script-found, repository-computed fixes whose target still matches are applied without asking, on a branch; everything else is asked
- [x] AC-10: The checker proves every rule can fail against a committed sample, and CI runs it
- [x] AC-11: Ship, wrap and a Gate step run the check script read-only, and the Gate fails only when the script is broken or an agent document is over its size limit
- [x] AC-12: Each always-loaded agent document has a fixed, committed size limit, and the Gate fails a pull request that takes one over it
- [x] AC-13: The report drafts a Fixed line for each reader-facing correction, and the run never edits CHANGELOG.md
- [x] AC-14: The skill ships a guide, a reference page and worked examples, and the Gate holds every newer skill to the same three pages

### Currently In Progress

None. Every decision is made and the criteria they changed were rewritten on 2026-12-14. This skill is built first, because the write skill's sweep, `plab-ship`, `plab-wrap-session` and the Gate all run its check script. Phases 1 to 4 of the implementation plan are merged, and Phase 5 is next.

---

## Purpose

The maintainer asked for skills that curate and update documentation, not only create it [S1]. No outside skill found on 2026-11-21 keeps documents current [S2], and in this repository a stale document is caught only when a wrap's hygiene sweep or an audit happens to touch it [S3]. The documentation standard says "a stale sentence does more harm than a missing one" [S4]. This spec defines a mode that finds what is no longer true across the repository, between releases, mostly with scripts.

## Scope

### In Scope

- Claims a script can check: cited paths, flags, skill names, stated counts, and citations of gitignored files from tracked files.
- Claims a model must judge, kept separate and marked: a file's promises about itself, and tense contradictions inside an unreleased section [S3].
- A proposed fix for every finding, and a report of gate gaps.

### Non-Goals

- Version parity between documents and manifests, which the deterministic gates own [S3].
- Finding missing documents. That is DS-01 (docs plan).
- Writing new pages. That is DS-02 (docs write).
- Specs, implementation plans, release plans and idea notes, which record intent and are supposed to age (DS-01 D8).
- Prose style, spelling and grammar [S3].

## Users / Actors

| Actor | Role | Interaction |
|---|---|---|
| Maintainer | Accepts or rejects each asked fix | Invokes `/plab-docs-refresh`, between releases or before one |
| Facts script | Deterministic checker | Runs every mechanical check and reports findings with evidence |
| Judge agent | Model reading for what scripts cannot check | Reports self-promises and tense contradictions, each marked as judged |

## Requirements

### What is checked

1. A cited path that does not resolve is the most common stale claim, and a tracked file citing a gitignored one is "unresolvable by construction" [S3].
2. Commands, flags and names in documents are tested against the current tree [S3].
3. A file's promise about itself, such as "this list is generated" for a hand-maintained list, is among "the highest-yield staleness findings", because the file states its own contract [S3].
4. Counts stated in prose, such as the number of skills, are checked against the repository. [model-inference]

### How findings are made

5. Mechanical checks run as a script with no model, and model judgments are reported apart from them and marked, so a reader knows which findings are proven [S5].
6. If the refresh keeps finding drift a deterministic gate missed, the gate is fixed rather than the refresh widened [S3].

### Conduct

7. The refresh changes nothing its report does not list. It applies a fix without asking only under the objective rule of D2, asks about every other finding with a suggested patch and its confidence, and lands its work on a branch through the merge check [S5].
8. The mode follows the checker pattern: a committed sample, a canary proven to fail, and a CI self-test [S5].

## Acceptance Criteria

AC-1: Given a document that asserts, in running prose or a link, `skills/plab-x/missing.md` as a current file, which does not exist, the refresh reports that file and line with the finding "path does not exist". A path inside a fenced code block, or in a sentence that marks it as an example, a placeholder or a deliberately missing path, is not reported; a mention the checker cannot classify is reported as `unverified`, never as false. Relative paths resolve against the citing document's own folder and then the repository root. [S3] [model-inference]
  Given: a document with the asserted missing path and, elsewhere, the same path inside a fenced example
  When: the refresh runs
  Then: it reports the asserted one only

AC-2: Given a document that asserts `--no-such-flag` as a current flag of a skill whose scripts and `argument-hint` define no such flag, or names a `plab-` skill with no `skills/<name>/` folder as an existing skill, the refresh reports it. A flag is checked against the skill the sentence names, and a flag shown in a fenced example or marked as invalid is not reported; an ambiguous mention is reported as `unverified`. [S3] [model-inference]
  Given: a document that shows `--no-such-flag` in a sentence saying the flag does not exist
  When: the refresh runs
  Then: it reports nothing for that sentence

AC-3: Given a document stating "Fifteen general-purpose agent skills" as the present count in a repository with sixteen `skills/*/SKILL.md` files, the refresh reports the count, the stated number and the real number. A count tied to a dated release or a CHANGELOG section is history and is left unchanged, and a count with no stated scope is reported as `unverified`. [model-inference]
  Given: a CHANGELOG section for a past release stating "fifteen skills", in a repository that now has sixteen
  When: the refresh runs
  Then: it reports nothing for that section

AC-4: A tracked document that cites a path inside a gitignored folder is reported as unresolvable for anyone who clones the repository. [S3]

AC-5: A document that says its content is generated, or that changes will be recorded in it, and does not deliver that, is reported in a separate section marked as judged by a model, with the sentence quoted. [S3]

AC-6: Every finding carries the file, the line, the claim as written, the evidence that it is false, and a proposed replacement or deletion. [S4]

AC-7: A finding of a kind an existing gate is meant to catch, such as a version number or a dash, is reported under "gate gaps", naming the gate, in addition to the document fix. [S3]

AC-8: Every run applies the mechanical checks to every document the documentation map names. The judge reads only the documents changed since the latest version-shaped tag, or citing a file changed since it; with no such tag it reads every document, and `--all` widens it to every document. [model-inference]
  Given: a skill added since the latest tag, and `AGENTS.md` unchanged since it
  When: a run without options happens
  Then: the mechanical checks report `AGENTS.md`'s stale skill count, and the judge does not read `AGENTS.md`

AC-9: A fix is applied without asking only when all three hold: a script check found it, the replacement text is computed from the repository, and the target line still matches the text the report quoted. Such fixes are committed on one branch other than the default branch and listed in the report. Every other finding is asked, each with a suggested patch and a confidence. A run on the default branch applies nothing, and after any run `git status --porcelain` shows no change the report does not list. [S5] [model-inference]
  Given: a stale skill count found by the script and a self-promise found by the judge
  When: the run finishes on a branch
  Then: the count is fixed in a commit the report lists, and the self-promise is asked with a suggested patch

AC-10: The checker's self-test runs in CI against a committed sample with one planted finding of each mechanical kind, each paired with a valid lookalike that must stay clean (a fenced example, an example sentence and a dated historical count), and removing any one rule makes its canary fail. [S5] [model-inference]

AC-11: `lib/docs-check.py`, when `plab-ship`'s documentation step, `plab-wrap-session`'s hygiene sweep or the Gate's report-only step runs it, changes no file. The Gate step fails a pull request only when the script reports itself broken or when an agent document is over its size limit (AC-12), never on any other finding, and `scripts/run-tests.py --check-gate` passes with the step in place. [S5] [model-inference]

AC-12: Each always-loaded agent document, starting with `AGENTS.md` and `CLAUDE.md`, has a fixed size limit in a committed configuration file, and the check script reports any document over its limit. Size is the file's bytes with LF line endings plus one byte per line, which is its size in a Windows checkout. The limit for `AGENTS.md` is 24,576 bytes, below the 32,768 bytes at which Codex stops reading project instructions by default [S6]. New text fits under the limit by shortening or moving other text; a limit is raised only by the maintainer's decision, and never to 32,768 or above. [S5] [S6] [model-inference]
  Given: a fixture `AGENTS.md` one byte over its recorded limit
  When: the check runs
  Then: it reports the file, its size and its limit, the Gate's form of the run exits non-zero, and the same file at its limit is clean

AC-13: When a run applies or proposes a fix that corrects a false statement in a page outside `docs/internal/`, its report drafts one `CHANGELOG.md` line under Fixed. The run does not edit `CHANGELOG.md`. [S4] [model-inference]

AC-14: `docs/skills/plab-docs-refresh/` holds `README.md` (a how-to), `reference.md` (a reference) and `examples.md` (a how-to with at least three real runs, at least one of which refused, found nothing or failed), as DS-01 D9 (how a skill's documentation is divided) settles. A Gate step runs `scripts/skill-docs-check.py`, which fails when a skill lacks one of the three pages, when the pages do not link to each other, when `reference.md` omits a flag from the skill's `argument-hint` or a script the skill ships, or when `examples.md` is short of those runs. Skills older than this rule are named in a list inside the script, which may only shrink: the script also fails when a listed skill already passes. [model-inference]
  Given: a fixture skill whose `argument-hint` names `--all` and whose `reference.md` does not
  When: the check runs
  Then: it fails, naming the skill and the flag, and passes once the flag is documented

## Behavior / Examples

### Example 1: a refresh before a release (AC-1, AC-3, AC-6)

A skill was renamed since the last tag. The refresh finds two documents still citing the old folder, reports each with its line and the new path as the proposed fix, and finds that `AGENTS.md`'s opening sentence states the old skill count. The maintainer accepts all three, and the fixes land on one branch, which `plab-ship` then carries.

### Example 2: a gate gap (AC-7)

The refresh finds a version number in a document that disagrees with `library.json`. Version parity belongs to `scripts/version-parity-check.py`, so the refresh reports the document fix and, under gate gaps, that the parity check does not read that document.

## Non-Functional Requirements

| Category | Requirement | Source |
|---|---|---|
| Determinism | Two runs on the same commit report the same mechanical findings | [S5] |
| Cost | The judge agent runs only on the documents in scope, with an explicit model | [S5] |

## Revisions

| Date | Author | Type | Description |
|---|---|---|---|
| 2026-11-24 | claude (Opus 5.5) | added | Initial draft created |
| 2026-11-25 | claude (Opus 5.5) | revised | D1 gains option D and its recommendation moves from A to D; D2's recommendation adds a re-check of each target before applying. Both follow the Codex adversarial review of 2026-11-25; no acceptance criterion changed |
| 2026-12-12 | claude (Sonnet 5.5) | revised | Four acceptance criteria tightened after the maintainer approved decision card CODEX-FIXES, option A, on 2026-12-12, from Codex review finding F7 (the finding ids are in `docs/internal/ideas/2026-11-25_docs-skills-codex-review.md`). Source citations are unchanged, and `[model-inference]` is added where the rule is this spec's own reading. **AC-1 old text:** "Given a document that cites `skills/plab-x/missing.md`, which does not exist, the refresh reports that file and line with the finding \"path does not exist\"." **AC-2 old text:** "Given a document that cites `--no-such-flag` for a skill whose scripts and `argument-hint` define no such flag, or names a `plab-` skill with no `skills/<name>/` folder, the refresh reports it." **AC-3 old text:** "Given a document stating \"Fifteen general-purpose agent skills\" in a repository with sixteen `skills/*/SKILL.md` files, the refresh reports the count, the stated number and the real number." Reason for all three: a literal matcher would report this spec's own deliberately missing path, invalid flag and sample count, and would propose replacing a past release's count with today's. **AC-10 old text:** "The checker's self-test runs in CI against a committed sample with one planted finding of each mechanical kind, and removing any one rule makes its canary fail." Reason: a canary with no valid lookalike cannot show that the checker leaves examples and history alone. No criterion was added, so `ac-count` stays 10 |
| 2026-12-12 | claude (Opus 5.5) | added | D2 gains option D (apply high-confidence fixes by an objective rule, and ask about the rest), and D3 (where else the script checks run) is added, from the maintainer's answers and questions in the walk of 2026-12-12. No criterion changed |
| 2026-12-14 | claude (Opus 5.5) | revised | Criteria owed by D1, D2 and D3 and by DS-01 D6 and D7, written before the implementation plan as its template requires. **AC-8 old text:** "AC-8: A run without options covers documents changed since the latest version-shaped tag, plus documents that cite a file changed since that tag; `--all` covers every document the documentation map names. [model-inference]" Reason: D1 option D runs the mechanical checks on every mapped document and scopes only the judge. **AC-9 old text:** "AC-9: After a run and before a yes, `git status --porcelain` shows no change except the refresh's own report; after a yes, the accepted fixes are applied on one branch other than the default branch. [S5]" Reason: D2 option D applies script-found, repository-computed fixes without asking. **Requirement 7 old text:** "7. The refresh proposes and the maintainer disposes: nothing changes without a yes, and work lands on a branch through the merge check [S5]." **AC-11 added** for D3 option C's read-only callers, **AC-12** for DS-01 D7's byte budget, whose first value is this spec's own rule, and **AC-13** for DS-01 D6 option E's drafted changelog line. `ac-count` goes from 10 to 13 |
| 2026-12-15 | claude (Opus 5.5) | revised | The size rule becomes a fixed limit that blocks, after the maintainer answered "enforce best practices... whatever that is" when asked what limit `AGENTS.md` should have. **AC-11 old text:** "`lib/docs-check.py`, when `plab-ship`'s documentation step, `plab-wrap-session`'s hygiene sweep or the Gate's report-only step runs it, changes no file. The Gate step fails a pull request only when the script reports itself broken, never on a finding, and `scripts/run-tests.py --check-gate` passes with the step in place. [S5] [model-inference]" **AC-12 old text:** "The check script reports each always-loaded agent document, starting with `AGENTS.md` and `CLAUDE.md`, whose size in bytes exceeds the budget recorded for it in a committed configuration file. Each file's first budget is its size when the check lands, rounded up to the next 1,024 bytes, and raising a budget is a reviewed change to that file. [S5] [model-inference]" Reason: a first budget equal to the current size rounded up (35,840 bytes) would have approved a file Codex already cut at 32,768 bytes, and raising the budget with each addition limits nothing. The 32,768-byte cut is Codex's; 24,576 is this spec's own choice, made under that delegation. Blocking on size alone is an exception to D3 option C, whose step otherwise still reports without blocking. `AGENTS.md` was cut to 20,373 bytes in the same pull request, and source S6 is added |
| 2026-12-15 | claude (Opus 5.5) | added | A Non-Goals line for DS-01 D8 (planning files are not documentation). No criterion changed |
| 2026-12-15 | claude (Opus 5.5) | revised | Committed, with no question open. **AC-14 added**, so `ac-count` goes from 13 to 14. Reason: the maintainer asked on 2026-12-15: "Create properly robust documentation, references, and examples for each skill... Ideally this repo will also leverage / embody the best in class example. Also create a reference documentation about the types, structure, best practices, etc". The new reference is `references/documentation-guide.md`, with `references/documentation-templates.md` |
| 2026-12-15 | claude (Opus 5.5) | status | All fourteen criteria ticked, from the results in the implementation plan. No criterion changed |

## Sources & Evidence

- **[S1]** The maintainer's request in session on 2026-11-21: "a couple skills for creating, expanding, curating, and updating docs" - private session transcript, summarized in [S2] - class A
- **[S2]** Approach and open questions for the docs skills, including the 2026-11-21 research finding that no outside skill handles maintenance - `docs/internal/ideas/2026-11-24_docs-skills-approach.md` - class A
- **[S3]** The audit's docs lens: staleness of substance, self-promises, citations that do not resolve, and the rule to fix gates rather than widen a lens - `skills/plab-audit/references/lenses/docs.md` - class A
- **[S4]** The documentation standard: "Update what the change made false" - `skills/plab-ship/references/documentation-standard.md` - class A
- **[S5]** The repository's engineering discipline, facts-script convention and branch protection - `AGENTS.md` - class A
- **[S6]** Codex's default `project_doc_max_bytes` of 32,768 and its truncation of a larger `AGENTS.md`, in `openai/codex` at `codex-rs/config/src/config_toml.rs` and `codex-rs/core/src/agents_md.rs`; confirmed on 2026-12-15 with `codex debug prompt-input` (codex-cli 0.169.1) in this repository, which loaded the file only to byte 32,768 on disk - class A

### Unverified Claims

- "Counts stated in prose, such as the number of skills, are checked against the repository." - appears in Requirements and AC-3
- "The judge reads only the documents changed since the latest version-shaped tag" - appears in AC-8

## Open Questions / Decisions

| ID | Title | Resolution | Status | Updated |
|----|-------|------------|--------|---------|
| D1 | Default scope of a refresh | Option D | Decided | 2026-12-12 |
| D2 | Report only, or apply fixes | Option D | Decided | 2026-12-12 |
| D3 | Where else the refresh mode's script checks run | Option C | Decided | 2026-12-12 |

### D1: Default scope of a refresh (Decided)

**Summary.** A refresh can cover what changed since the last release, or every document every time.

**Context.** A full run on this repository reads every specification, plan and reference file, which costs judge time for documents nothing has touched. A since-tag run can miss a document that went stale because something it does not cite changed.

**Desired outcome.** A routine refresh is cheap enough to run before every release, and a full refresh is available when wanted.

**Options / approaches.**

* **Option A:** documents changed or citing a changed file since the latest version tag by default; `--all` for everything.
* **Option B:** every document, every run.
* **Option C:** since the previous refresh, recorded in a state file.
* **Option D (added 2026-11-25):** the mechanical checks run on every document the map names on every run; the judge agent reads only the documents changed, or citing a changed file, since the latest version tag. With no version tag, the judge reads every document. `--all` widens the judge to everything.

**Challenged 2026-11-25.** The Codex adversarial review (F4 in `docs/internal/ideas/2026-11-25_docs-skills-codex-review.md`) showed that option A misses this spec's own AC-3 case. When a skill is added, `AGENTS.md` does not change and cites no changed file, so its skill count goes false outside the since-tag scope.

**Recommendation.** Option D, revised from option A on 2026-11-25. The mechanical checks are cheap enough to run everywhere, which the first recommendation already said, and only the judge needs a scope.

---

> **Maintainer decision:** Decided 2026-12-12 by jprisant
>
> * **Status:** Decided
> * **Choice:** Option D
> * **Reasoning:** In the maintainer's words, first "d, just to confirm this builds a deterministic script/ ci to decrease unnecessary token spend... That's the approach, right?", then "ok" once the answer confirmed that the mechanical checks run as a script with no model, and that running them in CI is a separate choice, D3.
> * **Follow-up:** Rewrite AC-8 for option D's two scopes, the mechanical checks on every document and the judge on documents changed since the tag, in the spec revision that accompanies the implementation plan.
> * **Decided by / date:** jprisant / 2026-12-12

### D2: Report only, or apply fixes (Decided)

**Summary.** The refresh can stop at a report, or apply the fixes the maintainer accepts.

**Context.** Most mechanical fixes are one-line replacements with an exact proposed text, which a person should not have to retype. Judged findings, such as a self-promise, need a decision about what the document should say.

**Desired outcome.** Accepting a fix costs one word, and no fix is applied that the maintainer did not see.

**Options / approaches.**

* **Option A:** report with a proposed patch per finding; apply the accepted ones in one batch on a yes, on one branch.
* **Option B:** report only; the maintainer or DS-02 makes the changes.
* **Option C:** apply mechanical fixes automatically and report the judged ones.
* **Option D (added 2026-12-12):** apply a fix without asking only when all three conditions hold: a script check found the problem, not the judge; the replacement text is computed from the repository, such as a count, a path, a flag name, or a legend copied from its generator; and the target line still matches the text the report quoted. Those fixes land on one branch other than the default branch and are listed in the report. Every other finding is asked, each with a suggested patch and its confidence. The rule "no fix the maintainer did not see" becomes "no fix the report does not list", and the branch is the rollback.

**Challenged 2026-11-25.** The Codex adversarial review (F2 in `docs/internal/ideas/2026-11-25_docs-skills-codex-review.md`) says a yes is not tied to the patch it approved. A target paragraph can change between the report and the yes, and `git status --porcelain` cannot see a new edit to a file that was already modified.

**Recommendation.** Option A, with one addition from 2026-11-25. Before applying, the run re-reads each target line and compares it with the text the report quoted. Any fix whose target changed is held and asked again. The branch is the rollback.

---

> **Maintainer decision:** Decided 2026-12-12 by jprisant
>
> * **Status:** Decided
> * **Choice:** Option D
> * **Reasoning:** In the maintainer's words, first "a, but can there by a fairly objective rulingb to fix high confidence issues and ask for direction on medium and low confidence rulings (with suggestions)?", then "d". The maintainer also asked whether documentation changes need their own changelog; that question is DS-01 D6.
> * **Follow-up:** Rewrite AC-9 and Requirement 7, "nothing changes without a yes", for option D, in the spec revision that accompanies the implementation plan.
> * **Decided by / date:** jprisant / 2026-12-12

### D3: Where else the refresh mode's script checks run (Decided)

**Summary.** The mechanical checks cost no model tokens, so they could run outside the skill as well: in `plab-ship`, in `plab-wrap-session`, and in CI.

**Context.** The maintainer asked on 2026-12-12 whether ship or wrap should involve the docs skill. A manual-only skill cannot be invoked by the model, so another skill cannot call it through the Skill tool, but it can run the skill's script directly, as `plab-ship` already runs the merge check. `plab-ship`'s documentation step and `plab-wrap-session`'s hygiene sweep both look for drift today, by reading. A check that blocks too early costs trust: this repository's first mechanized path-citation check reported every markdown inline link as broken, and `plab-audit` still forbids running it.

**Desired outcome.** Drift is found when a branch ships or a session ends, without anyone remembering to run a refresh, and no check blocks work before its false-alarm rate is known.

**Options / approaches.**

* **Option A:** only inside the refresh mode.
* **Option B:** also in `plab-ship`'s documentation step and `plab-wrap-session`'s hygiene sweep, each calling the script directly.
* **Option C:** option B, plus a Gate step that runs the script on every pull request and reports without blocking.
* **Option D:** option B, plus a Gate step that blocks a pull request on any finding.

In every option, the script is read-only when ship, wrap or CI runs it. Fixes are applied only inside a refresh run, on a branch other than the default branch, under D2.

**Recommendation.** Option C. Run it everywhere it is free, and let a few weeks of reports show the false-alarm rate before the Gate step blocks. Confidence medium.

---

> **Maintainer decision:** Decided 2026-12-12 by jprisant
>
> * **Status:** Decided
> * **Choice:** Option C
> * **Reasoning:** In the maintainer's words: "c".
> * **Follow-up:** Add a Gate step that runs the script and reports without blocking, and add it to `scripts/run-tests.py` in the same change so that `--check-gate` stays in step. Call the script from `plab-ship`'s documentation step and `plab-wrap-session`'s hygiene sweep, each with its version bump and `HISTORY.md` entry. Revisit blocking once a few weeks of reports show the false-alarm rate.
> * **Decided by / date:** jprisant / 2026-12-12
