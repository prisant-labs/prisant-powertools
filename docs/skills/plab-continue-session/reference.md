# plab-continue-session reference

Arguments, phases, rules, scripts and limits of the skill. To use it, see [the guide](README.md). For real output, see the [examples](examples.md).

## Synopsis

```text
/plab-continue-session [--log <path>]
```

| Argument | Default | Effect |
|---|---|---|
| `--log <path>` | Off | Resumes from this log, and skips the search for candidates |

The skill can start from "continue", "resume", "continue session" or "pick up where we left off". It does not start from a status question such as "where are we", "where were we", "what's next" or "what were we doing". Those are answered directly, from the conversation or from the log, without this skill's steps. It is not manual-only.

## Phases

| Phase | What happens |
|---|---|
| 1. Choose | `list-candidates.py` runs once, and the skill acts on the mode it reports. `--log` skips this phase |
| 2. Read | The skill reads the whole log and its frontmatter. It extracts the Continuation Prompt, Waiting on You, Outstanding Issues, What's Next, and the proposals in Hygiene Sweep that were declined or unanswered |
| 3. Reconcile | `reconcile.py` runs on the project and the log. Its output is pasted verbatim, and never summarized |
| 4. Present | The display, in the order below |
| 5. Confirm | The skill asks: "Resume with the named immediate next action, or pick something else?" |
| 6. Hand off | On a yes, the skill starts the action and does not narrate it. It also titles the session, where the harness allows |

### The modes of phase 1

| Mode | When | The skill |
|---|---|---|
| `one` | Exactly one candidate | Resumes from it |
| `choose` | Two or more candidates | Shows the list and asks. It marks the one on the current branch as the default, when exactly one is, and never picks silently |
| `fallback` | No candidate, but logs exist | Resumes from the newest log, after the age warning |
| `none` | No log anywhere | Reports "no prior session log found", after the version-skew check, and asks how to go on |

### Which logs count

A log is a **candidate** when its file name's date is within the last 7 days, and no newer log took up its handoff. A newer log takes it up when the newer log names it in `resumed-from:`, or names it in `carried-from:` and its own session started after the older log was written. A session that was already running when the older log was written carried its items without taking up its handoff, so the older log stays a candidate. A log from before session ids existed has no `session-id`, and any newer log on its branch takes it up. Two logs with one `session-id` count once, as the newer.

The rule is in `lib/session-logs.py`, shared with `plab-wrap-session`. The file name's `HH-MM` is the time the wrap ran. A log from `plab-wrap-session` 1.10.0 or later records when the session began in `session-start:`.

### Where logs are

| Location | Written by | Read |
|---|---|---|
| `_local/_session-logs/*.md` | The wrap skill, version 1.2 and later | Yes. Hot logs |
| `_local/_session-logs/YYYY-MM/*.md` | `--organize` | Yes. Filed logs |
| Any other folder of `_session-logs/`, such as `_capture/` or `_superseded/` | Hooks, and archiving | No. The search reads month folders by a date-shaped name, one level deep, and never walks the tree |
| `_agent-context/session-log/` | The wrap skill, versions 1.1 and 1.2 | Yes. Legacy, read flat |
| `AGENTS/session-log/` | The wrap skill, version 1.0 | Yes. Legacy, read flat |

The locations are pooled and sorted by file name, newest first, so a filed log and a hot log order correctly against each other. A log from a legacy folder adds a migration note to the display, and nothing is moved. Only files whose names start with a date count, so a stray `notes.md` is never resumed from. In a linked git worktree the store is the main checkout's, found through `git rev-parse --git-common-dir`.

## The display

The sections appear in this order. A section with nothing to show is left out, except where noted.

| Section | Holds |
|---|---|
| `Resuming from:` | The log's file name |
| What changed since this log | The output of `reconcile.py`, verbatim |
| Last session | The date, the model, the status, the summary and the branch. A branch warning is added when the log's branch is not the current one |
| Waiting on you | The Waiting on You items, oldest first, with their links. `Nothing pending.` when the log says so, and a note when the log is older than the section |
| Outstanding from last session | The log's Outstanding Issues |
| Declined hygiene proposals | The proposals the wrap left declined or unanswered. Left out when there are none |
| What's next | The numbered list, or `Not specified.` |
| Immediate next action | The prompt's immediate action, as ordinary text and not in a fenced block |
| The log's path | One line, with the offer to print the prompt |

The prompt is never printed whole unless you ask ("show the prompt"). It runs to a hundred lines or more, and inside a fenced block none of its formatting renders. When you ask, the skill prints it exactly as written. The Decisions Made, Files Changed, Verification, Summary body and Parked sections are left out on purpose, and a link to the log is the way to depth.

If the prompt is lighter than the wrap's rule requires, the display says so. A prompt is lighter when it lacks two or more of: the task context, the current state, a named immediate action, one ordered secondary step, the relevant file paths and the branch. If the wrap recorded an objection, the display quotes it. If it did not, the display says that none was recorded. The skill never invents a reason. A log from before 2026-05-28 is exempt, because the rule did not exist.

## The checks against the repository

`reconcile.py` runs nine checks. Each ends in one state.

| State | Meaning |
|---|---|
| `ok` | The check finished and found no drift |
| `finding` (`[FINDING]`) | The check finished and found drift |
| `broken` (`[BROKEN]`) | The check could not finish, for example when the network was unreachable, a fetch timed out, the log's branch is gone from the remote and nothing proves it was merged, or the log could not be read |

| Check | Looks at |
|---|---|
| Remote fetch | `git fetch --no-prune origin --tags`, with a 20-second default budget. If it fails, the check is `broken`, and no ahead or behind count is reported from a possibly stale upstream |
| Ahead and behind | The current branch against its upstream |
| Remote branches | Remote branches with no local counterpart, and the five highest tags |
| Commits since the log | Commits since the log's `commit-sha`, else the end of its `commit-range`, else its date. The `commit-range` end comes before the date because a pull request merged during the wrap would otherwise read as new work. When the log's branch is gone from the remote, the default branch is used instead, if it holds the log's commit. A squash merge rewrites that commit, so it stays `broken` |
| Release cut | A tag created after the log's date |
| The log's branch, locally and on the remote | Whether the branch still exists. This is separate from the branch warning, which fires when you are on another branch |
| Continuation-prompt paths | Cited paths that do not exist, with a hint when the history shows a rename. Only a citation with a slash in it is checked for existence. A bare file name or a plain word is never reported |
| Next action against recent commits | An advisory that the named action may already be done, when recent commits touch files the prompt cites. It never says the work is done |

The log's branch counts as two of the nine, because the local and the remote copy are checked apart.

The step is read-only apart from the fetch. No `pull`, `merge`, `checkout`, `reset` or `push` runs, and `test-reconcile.py` asserts this against the script's own list of commands.

## The safety checks

| Check | Behavior |
|---|---|
| The log is older than 7 days | A warning: "this log is N days old; are you sure?" You confirm or point the skill at another log |
| The log's `repo` differs from this repository | The skill refuses to resume, and reports both |
| The log's `branch` differs from the current branch | A warning, and the skill asks before it goes on |
| The log is malformed, or has no Continuation Prompt | The skill reports the path and offers to read the file, to pick another log, or to start fresh. It never builds a resumption from broken data |
| No log is found | The skill names the places it looked and offers two ways on |
| Several sessions are waiting | The list, and a question |
| The shared rules are missing | `list-candidates.py` exits 2 and names the path. The skill falls back to the manual search described in its [`log-discovery.md`](../../../skills/plab-continue-session/references/log-discovery.md) |

## The session title

After you answer phase 5, and before the first action, the skill gives the session a title that names the work, so that a list of resumed sessions does not read "next steps" every time. It is never asked of you.

- On a yes, the title comes from the immediate action, with the log's summary for context. When you pick something else, it comes from what you named. A title from the past session's summary alone is wrong.
- It has 3 to 7 words and at most 50 characters, with the words that tell sessions apart first. It leaves out prefixes such as "Resume", "Continue", the skill's name and the repository's name. An id keeps its handle. It has no em-dash or en-dash.
- It is set once, with `set_session_title` and `session_id: "self"`, in the Claude desktop app. Where no such tool exists, the step is skipped without a word. If the call fails, the skill goes on and does not retry.
- It is skipped when no log was found and you have named no work.

## Files it reads and writes

| File | Purpose | When it is missing |
|---|---|---|
| The session log | Everything the display shows | The `none` path |
| Other logs in the store | The candidate list | Fewer candidates |
| `lib/session-logs.py` | The shared rules for the store and the candidates | `list-candidates.py` exits 2 |
| `_local/_session-logs/_capture/*.jsonl` | On the no-log and stale-log paths, one line about records newer than the log you resume, or about any record when there is no log, when a capture hook wrote any | Nothing is said |
| The git repository | Every check of phase 3 | Those checks report `broken` |

The skill writes no file. It never modifies the log it resumes from. The only change it can cause is the fetch, which updates remote-tracking branches and tags.

When the session is wrapped later, `/plab-wrap-session` records the file name of the log you resumed from in `resumed-from:`, and since 1.10.0 passes it to its facts script, which makes it the log the wrap carries Waiting on You items from. Since `plab-wrap-session` 1.12.0 the wrap also records `resumed-from-outcome:`. This skill does not read that field.

## Scripts

Both are in the skill's `scripts/` folder. Run them with the skill's own folder, wherever the plugin is installed, and not the project's. A bare `scripts/reconcile.py` run from the project fails. Exit 2 never means clean.

| Script | Does | Exit 0 | Exit 1 | Exit 2 |
|---|---|---|---|---|
| `list-candidates.py` | Prints the logs to offer and the mode | Printed, in any of the four modes | Not used | The project is not a folder, or `lib/session-logs.py` is missing |
| `reconcile.py` | Runs the nine checks against a log | Every check is `ok` | Every check finished, and at least one is `finding` | At least one check is `broken` |

| Script | Option | Effect |
|---|---|---|
| `list-candidates.py` | `[project_root]` | The project to resume in. The default is the current folder |
| | `--json` | Prints JSON instead of text |
| `reconcile.py` | `<project_root> <log_path>` | The project, and the log the skill chose. Both are required |
| | `--fetch-timeout <seconds>` | The budget of every network command: the fetch and the three `ls-remote` calls. The default is 20 |
| | `--json` | Prints the full report as JSON. Without it the output is Markdown, ready to paste under its heading |

The text of `list-candidates.py` starts with the store and how it was found (`checkout`, `main-checkout` from a linked worktree, or `checkout-fallback` with a reason), the current branch and the mode. A log listed with `start unknown` was written before logs recorded when a session started.

## Limits

- It does not run the continuation prompt, and does not decide for you. It shows the log and asks.
- It trusts the log's own text. The checks find drift in the repository, and cannot find a statement in the log that was never true.
- It resumes exactly one log. It never merges two logs.
- It does not judge whether the continuation prompt is good. It says when the prompt is lighter than usual, and who recorded why.
- The repository check compares the log's `repo` field with the checkout's remote. In one run, the remote was a folder on disk with no owner and name, so the skill said it could not compare, and went on because the branch, the commit and the files all matched. A remote with no owner and name cannot be compared.
- A log's age is read from its file name, and not from its content.
