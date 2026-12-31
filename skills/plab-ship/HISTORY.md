# History - plab-ship

| Version | Date | Release | Type | Summary |
|---|---|---|---|---|
| 1.4.0 | 2026-12-31 | Unreleased | changed | The documentation map is read from `docs/internal/docs-map.md`, and from the older `.claude/plab-ship.local.md` when that is missing. The facts name the file that was read. A mistake in the map is reported. `ship-check.py` asks the map's own rule what a document is, so a change to the map alone no longer has to be listed as a documentation update. |
| 1.3.1 | 2026-12-27 | v0.19.2 | fixed | `ship-check.py` accepts a note beside the undo point in a record's Merged table. |
| 1.3.0 | 2026-12-15 | v0.18.0 | added | Step 3 runs `lib/docs-check.py`, which finds documentation that is no longer true, read-only, in a repository that has a documentation map. The documentation map moved to `lib/docs-map.py`, shared with the documentation check. Without a settings file, specs, plans, release plans and idea notes under `docs/internal/` no longer count as documentation. The credential screen reads two kinds of line it used to miss, and knows five more shapes. `derive-ship-facts.py --repo` accepts a relative folder. |
| 1.2.0 | 2026-12-12 | v0.17.0 | added | In a repository that releases on merge (`RELEASING.md` and `.github/release-on-merge.json`), the skill needs no flag, decides per branch whether to bump by a stated default rule, carries the version in the branch's own pull request, and pushes no tag. The facts report `release.on_merge`, and the record accepts `release: on merge`. Phase 5 of RL-01 (release on merge). |
| 1.1.0 | 2026-11-15 | v0.14.1 | fixed | A pending decision blocks a branch only when the branch changes that decision's own entry. The facts report `decisions_in_diff` on each local branch and pull request, with `touched` true or false. |
| 1.0.0 | 2026-11-06 | v0.13.0 | added | First version, specified by SH-01 (the ship skill). Documents, verifies, screens and merges finished branches in one pass, with an optional `--release` whose version the model decides, and writes a checked run record to `_local/_shipped/`. Manual invocation only. |

## 1.3.0 - 2026-12-15

**Added: the documentation check.** In a repository with a documentation map, step 3 runs `lib/docs-check.py` read-only. The skill fixes findings in documents the branch changed, and names findings elsewhere under Unverified without blocking the merge.

**Changed: the documentation map has one home.** The documentation map moved to `lib/docs-map.py`, shared with the documentation check. Without a settings file, specs, plans, release plans and idea notes under `docs/internal/` no longer count as documentation. `derive-ship-facts.py` loads the file by path and exits 2 when it is missing. `ship-check.py` reads the same map for rule R8, in place of its own copy of the exclusions, so a record that leaves out a planning file passes and a repository's own `not-docs` line counts in the final check too.

**Why planning files left the default.** They record what was intended when they were written, so a ship that counted them as documentation counted pages nobody is expected to keep current. The maintainer decided this as DS-01 D8 (whether planning files are documentation).

**What does not change.** A repository whose `.claude/plab-ship.local.md` sets all four layers reports the same map as under 1.2.0; on this repository the `doc_map` facts were compared before and after and are equal.

**Fixed: two holes in the credential screen.** `screen-branch.py` took an added line that starts with `++ ` for the header of another file, because git shows it as `+++ `, and read nothing after it in that file. It also skipped every file whose name holds a letter outside ASCII, because git quotes such names. It now reads a header only before a file's first hunk, and asks git for plain names. An independent review of `/plab-docs-write`, whose screen had the same fault, found both. The screen also knows GitLab, Stripe and npm tokens, AWS secret keys and bearer tokens.

**Added: a link to the cold reader's explanation.** The documentation standard points to a page on what the cold reader is and how to read its report.

**Fixed: a relative folder after `--repo`.** `derive-ship-facts.py --repo demo` applied the folder twice, once as the working folder and once for Git, and stopped with "not a git repository". The skill gives a full path, so no run was affected.

## 1.2.0 - 2026-12-12

**Added: a repository can release on merge.** Through 1.1.0, a version needed `--release`, and the skill then opened a separate `chore(release)` pull request and pushed the tag itself. Under RL-01 (release on merge), a repository that carries both `RELEASING.md` and `.github/release-on-merge.json` releases through its own workflow instead, which reruns the tests on the merged commit and then creates the tag and the GitHub Release together. Two components pushing tags would race, so in such a repository the skill pushes none.

What changed in the skill:

- `derive-ship-facts.py` reports `release.on_merge`, true only when both files exist, so a half-done opt-in keeps the manual path.
- Step 3 now states the default bump rule, which RL-01's AC-15 requires: bump for a change to what users run (a skill's `SKILL.md`, its scripts, its references, or `lib/`), do not bump for internal material only (CI, internal documents, release plans or tests), and name every held-back bump in the report. When a branch releases, the bump, the CHANGELOG section, the filled `Unreleased` cells and the eval line travel in its own pull request, under a conventional title whose type matches the size, because the repository's pull request check sizes the bump from the titles.
- Step 7 is titled "Release". In an opted-in repository it confirms the release workflow's run and records the result; elsewhere it is the `--release` path, unchanged.
- The constraint "No version without the flag" carries the exception for an opted-in repository, so no sentence in the skill forbids what the pipeline does (AC-14).
- `ship-check.py` accepts `release: on merge` in R2, and R7 requires a `**Why:**` line when such a record carries no version, so a held-back bump cannot be recorded without its reason. Both are proved by the self-test against the committed sample, with one mutation each.

**What does not change.** A repository without both files behaves exactly as under 1.1.0. This repository does not opt in until RL-01's Phase 7, so the on-merge path is proved here by tests and fixtures only, not yet by a live run.

## 1.1.0 - 2026-11-15

**Fixed: a count line no longer stops a merge.** Through 1.0.0, a pending decision blocked any branch whose diff held the decision's home document. On 2026-11-15 that stopped a merge in a template library that every check had passed: the branch added four decision records, so it moved the decision-record count in the project plan, and the plan is also where four unrelated open decisions live. The maintainer approved the merge and asked for the rule to be narrowed.

`derive-ship-facts.py` now diffs each local branch and each pull request against its base, restricted to the home documents of pending decisions. A changed line touches a decision when it holds the decision's id as a whole word, or its full title, which is how a decisions-table row or a waiting bullet reads. Each branch and pull request carries `decisions_in_diff`, one entry per decision whose home it changes, with `touched` true or false. The skill blocks only on `touched: true`, and treats a branch that could not be diffed (`null`) as touching every such decision.

**What it does not catch.** An edit to prose about a decision that names neither its id nor its title, such as a paragraph below the table, reads as untouched. The skill therefore still asks the agent to read the home document's hunks once before merging through a `touched: false`.

**Proof.** A new test builds three branches over one decisions table: a count edit, an edit to the decision's row, and a README edit. It failed with all three cases before the change and passes after. On the real repository, the 2026-11-15 merge range reports its four decisions untouched, and the commit that first wrote those decision rows reports all four touched.

## 1.0.0 - 2026-11-06

**Added: the skill.** The maintainer had been pasting one prompt to close out work, in 8 sessions across 6 repositories between 2026-10-28 and 2026-11-05, and asked for it to become a skill. A measurement of those sessions shaped three departures from the prompt: the secret and `_local/` checks became a script that runs before the merge, because a scanner ran in 0 of 8 sessions and a `_local/` check in 1 of 8; the session-long approval became one pass, because two sessions ran about 40 hours through 3 compactions; and the merge list moved to a record written as merges happen, because a list held in the conversation does not survive compaction.

The maintainer also ruled that `--release` takes no number and no size, and that the model decides patch, minor and major itself, so a major version does not stop to ask.

The closing report opens with a plain-English account of everything the session accomplished and the ship delivered, split into end-user value and technical value, at the maintainer's request of 2026-11-06. The record carries it too, and rule R11 rejects a record without both lines, or one naming files, flags, ids or commits.

**Fixed before release: a quoted flag read as a new flag.** The first real run of `ship-check.py --repo`, on the delivery of this skill, failed R9 on `--example-flag`, which is text inside the self-test's own fixture and defines nothing. Fixture runs had missed it, because no fixture held a flag quoted in a string. The pattern now anchors to the start of the statement, and the fixture holds a quoted flag as an anti-canary, which broke the self-test before the fix. The version stays 1.0.0, because 1.0.0 has not been released.
