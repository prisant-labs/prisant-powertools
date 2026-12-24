# plab-continue-session

**Version:** 1.8.0
**Source:** [`skills/plab-continue-session/`](../../../skills/plab-continue-session/)

Start a session where the last one stopped. The skill finds the session log that [`/plab-wrap-session`](../plab-wrap-session/README.md) wrote, checks it against the repository as it is now, shows what waits on you and what the named next action is, and asks before it does anything. It writes no file and never runs the log's continuation prompt on its own. Every option and rule is in the [reference](reference.md), and real runs are in the [examples](examples.md).

You can type the skill's name, or say "resume", "continue session" or "pick up where we left off". Do not use it to ask where things stand. "Where are we" and "what's next" get a direct answer, not this skill.

## Quick start

1. Check that the project has a log. A wrap writes one to `_local/_session-logs/`. With no log there is nothing to resume, and the skill says so.
2. In Claude Code, in the project, type:

   ```text
   /plab-continue-session
   ```

3. If more than one session left a handoff, the skill lists them, newest first, with each one's branch, time and number of waiting items. Answer with a number.
4. Read the display. It shows, in this order, what changed in the repository since the log, the last session's facts, what waits on you, what was left outstanding, any proposals the wrap left unanswered, what comes next, and the one immediate action.
5. Answer the one question it ends with: resume with the named action, pick something else, or read more of the log. Say "show the prompt" to see the whole continuation prompt.

To resume from a log you choose, and skip the search, give its path:

```text
/plab-continue-session --log _local/_session-logs/2026-12-16_01-20_claude_min-length-option.md
```

## When to use it

- At the start of a session, when earlier work left a log.
- After a break of a day or a week.
- To take up work that another agent or person wrapped.

## When to use something else

| You want | Use |
|---|---|
| To know where things stand, or what is next | Ask in the chat. A status question is answered directly |
| To start work you have already named | Name it. There is nothing to resume |
| To end a session and write the log | [`/plab-wrap-session`](../plab-wrap-session/README.md) |
| To settle the questions a log left open | [`/plab-resolve-open-items`](../plab-resolve-open-items/README.md) |
| To start in a project with no log | Say what you want to work on |

## How to tell it worked

- The reply opens with `Resuming from:` and the log's file name.
- A "What changed since this log" section comes next, with one line for each of nine checks. [An example](examples.md#how-to-resume-from-the-last-session) shows it.
- Nothing in your repository changed, apart from the remote-tracking branches and tags that a fetch updates. The skill never pulls, merges, checks out, resets or pushes.
- The log is exactly as it was. The skill never edits the log it resumes from.
- In the Claude desktop app, the session has a short title that names the work, which the skill chose. Elsewhere there is no title step, and nothing is said about it.

## Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| `Reconciliation incomplete; one or more checks could not complete.` with a `[BROKEN]` line | A check could not finish, for example because the log's branch was never pushed, so there is no remote copy to compare with | It is never a clean result. Read the line by name, and check the fact yourself. [An example](examples.md#how-to-read-a-check-marked-broken) shows this case |
| `[FINDING]` on a line | The check finished and found drift: a commit landed, a tag was cut, the branch is gone, or a cited file moved | Read what changed before you accept the log's next action. It may already be done |
| `Heads up: the latest session log is ... days old` | No log from the last 7 days is waiting, so the skill fell back to the newest one | Confirm that you want it, or give a more recent path with `--log` |
| `No session log found` | The skill searched the current store, month folders and the two older stores, and found none | Say what to work on, or give a log's path. A store that holds only month folders was filed by a newer plugin, so run `/plugin update` first |
| A refusal that names two repositories | The log's `repo` differs from this checkout. Resuming across repositories is almost always a mistake | Go to the right project, or give a log from this one |
| A warning that the log's branch differs from yours | You are on another branch than the log was written on | It is allowed. Confirm, or switch branches first |
| A note that the log has no Continuation Prompt, or is malformed | The log is incomplete | Open the file, pick a different log, or start fresh. The skill does not guess a resumption from broken data |
| `error: the shared session-log rules are missing: <path>` | The plugin install is incomplete, so `list-candidates.py` stopped with exit 2 | Update or reinstall the plugin and restart Claude Code |
| A note that the prompt is lighter than usual | The wrap recorded a reason for a short prompt, or did not | Skim the log itself before you go on |
