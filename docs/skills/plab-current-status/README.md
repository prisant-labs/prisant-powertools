# plab-current-status

**Version:** 1.1.1
**Source:** [`skills/plab-current-status/`](../../../skills/plab-current-status/)

Write one dated status snapshot of the repository you are in. It puts the answer first: where the project stands, what changed since the last snapshot, what waits on you, what an agent can do next, which decisions are pending, and what is still unknown. The facts come from one script, and not from the agent's memory. Every option and file is in the [reference](reference.md), and real runs are in the [examples](examples.md).

The skill runs only when you type its name. A quick question such as "where are we?" does not start it. The agent answers that directly, and writes no file.

## Quick start

If you do not have the plugin yet, [install it](../../../README.md#-quick-start) first.

1. Open Claude Code in a Git repository. Any repository works, with or without session logs, specifications or a remote.

2. Type:

   ```text
   /plab-current-status
   ```

   You can give a byline, which is a few words for the file name, such as `release-week-check`. Add `--no-fetch` when you are offline.

3. Read the reply. It gives the path of the snapshot, its first section, "The Answer", and the result of the check. If you stop reading there, you have a usable answer.

4. Open the file when you want the ranked lists. It is in `_local/_status/`, in the root folder of the repository, and its name holds the date, the model and the byline, such as `2026-12-16_opus-5-5_subfolder-counting-is-next.md`.

5. If decisions are pending, the skill offers `/plab-resolve-open-items`. That skill walks you through them, and this one does not.

The skill works from what the repository holds. With only Git, the snapshot draws on commits, tags and the README. With session logs, it adds what they say waits on you. With specifications or plans that have a type in their frontmatter, it adds pending and recent decisions. The [reference](reference.md#the-level) lists the three levels.

## When to use it

- You want one document that says where a repository stands and what to do next, ranked, with the reason for each place in the ranking.
- Several sessions or lines of work have run since you last looked, and you want them pulled together.
- You are about to sit down with the open decisions, and want them ranked first. The snapshot ranks them, and `/plab-resolve-open-items` settles them.

## When to use something else

| You want | Use |
|---|---|
| A quick answer to "where are we?" | Ask it in the chat. The agent answers without writing a file |
| To resume one session where it stopped | [`/plab-continue-session`](../plab-continue-session/README.md) |
| To answer the open decisions | [`/plab-resolve-open-items`](../plab-resolve-open-items/README.md). A snapshot reports decisions and never edits them |
| A view across all your repositories | [`/plab-project-pulse`](../plab-project-pulse/README.md), which reads these snapshots |
| To know what is wrong with a repository | [`/plab-audit`](../plab-audit/README.md) |
| To close a session and record it | [`/plab-wrap-session`](../plab-wrap-session/README.md) |

## How to tell it worked

- A new file is in `_local/_status/`, and it is the only file the skill wrote in the repository, unless you let it add `_local/` to `.gitignore`. An older snapshot is never edited or overwritten.
- The reply ends with the result of the check, which reads `CLEAN: canary proved, ... satisfies every rule`.
- The next snapshot names this one under "Changed Since Last Status". That is how the snapshots chain.
- What the skill could not read is listed under "What I Don't Know". A snapshot with no such list in a repository with no remote, no logs and no specifications is wrong.

The skill comes with the `prisant-powertools` plugin and needs nothing else installed.

## Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| The skill asks before it writes, and offers to edit `.gitignore` | Git does not ignore `_local/_status/`, and a snapshot holds paths from your computer and frank notes | Say yes to adding `_local/` to `.gitignore`, or ignore it yourself |
| The reply says the facts script exited with `BROKEN`, and stops | The folder is not a Git repository, or the decisions sweep could not read a file that exists | Start Claude Code in the repository, or fix the file the message names. Nothing is written from memory |
| The checker reports `FINDINGS` and a rule such as `R4` | The snapshot broke a rule of its format | The skill fixes the file and checks again. If it did not, ask it to |
| The reply says the checker was `BROKEN` | The checker could not prove its own rules | The snapshot is unverified, not checked. Run `python <plugin folder>/skills/plab-current-status/scripts/status-check.py --self-test` to see why. The [README](../../../README.md#-quick-start) says where the plugin's folder is. |
| "Pull requests" is under "What I Don't Know" | The repository has no remote, or `gh` is not installed or not signed in | Install and sign in to `gh`, or accept the gap |
| The comparison with the remote is "as of the last fetch" | You passed `--no-fetch`, or the fetch failed | Run again without `--no-fetch` when you are online |
| A decision you expected is missing | The sweep reads only the files that are checked out, and a decision on another branch is not seen | Check out that branch, and run again |
| Decisions show as "unrecognised" and are not ranked | A row's status word is outside the vocabulary of the decisions sweep | Correct the word in the document to one from the [list of statuses](../../../references/decisions-section.md), and run again |
| The skill says the previous snapshot is `none` and you have older notes | Only a file named `YYYY-MM-DD_<model>_<byline>.md` counts, so a note you wrote by hand is never read as one | Rename the note, or accept a fresh start |
