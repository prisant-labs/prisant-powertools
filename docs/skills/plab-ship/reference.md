# plab-ship reference

Arguments, output, rules, scripts and limits of the skill. To use it, see [the guide](README.md). For real output, see the [examples](examples.md).

## Synopsis

```text
/plab-ship [<branch|PR> ...] [--release] [--no-fetch]
```

The skill is manual-only. Claude Code reads that from `disable-model-invocation: true` in `SKILL.md`, and Codex from `policy.allow_implicit_invocation: false` in `agents/openai.yaml`. It is meant for a repository whose owner keeps a merge rule and a merge check outside the plugin, and it does one pass and stops.

## Arguments

| Argument | Values | Default | Effect |
|---|---|---|---|
| `<branch\|PR> ...` | A local branch name, or a pull request number such as `71` | None | The branches to ship. With none, the skill lists the candidates from its facts and asks which. With several, it works out the order from their dependencies, so a branch built on another ships after it |
| `--release` | A flag, with no value | Off | The maintainer's approval, for this run only, to publish a new version of what reaches the main branch. It takes no number and no size, because the model decides the version |
| `--no-fetch` | A flag | The skill fetches | Skips `git fetch`, which would otherwise hang when the remote cannot be reached. The comparison with the remote then becomes a named gap |

Merging needs no flag. Whether a merge may happen without asking is decided by your merge rule and its check, and not by this skill.

## What a run does

| Step | The skill | Script or file |
|---|---|---|
| 1 | Gathers the facts about the repository in one call, into a file outside the repository | [`derive-ship-facts.py`](#derive-ship-factspy) |
| 2 | Opens the run record before any merge, and appends each merge as it lands | [Output](#output) |
| 3 | Documents each branch on the branch, to the [documentation standard](../../../skills/plab-ship/references/documentation-standard.md), and runs the cold reader | `lib/docs-check.py`, where the repository has a documentation map |
| 4 | Runs the tests, the build and the repository's own validation scripts, and runs any script the branch changed against the real checkout | |
| 5 | Screens the branch | [`screen-branch.py`](#screen-branchpy) |
| 6 | Waits for CI, runs your merge check, and merges what passes | Your merge rule |
| 7 | Releases, if the run or the repository calls for it | [The version](#the-version) |
| 8 | Cleans up: closes or re-dates open items, deletes merged branches, removes clean worktrees | |
| 9 | Writes the plain-English summary, checks the record, and reports | [`ship-check.py`](#ship-checkpy) |

### When a branch merges

The skill merges only when all of these hold:

- The merge check ends in `VERDICT: merge`. The skill runs the check again before each merge, and once more if it reports the clean check as unknown.
- The documents match the change.
- The pull request has no unresolved review thread.
- No pending decision blocks the branch. A decision blocks a branch when the branch changes the decision's own entry, or when the decision names the branch's work. An edit elsewhere in the decision's document, such as a count, does not block. The facts report this as `touched: true` or `touched: false` for each decision. When the branch could not be compared, the skill treats every decision in the changed documents as touched.

The skill uses the merge command that the check prints, which carries `--match-head-commit`, with the merge method that the repository's history shows. Anything else stays open, and the record says why. If there is no merge rule in your instructions, or the check cannot run, the skill does not merge. A missing check is never a pass.

### Words used here

| Word | Meaning |
|---|---|
| Merge rule | Instructions you keep outside this plugin that say when an agent may merge without asking. On this plugin's maintainer's computer, the solo-repo merge rule |
| Merge check | The script that rule names, which tests one merge and ends in a verdict. On the maintainer's computer, `merge-check.py`, kept in a private configuration repository |
| `VERDICT: merge`, `VERDICT: ask` | The merge check's two answers. Only the first allows a merge. The second names the check that wants you, which the pages here call an ask |
| Undo point | The state of the main branch just before a merge: a backup tag or a commit hash. The report gives one for each merge |
| Layer | Who a document is for: human readers, technical maintainers, or agents |
| Pending decision | A question recorded in a spec or plan that is still open |
| Cold reader | A fresh agent on the Sonnet model, which reads only the documents and tries to use them. [The cold reader](../plab-docs-write/cold-reader.md) explains what it is and how to read its report |
| Canary | A deliberate fault used to prove that a check can fail. A check that cannot fail proves nothing |

## The version

Merging and publishing are separate permissions, and `--release` controls only publishing.

| You type | Merges | Publishes a version |
|---|---|---|
| `/plab-ship` | Yes, what passes the merge check | No |
| `/plab-ship --release` | Yes, what passes the merge check | Yes, once, for this run |
| `/plab-ship` in a repository that releases on merge | Yes, what passes the merge check | Yes, when a branch carries a version bump. The skill pushes no tag, and the release workflow tags and publishes after the merge |

You never type a number or a size. The model reads the diff and the CHANGELOG since the latest version tag, and not only the commit prefixes, and decides:

| What the changes do to someone already using the repository | The number that rises | From 1.4.2 |
|---|---|---|
| Fix behaviour or change documents only | Patch | 1.4.3 |
| Add something, and existing use still works | Minor | 1.5.0 |
| Break existing use, such as a renamed command, a removed flag or a changed file format | Major | 2.0.0 |

- **Below 1.0.0,** a breaking change raises the minor number, which is the Semantic Versioning convention, so 0.12.0 becomes 0.13.0. The skill moves to 1.0.0 only if the repository's own documents say its interface is stable.
- **The latest version tag** comes from `release.latest_version_tag` in the facts, and never from `git describe`, which returns backup tags. Only tags shaped like a version count, so a floating tag such as `v1` is not one.
- **The tag's shape** follows `release.tag_prefix` and `release.tag_parts`.
- **A version already bumped on a merged branch** is kept if the skill's own reading of the changes agrees. If it disagrees, the skill uses its own and says so.
- **A major version does not stop to ask.** The skill states the version and the reason before tagging, and records them on a `**Why:**` line.
- **The one time it asks** is when the repository has no version tag at all, because a first release also decides whether the repository versions at all.
- **The flag does not override anything else.** Failing tests, merge conflicts, deleted files and outside authors still stop a merge, and the flag does not carry over to a later run.

With `--release`, the skill releases through the repository's own path:

1. It bumps the version files and writes the CHANGELOG entry. If the main branch is protected, this goes through a pull request titled `chore(release): release vX.Y.Z`, so that the merge check recognises a release pull request. That pull request goes through steps 4 to 6 like any other branch.
2. It creates and pushes the tag, and confirms that each workflow named in `release.tag_workflows` succeeded.
3. It finishes the steps the repository documents in `release.release_docs` and its agent instructions, and names each step that only you can do. In a plugin repository it says what still has to happen before the new version loads, because merged is not installed.

Without `--release`, outside a repository that releases on merge, the skill creates no version, tag or release. The record's Release section says that the release was not approved.

### Letting `--release` merge a release pull request

A merge check that sees a release pull request asks you first, as a `release` ask. The flag answers that ask only if your merge rule says so. The rule lives in your agent's global instructions: for Claude Code, in `CLAUDE.md` or a file under `.claude/rules/` in your home folder, and for Codex, in `.codex/AGENTS.md` there. Add a sentence like this one to the rule, and to any copy of it for another harness:

> Running `/plab-ship --release` is the maintainer's yes for that run's tag and release. It answers a `release` ask from the merge check and no other check.

Until the rule says this, the skill stops at that ask and names it. Nothing publishes, and the report tells you why.

### A repository that releases on merge

A repository releases on merge when it carries both `RELEASING.md` and `.github/release-on-merge.json`. The facts report the answer as `release.on_merge`. With only one of the two files, the repository keeps the `--release` path. From version 1.2.0 the skill changes three things on this path:

- **No flag is needed.** For each branch, the skill decides whether it releases, while it documents the branch. It bumps the version for a change to what users run: a skill's `SKILL.md`, its scripts, its references, or `lib/`. It does not bump for internal material only, such as CI, internal documents, release plans or tests.
- **The version travels in the branch's own pull request.** The skill sets the version in every file that the configuration lists, fills each `Unreleased` cell in the skills' `HISTORY.md` files, adds the CHANGELOG section, and gives the pull request a conventional title: `fix(...)` for a patch, `feat(...)` for a minor, or a `!` for a breaking change. The repository's pull request checks size the bump from those titles. When the branch changes a skill's description or body, the skill also puts a `Behaviour evals: N/M passed` line in the pull request body, from a local `claude plugin eval . --no-publish` run.
- **The skill pushes no tag and creates no GitHub Release.** After the merge, the repository's release workflow reruns the tests on the merged commit, and then creates the tag and the Release together. The skill confirms that the workflow's run succeeded, and records the result.

The skill may hold a bump back, to release several pull requests together. When it does, the report's release item names every held-back bump and gives the reason, and the record says `release: on merge` and `version: none`, with a `**Why:**` line. The held-back skill's `HISTORY.md` row keeps reading `Unreleased`. The next branch that bumps fills those rows with its new version, and the pull request check sizes that version against every change since the last tag, so a held-back feature still raises the minor number when it ships.

`--release` adds nothing on this path. It keeps one meaning, the answer to the merge check's `release` ask, and only if your merge rule says so.

The release workflow contains a publish step and runs on every push to the main branch. A merge check that looks for such workflows therefore asks you before every merge in that repository, with or without a version. Until your merge rule says how to treat a repository that releases on merge, the skill stops at that ask on each branch and names it. The repository's own `RELEASING.md` says how to stop a release and how to undo a bad one.

## Output

| What | Where |
|---|---|
| The run record | `_local/_shipped/YYYY-MM-DD_<byline>.md`. The byline is two to six lowercase words that the agent chooses. The skill never overwrites a record, so it chooses another byline when the name is taken |
| The closing report | The session's final reply |
| The facts file | A temporary folder outside the repository |
| Merged branches, deleted branches and, with a release, a version | The repository, and GitHub |

The record is what a later review of your merge rule reads, so it is worth keeping. It is not a session log. It does not go in `_local/_session-logs/`, where `/plab-continue-session` would read it as one. It is written first and appended as each merge lands, because a list held only in the conversation does not survive a compaction. If `_local/` is not ignored by Git, the skill asks before writing, and offers to add it to `.gitignore`, because the record carries candid notes.

The closing report opens with a plain-English summary under two labels, `End-user value` and `Technical value`, with no file names, flags, ids or commits. Its other parts are, in order: what merged with each undo point, what stayed open and why, what needs your decision, the release, the documents updated, and what is unverified with the checker's result line. The skill also lists every merge in the final message: the repository, the pull request or branch, and the undo point.

### Sections of the record

The level-2 sections are exactly these, in this order. A section with nothing to say holds the word "None".

| Section | Holds |
|---|---|
| `## In Plain English` | An `**End-user value:**` line and a `**Technical value:**` line |
| `## Merged` | One row for each merge: branch, pull request with a short handle, commit, undo point, and what the merge check said. A note may follow the undo point in its cell |
| `## Left Open` | Each branch that did not merge, why, and the next action |
| `## Needs Your Decision` | Each decision a person must make, with its id, a short handle and its home document |
| `## Documents` | One `### <branch>` block for each merged branch |
| `## Release` | The version with its `**Why:**` line, the tag and the state of its workflows, and the steps only you can do. Without the flag, the words "Not approved for this run." |
| `## Cleanup` | Branches and worktrees removed, open items re-dated, and the final state of the tree |
| `## Unverified` | What was not checked, every gap from the facts, and any proposed documentation map |

The frontmatter holds `type: ship-record`, the `date`, the `repo`, `release` (`approved`, `not approved` or `on merge`), `version` (a version, or `none`) and the `model`. A version may be named only when `release` is `approved` or `on merge`. The worked example is [`skills/plab-ship/examples/sample-run/`](../../../skills/plab-ship/examples/sample-run/), and the full format is in [`references/record-format.md`](../../../skills/plab-ship/references/record-format.md).

### A Documents block

Each block holds a table of twelve rows, which are the three layers at four depths each, and four lines:

| Part | Holds |
|---|---|
| Layer and depth | Human, technical or agentic, and discover, use, understand or trust |
| State | `updated` (the file changed in this merge), `correct` (a file already covers it, and the skill read it), or `n/a` (with a reason of at least three words) |
| `**New surface:**` | Each new flag, command, path and skill name, in backticks, or the word "none". Each must appear in a human-layer file |
| `**Cold reader:**` | The result, or why it did not run |
| `**Verification:**` | What the tests and CI showed |
| `**Screen:**` | The result of `screen-branch.py` |

The twelve cells, and what each one asks of a change, are in [`references/documentation-standard.md`](../../../skills/plab-ship/references/documentation-standard.md). A fix that changes no behaviour owes its CHANGELOG line and any cell it touches. A feature owes every cell considered on its merits. A breaking change also owes a migration path.

## Files it reads

| File | Purpose | When it is missing |
|---|---|---|
| `docs/internal/docs-map.md` | The documentation map: which files belong to which layer | The skill detects a map, reports `source: detected`, and proposes the map in the record's Unverified section |
| Your merge rule, in your agent's instructions | The command that runs the merge check | The skill does not merge |
| `RELEASING.md` and `.github/release-on-merge.json` | Whether the repository releases on merge | The repository keeps the `--release` path |
| `CHANGELOG.md`, `library.json`, `package.json`, `pyproject.toml`, `Cargo.toml`, `plugin.json`, `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `manifest.json` | The version files and the unreleased changes | Not reported |
| `OPEN.md`, `docs/OPEN.md`, `TODO.md`, `BACKLOG.md` | Open items that this work may touch | The report says the repository has no such file |
| `docs/internal/release-plans/release-checklist.yaml`, `RELEASING.md`, `docs/RELEASING.md`, `docs/releasing.md` | The release steps the repository documents | Not reported |
| `.github/workflows/*` | Workflows that fire on a pushed tag | Not reported |
| `skills/plab-resolve-open-items/scripts/gather-backlog.py`, in the plugin | The pending decisions | A named gap |
| `lib/docs-map.py`, in the plugin | The documentation map rules | `derive-ship-facts.py` exits 2 |

### The documentation map

A map at `docs/internal/docs-map.md`, or at the older `.claude/plab-ship.local.md`, has up to four lines of comma-separated globs between two `---` lines. A line that you leave out keeps its default. In a glob, `*` also matches `/`.

```markdown
---
human: README.md, CHANGELOG.md, docs/skills/*
technical: docs/internal/*, docs/status-skills.md
agentic: AGENTS.md, CLAUDE.md, skills/*/SKILL.md, skills/*/references/*
not-docs: evals/*, */examples/*, docs/internal/release-plans/*/*, docs/internal/ideas/*
---
```

The detected map leaves out specs, plans, release plans and idea notes under `docs/internal/`, because they record what was intended and are supposed to age. A `not-docs` line in your own map replaces the detected one whole, so repeat those globs if you want them. Where the map came from a settings file, step 3 also runs `lib/docs-check.py`, which reads and never writes. The skill fixes each finding in a document that the branch changed, names every other finding in one line under Unverified, and never lets one block a merge. When that check exits 2, the skill records "docs check: broken". Without a map of its own, it records "docs check: not run, no documentation map".

## Scripts

The skill runs these for you, from its `scripts/` folder. `test-ship-scripts.py` tests the first two on throwaway repositories, and is left out below.

| Script | Does | Exit 0 | Exit 1 | Exit 2 |
|---|---|---|---|---|
| `derive-ship-facts.py` | Gathers the facts for the run | The facts were gathered | Not used | The target is not a repository, or a required step failed |
| `screen-branch.py` | Screens one branch's added lines | Clean | Findings | The range could not be read |
| `ship-check.py` | Checks the run record | Clean, after the self-test passed | A rule failed | The self-test failed, or the record could not be read |

Exit 2 never means clean. You can run each script yourself, as the [examples](examples.md) do.

### derive-ship-facts.py

```text
derive-ship-facts.py [--repo <root>] [--json] [--out <file>] [--no-fetch] [--gh <exe>]
```

| Option | Default | Effect |
|---|---|---|
| `--repo <root>` | The current folder | The repository to read |
| `--json` | Accepted, with no effect | The output is always JSON |
| `--out <file>` | The facts print to the screen | Writes the JSON to a file, which belongs outside the repository, and prints one summary line |
| `--no-fetch` | The script fetches | Skips `git fetch`, which otherwise waits for up to 60 seconds. The skipped fetch becomes a named gap |
| `--gh <exe>` | `gh` | The GitHub CLI executable. The tests name an absent one |

The script writes nothing except the `--out` file. It runs `git fetch --prune`, which updates and removes your copies of the remote's branches. No file and no local branch changes. A source that cannot be read becomes a named gap, never an empty result.

The facts hold these top-level keys. The skill puts every entry of `gaps` under Unverified in the record.

| Key | Holds |
|---|---|
| `repo`, `root`, `branch`, `default_branch`, `head` | Which repository and which branch. `repo` is `owner/name` when the repository has a GitHub remote |
| `tree_clean`, `dirty_files`, `upstream` | The working tree, and how far the branch is ahead of and behind its upstream |
| `record_dir`, `record_dir_ignored`, `tracked_local_files` | Where the record goes, whether Git ignores that folder, and any tracked file under `_local/` |
| `release` | The latest version tag, its prefix and number of parts, the commits since it (at most 200), the unreleased CHANGELOG lines, the version files, the workflows that a tag triggers, the release documents, `plugin_repo` and `on_merge` |
| `open_item_files`, `worktrees` | The open-item files found, and each worktree |
| `local_branches`, `pull_requests` | Each branch and each open pull request (at most 50) with its checks and the number of unresolved review threads. Each carries `decisions_in_diff` |
| `pending_decisions` | The open decisions: id, title, home document, status and age in days |
| `doc_map` | The globs, the source (`settings` or `detected`), and how many tracked files each layer holds |
| `gaps` | Each source that could not be read, and why |

The latest version tag is found by listing the tags in the current branch's history and keeping only those shaped like a version, sorted by number, because `git describe` returns backup tags named `pre-merge/<date>-<branch>`. Measured in one repository on 2026-11-05, a check that started from a backup tag saw 8 changed files, where the true range since the last release held 1,149.

### screen-branch.py

```text
screen-branch.py [--repo <root>] --range <base>..<head>
```

| Option | Default | Effect |
|---|---|---|
| `--repo <root>` | The current folder | The repository to read |
| `--range <base>..<head>` | Required | The branch's commits. The two dots are required |

The screen reports three kinds of finding, and names the file and the rule but never the value, so a log that quotes its output cannot leak what it found.

| Finding | When |
|---|---|
| `tracked-local` | Any file under `_local/` is tracked at the branch's head |
| `sensitive-name` | The branch adds or changes a file whose name usually holds a credential: `.env`, `.env.*`, `*.pem`, `*.key`, `*.p12`, `*.pfx`, `id_rsa`, `id_ed25519`, `credentials.json`, `.credentials.json`, `credentials.yml`, `.npmrc` or `.pypirc`. `.env.example`, `.env.sample` and `.env.template` pass |
| `credential-pattern` | An added line matches one of thirteen shapes: `aws-access-key`, `github-token`, `anthropic-key`, `openai-style-key`, `google-api-key`, `slack-token`, `gitlab-token`, `stripe-live-key`, `npm-token`, `aws-secret-key`, `bearer-token`, `private-key-block` or `assigned-secret`. The last is a key, secret, token or password name assigned a quoted value of at least 16 characters. The line says how many added lines matched |

It reads only the lines that the range adds. It reads a file's header only before its first hunk, so a line that begins with `++ ` is not taken for a new file, and it asks Git for plain names, so a file with an accent in its name is read like any other.

### ship-check.py

```text
ship-check.py <record.md> [--repo <root>]
ship-check.py --self-test
```

| Option | Effect |
|---|---|
| `<record.md>` | The record to check |
| `--repo <root>` | Compares the record with the real commits, which rules R8 to R10 need. Without it they are skipped, and the result line says so |
| `--self-test` | Proves the rules against the committed sample only |

Every run proves the rules first, against the committed sample and one mutation for each rule, so that a rule that has gone blind stops the run. CI runs that proof on every pull request.

#### The rules of ship-check.py

| Rule | Fails when |
|---|---|
| R1 | The file is not `_local/_shipped/YYYY-MM-DD_<byline>.md`, with a byline of two to six lowercase words joined by hyphens |
| R2 | A frontmatter field is missing or wrong, the date does not match the file name, or a version is recorded without approval or `on merge` |
| R3 | A section is missing, renamed or out of order |
| R4 | A Merged row has no branch, commit hash or undo point |
| R5 | A merged branch has no block, a cell is missing, a state is unknown, or a cell lacks its path or its reason |
| R6 | A block has no `**Cold reader:**` line or no `**New surface:**` line |
| R7 | A version is not named in the Release section with a `**Why:**` line, an unapproved release is not stated, or an `on merge` record with no version gives no `**Why:**` line |
| R8 | A file listed as `updated` did not change in that merge, a changed document is not listed, or a `correct` file does not exist. A document is a file ending in `.md`, `.mdx`, `.rst`, `.adoc` or `.txt`, outside `_local/` and outside what the documentation map lists as `not-docs` |
| R9 | A new-surface token appears in no human-layer file that the record names. The checker adds the flags and skills it finds in the diff: `add_argument` definitions, `argument-hint` lines, and added `skills/<name>/SKILL.md` files |
| R10 | A recorded version has no tag |
| R11 | In Plain English lacks either value line, a line is under eight words, or it holds a backtick, reference id, commit hash, flag or file name |

R11 is a proxy for plainness. It rejects the common ways a summary stops being plain, and it cannot prove that a person understands the summary.

| What you see | What to do |
|---|---|
| R2 or R7 on an `on merge` record | The record says `release: on merge` but has a version with no `**Why:**` line, or no version and no `**Why:**` line saying why nothing was bumped. Add the line to the Release section |
| R8 | The record and the real commits disagree. Correct the record, or ship the missing document on a new branch |
| R9 | A new flag or skill appears in no human-facing file. Document it |
| R11 | Rewrite the summary to say what the thing does, and not what it is called |
| Any other rule | The record's format is wrong. Correct the record, and run the check again. `references/record-format.md` says what each rule wants |
| Exit 2 | Treat the record as unverified. The line above the exit names the cause |

## More symptoms

The guide lists the common ones. These are rarer.

| What you see | Why | What to do |
|---|---|---|
| `VERDICT: ask` naming a check other than `release` | That check found something the skill must not decide | Read what it reported. The branch stays open |
| The cold reader reports a gap that cannot be fixed now | The documents do not yet work for a new reader | The skill fixes the gap before the merge, or records why not under Unverified. Read that section |
| `VERDICT: ask` naming `release`, in a repository that releases on merge | The release workflow publishes on every push to the main branch, so the check asks on every merge there | Merge by hand, or amend your merge rule for repositories that release on merge |
| After a merge that carried a version, the release workflow's run failed, or no tag appeared | The tests failed on the merged commit, or a step failed while publishing, or while pointing the plugin marketplace at the new version (the repin). Nothing is tagged until the tests pass | Read the run's log. Fix the cause on a new branch. The next merge reruns the decision, and a tag that exists without its Release gets only the Release. The repository's `RELEASING.md` covers a failed repin and undoing a bad release |
| The record says `release: on merge` and a version, and R7 fails | The Release section has no `**Why:**` line | Add the line |

## Limits

- The merge rule and the merge check are not part of this plugin. Without them the skill documents and verifies, and then leaves the branch open.
- `screen-branch.py` is a pattern screen. A clean result means that none of the known shapes matched, and never that the branch holds no secret. A password written without quotes is one it does not find.
- `ship-check.py` proves presence and not quality. R8 and R9 prove that a document changed and mentions each new thing. Only the cold reader tests whether the documents work for someone new.
- The skill makes one pass and stops. It does no new feature work.
- A branch that holds someone else's work is left open, because the merge check sends outside authors to you.
- The skill never rewrites history and never force-pushes. It never edits the merge rule or its list of repositories to get a merge through. A matched secret value is never printed.
- A matched finding that is a false alarm cannot be overridden by the skill. Merge that branch yourself.
- No version, tag or release is made without `--release`, except in a repository that releases on merge, where the release workflow and never this skill creates the tag and the Release.
