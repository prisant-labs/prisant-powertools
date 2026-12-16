# plab-current-status examples

Real runs with their real output. The first section shows the committed sample, which is a made-up project called `example-app`. The run on a project was on 2026-12-16, on a Git copy of a small sample project called Tally. [Tally](../../tutorials/examples/tally/README.md) counts the words in a folder of text files. The copy had four commits, a tag and no remote. The commands that show facts and checks were run by `run-commands.py` on a throwaway copy of this repository. Long text is trimmed, and `[...]` marks each cut. To use the skill, start with [the guide](README.md). For every option, see the [reference](reference.md).

## How to read what a snapshot holds

<!-- outcome: ok -->

This is the top of the committed sample snapshot in `skills/plab-current-status/examples/sample-status/`. Its project is made up, so its pull request and decisions are illustrations. The sections shown are the ones to read first.

````markdown
## The Answer

Billing retry shipped in v1.4.0, so the project's main thread is now CSV export, open as PR #88. Two
answers from you unblock it: the column order (EX-02 D1) and whether exports include archived rows
(EX-02 D2). Everything else can wait a week. Confidence: high, from the tag, the pull request and the spec.

## Changed Since Last Status

Compared with `2026-10-14_opus-5-5_billing-retry-in-review.md`:

- **Shipped:** billing retry, tagged v1.4.0 on 2026-10-20. It was in review at the previous snapshot.
- **Opened:** PR #88 (CSV export), on 2026-10-24.

## Waiting on You

1. **Answer EX-02 D1 (column order) and D2 (archived rows).** PR #88 cannot be finished until both are
   set, and each is a one-line answer. Why here: it is the only item blocking work in flight.
2. **Renew the staging credentials.** The deploy check has been skipped since 2026-10-07. Why here: it
   blocks nothing today, but the next release cannot be verified on staging without it.

## What's Next

1. **Finish PR #88 (CSV export) once D1 and D2 are answered.** Why here: it is the open pull request and
   the release's main feature.
2. **Add the retry metrics dashboard that BR-01 deferred.** Why here: it is the only BR-01 follow-up
   left, and it needs no decision.
````

If you stop after the first paragraph, you still have the answer. Each ranked item ends in `Why here:`, which says why it sits above the next one. "Waiting on You" holds what only you can do, and "What's Next" holds what an agent can do.

## How to read the first snapshot of a small project

<!-- outcome: ok -->

The copy of Tally had four commits, a tag named `v0.1.0`, a clean working tree and no remote. It had no session logs and no specifications, so the skill worked at the `git-only` level. The command had no options:

```text
/plab-current-status
```

The reply was short. This is its start, trimmed:

```text
The first status snapshot for Tally is written, and the checker passed it on every rule.

Snapshot: `<folder>/_local/_status/2026-12-16_opus-5-5_subfolder-counting-is-next.md`

The Answer (copied from the snapshot):

> Tally is a small Python 3.10 tool that counts the words in a folder of text files and prints the most
> frequent ones (high: `README.md`). Version `v0.1.0` was tagged today, and the only later commit adds a
> README note about the next feature (high: facts). Nothing is waiting on you, and no decision is pending
> (high: facts). The one thing that matters next is the planned feature in the README: counting words in
> subfolders as well as in the top folder (medium: the README gives one line and no scope).

Checker result: `CLEAN: canary proved, ... satisfies every rule.`
[...]
```

These are the frontmatter and the "What's Next" section of the file:

```text
---
type: status-snapshot
date: 2026-12-16
model: opus-5-5
repo: tally
branch: main
head: c1bc762
level: git-only
previous: none
waiting: 0
pending-decisions: 0
next: 1
---

## What's Next

1. **Add subfolder counting.** The README lists "planned: count words in subfolders", so the next feature
   is to read text files in nested folders as well as the top folder. The README does not say whether
   hidden folders count or whether `ignore.txt` applies everywhere, so the agent should state those
   choices in the change (medium: `README.md`). Why here: it is the only planned work the sources name.
```

Notice the confidence marks in brackets, and that the one item rests on one line of the README, so its mark is medium. Nothing waits on you, and the snapshot says so in words and does not leave the section out.

## How to read what the snapshot does not know

<!-- outcome: empty -->

The same snapshot ended with a list of what it could not read. Because Tally had no remote, no logs and no specifications, most of that list is a list of empty sources:

```text
## What I Don't Know

- **remote:** The repository has no `origin` remote, so I cannot say whether a copy exists elsewhere or
  whether `v0.1.0` was published.
- **previous status:** No earlier snapshot exists, so this snapshot cannot report changes against one.
- **session logs:** No session logs exist in `_local/_session-logs/` or the legacy stores [...]
- **decision documents:** The repository has no tracked spec, implementation plan or release plan [...]
- **pull requests:** `gh pr list` failed because the repository has no git remotes [...]
- I did not run Tally or any tests, so I cannot say whether `v0.1.0` works as the README describes.
```

Each bold name is a gap that the facts script reported, and the check requires every one of them to appear. An empty source is not an error, and the snapshot does not hide it. Do not read "nothing is waiting on you" as a promise that nothing is. It means that the sources the skill could read held nothing.

## How to see the facts before a snapshot

<!-- outcome: ok -->

The skill builds a snapshot from one script, and you can run it yourself. First make a small repository from the Tally sample, with one commit:

<!-- expect: no output -->
```bash
cp -r docs/tutorials/examples/tally my-tally
```
<!-- ran: exit 0, matched -->

<!-- expect: no output -->
```bash
git -C my-tally init -q -b main
```
<!-- ran: exit 0, matched -->

<!-- expect: no output -->
```bash
git -C my-tally add -A
```
<!-- ran: exit 0, matched -->

<!-- expect: no output -->
```bash
git -C my-tally commit -q -m "Add Tally"
```
<!-- ran: exit 0, matched -->

Then read its facts. `--no-fetch` is there because the repository has no remote to fetch from:

<!-- expect: level git-only -->
```bash
python skills/plab-current-status/scripts/derive-status-facts.py --repo my-tally --no-fetch
```

```text
my-tally: level git-only, branch main at 641365a
tag none, 1 commit(s) since it; tree clean
decisions: 0 pending, 0 answered since 2026-12-02, 0 unrecognised
previous status: none
gaps: remote, tags, previous status, session logs, decision documents, pull requests
```
<!-- ran: exit 0, matched -->

The first line gives the level, `git-only`, and the last line names every gap. The list of gaps is the list of sources the snapshot will have to say it does not know. Add `--json` to see all of the facts, and `--out <file>` to keep them for the checker.

## How to fix a snapshot that the check rejects

<!-- outcome: failed -->

Copy the sample into a `_local/_status/` folder, where the checker expects snapshots, and remove the reason from the first item of "Waiting on You":

<!-- expect: no output -->
```bash
mkdir -p _local/_status
```
<!-- ran: exit 0, matched -->

<!-- expect: no output -->
```bash
cp skills/plab-current-status/examples/sample-status/2026-10-28_opus-5-5_billing-retry-shipped-export-next.md _local/_status/
```
<!-- ran: exit 0, matched -->

<!-- expect: no output -->
```bash
sed -i 's/ Why here: it is the only item blocking work in flight\.//' _local/_status/2026-10-28_opus-5-5_billing-retry-shipped-export-next.md
```
<!-- ran: exit 0, matched -->

The command ends by printing the exit code, because a failed check is an error, and an error would stop this page's own check.

<!-- expect: exit code: 1 -->
```bash
python skills/plab-current-status/scripts/status-check.py _local/_status/2026-10-28_opus-5-5_billing-retry-shipped-export-next.md --facts skills/plab-current-status/examples/sample-status/facts.json || echo "exit code: $?"
```

```text
self-test: PASS (the sample is clean and each of 8 rules failed its own mutation)
R4: item 1 under Waiting on You has no `Why here:` clause
FINDINGS: 1 rule failure(s) in _local/_status/2026-10-28_opus-5-5_billing-retry-shipped-export-next.md
exit code: 1
```
<!-- ran: exit 0, matched -->

Exit 1 means the checker ran and one rule failed. It names the rule, R4, and the item. The skill fixes the snapshot and runs the check again, and you do the same by writing the reason back. If you run the checker on the sample where it is committed, it fails R1 for another reason: the file is not in a `_local/_status/` folder.

## How to read a stop on exit 2

<!-- outcome: refused -->

The facts script stops when the folder is not a Git repository. This command makes a plain folder, and tells Git not to look above it:

<!-- expect: no output -->
```bash
mkdir plain-folder
```
<!-- ran: exit 0, matched -->

<!-- expect: BROKEN -->
```bash
GIT_CEILING_DIRECTORIES="$PWD" python skills/plab-current-status/scripts/derive-status-facts.py --repo plain-folder || echo "exit code: $?"
```

```text
BROKEN: not a git repository: <repository>\plain-folder (fatal: not a git repository (or any of the parent directories): .git)
exit code: 2
```
<!-- ran: exit 0, matched -->

Exit 2 says that the script could not read what it was asked to read. It is not a clean result and not a gap. The skill reports the cause and stops, and it writes no snapshot from memory. Run the skill from inside a Git repository.
