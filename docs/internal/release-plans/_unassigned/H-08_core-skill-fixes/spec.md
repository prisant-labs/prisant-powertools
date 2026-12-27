---
id: H-08
title: Fix the known gaps in the core skills
type: spec
status: fulfilled
created: 2026-12-27
updated: 2026-12-27
linked-effort: "the maintainer's decision of 2026-12-16 to ship eight named fixes and one description change, and the plan approved on 2026-12-27; both records are private"
linked-plan: null
linked-release: null
ac-count: 13
source-count: 12
requires-human-review: true
target-release: v0.19.2
priority: P2
---

# Spec: Fix the known gaps in the core skills

## Task Summary

**Status:** fulfilled. Released in v0.19.2
**Last updated:** 2026-12-27 by claude, all thirteen criteria shown in the pull requests
**Linked plan:** not yet planned
**Open questions:** none
**Revisions:** 0

### Acceptance Criteria Fulfillment

- [x] AC-1: The wrap skill's instructions are under 20,000 bytes and lose no rule
- [x] AC-2: CI fails when any skill's instructions pass 20,000 bytes
- [x] AC-3: The wrap and status facts read a version tag without a `v`
- [x] AC-4: A ship record accepts a note beside its undo point
- [x] AC-5: The continue skill's test never writes to the real script
- [x] AC-6: The resume check works after the log's branch is merged and deleted
- [x] AC-7: The wrap check accepts a log that lists a deleted file in its frontmatter
- [x] AC-8: A wrap starts only when the maintainer asks for one
- [x] AC-9: Each core skill has three behaviour tests, or a recorded reason
- [x] AC-10: The price file covers every current model
- [x] AC-11: The strict plugin validator passes in a clean clone
- [x] AC-12: The release guide lists the price check and the validator
- [x] AC-13: Every changed skill carries a version bump and its records

### Currently In Progress

None. The work is finished.

---

## Purpose

A review of this plugin on 2026-12-10 named eight gaps, most of them in the four skills the maintainer relies on: `plab-wrap-session`, `plab-continue-session`, `plab-resolve-open-items` and `plab-ship`. On 2026-12-16 the maintainer approved fixing all eight in one release, and approved a wrap that starts only on request [S1]. On 2026-12-27 the maintainer added two bugs that a later audit found, and a CI limit on the size of a skill's instructions [S2].

One of the eight gaps, the dash check, has its own spec: [H-05 (retire dash enforcement)](../H-05_retire-dash-enforcement/spec.md). It ships in the same release and is not repeated here [S2].

## Scope

### In Scope

1. The size of the wrap skill's `SKILL.md`, and a CI check that limits every skill's `SKILL.md`.
2. Five script or test defects in the wrap, continue, current-status and ship skills.
3. The wrap skill's description, and behaviour tests for the four core skills.
4. The usage audit's price file.
5. The strict plugin validator, and the release guide.

### Non-Goals

1. **A redesign of wrap or continue.** One list of open items, a shorter default log and a new resume screen wait for the maintainer's rulings [S3].
2. **A change to what a wrap does.** Shortening the instructions moves text and changes no rule [S2].
3. **The dash check.** H-05 (retire dash enforcement) owns it [S2].
4. **A looser path check in the log body.** Only the frontmatter is skipped. Whether body findings should become warnings stays open [S3].
5. **The validator in CI.** The CI machine does not have Claude Code [S2].

## Users / Actors

| Actor | Role | Interaction |
|---|---|---|
| Maintainer | Wraps, resumes and ships work | Sees fewer false failures, and no wrap that was not asked for |
| Running agent (Claude Code or Codex) | Follows the skills | Keeps the whole of the wrap instructions in a long session |
| CI | Checks every pull request | Rejects a skill whose instructions grow past the limit |

## Requirements

**Instructions and size**

1. `skills/plab-wrap-session/SKILL.md` is under 20,000 bytes with LF line endings. In a long session Claude Code can drop what comes after about that point, and the file is 35,467 bytes today [S1, S4].
2. A rule that leaves `SKILL.md` moves to a file under the skill's `references/`, and `SKILL.md` says when to read that file. History and reasons may move to `HISTORY.md` [S2].
3. A script in the `document-gates` job fails when any `skills/*/SKILL.md` is over 20,000 bytes [S2].

**Script and test defects**

4. `derive-log-facts.py` and `derive-status-facts.py` treat a tag such as `0.5.0` as a release tag, as well as `v0.5.0`. They still ignore `pre-merge/*` backups and floating tags such as `v1` [S5, S6].
5. `ship-check.py` reads the undo point as the first token of its cell and ignores a note after it. A cell whose first token is not a commit or a ref that git resolves is still a finding when `--repo` is given [S7].
6. `test-reconcile.py` proves its canary against a temporary copy of `reconcile.py` [S8].
7. When `origin/<the log's branch>` does not exist, `reconcile.py` compares with the remote's default branch. It says that the branch was merged when the default branch contains the log's commit. When it does not, the check says that it cannot tell, and stays broken [S3, S9].
8. `path-citation-check.py` does not evaluate the log's frontmatter, because `files-changed` properly lists files that the session deleted [S3, S10].

**Triggers and behaviour tests**

9. The wrap skill's description says that the skill starts only when the user asks to wrap or to write a session log. It no longer offers the end of a session, a switch of task or a blocker as reasons to start [S1].
10. Each of the four core skills has at least three behaviour cases, or `evals/README.md` records why it cannot. One new wrap case ends its work without asking for a wrap, and passes only when the skill stays quiet [S1, S11].

**Prices, validator and release guide**

11. `pricing.json` has a row for every model that Anthropic's published pricing page lists as current, and records the date and the source [S1, S12].
12. `CLAUDE.md` moves to `.claude/CLAUDE.md`, imports `../AGENTS.md`, and keeps its size limit in `.github/docs-budgets.json` [S2].
13. `docs/internal/build-test-release.md` gains two release steps: compare the price file with the published models, and run the strict validator in a clean clone [S2].

## Acceptance Criteria

**AC-1:** `git show HEAD:skills/plab-wrap-session/SKILL.md | wc -c` prints less than 20,000. A table in the pull request maps every rule removed from `SKILL.md` to the file that now holds it, and the skill's tests pass. [S1, S2, S4]

**AC-2:** The size check exits 0 on this repository. Canary: with one skill's `SKILL.md` padded to 20,001 bytes, it exits 1 and names that skill. It runs in the `document-gates` job and in `scripts/run-tests.py`. [S2]

**AC-3:** In a fixture whose nearest release tag is `0.5.0`, both facts scripts report `0.5.0`. With a nearer `pre-merge/2026-12-01-x` tag and a nearer `v1` tag, both still report `0.5.0`. [S5, S6]

**AC-4:** `ship-check.py` accepts an undo cell that holds a commit followed by a note, with and without backticks around the commit, and rejects an empty cell. With `--repo`, it rejects a cell whose first token git cannot resolve. [S7]

**AC-5:** `reconcile.py`'s bytes and modification time are the same before, during and after `test-reconcile.py` runs. The canary still fails when the rename hint is disabled in the copy. [S8]

**AC-6:** In a fixture whose log names a branch that was merged and deleted on the remote, `reconcile.py` counts the commits on the remote's default branch, says the branch was merged, and is not broken. In a fixture where the default branch lacks the log's commit, the check is broken and says it cannot tell. [S3, S9]

**AC-7:** A log whose `files-changed` lists a deleted file passes the path check. The same path cited in the Continuation Prompt is still a finding. [S3, S10]

**AC-8:** The new wrap case, which finishes a task without asking for a wrap, passes in three runs out of three. The existing wrap case that asks for a wrap also passes. [S1, S11]

**AC-9:** `evals/` holds at least three cases for each of the four core skills, or `evals/README.md` states the reason for fewer. The full suite's result, with its cost, is recorded in `evals/README.md`. [S1, S11]

**AC-10:** Every model on Anthropic's published pricing page that is offered as current has a row in `pricing.json`, and the file's date and source name that page. [S1, S12]

**AC-11:** `claude plugin validate . --strict` exits 0 in a fresh clone, and a Claude Code session in that clone can state a rule that only `AGENTS.md` holds. [S2]

**AC-12:** `docs/internal/build-test-release.md` lists the price comparison and the strict validator as steps before the release pull request. [S2]

**AC-13:** `python scripts/version-parity-check.py` and `python scripts/skill-drift-check.py --strict` exit 0 on the release pull request, and `CHANGELOG.md` describes each change. [model-inference]

## Behavior / Examples

### Example 1: Resuming after a merge

A log names the branch `feat/x`. The pull request merged and GitHub deleted the branch. Today the resume check reports BROKEN twice, because `origin/feat/x` is gone. Afterwards it reports the commits that landed on `origin/main` since the log, and says that `feat/x` was merged.

### Example 2: An undo point with a note

The cell reads `ea76e9a`, then "(the commit before the merge)". Today the record is rejected. Afterwards the checker uses `ea76e9a`.

### Example 3: Finishing without a wrap

The user says "thanks, that's everything for this fix". The skill stays quiet. The user says "wrap up". The skill starts.

## Non-Functional Requirements

| Category | Requirement | Source |
|---|---|---|
| Sequencing | H-05 (retire dash enforcement) merges before Requirement 1 is built, because it changes the self-check text that Requirement 1 moves. | [S2] |
| Proof | Each script fix starts with a test that fails on the code as it stands. | [S2] |
| Safety | No fix makes a broken check read as clean. | [S9] |

## Revisions

None yet.

## Sources & Evidence

- **[S1]** The maintainer's decisions of 2026-12-16 on the plugin review: ship the eight named fixes as one release, and reword the wrap description so that it starts only on request. Maintainer-local. Class A.
- **[S2]** The maintainer's approval of 2026-12-27 of the plan for this release, including the two audit bugs, the CI size limit and the full H-05 build. Maintainer-local. Class A.
- **[S3]** The audit of the wrap and continue skills of 2026-12-24, which measured both bugs and proposed the redesign that is out of scope here. Maintainer-local. Class A.
- **[S4]** `skills/plab-wrap-session/SKILL.md`, 35,467 bytes at `32b4ffe`. Class A.
- **[S5]** `skills/plab-wrap-session/scripts/derive-log-facts.py`, `RELEASE_TAG_GLOB` and `get_latest_tag`. Class A.
- **[S6]** `skills/plab-current-status/scripts/derive-status-facts.py`, `RELEASE_TAG_GLOB`. Class A.
- **[S7]** `skills/plab-ship/scripts/ship-check.py`, the Merged table parser and rules R4 and R8. Class A.
- **[S8]** `skills/plab-continue-session/scripts/test-reconcile.py`, the canary that writes to the real script and restores it. Class A.
- **[S9]** `skills/plab-continue-session/scripts/reconcile.py`, `check_commits_since` and its three states. Class A.
- **[S10]** `skills/plab-wrap-session/scripts/path-citation-check.py`. Class A.
- **[S11]** `evals/README.md` and the cases beside it. Class A.
- **[S12]** `skills/plab-usage-audit/references/pricing.json`, last checked against a table cached on 2026-10-06. Class A.

### Unverified Claims

- AC-13, the closing checks, follows this repository's release practice and was not named in the approval. Marked `[model-inference]`.

## Open Questions / Decisions

N/A - the maintainer settled this effort's choices on 2026-12-27.
