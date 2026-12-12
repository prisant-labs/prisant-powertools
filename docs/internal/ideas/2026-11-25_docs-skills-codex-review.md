# Codex adversarial review of the docs skills specs, 2026-11-25

Codex reviewed the PR 103 diff (`4db7d40..d5c2e5f`): the draft specs [DS-01 (docs plan)](../release-plans/_unassigned/DS-01_docs-plan/spec.md), [DS-02 (docs write)](../release-plans/_unassigned/DS-02_docs-write/spec.md) and [DS-03 (docs refresh)](../release-plans/_unassigned/DS-03_docs-refresh/spec.md), and the [approach note](2026-11-24_docs-skills-approach.md). It ran through `/codex:adversarial-review` from a clean worktree at `d5c2e5f`. Its verdict was "needs-attention": hold the drafts before implementation.

Claude (Opus 5.5) checked every finding against the spec text and the documentation standard. Eight findings are accepted in whole or in part. One, the mapping error, was fixed on 2026-11-25. None is rejected outright. No acceptance criterion has been rewritten yet. Accepted changes land as append-only revisions after the maintainer rules, in one pull request.

## Status of the five acceptance-criterion gaps (updated 2026-12-12)

The maintainer approved decision card CODEX-FIXES, option A, on 2026-12-12. One pull request rewrote the acceptance criteria below, and each spec's revision history records the old text and the reason. The other findings (F2, F4, F6, F8) and D5 stay open, because they contest or add decisions that are the maintainer's.

| Gap | Finding | Status | Criteria changed |
|---|---|---|---|
| A command example must show that it worked | F1, first half | Addressed 2026-12-12 | DS-02 AC-5 |
| The fresh reader also tries the quick start | F1, second half | Addressed 2026-12-12 | DS-02 AC-8 |
| A gap request names the plan it came from | F3 | Addressed 2026-12-12 | DS-02 AC-1 |
| "Present" needs proof, and an empty folder does not count | F5, evidence half | Addressed 2026-12-12 | DS-01 AC-2, AC-3, AC-4 |
| The refresh ignores made-up examples and old history | F7 | Addressed 2026-12-12 | DS-03 AC-1, AC-2, AC-3, AC-10 |

## Verdicts

| # | Finding (Codex severity) | Verdict | Evidence checked | Where it lands |
|---|---|---|---|---|
| F1 | DS-02: example verification can pass on failure or run a real mutation (high) | Accept in part | DS-02 AC-5 accepts captured output with no exit status or expected result. AC-8 asks only the five questions, but the standard also has the cold reader follow the quick start (`documentation-standard.md` line 68). The mutation half is answered in principle: the standard and DS-02's Safety row already forbid running a step that changes anything outside a throwaway folder. What is missing is a rule that classifies such steps, for example push, merge, tag and publish | Batch revision to DS-02 AC-5 and AC-8 |
| F2 | DS-03: a yes is not tied to the patch it approved (high) | Accept in part | AC-9 applies fixes after a yes without re-checking the target text. `git status --porcelain` cannot see a new edit to a file that was already modified. With one maintainer, concurrent drift is rare, so the cheap fix is enough: re-check each target line before applying, and re-ask on any change. Rollback is the branch itself | Contests DS-03 D2 (report or apply) |
| F3 | DS-02: a gap id can resolve to a different target (high) | Accept | DS-02 AC-1 reads a bare `gap-NN` from "the newest plan". DS-01 AC-9 checks that ids are unique only within one plan | Batch revision: DS-02 AC-1 takes a plan file plus gap id and re-checks the gap's evidence |
| F4 | DS-03: the default scope skips unchanged documents that became false (high) | Accept | AC-8's since-tag scope misses `AGENTS.md`'s skill count when a skill is added, which is the exact case AC-3 uses. D1's own recommendation already says the mechanical checks are cheap enough to run everywhere | Contests DS-03 D1 (default scope): mechanical checks on every document, the judge on the since-tag scope |
| F5 | DS-01: the plan checker can certify false coverage (medium) | Accept in part | AC-2 never defines when a cell is `present`, so an empty folder could count. AC-4 passes on an empty finding list. The releases-folder half is a question, not a fix: the standard's technical Discover cell names a "release index" (line 13), while AC-10's "releases folder" comes from the maintainer's to-do list. `docs/internal/release-plans/INDEX.md` and the GitHub Releases may already meet the need | Batch revision for the evidence rule and clean fixtures; a question for AC-10 |
| F6 | DS-02: a required split breaks the one-page contract (medium) | Accept | AC-2 allows one substantive file plus one link. AC-3 requires other-kind content to go to a separate page, which makes two substantive files | New decision: a split is one run that may touch two pages, or a second run |
| F7 | DS-03: examples and historical claims read as stale facts (medium) | Accept | DS-03 itself cites `skills/plab-x/missing.md`, `--no-such-flag` and "Fifteen" as examples, so a literal matcher would flag the spec that defines it. A CHANGELOG count from a past release is true of its release | Batch revision: skip fenced examples and dated history, report ambiguous mentions as unverified, and pair each canary with a valid lookalike |
| F8 | Packaging leaves overlapping checks without an owner (medium) | Accept in part | DS-03 lists version parity as a non-goal, yet its Example 2 finds a version mismatch. That example should be a gate gap only, raised when refresh meets a version claim it does not check. The suggestion to compare a lens-only pilot first is idea-19 (run `plab-audit --lens=docs` before building `--plan`) in the ideas backlog | Contests DS-01 D1 (packaging) |
| F9 | The decision-page mapping approves more than a reply names (medium) | Accept; fixed 2026-11-25 | DOC-1 B (a planning skill) mapped to three skills, and DOC-1 A with DOC-2 B mapped to an option that includes refresh | Fixed in the approach note and DS-01 D1; DS-01 revision 2 |

## Raw output

The review below is Codex's output as returned, kept verbatim.

````text
# Codex Adversarial Review

Target: branch diff against 4db7d40
Verdict: needs-attention

Hold these drafts before implementation. The writer can pass with broken examples, the default refresh can miss stale claims it explicitly promises to catch, and neither write handoff binds the maintainer’s intent to the repository state it acts on.

Findings:
- [high] Example verification can pass on failure or execute a real mutation (docs/internal/release-plans/_unassigned/DS-02_docs-write/spec.md:111-121)
  The writer accepts captured output without requiring a successful exit or the expected result, and accepts a skip explanation for every command. The cold-reader criterion also requires only answers to five questions, while the ship standard requires attempting the quick start and reporting failed steps. The only stated execution boundary is a throwaway folder, yet the existing plab-ship quick start can push and merge through GitHub. Running from a disposable directory does not isolate that effect.
  Recommendation: Require isolated execution for eligible examples with fixture inputs, exit status and expected-result assertions. Mark skipped or failed examples as unverified, define which results block readiness, and test that publish, push and merge examples are never executed during verification.
- [high] Refresh approval is not tied to the patch or evidence reviewed (docs/internal/release-plans/_unassigned/DS-03_docs-refresh/spec.md:107-115)
  The criterion permits applying accepted fixes after a yes without checking that the target text, source evidence or branch is still the same. A flag can be restored after a deletion is proposed, or a maintainer can edit the same paragraph while the report is open. The approved patch could then remove correct guidance or overwrite the edit. The pre-approval porcelain check also misses content changes to a file that was already marked modified.
  Recommendation: Bind approval to the exact patch, branch and input fingerprints. Preflight all accepted fixes before writing, require renewed approval on drift, and specify rollback on partial failure. Verify pre-approval immutability with staged and working-tree content comparisons.
- [high] A gap ID can resolve to a different write target (docs/internal/release-plans/_unassigned/DS-02_docs-write/spec.md:79-100)
  The writer resolves a bare gap ID from the newest plan. The planner’s acceptance check requires unique IDs within one report, but never tests identity across runs. A replan can reuse an ID after its original gap disappears, or a newer plan can come from another worktree. The writer can satisfy its criterion by changing a different page from the one the maintainer selected.
  Recommendation: Require an explicit plan identifier with each gap ID, scope the artifact to its repository and snapshot, and revalidate the target and evidence before writing. Test reranking, resolved gaps, stale plans and plans from another worktree.
- [high] Default refresh skips unchanged documents with newly stale claims (docs/internal/release-plans/_unassigned/DS-03_docs-refresh/spec.md:109-115)
  The default scope selects changed documents and documents that cite changed files. Adding a skill requires no change to AGENTS.md and no cited path to the new skill, so the opening skill count can become false while the default run correctly skips it. The draft acknowledges this failure mode and defers wider mechanical coverage until a later run exposes misses.
  Recommendation: Run mechanical checks across all in-scope tracked docs by default and scope the model pass separately. Define coverage when no reachable version tag exists and test an unchanged count after adding a skill.
- [medium] The plan checker can certify false coverage (docs/internal/release-plans/_unassigned/DS-01_docs-plan/spec.md:103-126)
  The checker validates twelve rows and complete gap fields, but the criteria never define what makes a cell present or a surface documented. The reference fixture equates a directory with a page, so an empty folder can count. The mixed-kind criterion only validates the findings emitted, so an empty finding list passes. The live fixture also requires a releases folder even though the ship standard names a release index and this tree already has one.
  Recommendation: Define applicable cells and required evidence, define how an actual page maps to each public surface, and test expected findings and expected clean results against pinned fixtures. Replace the releases-folder assertion with a specific reader need the existing index fails to meet.
- [medium] The writer requires a split its one-page contract cannot always permit (docs/internal/release-plans/_unassigned/DS-02_docs-write/spec.md:100-109)
  An expansion that adds how-to content to one page and moves reference content to another requires two substantive file changes. The criteria allow one substantive change plus one link. The example only works by leaving the original how-to unchanged apart from a link, which leaves the requested expansion incomplete when it also contains valid how-to material.
  Recommendation: Decide whether a split is an explicitly authorized multi-page operation or a second run. Test a request containing both same-kind and other-kind additions, with the exact allowed changed files and expected outcome.
- [medium] Refresh can mistake examples and historical claims for stale facts (docs/internal/release-plans/_unassigned/DS-03_docs-refresh/spec.md:95-115)
  The mechanical criteria specify what a broken literal looks like, but omit how to tell whether the page asserts it as a current fact. The refresh spec itself contains a deliberately missing path, an invalid flag and a sample count. A literal matcher could report those fixtures and pass the planted-finding canaries. The same rule could propose replacing a historical release count with today’s count.
  Recommendation: Define how the checker resolves path bases, flag ownership and count scope. Preserve examples and historical claims, report ambiguous mentions as unverified, and pair each planted failure with a valid lookalike that must remain clean.
- [medium] Packaging leaves overlapping checks without an authoritative owner (docs/internal/release-plans/_unassigned/DS-01_docs-plan/spec.md:177-192)
  The proposed single skill lets the audit lens read plan facts, but leaves refresh’s overlapping staleness checks without a shared contract. The lens tests runnable examples, while refresh mainly checks whether names exist. Refresh also excludes version parity in scope, then requires a version-parity finding in its gate-gap criterion and example. Either command could give a different answer while meeting its own draft contract. One facts script can be shared regardless of how many command names are exposed.
  Recommendation: Assign one owner and evidence contract per shared check, including how refresh consumes parity-gate results and how ship verifies the release branch. Compare a lens-only pilot against the standalone plan using the same checks before choosing packaging.
- [medium] Prior decision replies are mapped to broader build approval (docs/internal/ideas/2026-11-24_docs-skills-approach.md:63-73)
  The approach maps a reply for a planning skill alone to the same option as approval for all three skills. It also maps lens-for-planning plus writer-now to an option that includes refresh, although the note says the prior decision page never covered curation and updating. If used as written, the crosswalk can turn a narrow answer into authorization for a mode that applies document patches.
  Recommendation: Carry forward only the capabilities each reply selects. Record refresh and patch application as separate unanswered decisions, then choose packaging and invocation rules for the capabilities the maintainer approves.

Next steps:
- Resolve capability ownership, release-gate boundaries and write permissions before selecting the command packaging.
- Replace structure-only checks with pinned positive and negative fixtures covering stale plans, changed evidence, failed examples and false findings.
````
