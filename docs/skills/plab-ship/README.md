# plab-ship

**Version:** 1.3.0
**Source:** [`skills/plab-ship/`](../../../skills/plab-ship/)

Carry finished branches over the line in one pass. For each branch, the skill documents the change in depth, runs your tests, screens the added lines for credentials, merges the branch if your own merge check allows it, cleans up, and writes a plain-English report. It can also publish a new version, and it decides the version number itself. Every option and rule is in the [reference](reference.md), and real output is in the [examples](examples.md).

The skill runs only when you type its name. It is built for its maintainer, whose private merge rule and merge check it relies on. Without a merge rule and a check that ends in `VERDICT: merge`, it still documents and verifies, and then leaves the branch open.

## Quick start

If you do not have the plugin yet, [install it](../../../README.md#-quick-start) first.

1. Have Python 3 and Git, and the GitHub command line `gh` signed in. Then ask your agent "what does your merge rule say?" A good answer names the rule and the command that runs the merge check. Without a rule, nothing will merge.

2. Finish the branch. The skill makes one pass and does no new feature work. It commits the documents it writes to your branch, and pushes the branch. Then, in Claude Code, name the branch. It may have a pull request already, or exist only on your computer:

   ```text
   /plab-ship feat/my-branch
   ```

   You can also name several branches, or a pull request number such as `71`. With several, the skill works out the order, so a branch built on another ships after it.

3. Let it run. It runs unattended, and asks only when you named no branch, when `_local/` is not ignored by Git, or when `--release` meets a repository with no version tag.

4. Read the report. It opens with what the work gives people who use the project, and then says what merged, what stayed open and why, and what needs your decision. The record of the run is in `_local/_shipped/`.

To publish a version too, add `--release`. To work offline, add `--no-fetch`. A repository that releases on merge needs no flag. The [reference](reference.md#arguments) explains both flags, and [how the version is decided](reference.md#the-version).

## When to use it

- A branch or pull request is finished, and you want it documented, checked and merged without steering each step.
- You want to publish a new version of what just merged.
- You used to paste a long close-out prompt at this point. This skill replaces that prompt.

## When to use something else

| You want | Use |
|---|---|
| To end the session and write a log of it | [`/plab-wrap-session`](../plab-wrap-session/README.md), after this skill if you are also stopping |
| A release plan or a readiness report before a tag | [`/plab-release-plan`](../plab-release-plan/README.md) with `--gate` |
| A second model to review a document | [`/plab-ai-review`](../plab-ai-review/README.md) |
| To find out which pages are missing, or write one | [`/plab-docs-plan`](../plab-docs-plan/README.md) and [`/plab-docs-write`](../plab-docs-write/README.md) |
| To ship work that is not finished | Finish it first. The skill does no new work |

A branch that holds someone else's work stays open, because the merge check sends outside authors to you.

## How to tell it worked

- The report ends with the checker's line, such as `CLEAN: canary proved, _local/_shipped/2026-11-05_example-flag-shipped.md satisfies every rule.`
- Every merge in the report has an undo point.
- `git status` is clean on the main branch, and the merged branches are gone.
- With `--release`, the tag exists and each workflow it triggered succeeded. In a repository that releases on merge, so do the release workflow's run and the GitHub Release.

The report's plain-English opening reads like this:

```text
End-user value: You can now turn on the example behaviour with one option instead of editing a settings file by hand, and the guide explains what it does. It is live in the new release.

Technical value: The new option is covered by the existing test suite, so a later change that breaks it fails a test rather than reaching a user. Every merge has a recorded way back.
```

## Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| The report says nothing merged because no rule or check was available | Your agent's instructions hold no merge rule, or the check could not run | Add a merge rule to your agent's instructions, with a check that ends in `VERDICT: merge`, or merge by hand. A missing check is never a pass |
| The record's Unverified section names `pull requests` as a gap | `gh` is missing or not signed in | Install `gh`, run `gh auth login`, and run the skill again |
| A branch stayed open, with test output in the report | Its tests, build or validation scripts failed | Fix them on the branch, and run the skill again |
| `screen-branch.py` FINDINGS in the report | A file holds a credential shape, has a name that usually holds one, or `_local/` is tracked | Open the named file. If the match is a false alarm, merge the branch yourself. [An example](examples.md#how-to-read-a-screen-that-finds-something) |
| `VERDICT: ask` naming `release` | A release pull request needs your merge rule to accept `--release` | Add the sentence in the [reference](reference.md#letting---release-merge-a-release-pull-request) to your rule |
| The first step waits for up to a minute | `git fetch` cannot reach the remote. It stops after 60 seconds, and the comparison with the remote becomes a named gap | Nothing, or add `--no-fetch` to skip the wait |
| `ship-check.py` names a rule, such as R8 | The record and the real commits disagree, or its format is wrong | The [reference](reference.md#the-rules-of-ship-checkpy) says what to do for each rule |
| The run stopped partway | A crash, a closed session or a limit | Run it again and name the branches still open. This is safe, because each merge is checked again, and the new run writes its own record |

## Undo a merge

The record's Merged table gives two things for each merge: the commit, and the undo point, which is the main branch just before the merge. To reverse a merge, create a new branch from the main branch, and run `git revert <commit>` there, adding `-m 1` if the commit is a merge commit. Then put the revert through a pull request. Use the undo point to compare against, as in `git diff <undo point> main`. Do not rewrite the main branch.
