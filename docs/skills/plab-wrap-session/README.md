# plab-wrap-session

**Version:** 1.15.1
**Source:** [`skills/plab-wrap-session/`](../../../skills/plab-wrap-session/)

Close a coding session with a log that the next session can start from. The skill reads git and the session, writes one log of what was done, what is unproven and what waits on you, adds a continuation prompt you can paste into a fresh session, and checks the repository for loose ends. It asks about those loose ends only after the log is written, in one batch. Every option, file and rule is in the [reference](reference.md), and real runs are in the [examples](examples.md).

It starts only when you ask: type the skill's name, or say "wrap up", "end of session", "session log" or "close out". Finishing a task or saying thanks does not start it. It never commits, pushes or edits a project file until you approve that proposal by its number. The one exception is four small, undoable actions that change only your own checkout, and the log records each one.

## Quick start

1. Install the plugin, once:

   ```text
   /plugin marketplace add prisant-labs/agent-plugins
   /plugin install prisant-powertools@prisant-labs
   ```

2. Check that git ignores `_local/`, because a log is a private working note and must never be committed:

   <!-- expect: _local/ -->
   ```bash
   git check-ignore _local/
   ```

   ```text
   _local/
   ```
   <!-- ran: exit 0, matched -->

   If the command prints nothing, add `_local/` to `.gitignore` first.

3. At the end of a session, type:

   ```text
   /plab-wrap-session
   ```

4. Read the closing summary in the chat. It says what the session did, the next steps in priority order, how many items wait on you, and where the log is.

5. If the message ends with numbered proposals, answer in one line. `H1 y, H2 n` approves the first and declines the second, and `ok` approves all. A number you leave out stays unanswered.

6. In the next session, type [`/plab-continue-session`](../plab-continue-session/README.md) to pick the log up.

## When to use it

- At the end of any coding session.
- When you switch to other work in the middle of a task.
- When you are blocked. Wrap at once, while the blocker is fresh.

The skill writes a deep log unless it records a reason for a lighter one. You can ask for `quick`, `final`, `deep` or `blocked` by name. The [reference](reference.md#modes) says what each holds.

## When to use something else

| You want | Use |
|---|---|
| To know what happened so far, in the middle of a session | Ask in the chat. A status question needs no log |
| To start from a log | [`/plab-continue-session`](../plab-continue-session/README.md) |
| To settle the questions a session left open | [`/plab-resolve-open-items`](../plab-resolve-open-items/README.md) |
| To file old logs into month folders | `/plab-wrap-session --organize` |
| To record a design decision | A decision record in your repository |
| To write project documentation | A page under `docs/`, or [`/plab-docs-write`](../plab-docs-write/README.md) |

## How to tell it worked

- A new file is in `_local/_session-logs/`, named `YYYY-MM-DD_HH-MM_<llm>_<title>.md`. In a linked git worktree it is in the main checkout's folder.
- The chat shows the closing summary, which ends with the log's path.
- `check-log.py` ended in `CLEAN`. The skill runs it after writing the log, and again after it amends the log with your answers. [An example](examples.md#how-to-check-a-log-yourself) shows how to run it by hand.
- Every item that waits on you is in the log's Waiting on You section, with the date it first blocked.

## Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| `error: the shared session-log rules are missing: <path>` | The plugin install is incomplete, so `derive-log-facts.py` stopped with exit 2 | Update or reinstall the plugin, then restart Claude Code |
| `FINDINGS`, with one line for each problem | The log failed a gate of `check-log.py` | Fix each line it names, and run it again. [An example](examples.md#how-to-read-a-log-that-fails-its-check) shows the lines |
| `BROKEN`, or exit code 2 | A gate could not prove itself, so the log was not checked | Never read it as clean. Fix the cause it names and run it again |
| `BROKEN: <n> fact(s) could not be derived` at the top of the facts | A git command failed or ran out of time, often because the disk was busy. Those facts are unknown, not empty | Nothing, in most cases. The skill runs the named command again by hand, and the log names any fact it still could not read |
| `date ... is not later than session-start ...` | The session's start time was written where the wrap's time belongs | Copy the time from the `date:` line of `derive-log-facts.py`'s output into the log's `date:`, rename the file to match, and check again |
| `resumed-from is set, so resumed-from-outcome must be one of fulfilled, superseded, ignored` | The log carries one of the two resume fields without the other | Add the missing field, or remove the stray one if this session did not start with `/plab-continue-session` |
| `session-id: null (no-session-id)` in the facts | The session's transcript could not be read, which is normal under Codex | Nothing. The log is still valid, without the session fields |
| The wrap ended with no summary in the chat | The summary is copied from the log, and the message was lost | Ask for the summary. The log is the complete record |
| `SKIPPED, target already exists` | A month folder already holds a log with that name | See [the example](examples.md#how-to-read-a-filing-run-that-skips-a-log) |
