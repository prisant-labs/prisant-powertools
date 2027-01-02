# plab-wrap-session reference

Arguments, modes, output, rules, scripts and limits of the skill. To use it, see [the guide](README.md). For real output, see the [examples](examples.md).

## Synopsis

```text
/plab-wrap-session [quick|final|deep|blocked] [--organize]
```

| Argument | Default | Effect |
|---|---|---|
| `quick`, `final`, `deep` or `blocked` | `deep` | The mode of the log. See [Modes](#modes) |
| `--organize` | Off | Files the logs of closed months into `YYYY-MM/` folders, **instead of** a wrap. No log is written, no sweep runs and no closing summary is sent. See [Organize mode](#organize-mode) |

The skill starts from its name, or from the words "wrap up", "wrap session", "end of session", "session log", "close out" or "document this session". It does not start because work looks finished, the task changes or the session is blocked, although the agent may offer a wrap in one line. It is not manual-only.

## Modes

Every wrap is deep unless the skill records a specific reason for a lighter mode in the log. You can ask for any mode, in either direction. A valid reason is "trivial typo fix, clean tree, nothing pending from the maintainer" or "user asked for a quick wrap".

| Mode | Use it when | The log holds | Sweep |
|---|---|---|---|
| `deep` | Always, unless a reason is recorded | Everything in `final`, and four more sections | All five checks |
| `final` | The session was of middle length, low risk and had nothing autonomous | The full set of sections | All five checks |
| `quick` | The session was under 30 minutes, touched fewer than 3 files and made a trivial fix | Summary, Files Changed, Waiting on You and the continuation prompt | Check 2 only |
| `blocked` | An unresolved blocker ended the session | Summary, a Blocker section (what, who can unblock it, the impact), Waiting on You and the continuation prompt | Check 2 only |

## The log

### Where it goes

```text
_local/_session-logs/YYYY-MM-DD_HH-MM_<llm>_<brief-kebab-title>.md
```

| Part | Rule |
|---|---|
| `HH-MM` | The local time the wrap ran, not the time the session began. A session wrapped on Monday is named for Monday, so the newest handoff sorts first. The start goes in `session-start:` |
| `<llm>` | A short name: `claude`, `codex`, `gpt`, `gemini`, `grok` or `mistral`. The model's full name goes in the frontmatter |
| Folder | Every agent writes to the same folder. The skill creates it when it does not exist |
| Linked worktree | The main checkout's `_local/_session-logs/`, so the log outlives the worktree |
| Month folders | New logs are written flat. `--organize` files them into `YYYY-MM/` once their month closes. The file name never changes |
| Legacy folders | The skill always writes to the current folder. When `_agent-context/session-log/` or `AGENTS/session-log/` holds logs, it adds one migration note and moves nothing |

Prose in a log is not hard-wrapped. One paragraph is one line. Tables, code blocks and frontmatter keep their lines.

### Frontmatter

Every log carries frontmatter in three tiers. Tier 1 is in every log, and Tiers 2 and 3 are added when the data exists. The list of fields, with what each means and how it is found, is in [`frontmatter-schema.md`](../../../skills/plab-wrap-session/references/frontmatter-schema.md). It is the one list. `check-log.py` fails a log that lacks a Tier 1 field, and a test in CI fails when the template, `SKILL.md` or a script disagrees with it.

`derive-log-facts.py` supplies `date`, `machine`, `repo`, `branch`, `files-changed`, `commit-range`, `latest-tag`, `session-id`, `session-start` and `carried-from`. The agent writes `summary` (at most 120 characters), `type` (always `session-log`), `decisions-count`, and the rest.

| Field | Values |
|---|---|
| `session-type` | `bugfix`, `feature`, `refactor`, `research`, `planning`, `review`, `docs`, `autonomous` or `exploration` |
| `status` | `completed`, `interrupted` or `blocked`. The schema also lists `in-progress` |
| `resumed-from` | The file name of the log this session resumed from. Written only after `/plab-continue-session` ran in this session |
| `resumed-from-outcome` | `fulfilled`, `superseded` or `ignored`. Written only with `resumed-from`, and only into this log. A mixed session takes the closest of the three. A run of `ignored` says the handoffs are not being used. Nothing reads the field yet |
| `session-id`, `session-start` | From the session's transcript. Omitted when the script reports null, as under Codex |
| `carried-from` | The log whose Waiting on You and Parked items this wrap carried. Copied from the script's `carry-forward` line, never chosen |

Logs are cited by file name only, never by a path, because filing a log into a month folder would break a path.

### Sections

| Section | In | Holds |
|---|---|---|
| Summary | all | Two to four sentences. Names every log another session wrote while this one ran. Ends with the file name of a log this one supersedes, and whether it was archived |
| Work Completed | final, deep | What was done |
| Decisions Made | final, deep | Each decision with its reason, scaled to its weight |
| Files Changed | quick, final, deep | From git, grouped by purpose |
| Gitignored Outputs | final, deep | Work products in gitignored places, with a line each. Omitted when there are none |
| Verification | final, deep | What was tested, assumed and skipped. "Completed" is never written as "verified" |
| Outstanding Issues | final, deep | Blockers, risks and unfinished work |
| Hygiene Sweep | final, deep, and quick for its one check | The state found, one `auto:` line for each auto action, and each numbered proposal with its status |
| Waiting on You | all | Only what is blocked on you, each with a `(blocked since YYYY-MM-DD)` marker and links. `Nothing pending.` when empty. Never omitted |
| What's Next | final, deep | An ordered list, most important first. Names the one decision that unlocks the rest, when there is one |
| Continuation Prompt | all | In a fenced block |
| Evidence Index, Verification Detail | deep | The evidence for each claim, and a table of what was proved |
| Uncertainty Ledger | deep | One table sorted by blast radius, largest first. A row with high confidence and high blast radius is marked `(!)`. Every row names what would settle it. `Nothing material.` when empty |
| What You May Not Realize | deep | What the session saw and you did not. Every item cites a source from the session, or it is dropped. `Nothing surfaced.` when empty |
| Parked | when carried | Items that are not blocking you. Carried forward verbatim until resolved |

An item that has the word "optional" in front of it does not belong in Waiting on You. Put it in Parked, so that a real blocker does not hide among the others.

### The continuation prompt

The prompt is the most important output. It must be:

- **Copy-paste ready**, in a fenced block.
- **Specific**, naming exact files, branches and actions.
- **Bounded**, with one immediate action and then ordered steps.
- **Self-contained**, readable by a session that has seen nothing else.

"Continue where we left off" fails the rule. The prompt is verbose in every mode, quick included. A lighter prompt needs one sentence in the log that says why, such as "trivial typo fix; no context to carry forward". The prompt also repeats the Waiting on You list and every proposal still pending.

## Run order

| Step | What happens |
|---|---|
| 1 | `derive-log-facts.py` runs once, with `--fetch` in deep and final modes. If the session began with `/plab-continue-session`, `--resumed-from <file name>` is added |
| 2 | The skill judges the sweep, and drafts every proposal: hygiene findings, archiving a log this one supersedes, and updates to surrounding documents. They are numbered `H1` to `Hn` |
| 3 | The auto actions run, and each is recorded |
| 4 | The log is written. Every proposal reads `Status: unanswered` |
| 5 | `check-log.py` runs, and each finding is fixed |
| 6 | The closing summary is sent. When there are proposals, they follow it in the same message, and the last line says how to answer |
| 7 | Exactly the approved proposals are carried out, and nothing adjacent |
| 8 | The log is amended. Each status becomes `done`, `failed` with the result, or `declined`. A number you left out stays `unanswered` |
| 9 | `check-log.py` runs again on the amended log. A clean second run completes the wrap |

The log is written before any question so that a terminal closed during the question still leaves a complete log. Silence approves nothing. Only `ok`, `all y` or a phrase that says the same approves every proposal.

### Closing summary

About fifteen lines, copied from the log just written and never re-derived. It holds, in order:

1. Three to six bullets of what was accomplished.
2. The next three to five steps, most important first, with `(you)` on a step that waits on you.
3. One line: the number of items waiting on you and the date of the oldest, or `Nothing pending.`
4. The path of the log.

Quick and blocked logs have no Work Completed or What's Next section, so the summary takes those from Summary and the continuation prompt. A blocked wrap leads with the blocker and who can unblock it.

## Hygiene sweep

Detection is read-only. The five checks all read fields of the one `derive-log-facts.py` run.

| Check | Field | Looks for |
|---|---|---|
| 1. Remote | `check1-remote` | Ahead and behind counts, unpushed commits, remote branches, and tags that appeared without a local release. Parallel work from another checkout |
| 2. Working tree | `check2-worktree` | Uncommitted and untracked files, stashes and worktrees |
| 3. Release | `check3-release` | CHANGELOG content above the last released version, and version fields against the latest tag. The repository's own validation scripts are run separately, and a failure is reported, never fixed |
| 4. Documentation drift | `check4-doc-drift` | A skill that changed since the last release tag with no version bump, or with no `HISTORY.md` entry. With a documentation map in `docs/internal/docs-map.md`, `lib/docs-check.py` also runs read-only, and a finding in a document the session changed becomes a proposal |
| 5. Log store | `check5-log-store` | Logs of closed months that are not filed. Nothing is said when there are none. A name collision goes to Waiting on You |

Quick and blocked modes run check 2 only, and the log says what was skipped.

A check whose git command failed or ran out of time is shown as `BROKEN`, with the command and the reason, and never as an empty result. The skill runs that command once by hand. If it fails again, the log names the gap.

### Auto actions

Four actions run without asking, in this order. Each changes only this checkout, can be undone from what the log records, and is refused by git or the script when its condition fails.

| Rule | Command | When |
|---|---|---|
| `fetch-prune` | `git fetch --prune origin` | Deep and final modes, when `git remote prune origin --dry-run` lists a stale ref. The log records each ref and its SHA |
| `merged-branch` | `git branch -d <branch>` | `git branch -vv` marks the branch's upstream gone. `-d` refuses an unmerged branch |
| `worktree-prune` | `git worktree prune` | `git worktree list` marks an entry prunable |
| `log-store` | `organize-logs.py <store> --apply` | Check 5 reports moves and no collisions |

Everything else asks first: pushes, remote deletes, commits, tags, pointing the plugin marketplace at a new version (a repin), `git branch -D`, stash drops, file deletions and content edits.

### Surrounding documents

Before writing the log, the skill checks whether the session made another document stale. Each edit is a numbered proposal, and nothing is edited before you approve it.

| Document | Updated only when |
|---|---|
| `README.md` | A capability users can see changed |
| `CHANGELOG.md` | The change is worth a release: a new feature, a visible fix or a breaking change |
| Active plans | The order, scope or assumptions changed |
| Decision records | The session made an architectural decision. The skill proposes writing one |
| Agent memory | A durable fact outlives the session. The skill confirms it is recorded outside the log |

## Organize mode

`--organize` runs `organize-logs.py` on the store, first as a dry run. It shows you the plan, asks once, and moves files only after your yes.

| Situation | Behavior |
|---|---|
| The current month and the one before it | Never filed |
| The target file name already exists | Skipped, reported, and nothing is overwritten |
| A file that is not a session log | Left in place, and reported |
| A subfolder other than `YYYY-MM` | Never entered. `_capture/` and `_superseded/` are outside the corpus |
| Legacy log folders | Never touched |
| Anything | Never deleted. It only moves |

A second run does nothing. `/plab-continue-session` 1.3.0 and later reads month folders. Both skills ship in one plugin, so an install is never mismatched with itself.

## Files it reads

| File | Purpose | When it is missing |
|---|---|---|
| The git repository | Every fact about files, commits, branches, remotes, stashes and worktrees | The skill notes that git is unavailable and goes on with the session alone |
| The session's transcript, in Claude Code's projects folder | The session id, its start time and what was verified | `session-id` and `session-start` are null. The log has no session fields |
| The previous logs in the store | The carry-forward of Waiting on You and Parked items, and the logs another session wrote meanwhile | Nothing is carried, and the log starts fresh |
| `lib/session-logs.py` | The shared rules for the store, the carry-forward and concurrent logs | `derive-log-facts.py` stops with exit 2 and names the path |
| `docs/internal/docs-map.md` | The documentation map that turns on `docs-check.py` in check 4 | The documentation check does not run |
| `CHANGELOG.md`, `library.json`, `skills/*/SKILL.md`, `skills/*/HISTORY.md` | Checks 3 and 4 | Those checks report what is absent |
| `_local/_session-logs/_capture/*.jsonl` | Records of sessions that ended without a wrap, when a capture hook wrote them | Not used |

## Scripts

All are in the skill's `scripts/` folder. Run each with the skill's own folder, wherever the plugin is installed, and the project as an argument. Never assume they share a root. Exit 2 never means clean.

| Script | Does | Exit 0 | Exit 1 | Exit 2 |
|---|---|---|---|---|
| `derive-log-facts.py` | Prints the facts of a wrap: the frontmatter fields, the carry-forward, the five checks and the verification facts | Printed | Not used | The folder is not a directory, `lib/session-logs.py` is missing, or the file given to `--count-decisions` does not exist. A `BROKEN` fact does not change the exit code, because the rest of the facts are still good |
| `check-log.py` | Runs every gate of the log self-check in one call | Every gate passed | A gate found a real problem | A gate could not prove itself, or the log could not be read |
| `path-citation-check.py` | Checks that the paths cited in a log's body exist. Skips the frontmatter, because `files-changed` may list a deleted file. Proves its own detector first | Clean | A path does not exist | The detector failed its proof, or the log could not be read |
| `organize-logs.py` | Files logs into month folders. A dry run unless `--apply` | Done, or nothing to do | A target name already exists | Not used |

### Options

| Script | Option | Effect |
|---|---|---|
| `derive-log-facts.py` | `[project_root]` | The project to inspect. The default is the current folder. Never the plugin's own folder |
| | `--base <ref>` | The diff base. The default is the commit before the session began, from its transcript, then the upstream, then the latest tag, then none |
| | `--fetch` | Runs `git fetch --no-prune origin --tags` first. This is the script's only write |
| | `--json` | Prints JSON instead of the text digest. The agent reads the text form. Facts that could not be read are listed under `broken`, and their own fields are empty |
| | `--resumed-from <file name>` | The log this session resumed from. It becomes the first carry-forward rule. A name the script cannot find falls back to the newest log, and the digest says `resumed-from-not-found` |
| | `--gitignored-limit <n>` | Caps the gitignored files it lists. The default is 200 |
| | `--count-decisions <path or ->` | Counts the Decisions Made entries in a log. Kept for callers. `check-log.py` does this now |
| | `--session-id <id>`, `--transcript-dir <folder>` | Override the session's id and the transcript folder, for testing |
| `check-log.py` | `<log path>` | The drafted log |
| | `--repo-root <folder>` | The project being wrapped. The default is the current folder |
| | `--mode quick\|final\|deep\|blocked` | Which mode's gates apply. The default is `deep` |
| | `--json` | Prints JSON |
| `path-citation-check.py` | `--self-test-only` | Proves the detector and scans nothing |
| `path-citation-check.py` | `--repo-root <folder>` | The project being wrapped |
| `organize-logs.py` | `[store]` | The store. The default is `_local/_session-logs` |
| | `--apply` | Performs the moves |
| | `--today <YYYY-MM-DD>` | Overrides today's date, for testing |
| | `--json` | Prints the plan as JSON |

The digest of `derive-log-facts.py` is meant to be read once, whole. It prints every Waiting on You item verbatim and the whole `files-changed` list, because the log copies both. Each list that can grow without limit is capped at 10 lines, followed by a line that says how many more there are, and `--json` has them all. A session that changes several hundred files can pass 20,000 characters through `files-changed` alone.

### What `check-log.py` checks

| Gate | Fails when |
|---|---|
| `path-citations` | A citation that asserts a place does not exist. A citation with a path separator must exist as written. A backticked name with no separator is resolved from the repository root, and passes silently when it does not resolve. A bare word with an extension is prose. URIs, drive letters, home-relative and absolute paths, globs, placeholders, slash commands, git ranges and names ending in a version number are left out |
| `decisions-count` | The frontmatter count differs from the count of entries in Decisions Made. Skipped in quick and blocked modes |
| `summary-length` | The summary is missing or over 120 characters |
| `tier1-frontmatter` | A Tier 1 field is missing. `date`, `type`, `machine`, `repo`, `branch` and `summary` must also not be empty |
| `session-fields` | `session-start` is not an ISO 8601 time, `carried-from` holds a directory, `date` is not later than `session-start`, the file name's time is earlier than the `carried-from` log's, or `resumed-from` and `resumed-from-outcome` do not appear together with a valid value. Each rule is skipped when a value it needs is missing |
| `waiting-on-you` | The section is missing, an empty list does not say `Nothing pending.`, an item begins with "Optional", or an item lacks `(blocked since YYYY-MM-DD)` |
| `uncertainty-ledger`, `what-you-may-not-realize` | In deep mode, a section is missing or empty. `Nothing material.` and `Nothing surfaced.` count |

Three checks stay with the agent, because no script can judge them: the continuation prompt is readable by a session that has seen nothing else, the ledger is sorted by blast radius, and every item of What You May Not Realize cites a source.

## Limits

- It does not write a design record, project documentation or a release. It can propose a record or an update, and does nothing until you approve.
- It cannot prove what the session did not run. Verification says what was tested, assumed and skipped, and "tests not run" is a valid entry.
- The facts are only as good as git and the transcript. With neither, the log rests on the conversation alone.
- The closing summary is not a gate. `check-log.py` reads the log and cannot see the chat.
- Whether a lighter mode is justified, and whether a log covers the same arc as an older one, are judgments the skill makes and records. A script does not check them.
- A log never embeds a transcript. It names the transcript's path only.
