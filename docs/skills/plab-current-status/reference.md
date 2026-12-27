# plab-current-status reference

Arguments, output, rules, scripts and limits of the skill. To use it, see [the guide](README.md). For real output, see the [examples](examples.md).

## Synopsis

```text
/plab-current-status [<byline>] [--no-fetch]
```

The skill is manual-only. Claude Code reads that from `disable-model-invocation: true` in `SKILL.md`, and Codex from `policy.allow_implicit_invocation: false` in `agents/openai.yaml`.

## Arguments

| Argument | Values | Default | Effect |
|---|---|---|---|
| `<byline>` | Two to six lowercase words joined by hyphens, such as `export-blocked-on-two-answers` | The agent chooses one | The last part of the snapshot's file name. It should say what the snapshot found, so `status-update` is a poor one |
| `--no-fetch` | A flag | The skill fetches | Skips `git fetch`. The comparison with the remote is then as of your last fetch, and the snapshot lists that as something it does not know |

## Output

The skill writes one file in the repository. The facts it gathers go to a temporary folder outside it. It never edits an older snapshot, and it never overwrites one. When a file of that name exists, it picks another byline.

```text
_local/_status/YYYY-MM-DD_<model>_<byline>.md
```

The path is in the repository's root folder. `<model>` is the id of the model that wrote the snapshot, without its vendor prefix and in lowercase: `claude-opus-5-5` becomes `opus-5-5`. Only a file of exactly this shape counts as an earlier snapshot. A note that you wrote by hand in the same folder is never read as one.

When `_local/_status/` is not ignored by Git, the skill asks before it writes, and offers to add `_local/` to `.gitignore`. A snapshot holds paths from your computer and frank notes, so it should not be committed.

### The frontmatter

| Field | Holds |
|---|---|
| `type` | `status-snapshot` |
| `date`, `model` | The same as in the file name |
| `repo`, `branch` | The repository's name, and the branch |
| `head` | The commit, in seven characters |
| `level` | `git-only`, `logs` or `decisions`. See [the level](#the-level) |
| `previous` | The earlier snapshot's file name, or `none` |
| `waiting`, `pending-decisions`, `next` | The total number of items in each of those sections, before the cap of ten. A tool can read these without reading the text |

### The body

A title, `# Status: <repo>, YYYY-MM-DD`, then a paragraph that begins `**As of YYYY-MM-DD.**`. The paragraph gives the commit, the branch, how the branch compares with its upstream and whether a fetch ran, the state of the working tree, the nearest release tag, and each open pull request with its check state. It names the sources the agent read, and it explains the confidence marks: high means checked against a file or a command's output, medium means a reasonable reading of one, and low means judgment. A failing open pull request counts as work, and appears under What's Next, or under Waiting on You when only you can fix it.

Nine sections follow, with these exact headings, in this order.

| Section | Holds |
|---|---|
| `The Answer` | Three to five sentences on where the project is and the one thing that matters most next |
| `Changed Since Last Status` | The earlier snapshot's file name, then what shipped, opened, was decided and still waits. With no earlier snapshot it says so, and describes the window it used instead |
| `Waiting on You` | A ranked list of what only you can do: answers, actions and approvals |
| `What's Next` | A ranked list of work an agent can do, including what becomes possible once a waiting item is answered |
| `Pending Decisions` | A ranked list of every pending decision, each with its id, a short handle, its home file, its age and a recommendation when its home gives one |
| `Recent Decisions` | A bulleted list of decisions answered inside the window, or "None in the window." |
| `Accomplished` | What shipped inside the window |
| `Where the Project Is` | One line for each stream of work, with its state |
| `What I Don't Know` | Every gap the facts list, by name, and anything else the agent could not establish |

### Ranked items

A ranked item is one numbered line. It opens with a bold handle, gives the facts, and ends with `Why here:` and the reason it sits above the next item. For example, a line from the committed sample:

```text
1. **Answer EX-02 D1 (column order).** PR #88 cannot be finished until it is set. Why here: it is the only item blocking work in flight.
```

The order is: what blocks work in flight, then what blocks a release, then the oldest, then the cheapest to settle. A section shows at most ten items. When there are more, an unnumbered line after the list says how many more there are and where they are written down, such as in the output of `/plab-resolve-open-items --backlog`.

Every item under `Pending Decisions` and `Recent Decisions` names its home file in backticks and pairs its id with a handle. "EX-02 D1 (column order)" is right, and "D1" alone is not.

## Rules

### What a snapshot must satisfy

`status-check.py` checks a snapshot against eight rules.

| Rule | The snapshot fails when |
|---|---|
| R1 | The file is not in a `_local/_status/` folder, or its name is not `YYYY-MM-DD_<model>_<byline>.md` with a byline of two to six words |
| R2 | A frontmatter field is missing, the type is not `status-snapshot`, the date or model differs from the file name, the level is not one of the three, `previous` is neither a snapshot's file name nor `none`, or a count is not a whole number |
| R3 | The "As of" paragraph is missing, or the sections are not exactly the nine above, in that order |
| R4 | A numbered item in a ranked section has no `Why here:` |
| R5 | A ranked section's numbered items do not equal its frontmatter count, or ten when the count is larger |
| R6 | A list item under `Pending Decisions` or `Recent Decisions` names no home file in backticks |
| R7 | `Changed Since Last Status` does not contain the earlier snapshot's file name. When `previous` is `none`, it fails when the section does not say "no previous" snapshot exists |
| R8 | With `--facts`, `What I Don't Know` does not mention every gap that the facts list |

### What the skill must do

- **Facts, not memory.** A fact about the repository comes from the facts script. When the script did not report it, the agent reads it from a source the facts name, or lists it under `What I Don't Know`.
- **Read only what the facts name.** These are the earlier snapshot, every session log written since it (or the newest log when there is no earlier snapshot), the "Open Questions / Decisions" section of each document that is the home of a decision it will show, and, at level `git-only`, the root `README.md`. The agent does not search the repository for more.
- **Report decisions and never answer them.** Answering is the job of [`/plab-resolve-open-items`](../plab-resolve-open-items/README.md).
- **A reference id carries a handle.** The skill never writes a bare id such as `D1` or `PR #88`.
- **Silence is not clean.** A source that could not be read is a named gap.
- **Stop on exit 2.** When the facts script exits 2, the skill reports the cause it names, and writes nothing from memory.

## The facts

`derive-status-facts.py` reads the repository once and reports everything the snapshot states about it. These are its top-level fields, which you see with `--json`.

| Field | Holds |
|---|---|
| `schema`, `today` | The version of the layout, and today's date |
| `repo` | The repository's root and name |
| `level` | See below |
| `git` | The branch, whether the head is detached, the head commit, the count and first lines of changed files, the fetch result (`ok`, `failed`, `skipped` or `no-remote`), the upstream with how far ahead and behind, the nearest release tag with its date, and up to 50 commits since that tag and since the window began |
| `pull_requests` | Whether `gh` could read them, each open one with its check state, and those merged since the window began |
| `previous_status` | The newest earlier snapshot, or none |
| `status_dir`, `status_dir_ignored` | `_local/_status`, and whether Git ignores it |
| `window` | The dates the look-back starts from, and what they were based on |
| `session_logs` | The newest log, the logs since the previous snapshot, and the total |
| `typed_documents` | How many tracked specifications and plans there are |
| `decisions` | Pending decisions, decisions answered since the window began, and rows whose status the sweep did not recognise |
| `gaps` | Each source that could not be read, with the reason |

### The level

The level tells the skill which sections it can fill from evidence.

| Level | The repository has | The snapshot draws on |
|---|---|---|
| `git-only` | Git, and nothing else | Commits, tags, pull requests and the README |
| `logs` | Session logs in `_local/_session-logs/`, or the older `_agent-context/session-log/` or `AGENTS/session-log/` folders | Adds the logs' lists of what waits on you, and their next actions |
| `decisions` | A tracked Markdown file whose frontmatter `type` is `spec`, `implementation-plan` or `release-plan` | Adds pending and recently answered decisions |

`decisions` ranks above `logs`. The level comes from the frontmatter `type` of tracked files. It does not come from whether a file has an "Open Questions / Decisions" section.

### The window

A snapshot covers the time since the one before it. With none before it, accomplishments start at the date of the nearest release tag, and decisions start 14 days before today.

The nearest release tag is the nearest tag shaped like `v1.2.3` or `1.2.3`. A `pre-merge/` backup tag never counts, and neither does a floating major tag such as `v1` or `1`. A repository with no such tag has no release tag, and the missing tag is a gap.

### Pull request checks

For each open pull request the facts hold a check state, which `gh pr list` supplies.

| State | When |
|---|---|
| `failing` | Any check run concluded with something other than success, neutral or skipped, or any commit status is a failure or error. One failure outranks everything else |
| `pending` | No check failed and at least one has not finished |
| `passing` | Every check passed |
| `none` | The pull request has no checks |

The same split is used by `gh pr checks`, so the snapshot does not disagree with it.

### The gaps

Each gap has a `source`, and the check requires `What I Don't Know` to mention each one. The sources are `commits` (the repository has none yet), `remote` (no `origin`), `fetch` (skipped, or it failed), `upstream` (the branch tracks none), `tags` (no release tag is reachable), `previous status`, `session logs`, `decision documents`, `unrecognised statuses`, `pull requests` (`gh` is absent or failed), and `merged pull requests`.

A gap is an expected absence. A failure to read something that exists is exit 2, which is not a gap.

## Scripts

The skill runs both of these for you, from its `scripts/` folder.

| Script | Does | Exit 0 | Exit 1 | Exit 2 |
|---|---|---|---|---|
| `derive-status-facts.py` | Gathers the facts in one call | The facts were gathered. Every source missing for an expected reason is in `gaps` | Not used | The folder is not a Git repository, or the decisions sweep could not read a source that exists. Nothing is printed to standard output |
| `status-check.py` | Checks a snapshot against the eight rules, after proving each rule can fail | Clean | A rule failed. Each is named | The self-test failed, or the snapshot or the facts could not be read |

Exit 2 never means clean. `test-derive-status-facts.py` tests the first script against throwaway repositories, and is not part of a run.

### derive-status-facts.py

```text
python <skill>/scripts/derive-status-facts.py [--repo <path>] [--json] [--out <file>] [--no-fetch] [--gh <exe>] [--today YYYY-MM-DD]
```

| Option | Effect |
|---|---|
| `--repo <path>` | The repository to read. The default is the current folder |
| `--json` | Print the facts as JSON. Without it the script prints five summary lines |
| `--out <file>` | Also write the JSON to this file, for `status-check.py --facts`. Give a path outside the repository. The script writes the file itself, because a shell redirect in Windows PowerShell 5.1 writes UTF-16, which the checker cannot read |
| `--no-fetch` | Do not fetch from `origin` first |
| `--gh <exe>` | The GitHub command-line tool to use. The default is `gh` |
| `--today YYYY-MM-DD` | Pretend that today is this date. It is for tests |

The script writes no file in the working tree. Its one write to the repository is the fetch, `git fetch --no-prune origin --tags`, which updates only the remote-tracking references under `.git`. It runs only when an `origin` remote exists. `--no-prune` is explicit because a plain fetch prunes whenever `fetch.prune` is set. Every Git call sets `GIT_OPTIONAL_LOCKS=0`, so a read never refreshes the index, and `GIT_TERMINAL_PROMPT=0`, so a missing credential cannot hang the fetch.

The decisions come from `gather-backlog.py` in the `plab-resolve-open-items` skill, which the script runs by its path inside the plugin. When that sweep fails, so does this script.

### status-check.py

```text
python <skill>/scripts/status-check.py <snapshot.md> [--facts <facts.json>]
python <skill>/scripts/status-check.py --self-test
```

Each run first proves the rules. It checks the committed sample, and then checks that each of the eight rules fails on a copy of the sample with that one rule broken. A rule that stops working would otherwise pass everything, so the run stops with exit 2 instead. The sample lives in `skills/plab-current-status/examples/sample-status/`, a snapshot with its facts. It cannot be kept under `_local/`, which `.gitignore` ignores at every depth, so the checker tests it under the path `_local/_status/<its file name>`.

## Files it reads

| File | Purpose | When it is missing |
|---|---|---|
| The repository's Git history, tags and remote | The facts | With no commits, no remote or no tag, a gap |
| `_local/_status/*.md` | The earlier snapshot | A gap named `previous status` |
| `_local/_session-logs/`, its `YYYY-MM` folders, and the two older log folders | What waits on you, and what was planned | A gap named `session logs` |
| Tracked specifications and plans | Pending and answered decisions | A gap named `decision documents` |
| `README.md` | Where the project is, at level `git-only` | Where the project is is listed as unknown |
| `references/status-format.md`, in the plugin | The format of a snapshot | The plugin is damaged. Install it again |

## Limits

- It describes one repository, from what that repository holds. It does not read other repositories, memory files or anything the facts do not name. [`/plab-project-pulse`](../plab-project-pulse/README.md) rolls up many repositories.
- The decisions sweep reads only the checked-out files. A decision recorded on a branch that is not checked out is not seen.
- It does not run the project's tests. A snapshot cannot say whether the code works.
- The fetch is the one write outside the snapshot. It changes remote-tracking references only, and `--no-fetch` skips it.
- Pull requests need the `gh` tool and a remote it can read. Without them the snapshot says it could not read them.
- The check proves that a snapshot has the right shape. It does not prove that the ranking is wise, or that a confidence mark is honest.
