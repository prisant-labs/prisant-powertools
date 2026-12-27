# plab-continue-session examples

Real runs with their real output, from 2026-12-16. The skill itself ran on a copy of a small sample project called [Tally](../../tutorials/examples/tally/README.md), which counts the words in a folder of text files, using the log that [`/plab-wrap-session`](../plab-wrap-session/examples.md#how-to-wrap-a-short-session) had just written there. The scripts ran in a copy of this repository, on folders built by the commands you see. Long output is trimmed, and `[...]` marks each cut. To use the skill, start with [the guide](README.md). For every option, see the [reference](reference.md).

## How to resume from the last session

<!-- outcome: ok -->

The previous session had added a `--min-length` option to Tally on a new branch, `feature/min-length`, and had not pushed it. Its wrap left two proposals unanswered and one item waiting on the person. A new session began:

```text
/plab-continue-session
```

The reply began with the log's name, then the check against the repository, then the log's own content:

```text
## Resuming from: 2026-12-16_01-20_claude_min-length-option.md

### What changed since this log

Reconciliation incomplete; one or more checks could not complete.
- Remote fetch: [ok] fetched origin
- Ahead/behind upstream: [ok] no upstream configured for the current branch
[...]
- Commits since the log: [BROKEN] no commits landed on the local branch since commit-range end `74fbf69` on `feature/min-length`; remote commits could not be verified: no remote-tracking ref `origin/feature/min-length` exists; cannot verify commits on the remote.
[...]
- Log's branch, on origin: [FINDING] branch `feature/min-length` no longer exists on origin
[...]

**Last session:** 2026-12-16, Claude Opus 5.5, status completed
**Summary:** Added a `--min-length` option to `tally.py` on `feature/min-length`, tested it on the `notes` folder, and committed it as `74fbf69`. It was not pushed.
**Branch:** `feature/min-length` (this matches the current checkout)

### Waiting on you
- **Push and merge:** Do you want to push `feature/min-length` and merge it into `main`? You said not to push last session, so the branch stays local until you decide. This has been open since 2026-12-16.

### Declined hygiene proposals
These two proposals were left unanswered, not declined:
- **H1 (document the option in the README):** Add one sentence about `--min-length` to `README.md`, then commit it on `feature/min-length`.
- **H2 (delete the scratch note):** Delete the untracked `scratch-notes.txt`. [...]

### Immediate next action
Ask you about H1 (README sentence) and H2 (delete `scratch-notes.txt`), and do only what you approve. After that, ask whether to push and merge `feature/min-length`. Nothing gets pushed without a yes.

Full continuation prompt: `<folder>/_local/_session-logs/2026-12-16_01-20_claude_min-length-option.md`. Say "show the prompt" to print it verbatim.

Do you want to resume with the immediate next action, or pick something else? [...]
```

Notice the order. What is waiting on you comes before what was outstanding, and the check against the repository comes first of all. Nothing was started, because the skill always asks first. It also added its own reading of the three marked lines, which the next example explains. The run took 34 seconds and cost $0.48.

## How to read a check marked BROKEN

<!-- outcome: failed -->

Three lines of that display looked worse than the situation was. The branch had never been pushed, so there was no copy of it on the remote to compare with. This is the script's output in the same situation, before and after the branch was pushed. It was run again on 2026-12-27 with version 1.8.1, on a small project built the same way, so its commit and the wording of one line differ from the display above:

<!-- expect: BROKEN -->
```bash
python skills/plab-continue-session/scripts/reconcile.py <project folder> <log path>; echo "exit code: $?"
```
<!-- not run: it holds a placeholder that the reader replaces -->

```text
Reconciliation incomplete; one or more checks could not complete.
- Remote fetch: [ok] fetched origin
- Ahead/behind upstream: [ok] no upstream configured for the current branch
- Remote branches without a local counterpart: [ok] every remote branch has a local counterpart (1 checked).
- Commits since the log: [BROKEN] no commits landed on the local branch since commit-range end `f10486a` on `feature/min-length`; remote commits could not be verified: branch `feature/min-length` is not on origin, and origin/main does not hold the log's commit; cannot tell whether it was squash-merged or never merged.
- Release cut since the log: [ok] no tag cut since the log's date
- Log's branch, locally: [ok] branch `feature/min-length` still exists locally
- Log's branch, on origin: [FINDING] branch `feature/min-length` no longer exists on origin
- Continuation-prompt file paths: [ok] every cited path in the continuation prompt resolves (1 checked)
- Next action vs. recent commits: [BROKEN] commit history since the log could not be determined; cannot check for next-action overlap
exit code: 2
```

Exit code 2 means a check could not finish. It is never a clean result, and the skill must show the line by name. Here the local half passed: the branch exists locally, and its newest commit is the one the log names. The skill said so in its own words after the pasted lines, and you should check the same two facts yourself. "No longer exists on origin" is also not what happened. Nothing was deleted, because the branch was never there. After `git push -u origin feature/min-length`, the same command printed:

```text
- Remote fetch: [ok] fetched origin
- Ahead/behind upstream: [ok] up to date with upstream (## feature/min-length...origin/feature/min-length)
- Remote branches without a local counterpart: [ok] every remote branch has a local counterpart (2 checked).
- Commits since the log: [ok] no commits landed on the local branch since commit-range end `f10486a` on `feature/min-length`; no additional commits on origin/feature/min-length.
- Release cut since the log: [ok] no tag cut since the log's date
- Log's branch, locally: [ok] branch `feature/min-length` still exists locally
- Log's branch, on origin: [ok] branch `feature/min-length` still exists on origin
- Continuation-prompt file paths: [ok] every cited path in the continuation prompt resolves (1 checked)
- Next action vs. recent commits: [ok] no overlap between recently touched files and the continuation prompt
exit code: 0
```

Exit code 1 would mean every check finished and at least one found drift, such as a commit that landed since the log. A branch that was merged and then deleted also ends this way, and not as `BROKEN`: the script says the branch was merged, and counts the newer commits on the default branch.

## How to choose between two sessions

<!-- outcome: ok -->

When two sessions left handoffs that nobody took up, the skill lists both and asks. This command builds a project with two logs from today, from sessions that ran at the same time, and asks the script that makes the list:

<!-- expect: 2 sessions have unconsumed logs -->
```bash
today=$(date +%F)
d=two-sessions
git init -q -b docs/readme $d
mkdir -p $d/_local/_session-logs
cat > $d/_local/_session-logs/${today}_08-30_claude_fix-parser.md <<EOF
---
date: ${today}T08:30:00+00:00
type: session-log
branch: fix/parser
session-id: session-a
session-start: ${today}T07:00:00Z
---

## Waiting on You

- Decide whether the parser may drop empty lines. (blocked since ${today})
EOF
cat > $d/_local/_session-logs/${today}_09-10_claude_readme-quick-start.md <<EOF
---
date: ${today}T09:10:00+00:00
type: session-log
branch: docs/readme
session-id: session-b
session-start: ${today}T07:20:00Z
---

## Waiting on You

Nothing pending.
EOF
python skills/plab-continue-session/scripts/list-candidates.py $d
```

```text
store: <repository>\two-sessions\_local\_session-logs (checkout)
current branch: docs/readme
mode: choose
2 sessions have unconsumed logs from the last 7 days:

  1. 2026-12-16_09-10_claude_readme-quick-start.md  docs/readme  (session Tue 2026-12-15 23:20 to Wed 2026-12-16 01:10, 0 waiting)  [default: on the current branch]
     path: <repository>\two-sessions\_local\_session-logs\2026-12-16_09-10_claude_readme-quick-start.md
  2. 2026-12-16_08-30_claude_fix-parser.md  fix/parser  (session Tue 2026-12-15 23:00 to Wed 2026-12-16 00:30, 1 waiting)
     path: <repository>\two-sessions\_local\_session-logs\2026-12-16_08-30_claude_fix-parser.md

Which session should I resume?
```
<!-- ran: exit 0, matched -->

Each line names the log, its branch, when its session ran, and how many items it left waiting. The log on the branch you are on is marked as the default, and the skill still does not pick it for you. Answer with the number, and the skill resumes that log exactly as it resumes a single one.

## How to read the candidate list as data

<!-- outcome: ok -->

The same script can print JSON, for a tool that reads the list. Run it on the project built above:

<!-- expect: "mode": "choose" -->
```bash
python skills/plab-continue-session/scripts/list-candidates.py two-sessions --json
```

```text
{
  "store": {
    "path": "<repository>\\two-sessions\\_local\\_session-logs",
    "how": "checkout"
  },
  "branch": "docs/readme",
  "candidates": [
    {
      "name": "2026-12-16_09-10_claude_readme-quick-start.md",
      "path": "<repository>\\two-sessions\\_local\\_session-logs\\2026-12-16_09-10_claude_readme-quick-start.md",
      "branch": "docs/readme",
      "title": "readme-quick-start",
[...]
    "path": "<repository>\\two-sessions\\_local\\_session-logs\\2026-12-16_09-10_claude_readme-quick-start.md",
    "age-days": 0
  },
  "mode": "choose"
}
```
<!-- ran: exit 0, matched -->

Each candidate carries its name, path, branch and title, and more fields that the cut hides, such as the session times and the count of items waiting. The `default` field names the log on the current branch when exactly one is.

## How to read a resume with no log

<!-- outcome: empty -->

In a project that has never been wrapped, there is nothing to resume from:

<!-- expect: No session log found -->
```bash
git init -q -b main quiet
python skills/plab-continue-session/scripts/list-candidates.py quiet
```

```text
store: <repository>\quiet\_local\_session-logs (checkout)
current branch: main
mode: none
No session log found.
```
<!-- ran: exit 0, matched -->

The mode is `none`, and the exit code is 0. The skill reports that no prior log was found, names the places it looked, and offers two ways on: tell it what to work on, or give it the path of a log. Before it says so, it looks for month folders in the store, because a store that holds only month folders was filed by a newer wrap than the continue skill that is installed. In that case it tells you to update the plugin, and does not suggest starting fresh.

## How to resume from an old log

<!-- outcome: ok -->

A log older than seven days is not offered as waiting. It is still the newest log, so the skill falls back to it and warns you about its age:

<!-- expect: No log from the last 7 days is waiting -->
```bash
old=$(date -d "30 days ago" +%F)
d=stale
git init -q -b main $d
mkdir -p $d/_local/_session-logs
printf -- '---\ndate: %sT09:00:00+00:00\ntype: session-log\nbranch: main\n---\n\n## Waiting on You\n\nNothing pending.\n' "$old" > $d/_local/_session-logs/${old}_09-00_claude_old-work.md
python skills/plab-continue-session/scripts/list-candidates.py $d
```

```text
store: <repository>\stale\_local\_session-logs (checkout)
current branch: main
mode: fallback
No log from the last 7 days is waiting. Newest log: 2026-11-16_09-00_claude_old-work.md (30 days old).
  path: <repository>\stale\_local\_session-logs\2026-11-16_09-00_claude_old-work.md
```
<!-- ran: exit 0, matched -->

The mode is `fallback`. The skill shows the age and asks you to confirm before it goes on, because the repository may have moved since. The check against the repository then shows how far.
