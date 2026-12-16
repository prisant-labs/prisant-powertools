---
id: DS-01
title: "Docs plan: a read-only map of a repository's documentation gaps against the twelve-cell standard and the Diátaxis kinds"
type: spec
status: committed
created: 2026-11-24
updated: 2026-12-15
linked-effort: "the maintainer's request in session on 2026-11-21 for skills that create, expand, curate and update documentation, and his request on 2026-11-24 for their initial specs, approach and questions"
linked-plan: implementation-plan.md
linked-release: null
linked-strategy-brief: docs/internal/ideas/2026-11-24_docs-skills-approach.md
ac-count: 12
source-count: 8
requires-human-review: true
target-release: null
priority: P2
---

# Spec: docs plan, a read-only map of a repository's documentation gaps

## Task Summary

**Status:** committed. Nothing is built yet; it is built after `plab-docs-refresh`
**Last updated:** 2026-12-15 by claude (Opus 5.5), committed, with D9 (how a skill's documentation is divided) and AC-12 added
**Linked plan:** [implementation-plan.md](implementation-plan.md), six phases, built second, after DS-03 (docs refresh)
**Open questions:** 0. D1 to D8 are decided, and D9 is provisional
**Revisions:** 9

### Acceptance Criteria Fulfillment

- [ ] AC-1: Every documentation file in the repository is listed with its reader layer and its page kind, or as unclassified with a reason
- [ ] AC-2: The plan grades all twelve cells for the whole repository, each as present, partial or absent, naming the files and the evidence that each file does the cell's job, so an empty file or folder never counts as present
- [ ] AC-3: The plan counts every public surface against its reference pages, counting only a page with real content, and names each surface with no page
- [ ] AC-4: The plan flags each page that mixes kinds, naming the headings that carry each kind, and reports a clean page as clean rather than staying silent
- [ ] AC-5: Every gap carries a stable id, its cell, the kind of page it needs, a proposed path, its reader and its evidence, in a stated rank order
- [ ] AC-6: A run changes no file except its own output, and every repository fact comes from one script call
- [ ] AC-7: Without a documentation map, the plan proposes one built from the same detection `plab-ship` uses
- [ ] AC-8: The plan leaves version parity and drift to the deterministic gates and to the refresh mode
- [ ] AC-9: A checker validates the plan file, proves every rule can fail against a committed sample, and CI runs it
- [ ] AC-10: A run on this repository at commit 457646d reports the architecture overview and the documentation map as gaps, and the release-history need as met by `CHANGELOG.md`
- [ ] AC-11: An agent cold reader given only `AGENTS.md` answers committed routing questions, and each wrong answer becomes a gap
- [ ] AC-12: The skill ships a guide, a reference page and worked examples, and takes its page-kind definitions from the shared documentation guide

### Currently In Progress

None. Every decision is made, D9 provisionally. The skill is `plab-docs-plan`, one of three docs skills, and is built after `plab-docs-refresh` (DS-03), whose scripts it uses.

---

## Purpose

The maintainer asked for skills that create, expand, curate and update documentation [S1]. Before anything is written, someone has to know what is missing, and today that is known only at ship time, for one branch at a time, through `plab-ship`'s twelve-cell documentation standard [S3]. This spec defines the planning capability: a read-only pass over a whole repository that grades it against the same twelve cells and the four Diátaxis kinds [S5], and produces a ranked list of gaps that the write mode (DS-02, docs write) can take one at a time [S2].

## Scope

### In Scope

- Classifying every documentation file by reader layer (human, technical, agentic) and by page kind.
- Grading the twelve cells of the documentation standard for the repository as a whole.
- Counting public surfaces, such as skills, commands and scripts a user invokes, against their reference pages.
- Flagging pages that mix kinds.
- A ranked gap list with stable ids that DS-02 accepts as input.
- Proposing a documentation map when the repository has none.

### Non-Goals

- Writing or changing any documentation. That is DS-02 (docs write).
- Finding documents that are no longer true. That is DS-03 (docs refresh).
- Version parity between documents and manifests, which the repository's deterministic gates own [S4].
- Grading prose style, spelling or grammar [S4].
- Specs, implementation plans, release plans and idea notes, which record intent and are supposed to age (D8).
- Replacing `plab-ship`'s per-branch documentation block. A ship still fills its twelve cells for the change it carries [S3].

## Users / Actors

| Actor | Role | Interaction |
|---|---|---|
| Maintainer | Decides what to document next | Invokes the plan by name and reads the ranked gaps |
| Agent running `/plab-docs-write` (DS-02) | Downstream consumer | Takes one gap id from the plan as its input |
| Agent running `plab-audit --lens=docs` | Possible consumer | May read the plan instead of repeating the absence check |
| Agent cold reader | A Haiku subagent in a fresh context | Reads only `AGENTS.md` and answers the committed routing questions (AC-11) |

## Requirements

### Classification

1. Every documentation file is assigned one reader layer, using the documentation map when it exists and the detection `plab-ship` already performs when it does not [S3, S6].
2. Every human-layer page is assigned one Diátaxis kind: tutorial, how-to guide, reference or explanation [S5]. Pages that are not Diátaxis kinds get one of the additional kinds D3 settles. [model-inference]
3. A page that serves two kinds is flagged, because Diátaxis holds that one page does one job [S5, S2].

### Grading

4. The twelve cells are the three readers by the four depths of the documentation standard: Discover, Use, Understand and Trust [S3]. Each cell is graded for the whole repository, not for one change.
5. The absence checks of the audit lens carry over: a root instruction file for agents, an onboarding path, a reference page per public surface, and a recorded decision for anything surprising [S4].

### The gap list

6. Each gap is addressable by a stable id, so the write mode can be pointed at one gap, and a later plan run keeps the ids of gaps that remain [S2]. [model-inference]
7. The ranking rule is stated in the plan itself, so a reader can see why one gap precedes another. D4 settles the rule. [model-inference]

### Conduct

8. The plan changes nothing in the repository, and every repository fact comes from one script call rather than model recall, as in the repository's other facts-script skills [S6].
9. The plan is gated by a checker with a committed sample and a canary that is proven to fail, because "a gate that cannot fail is not a gate" [S6].
10. If the plan keeps finding drift a deterministic gate missed, the gate is fixed rather than the plan widened [S4].

## Acceptance Criteria

AC-1: Every tracked file matched by the documentation map's human, technical and agentic globs appears in the plan's inventory with exactly one layer and one kind, or as `unclassified` with a reason of at least three words. [S3, S5]

AC-2: The plan contains one row for each of the twelve cells, and each row reads `present`, `partial` or `absent`. For `present` and `partial` the row names each file it relied on and the evidence that the file does that cell's job: a tracked file with at least one heading and body text under it, whose content matches the cell's question, never a file or folder that merely exists. The row names what is missing for `partial` and `absent`. A cell whose only file is empty, or is a folder with no page in it, reads `absent`. [S3] [model-inference]
  Given: a pinned fixture whose `docs/` folder holds an empty file where the Use depth's page should be
  When: the plan runs
  Then: the Use cell reads `absent`, and the same fixture with real content in that file reads `present`

AC-3: The plan states the number of public surfaces, the number of reference pages, and names each surface that has no reference page. A folder counts as a reference page only when it holds a file with real content, as AC-2 defines it. [S4]
  Given: a repository with fifteen skills and fourteen `docs/skills/<name>/` folders, one of which is empty
  When: the plan runs
  Then: it reports 15 surfaces, 13 pages, and names the two skills without a page

AC-4: Each page the plan flags as mixing kinds names the page, the kinds it found, and the headings that carry each kind. A page of one kind appears in the inventory as clean, so an empty list of mixed pages is a stated result and not an absence of output. [S5] [model-inference]
  Given: a pinned fixture with one mixed page and one single-kind page
  When: the plan runs
  Then: it flags the mixed page with its headings, and lists the single-kind page as clean

AC-5: Every gap row carries an id of the form `gap-NN`, its cell, the kind of page it needs, a proposed path, the reader it serves, and the evidence for the gap; the rows appear in the order the plan's stated ranking rule produces. [S2]

AC-6: After a run, `git status --porcelain` differs from before only by the plan's own output path, and the run makes exactly one call to its facts script. [S6]

AC-7: In a repository without `.claude/plab-ship.local.md`, the plan includes a proposed map in that file's format, built from the same detection `derive-ship-facts.py` reports as `source: detected`, and does not write the file. [S3]

AC-8: The plan reports no finding about a version number disagreeing with a manifest, and no finding that a document's claim is out of date; such issues are named as out of scope, owned by the gates and by DS-03 (docs refresh). [S4]

AC-9: A checker script validates the plan's structure (all twelve cells, every gap row complete, ids unique), CI runs its self-test against a committed sample plan, and removing any one of its rules makes its canary fail. [S6]

AC-10: A run on a checkout of this repository at commit 457646d lists, among its gaps, an architecture overview and the documentation map file, and reports as met the need for a reader to find what each version changed without leaving the repository, naming `CHANGELOG.md` as the evidence. The commit is pinned so the test does not go false when those documents are written. [S2] [model-inference]

AC-11: The plan sends only `AGENTS.md` to a Haiku agent, with the routing questions committed in the skill's references, each with its expected answer. Every question answered wrongly or not at all becomes an agentic-layer gap that names the question. [S6] [model-inference]
  Given: a fixture `AGENTS.md` from which the section naming the skill that writes feature specifications has been removed
  When: the plan runs its agent cold reader
  Then: the question "which skill writes a feature specification" produces a gap, and the unmodified fixture produces none for it

AC-12: `docs/skills/plab-docs-plan/` holds `README.md`, `reference.md` and `examples.md`, and passes `scripts/skill-docs-check.py` (DS-03 AC-14, three documentation pages per skill). The skill's own files do not define the page kinds a second time: they point to `references/documentation-guide.md`, and a test fails when that guide's eight type headings and the kinds in `lib/docs-kinds-signals.json` differ. [model-inference]
  Given: a copy of the guide with one type heading removed
  When: the test runs
  Then: it fails, naming the missing kind

## Behavior / Examples

### Example 1: the first run on this repository (AC-5, AC-10)

The plan reads the twelve cells and finds Technical / Discover partial: `docs/internal/release-plans/INDEX.md` gives spec status, but no architecture overview exists. It writes `gap-01` for that cell, kind explanation, proposed path `docs/internal/architecture.md`, reader technical, evidence "no file in the technical globs describes the plugin's structure". The write mode can then be run against `gap-01` alone.

### Example 2: a mixed page (AC-4)

A skill's user guide carries a step-by-step quick start (a how-to guide) and a full flag table (reference) on one page. The plan flags it, naming the "Quick start" heading as how-to and the "Flags" heading as reference. It does not split the page; that is the write mode's work.

## Non-Functional Requirements

| Category | Requirement | Source |
|---|---|---|
| Cost | A run launches no more agents than the classification needs, and names every agent's model | [S6] |
| Privacy | The plan never quotes the content of a gitignored file into a tracked location | [S4] |

## Revisions

| Date | Author | Type | Description |
|---|---|---|---|
| 2026-11-24 | claude (Opus 5.5) | added | Initial draft created |
| 2026-11-25 | claude (Opus 5.5) | corrected | D1 context: a decision-page reply approves only what it names; DOC-1 B no longer maps to option B, and no reply approves refresh. Found by the Codex adversarial review of 2026-11-25, which also added the D1 challenge note and D5 (what AC-10's releases folder requires) |
| 2026-12-12 | claude (Sonnet 5.5) | revised | Three acceptance criteria tightened after the maintainer approved decision card CODEX-FIXES, option A, on 2026-12-12, from Codex review finding F5 (the finding ids are in `docs/internal/ideas/2026-11-25_docs-skills-codex-review.md`). Source citations are unchanged, and each revised criterion gains `[model-inference]` where the evidence rule is this spec's own reading of the standard. **AC-2 old text:** "The plan contains one row for each of the twelve cells, and each row reads `present`, `partial` or `absent`, names the files it relied on for `present` and `partial`, and names what is missing for `partial` and `absent`." Reason: the old text never said when a cell is present, so an empty folder could count. **AC-3 old text:** "The plan states the number of public surfaces, the number of reference pages, and names each surface that has no reference page", with the fixture "fifteen skills and fourteen `docs/skills/<name>/` folders" reporting 14 pages. Reason: the fixture equated a folder with a page; it now has one empty folder and reports 13 pages. **AC-4 old text:** "Each page the plan flags as mixing kinds names the page, the kinds it found, and the headings that carry each kind." Reason: an empty list of flagged pages passed, so a plan that emitted nothing was indistinguishable from a clean repository. D5 (the releases folder half of F5) is left open. No criterion was added, so `ac-count` stays 10 |
| 2026-12-12 | claude (Opus 5.5) | added | D6 (whether documentation changes get their own changelog) and D7 (how agent-facing documents are tested), from two questions the maintainer asked while answering D1 to D5 on 2026-12-12. No criterion changed |
| 2026-12-14 | claude (Opus 5.5) | revised | D1 reopened at the maintainer's request, with the facts that changed and a revised recommendation (option B). D6 gains option E and a revised recommendation (option E), after the maintainer asked how option B compares with Keep a Changelog. No criterion changed |
| 2026-12-14 | claude (Opus 5.5) | corrected | D1's reopen note no longer says two facts changed; they were true when the recommendation was written and had not been checked. It also records that Codex keeps a manual-only skill's description out of context. D6 option E is made exact (which changes earn a line, under which heading, and who edits the file), and the revised recommendation cites Release Please's default of hiding `docs` commits. No criterion changed |
| 2026-12-14 | claude (Opus 5.5) | revised | Criteria owed by the decisions of 2026-12-12 and 2026-12-14, written before the implementation plan as its template requires. **AC-10 old text:** "AC-10: A first run on this repository lists, among its gaps, an architecture overview, a releases folder and the documentation map file, the three documents the maintainer's to-do list records as missing. [S2]" Reason: D5 option C replaces the releases folder with the reader need it stood for, and the run is pinned to commit 457646d because the documents it expects to be missing may be written before the skill is built. **AC-11 added** for D7 option B, the agent cold reader. D7's byte budget is DS-03 AC-12, because the refresh check script owns it. `ac-count` goes from 10 to 11 |
| 2026-12-15 | claude (Opus 5.5) | added | D8 (whether planning files are documentation), raised while the maintainer answered D3, and the Non-Goals line that records its answer. DS-02 and DS-03 gain the same line. No criterion changed, because AC-1 already covers only the files the documentation map matches |
| 2026-12-15 | claude (Opus 5.5) | revised | Committed, with no question open. **D9 and AC-12 added**, so `ac-count` goes from 11 to 12. Reason: the maintainer asked on 2026-12-15: "Create properly robust documentation, references, and examples for each skill... Ideally this repo will also leverage / embody the best in class example. Also create a reference documentation about the types, structure, best practices, etc". The new reference is `references/documentation-guide.md`, with `references/documentation-templates.md` |

## Sources & Evidence

- **[S1]** The maintainer's request in session on 2026-11-21: "a couple skills for creating, expanding, curating, and updating docs" - private session transcript, summarized in [S2] - class A
- **[S2]** Approach and open questions for the docs skills - `docs/internal/ideas/2026-11-24_docs-skills-approach.md` - class A
- **[S3]** The documentation standard: twelve cells, three readers by four depths, and the documentation map - `skills/plab-ship/references/documentation-standard.md` - class A
- **[S4]** The audit's docs lens: absence, staleness, readability by audience, and its exclusions - `skills/plab-audit/references/lenses/docs.md` - class A
- **[S5]** Diátaxis, the four kinds of documentation and the one-page-one-job rule - https://diataxis.fr/ - class A
- **[S6]** The repository's engineering discipline and facts-script convention - `AGENTS.md` - class A
- **[S7]** The Toolchain Decision Sitting page of 2026-11-22, items DOC-1 (where documentation auditing lives) and DOC-2 (a skill that writes the documents) - the maintainer's private decision page, summarized in [S2] - class B
- **[S8]** A Sonnet research agent's survey of Diátaxis skills and documentation standards, 2026-11-21, not independently re-checked - private session transcript, summarized in [S2] - class B

### Unverified Claims

- "Pages that are not Diátaxis kinds get one of the additional kinds D3 settles." - appears in Requirements
- "a later plan run keeps the ids of gaps that remain" - appears in Requirements
- "D4 settles the rule." - appears in Requirements

## Open Questions / Decisions

| ID | Title | Resolution | Status | Updated |
|----|-------|------------|--------|---------|
| D1 | How the three docs modes are packaged | Option B | Decided | 2026-12-14 |
| D2 | Manual-only or auto-discoverable | Option A | Decided | 2026-12-14 |
| D3 | Which page kinds beyond Diátaxis's four | Option A | Decided | 2026-12-15 |
| D4 | How gaps are ranked | Option A | Decided | 2026-12-15 |
| D5 | What AC-10's "releases folder" requires | Option C | Decided | 2026-12-12 |
| D6 | Whether documentation changes get their own changelog | Option E | Decided | 2026-12-14 |
| D7 | How agent-facing documents are tested | Option B | Decided | 2026-12-14 |
| D8 | Whether planning files are documentation | Option A | Decided | 2026-12-15 |
| D9 | How a skill's documentation is divided | Option A | Provisional | 2026-12-15 |

### D1: How the three docs modes are packaged (Decided)

**Summary.** Plan, write and refresh can be one skill with three modes, three skills, or the plan can live inside `plab-audit`.

**Context.** The decision page's DOC-1 recommended extending `plab-audit --lens=docs` and building no skill [S7]. That was written before the maintainer asked for these specs. A reply on the decision page approves only the capabilities it names (corrected 2026-11-25; the table is in [S2]): DOC-1 A with DOC-2 A is option D; DOC-1 A with DOC-2 B is option C without refresh; DOC-1 B approves the plan alone and leaves this decision open between A and B; DOC-1 C is option B; DOC-1 D defers this decision. Option A has no card on the page, and no reply there approves DS-03 (docs refresh). The plan overlaps the lens's absence check, and the refresh overlaps its staleness check [S4]. Every auto-discoverable skill costs description budget in every session, so the number of skills matters [S6].

**Challenged 2026-11-25.** The Codex adversarial review (F8 in `docs/internal/ideas/2026-11-25_docs-skills-codex-review.md`) says no option yet names one owner for each check the lens, the plan and the refresh share. It also says a lens-only pilot should run before packaging is chosen. That pilot is idea-19 (run `plab-audit --lens=docs` before building `--plan`) in the ideas backlog. It is one manual run, and its result would show how much of the plan the lens already does.

**Reopened 2026-12-14.** After seeing every command and refusal of option A in one table, the maintainer said that one skill with many commands and states seems more confusing to operate than several skills. The recommendation had not been checked against two facts that were already true when it was written (corrected 2026-12-14: an earlier version of this note said the facts had changed). First, D2 is now option A, and the Claude Code documentation states that a skill with `disable-model-invocation: true` keeps its description out of the model's context, so option B's three descriptions cost nothing in a Claude Code session (Codex's own reference for `agents/openai.yaml`, checked 2026-12-14, says the same of `policy.allow_implicit_invocation: false`). Second, the refresh mode's check script is now called by the write mode, by `plab-ship`, by the wrap's hygiene sweep and by CI (DS-03 D3), so under either option it belongs in the plugin's shared `lib/` folder, which already holds `lib/session-logs.py` for two skills; option B therefore loses no shared script. Option B's remaining costs are local: three `HISTORY.md` files, three sets of evals, three `agents/openai.yaml` files, and more text in `AGENTS.md`, which D7 puts on a byte budget. Most of the refusals and limits in option A's table, such as the five-page cap, belong to the write and refresh work itself and move unchanged into the separate skills.

**Desired outcome.** One name for the maintainer to remember, no duplicated logic between the lens and the docs skills, and modes that share one facts script and the documentation map.

**Options / approaches.**

* **Option A:** one skill, `plab-docs`, with `--plan`, `--write` and `--refresh`, like `plab-audit`'s composable modes. The lens keeps its judgment questions and reads the plan's facts. One name and one facts script; the skill is larger.
* **Option B:** three skills, `plab-docs-plan`, `plab-docs-write` and `plab-docs-refresh`, as sketched on 2026-11-21. Each is small; three names and three descriptions.
* **Option C:** the plan becomes part of `plab-audit --lens=docs` (DOC-1 option A), and one skill, `plab-docs`, holds write and refresh. No new planning surface; the audit's five-file bundle is heavy for a gap list.
* **Option D:** no skill now; extend the lens only, and decide on a writer after a lens run (DOC-1 A with DOC-2 A).

**Recommendation.** Option A. It gives the maintainer one name for all four verbs he asked for, shares one facts script, and adds one skill rather than three. Confidence medium: option C is close, and is better if the maintainer wants documentation findings to stay inside the audit habit.

**Recommendation revised 2026-12-14.** Option B, with the shared scripts in `lib/` and one `AGENTS.md` section for the three skills together. Each command then names its effect, a read-only skill can never write, and the cost argument for option A no longer holds once the skills are manual-only. Confidence medium: option A remains reasonable if the maintainer prefers one name to remember over three.

---

> **Maintainer decision:** Decided 2026-12-14 by jprisant
>
> * **Status:** Decided
> * **Choice:** Option B
> * **Reasoning:** In the maintainer's words: "D1 three tools approved. Create the specs/plans for each." This follows his round-three objection, "The current proposed approach of one skill with lots of commands and states seems a bit more confusing operationally than multiple skills to me", and the revised recommendation. The arguments, refusals, page cap and fix rule are the same under either option; option B adds about 22 files of upkeep and gives each skill its own version.
> * **Follow-up:** Three manual-only skills, `plab-docs-plan`, `plab-docs-write` and `plab-docs-refresh`, sharing scripts in `lib/` and one `AGENTS.md` section. An implementation plan beside each spec, built in the order DS-03, DS-01, DS-02. `skills/plab-audit/references/lenses/docs.md` names the refresh check script as the owner of each mechanical check, in DS-03's plan.
> * **Decided by / date:** jprisant / 2026-12-14

### D2: Manual-only or auto-discoverable (Decided)

**Summary.** Whether the docs skill fires on its own or only when invoked by name.

**Context.** Eight of the fifteen skills are manual-only, and a manual-only skill must carry the flag in both harnesses, which `scripts/codex-invocation-check.py` enforces [S6]. "Update the docs" is an ordinary request in any session, which a skill that fired on it would hijack, and the write and refresh modes change files.

**Desired outcome.** The skill never fires on an ordinary documentation edit, and costs no description budget when unused.

**Options / approaches.**

* **Option A:** manual-only in both harnesses.
* **Option B:** auto-discoverable, with a do-NOT-fire clause for ordinary edits, as `plab-spec` does.

**Recommendation.** Option A. The trigger words collide with ordinary work, and the modes are deliberate, occasional runs.

---

> **Maintainer decision:** Decided 2026-12-14 by jprisant
>
> * **Status:** Decided
> * **Choice:** Option A
> * **Reasoning:** In the maintainer's words: "D2 ok", in the walk's third round, read as confirming the provisional choice of 2026-12-12: "a, but depending on how it is implemented, it should likely be involved by ship or wrap?". A manual-only skill cannot be invoked by the model, so ship and wrap cannot call it as a skill, but they can run its script, which DS-03 D3 places in each of them.
> * **Follow-up:** Every docs skill carries `disable-model-invocation: true` and `policy.allow_implicit_invocation: false`, which `scripts/codex-invocation-check.py` checks together. Tracked in this spec until the implementation plan exists.
> * **Decided by / date:** jprisant / 2026-12-14

### D3: Which page kinds beyond Diátaxis's four (Decided)

**Summary.** Diátaxis names four kinds for human documents; the technical and agentic layers need others.

**Context.** Diátaxis has no kind for changelogs, decision records, agent instructions or release notes, and no notion of an agent reader [S5, S8]. The documentation standard's cells name such files directly [S3].

**Desired outcome.** Every documentation file in this repository fits one kind, and no kind is so broad that the mixed-page check means nothing.

**Options / approaches.**

* **Option A:** the four Diátaxis kinds plus four more: changelog, decision record, agent instructions (`AGENTS.md`, `CLAUDE.md`), and skill reference (`SKILL.md` and its references).
* **Option B:** the four Diátaxis kinds only, with every other file `unclassified`.
* **Option C:** option A plus troubleshooting as its own kind, because the Trust depth asks for it and Diátaxis folds it into how-to guides.

**Recommendation.** Option A. It covers every file type the twelve cells name. Option C is worth it only if the first run shows troubleshooting content getting lost inside how-to pages.

---

> **Maintainer decision:** Decided 2026-12-15 by jprisant
>
> * **Status:** Decided
> * **Choice:** Option A
> * **Reasoning:** In the maintainer's words: "d1 a, what about technical / architecture documentation?", confirming the provisional answer of 2026-12-12 after the implementation plan was written. The question was answered in the walk: the architecture overview is classified as `explanation`, decision records have their own kind, and build, test and release pages fall under how-to and reference.
> * **Follow-up:** Build the eight kinds as DS-01 Phase 1 plans them. A hand check of the planned rules found that specs and implementation plans under `docs/internal/release-plans/` fit none of the eight kinds; whether they get a kind of their own is a separate decision, raised in the same walk, and settled before Phase 1 is built.
> * **Decided by / date:** jprisant / 2026-12-15

### D4: How gaps are ranked (Decided)

**Summary.** The order in which the plan lists gaps decides what gets written first.

**Context.** The standard's depths run from Discover to Trust [S3]. A reader who cannot discover a feature never reaches its troubleshooting page, which argues for depth order. Evidence of need, such as a question the maintainer typed or a detour an audit took, argues for evidence order [S4].

**Desired outcome.** The top of the list is the gap whose page would be read soonest and most often.

**Options / approaches.**

* **Option A:** by depth (Discover, Use, Understand, Trust), then by evidence of need within a depth.
* **Option B:** by evidence of need first, then by depth.
* **Option C:** by reader, agentic first, because agentic files load into every session.

**Recommendation.** Option A. It is predictable, and evidence still orders the gaps within each depth.

---

> **Maintainer decision:** Decided 2026-12-15 by jprisant
>
> * **Status:** Decided
> * **Choice:** Option A
> * **Reasoning:** In the maintainer's words: "d2 a", confirming the provisional answer of 2026-12-12 after the implementation plan was written.
> * **Follow-up:** Build the depth-then-evidence order as DS-01 Phase 3 plans it, with the ranking constants in one block. Compare the top of the list with what the maintainer would write first at the pinned run of Phase 6.
> * **Decided by / date:** jprisant / 2026-12-15

### D5: What AC-10's "releases folder" requires (Decided)

**Summary.** AC-10 expects the first run to report a missing releases folder. The standard asks for a release index, which this repository may already have.

**Context.** The documentation standard's technical Discover cell names a "release index" [S3]. AC-10's "releases folder" comes from the maintainer's private to-do list, which reads that cell as a `docs/releases` folder [S2]. `docs/internal/release-plans/INDEX.md` lists every spec and plan, and the GitHub Releases page lists every version. The Codex review of 2026-11-25 (F5) says a known-answer test should name a reader need, not a folder.

**Desired outcome.** The first run's known answer is a real gap, so the test cannot pass on a folder nobody needs.

**Options / approaches.**

* **Option A:** keep the item. A `docs/releases` folder holding one page per version is the release index the standard means.
* **Option B:** drop the item from AC-10. `INDEX.md` and the GitHub Releases already meet the cell, and AC-10 tests the other two documents.
* **Option C:** reword the item as a need: a reader can find what each version changed without leaving the repository. The plan reports whether anything meets that.

**Recommendation.** Option C. It keeps the test honest whichever way the folder question falls, and the CHANGELOG may already meet the need.

---

> **Maintainer decision:** Decided 2026-12-12 by jprisant
>
> * **Status:** Decided
> * **Choice:** Option C
> * **Reasoning:** In the maintainer's words: "c", after asking for the option in plain English. The first run's test stops asking for a `docs/releases` folder and asks whether a reader can find what each version changed without leaving the repository. `CHANGELOG.md` has one section per version, so the first run will probably report that need as met.
> * **Follow-up:** Reword AC-10 to name the reader need instead of the folder, in the spec revision that accompanies the implementation plan.
> * **Decided by / date:** jprisant / 2026-12-12

### D6: Whether documentation changes get their own changelog (Decided)

**Summary.** Documentation changes could be recorded in a changelog of their own, in a list on each page, or only where they are recorded today.

**Context.** The maintainer asked on 2026-12-12 whether there should be a changelog for documentation alone, a changelog for each document, or both. `CHANGELOG.md` already has one section per release, and each skill keeps its own `HISTORY.md`, which `scripts/skill-drift-check.py` holds to the skill's version. Under DS-02 D1 option D, each page the write mode produces is its own commit, so `git log --follow <page>` already gives a history for each page. A hand-kept line such as "changes are recorded below" is the kind of promise about itself that DS-03 AC-5 reports when the page stops keeping it.

**Desired outcome.** The maintainer can see what changed in the documentation in a release without opening every commit, and no new file can go stale.

**Options / approaches.**

* **Option A:** no new record. Each page's history comes from git, each run's report lists the pages it changed, and `CHANGELOG.md` notes documentation changes a user would notice, as it does today.
* **Option B:** each release section of `CHANGELOG.md` gains a Documentation list, generated by a script from the commits since the previous version tag that touched a file the documentation map names. Nothing is written by hand.
* **Option C:** a changelog for documentation alone, `docs/CHANGELOG.md`, to which every write and refresh run appends.
* **Option D:** a change list at the foot of each page, to which every run that touches the page appends.
* **Option E (added 2026-12-14, made exact later that day):** no generated list. A documentation change earns a `CHANGELOG.md` line only when it adds a page a reader would open, rewrites one, or corrects a false statement in one; nothing under `docs/internal/` qualifies. The line goes under Keep a Changelog's existing headings: Added for a new page, Changed for a rewrite, Fixed for a correction. There is no Documentation heading. The docs skills only draft the line, in their run report; `CHANGELOG.md` is edited by `plab-ship`'s documentation step, where the changelog is already a cell of the documentation standard's human Discover row, or by the maintainer.

**Recommendation.** Option B. It answers what changed in the documentation in each release, in the file readers already open, and a generated list cannot fall behind. Options C and D repeat what git already records, and each adds a promise that DS-03 would have to police. Confidence medium: option A is enough if the maintainer reads release notes rather than documentation history.

**Recommendation revised 2026-12-14.** Option E. `CHANGELOG.md` states that it follows Keep a Changelog 1.1.0, whose six change types have no Documentation heading and which names documentation changes among the noise that makes a commit log a poor changelog. Measured on this repository, the four releases from v0.14.0 to v0.17.0 carried 20 commits titled `docs`, of which about four changed a page a reader would open; the rest recorded specs, plans and decisions. A list filtered by path instead picks up 17 commits, most of them features and releases. Either generated list would be mostly noise, and `scripts/release-notes-from-changelog.py` copies the whole release section into the GitHub Release. Option E keeps the format the file already promises and still names every documentation change a reader would notice. Release Please, a widely used changelog generator, makes the same call by default: its default sections hide the `docs` commit type. Confidence medium: option B is the convention of tools such as git-cliff, which group `docs` commits under a Documentation heading, and suits a repository whose `docs` commits are mostly reader-facing.

---

> **Maintainer decision:** Decided 2026-12-14 by jprisant
>
> * **Status:** Decided
> * **Choice:** Option E
> * **Reasoning:** In the maintainer's words: "D13 my goal is best in class. Consult advisor and I approve the judgement." The maintainer delegated the choice; the judgment, made with the advisor, is option E. Keep a Changelog, which `CHANGELOG.md` follows, asks for curated entries of notable change and names documentation changes among commit-log noise; Release Please hides `docs` commits by default; and a generated list here would be mostly internal records. The earlier provisional choice was option B.
> * **Follow-up:** The write and refresh skills draft the line in their run reports and never edit `CHANGELOG.md`; the criteria are DS-02 AC-12 and DS-03 AC-13. Built in those specs' implementation plans.
> * **Decided by / date:** jprisant / 2026-12-14

### D7: How agent-facing documents are tested (Decided)

**Summary.** The cold reader tests human pages; nothing yet tests the documents an agent reads, such as `AGENTS.md` and each `SKILL.md`.

**Context.** Agent-facing documents differ from human pages in two ways. They load into sessions, so their size is a cost paid in every session [S6]. And their quality shows in what an agent does after reading them, not in whether a person understands them. `AGENTS.md` measured 9,518 bytes on 2026-08-29 and 35,753 bytes on 2026-12-12, much of it per-skill text that the skill pages already carry. The behaviour evals in `evals/` test whether each skill fires, but not whether an agent reading `AGENTS.md` alone finds the right skill or convention. The maintainer asked on 2026-12-12 what else the docs skill needs to create and maintain agent documentation as well as human documentation.

**Desired outcome.** An always-loaded agent document cannot grow without someone deciding it should, and a gap in what it tells an agent is found by a test rather than by a wrong action in a session.

**Options / approaches.**

* **Option A:** a byte budget for each always-loaded agent document, checked by the refresh mode's script, and so by CI under DS-03 D3.
* **Option B:** option A, plus an agent cold reader in the plan mode. A fresh Haiku agent receives only `AGENTS.md` and answers a fixed set of routing questions, such as which skill writes a spec and where generated files go. Each wrong answer becomes a gap.
* **Option C:** neither. The behaviour evals already test what matters for agents.

**Recommendation.** Option B. The budget costs nothing to check, and the agent cold reader is the agent-layer counterpart of the human cold reader, run only when the plan runs, so it costs one Haiku agent per plan. Confidence medium: the routing questions need care, or the reader tests the questions rather than the document.

---

> **Maintainer decision:** Decided 2026-12-14 by jprisant
>
> * **Status:** Decided
> * **Choice:** Option B
> * **Reasoning:** In the maintainer's words: "D14 b".
> * **Follow-up:** The refresh check script gains a byte budget for each always-loaded agent document, starting with `AGENTS.md`, and the plan mode gains an agent cold reader: a Haiku agent that reads only `AGENTS.md` and answers a fixed set of routing questions, each wrong answer becoming a gap. The questions and their expected answers are committed beside the skill, so a change to them is reviewed like a change to the test. The cold-reader explanation page owed under DS-02 D2 covers both readers. Tracked in this spec until the implementation plan exists.
> * **Decided by / date:** jprisant / 2026-12-14

### D8: Whether planning files are documentation (Decided)

**Summary.** Specs, implementation plans, release plans and idea notes sit under `docs/internal/`, so the documentation map counts them as technical documentation.

**Context.** They are 71 of the 80 Markdown files under `docs/internal/` on 2026-12-15. They record what was intended when they were written, so many of their statements are meant to stop being true. A hand run of the planned page-kind rules over 11 of them gave no label that fit. They already have their own checks, `scripts/frontmatter-check.py` and `scripts/doc-lifecycle-check.py`. The question came up when the maintainer asked, while answering D3, how technical and architecture documents fit the page kinds.

**Desired outcome.** The docs skills report on the pages someone reads to use, understand or change the plugin as it is now, and are not swamped by records of past intent.

**Options / approaches.**

* **Option A:** outside. The documentation map lists the spec, plan and release-plan folders and `docs/internal/ideas/` under `not-docs`. The release index, the plan template and the folder's README stay in.
* **Option B:** inside, with a ninth page kind, "planning record".
* **Option C:** inside, with the eight kinds as they are.

**Recommendation.** Option A. It matches what the maintainer asked the docs skills to cover, and it changes one line of data. Option B was recommended first, on the same day, without going back to that request. Confidence high.

---

> **Maintainer decision:** Decided 2026-12-15 by jprisant
>
> * **Status:** Decided
> * **Choice:** Option A
> * **Reasoning:** In the maintainer's words: "Yes, skip them", after "my initial intend for the docs skills was about the user, technical, and agent document at the \"public repo\" level of sort."
> * **Follow-up:** `.claude/plab-ship.local.md` carries the rule for this repository. DS-03 Phase 1 adds the same two globs to the built-in map in `lib/docs-map.py`, so that a repository with no map file follows it too.
> * **Decided by / date:** jprisant / 2026-12-15

### D9: How a skill's documentation is divided (Provisional)

**Summary.** Each skill has one usage guide that mixes directions, look-up tables and reasons, which the one-job rule counts as several kinds on one page.

**Context.** A hand run of the planned page-kind rules on 2026-12-15 flagged 9 of the 15 guides in `docs/skills/` as mixing kinds, and counted up to three kinds on one page. The fifteen guides also share no common layout. DS-02's page checker will fail a mixed page, so a new skill's guide written in the present shape would fail the checker it ships with. Diátaxis gives no rule for an overview page. It does advise improving pages in small steps over restructuring everything at once.

**Desired outcome.** A reader finds how to run a skill, every detail of it, and a real run of it, each in a predictable place, and the pages pass the checks this effort builds.

**Options / approaches.**

* **Option A:** three linked pages per skill: `README.md` (how-to), `reference.md` (reference) and `examples.md` (worked examples, a how-to), plus an explanation page only where there is a real question to answer. New skills start this way, and the fifteen older ones are converted one at a time.
* **Option B:** keep one guide per skill, and exempt it from the one-job rule as a ninth kind, "overview".
* **Option C:** keep one guide per skill, and loosen the thresholds until the guides pass.

**Recommendation.** Option A. It keeps the eight kinds of D3 and gives each reader one place to look. Option B exempts the pages people read most. Option C makes the rule mean nothing. Confidence high on the division, and medium on the cost of converting the older guides, because each needs real runs to show.

---

> **Maintainer decision:** Provisional 2026-12-15
>
> * **Status:** Provisional
> * **Choice:** Option A
> * **Reasoning:** In the maintainer's words: "Create properly robust documentation, references, and examples for each skill... Ideally this repo will also leverage / embody the best in class example." The maintainer named the three parts. Making each one a page is the agent's reading, so the decision stays provisional until the maintainer has seen the first set.
> * **Follow-up:** DS-03 AC-14 builds the check and the first set of pages. DS-01 AC-12 and DS-02 AC-14 apply it to the other two docs skills, and DS-02 AC-16 converts the older skills.
> * **Decided by / date:** claude (Opus 5.5), from the maintainer's request / 2026-12-15
