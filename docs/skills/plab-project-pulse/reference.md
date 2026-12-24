# plab-project-pulse reference

Arguments, settings, output, rules, scripts and limits of the skill. To use it, see [the guide](README.md). For real output, see the [examples](examples.md).

## Synopsis

```text
/plab-project-pulse [--quick|--week] [--date YYYY-MM-DD] [--config <path>] [--digest <digest.jsonl>] [--out <dir>]
```

| Argument | Default | Effect |
|---|---|---|
| `--quick` or `--week` | `--week` | `--quick` launches no agent. It gathers the facts and reads fresh snapshots and carried entries only |
| `--date` | Today | The last day of the focus week, in the configured time zone |
| `--config` | `.claude/plab-project-pulse.local.md` in the current repository | The settings file |
| `--digest` | None | A session-log digest for the same window, from `plab-usage-audit`. The skill copies it to the run folder and launches no log reader |
| `--out` | The settings file's `output_dir` | The run writes `<out>/YYYY-MM-DD/` |

The skill is manual-only. Claude Code reads that from `disable-model-invocation: true` in `SKILL.md`, and Codex from `policy.allow_implicit_invocation: false` in `agents/openai.yaml`.

## What a run does

| Step | What happens |
|---|---|
| 1 | The skill reads the settings file. If it is missing, the skill stops and shows the example. Then `check-placement.py` checks the run folder. On exit 1, the skill stops and asks for `--out` |
| 2 | `derive-pulse-facts.py` finds every repository, sweeps git read-only, optionally asks `gh`, classifies each repository as active or dormant, carries dormant entries forward, reads fresh snapshots, ages waiting items and finds recent work in folders git does not protect. Every gap it reports goes into `coverage.md` |
| 3 | In `--week`, log readers and scouts read only the active repositories without a fresh snapshot. The skill checks each scout's returned count against its assignment. Repositories with a fresh snapshot or a carried entry are never scouted |
| 4 | The skill writes `curation.json`: at most ten next steps across all repositories, ordered by what unblocks the most work, with repository, who acts, why and source. It adds one line for each cross-repository pattern and the agent routing table |
| 5 | `build-pulse.py` writes `pulse.json` and `coverage.md`, and updates the state file only after the pulse validates |
| 6 | In `--week`, `readiness.py candidates`, one judge agent and `readiness.py build` rank the active repositories' work by readiness for a long autonomous run |
| 7 | `render.py` writes the dashboard, and `pulse-check.py` checks all of it. On exit 1, the skill fixes each named failure and runs the check again. Exit 2 means the output is unverified, and the skill says so |
| 8 | The skill writes `readout.md`, and replies with the run folder, the three-sentence answer, the three oldest waiting items and the checker's result line. It offers `/plab-resolve-open-items` for the waiting decisions and does not start it |

The meanings follow `plab-current-status`. Waiting on You is what only you can do. What's Next is the work that comes next, and each item names who acts: you, an agent, or an agent after your yes.

## Output

The run folder is `<out>/YYYY-MM-DD/`. All of it is private. Nothing is committed, pushed or published.

| File | When | Contents |
|---|---|---|
| `pulse-facts.json` | Always | Every fact the script derived, one record per repository |
| `digest.jsonl` | `--week` | One line per session log, from the log readers or copied from `--digest` |
| `scouts.json` | When scouts ran | The scouts' returns, one record per scouted repository |
| `curation.json` | Always | The ranked next steps, the pattern lines and the agent list |
| `pulse.json` | Always | The pulse: totals, every repository's status, the ranked next steps and waiting items, agents and gaps |
| `coverage.md` | Always | What the run could not see. Nine fixed headings, listed below |
| `readiness-candidates.json`, `readiness-judge.json`, `readiness.json` | `--week` | The readiness ranking and the evidence for each criterion |
| `readout.md` | Always | The answer in three sentences, What's Next, Waiting on You by repository with ages, the top three readiness items in `--week`, conflicts, unprotected work, and the active repositories that need a snapshot |
| `dashboard.html` | Always | One self-contained page, with one card for each repository |

The state file named in the settings, `state_path`, is updated after validation. It is the carry-forward store.

### The nine headings of `coverage.md`

| Heading | Holds |
|---|---|
| `## Window and zone` | The focus week, the prior week and the time zone |
| `## Roots and depth` | Each root and the maximum depth |
| `## Repositories found and aliases skipped` | How many were found, and each alias skipped with its target |
| `## Repositories without an upstream` | Every repository with no upstream branch |
| `## gh failures` | Whether `gh` ran, and each failed call |
| `## Snapshots read and stale` | Snapshots read, snapshots found stale, the `/plab-current-status` candidates and when the sweep ran |
| `## Logs read and nonstandard names` | Logs read, logs with nonstandard names, and whether a supplied digest replaced the readers |
| `## Agents` | Every agent with its model and its assigned and returned counts |
| `## Escalations and items still missing` | Each escalation, and every assigned repository that no scout returned |

## Rules a run follows

- **Facts, not recall.** Repository state comes from `pulse-facts.json`. A scout reads only the documents its prompt names.
- **Git outranks documents, and documents outrank logs.** A contradiction is kept as a conflict, quoting both.
- **No repository is changed.** No fetch, pull, checkout, commit, stash, reset, branch change or branch deletion.
- **No agent opens a credential file.** The rules block in the skill's `references/workflow.md` goes unchanged into every agent prompt.
- **Every agent names a model.** The defaults are Sonnet and Haiku, and a short scout is re-run once on the next tier. The next section lists them.
- **All output is private.** The skill never commits, pushes or publishes, and `check-placement.py` refuses a folder that git would track, unless it is run with `--allow-tracked`, which the skill never does.

## Agents it starts

`--quick` starts none. A `--week` run starts at most ten agents, counting escalations and the readiness judge.

| Agent | Model | How many | Escalation |
|---|---|---|---|
| Log reader | Sonnet, medium effort | 0 to 2, at most 20 logs each | Missing records re-run once on Opus |
| Heavy scout | Sonnet, medium effort | 0 to 1, for the repositories with the most focus-week commits | Missing repositories re-run once on Opus |
| Light scout | Haiku, low effort | 0 to 3, at most eight repositories each | Missing repositories re-run once on Sonnet |
| Readiness judge | Sonnet, high effort | 0 to 1 | Missing candidates re-run once on Opus |

No agent may change a repository. The heavy scout takes the number of repositories in `heavy_rule.top_by_commits`, which is six by default. A scout reads at most eight files for each repository, and the judge at most four.

## Active, dormant and carried

A repository is active when it has an own commit or a new session log in the window. Every other repository is dormant. A repository whose snapshot is fresh takes its status from the snapshot, whether active or not.

| `status_source` | When | Agent |
|---|---|---|
| `snapshot` | A snapshot is fresh | None |
| `scout` | Active, with no fresh snapshot | A scout |
| `carried` | Dormant, with an entry in the state file. The entry keeps the date it was last refreshed | None |
| `sweep-only` | Dormant with no entry, or an alias. It has facts and an empty status | None |

A snapshot is fresh when its recorded commit equals the repository's head commit, or its date is on or after the date of the newest own commit.

An alias is a link or Windows junction whose target is another discovered repository. It is reported once as that repository's alias, and its sweep is not counted separately.

The state file is written only after `pulse.json` validates, so a failed run never replaces a good entry with a bad one. A carried entry may describe a state months old, and the dashboard shows its `carried_from` date on each carried card. The next run after a repository becomes active reads it again.

### Ages of waiting items

Every waiting item carries `first_seen` and `age_days`. When its source states a date with the word "since", the age counts from that date. Otherwise the state file's `first_seen` map gives the date the pulse first saw the same item, matched by repository and normalized text. Normalizing makes the text lowercase, collapses runs of whitespace and removes leading and trailing punctuation. A new item starts at age zero. An item whose wording changes between runs restarts its age. That is a known limit.

### Readiness

A work item is ready for an hours-long unattended run that ends in a reviewable pull request when all seven criteria hold.

| Criterion | Scored by |
|---|---|
| A GitHub remote and a pull-request flow | `readiness.py`, from the sweep |
| A test command, with evidence that it passes | The judge |
| A spec with acceptance criteria for this work item | The judge |
| Agent instructions: `AGENTS.md` or `CLAUDE.md` at the root | `readiness.py`, from the file system |
| Work that splits into stages that each end in a commit | The judge |
| Tests with no destructive side effects | The judge |
| A clean branch: no modified and no staged file | `readiness.py`, from the sweep |

A level is `high` at seven met, `medium` at five or six, and `low` below five. Items rank by met count. At most eight candidates are judged, those with an agent-actionable What's Next item first, then by focus-week commits.

### Unprotected work

Files changed in the window under the repository's `_local/` subfolders other than `_session-logs/` and `_status/`, and under the folders matched by `unprotected_globs`. Git does not protect these folders, because they are ignored. The facts list each folder with its changed-file count and newest change time.

## The settings file

`.claude/plab-project-pulse.local.md` in the repository you run the skill from, with YAML frontmatter. Keep it out of git. The scripts read a small subset: scalars, quoted strings, lists, and one level of mapping. Every path may start with `~`, and a relative path resolves from the repository the pulse runs from. The output folder must be outside any repository or ignored by it. The example is in [`references/settings-example.md`](../../../skills/plab-project-pulse/references/settings-example.md).

| Key | Default | Meaning |
|---|---|---|
| `roots` | None. With none, the run exits 2 | Folders to search. Each is a path, or `{path, folder}` with a label. A root may itself be a repository |
| `max_depth` | 2 | How deep to look. The search stops at a repository |
| `exclude` | None | Folder patterns to skip, such as `"_delete"` or `"*_worktrees"` |
| `author_pattern` | `.*`, with a gap in the coverage | A Python regular expression matched against `name email` of each commit, so that only your own commits count |
| `timezone` | `UTC`, with a gap in the coverage | An IANA name such as `America/Los_Angeles`. Never a fixed offset, because an offset is wrong for half the year in zones that change their clocks |
| `unprotected_globs` | None | Extra patterns for the unprotected-work check |
| `state_path` | None, so nothing carries forward | The carry-forward file. The older key name `state` also works |
| `gh.enabled` | `true` | Whether to ask `gh` for visibility, releases in the window and open pull requests |
| `gh.timeout_seconds` | 8 | How long each `gh` call may take |
| `output_dir` | None | Where each run writes `<output_dir>/YYYY-MM-DD/`. Read by the skill, and replaced by `--out` |
| `heavy_rule.top_by_commits` | 6 | How many repositories the heavy scout takes. Read by the skill |
| `credential_files` | None | Files that no agent may open. The skill adds them to the rules block |
| `usage_projects_json` | None | The usage audit's `projects.json` for the same week, for spend per repository. Not read by any script in this version. Pass the file to `build-pulse.py` with `--spend` |
| `extra_repos` | None | Listed in the example. Not read by any script in this version |

## Scripts

The skill runs these for you. Each can also be run alone, from the skill's `scripts/` folder. Exit 2 never means clean.

| Script | Usage | Exit 0 | Exit 1 | Exit 2 |
|---|---|---|---|---|
| `derive-pulse-facts.py` | `--out <file> [--config <settings>] [--mode quick\|week] [--state <file>] [--root <path> ...] [--tz <zone>] [--author-pattern <regex>] [--start <date>] [--end <date>] [--prior-start <date>] [--max-depth <n>] [--no-gh] [--unprotected-glob <glob> ...] [--today <date>]` | The facts were written. Every expected gap is a `gaps` entry | Not used | No root is a readable directory, or the time zone or pattern is invalid. Nothing is written |
| `discover.py` | `--root <path> ... --max-depth <n> [--exclude <glob> ...] [--json] [--out <file>]` | Repositories and session logs were found | A root was missing and skipped | No root is readable |
| `sweep.py` | `--repo <path> ... --start <date> --end <date> --prior-start <date> --tz <zone> --author-pattern <regex> [--json] [--out <file>]` | Every repository was swept | At least one repository could not be swept | None could |
| `build-pulse.py` | `--facts <file> --state <file> --out <dir> [--scouts <file>] [--curation <file>] [--digest <file>] [--spend <file>]` | `pulse.json` validated. `pulse.json`, `coverage.md` and the state file were written | `pulse.json` did not validate. It and `coverage.md` were written for inspection, and the state file is untouched | An input is missing, unreadable or not valid |
| `readiness.py` | `candidates --pulse <file> --out <file> [--max <n>]`, then `build --candidates <file> --judge <file> --out <file>` | The file was written and every candidate was judged | `build` wrote the file, but the judge returned nothing usable for at least one candidate, named in `gaps` | An input could not be read or is malformed |
| `render.py` | `--pulse <file> --out <file> [--readiness <file>] [--template <file>]` | The dashboard was written | Not used | An input could not be read or is malformed |
| `pulse-check.py` | `<dir>`, or `--self-test` | The self-test passed and every rule passed | The self-test passed and a rule failed | The self-test failed, or the folder could not be read |
| `check-placement.py` | `<output-dir> [--allow-tracked]` | The folder is outside any repository, or inside one that ignores it, or `--allow-tracked` was given | The folder is inside a repository that does not ignore it | Git could not be run, so placement cannot be decided |

`--spend` takes the `projects.json` that the usage audit wrote for the same week. `build-pulse.py` encodes each repository's path the way Claude Code names a transcript folder, and sets `spend_usd` to the focus week's `cost_total` for that folder and its worktrees. That figure excludes the advisor, because the file has no advisor figure for each project. Spend that matches no repository is named in `gaps`.

`derive-pulse-facts.py` values given as flags override the same values read from `--config`. Every sweep call is read-only, one of `log`, `status --porcelain`, `rev-list`, `rev-parse`, `for-each-ref`, `worktree list`, `stash list`, `branch --no-merged`, `remote get-url` and `check-ignore`, and none writes, prunes or fetches. The sweep counts the merge check's `pre-merge/*` backup tags apart from release tags.

## The eleven rules

`pulse-check.py` runs these on a run folder. Every run first proves each rule can fail, against the committed sample and one mutation for each rule.

| Rule | Fails when |
|---|---|
| R1 | A top-level key is missing, or a repository record lacks a key |
| R2 | `activity` is not `active` or `dormant`, `status_source` is not one of the four values, or `carried_from` is not a date exactly when the source is `carried` |
| R3 | A next step, waiting item, pending decision or risk has an empty `source` |
| R4 | A waiting item has no integer `age_days` of zero or more, or no `first_seen` date |
| R5 | More than ten next steps, ranks that skip, or a `who` that is not `owner`, `agent` or `agent-after-yes` |
| R6 | The ranked waiting list is not every repository's waiting items, oldest first |
| R7 | `totals.repos` differs from the number of records, or active plus dormant differs from it |
| R8 | An agent names no model, or returned more than it was assigned |
| R9 | The level-2 headings of `coverage.md` are not exactly the nine, in order |
| R10 | The number of `class="repo-card"` elements in `dashboard.html` differs from the number of repositories |
| R11 | A `--week` run has no `readiness.json`, or it is malformed: a judge with no model, ranks that skip, a repository not in `pulse.json`, criteria that are not exactly the seven, a missing `evidence`, or a count or level that disagrees with the criteria |

## Files it reads

| File | Purpose | When it is missing |
|---|---|---|
| The settings file | Roots, depth, author pattern, zone and the rest | The skill stops and shows the example |
| `.git` of each repository | Commits, tags, branches, worktrees and stashes, read-only | That repository is a gap in `coverage.md` |
| `_local/_status/<date>_<model>_<name>.md` in each repository | The newest `plab-current-status` snapshot. The name must match that skill's pattern | The repository has no snapshot, and an active one becomes a `/plab-current-status` candidate |
| `_local/_session-logs/` in each repository, with `YYYY-MM/` month folders | Session logs in the window. Folders named `_superseded` and `_capture` are skipped. The older stores `_agent-context/session-log/` and `AGENTS/session-log/` are read when present | No logs are counted. A log whose name lacks the time segment is read and marked nonstandard |
| The state file | Dormant entries and first-seen dates | Nothing carries forward, and the facts hold a gap |
| `projects.json` of the usage audit | Spend for each repository | Spend is `null` |
| `gh`, when enabled | Visibility, releases in the window, open pull requests | The facts hold a gap and `gh` is `null` |

The skill reads a root with one directory listing for each level, stops at every repository, and never enters `node_modules`, `.git` or a directory link. A scout reads the status documents of a repository: the README, `AGENTS.md` or `CLAUDE.md`, any `ROADMAP`, `TODO`, `STATUS` or `OPEN` file at the root, the newest file under `docs/internal/release-plans/` or `docs/plans/`, and the newest session log.

## Limits

- It does not change a repository, and does not open a credential file.
- Its entry for a dormant repository can be months old. It shows the date.
- A waiting item whose wording changes loses its age.
- Spend excludes the advisor.
- It does not publish or update a GitHub board.
- It has no full re-scout mode. A repository becomes fresh again when it is active.
- A scout can miss a document. The coverage statement lists what each run could not see, and cannot list what a scout overlooked.
