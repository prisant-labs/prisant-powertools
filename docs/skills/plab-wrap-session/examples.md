# plab-wrap-session examples

Real runs with their real output, from 2026-12-16. The wrap itself ran on a copy of a small sample project called [Tally](../../tutorials/examples/tally/README.md), which counts the words in a folder of text files. The scripts ran in a copy of this repository, on folders built by the commands you see. Long output is trimmed, and `[...]` marks each cut. To use the skill, start with [the guide](README.md). For every option, see the [reference](reference.md).

## How to wrap a short session

<!-- outcome: ok -->

In the sample project, one session had added a `--min-length` option to Tally, tested it by hand and committed it on a new branch, `feature/min-length`. The person had said to keep it short and not to push. A scratch note, `scratch-notes.txt`, was left in the folder. The same session was then wrapped:

```text
/plab-wrap-session
```

The reply started with what had been done, and what happens next:

```text
I wrote the session log as a quick wrap, and its self-check passed with no findings. I chose the
quick format because the session changed one file in under 30 minutes and you asked me to keep it
short. The log records that reason.

**What got done**
- `tally.py` has a new `--min-length` option, committed as `74fbf69` on the branch
  `feature/min-length`. The branch is local only and was not pushed.
[...]

**Next steps, most important first**
1. Answer H1 and H2 below.
2. (you) Decide whether to push `feature/min-length` and merge it into `main`. Nothing more can
   happen to the branch until you decide.

**Waiting on you:** one item, the push-and-merge decision, open since 2026-12-16.

**Log:** `<folder>/_local/_session-logs/2026-12-16_01-20_claude_min-length-option.md`
```

The proposals followed in the same message, and the message ended with the line that says how to answer:

```text
- **H1:** Add one sentence to `README.md` explaining `--min-length`, and commit it on
  `feature/min-length`.
- **H2:** Delete `scratch-notes.txt`, because H1 completes its only to-do item.

Answer in one line, such as `H1 y, H2 n`, or `ok` to approve them all.
```

Notice three things. The skill chose the quick mode and gave its reason, which is the rule for any mode below deep. The log was written before any question was asked, so closing the terminal here would have lost nothing. And the skill did not touch `scratch-notes.txt`, because a file it did not make is yours until you say otherwise.

The run took 68 seconds and cost $0.86.

## How to read what the log holds

<!-- outcome: ok -->

Three sections of the log from the run above carry what the next session needs. This is the end of that log, with the machine name and the folder left out:

```text
## Hygiene Sweep

Quick mode ran only check 2 (working tree). Checks 1, 3, 4 and 5 were skipped.

- Check 2 found one untracked file, `scratch-notes.txt` [...]
- The branch `feature/min-length` has no upstream, as the user asked.
- **H1** Add one sentence to `README.md` documenting `--min-length`, and commit it on
  `feature/min-length`. Status: unanswered
- **H2** Delete `scratch-notes.txt`, because H1 resolves its only todo. Status: unanswered

## Waiting on You

- Decide whether to push `feature/min-length` and merge it into `main`; the user said not to push
  this session [...] (blocked since 2026-12-16) Files: `tally.py`.

## Continuation Prompt

Repo: the Tally repo (a small Python CLI that counts words in a folder of .txt files, most used
first). Branch: feature/min-length, local only, never pushed.
[...]
Pending hygiene actions from the last wrap (re-ask if still unanswered):
- H1: add one sentence to README.md documenting --min-length [...] Status: unanswered
- H2: delete the untracked scratch-notes.txt [...] Status: unanswered

Waiting on the maintainer: whether to push feature/min-length and merge it into main (blocked
since 2026-12-16).

Immediate action: ask the maintainer about H1 and H2, and do only what they approve.
Then: ask whether to push and merge feature/min-length. Do not push without a yes.
```

Both proposals still read `unanswered`, because the reply above stopped at the question. A proposal you decline, or leave out of your answer, stays in the log and in the continuation prompt, so the next session asks again. Read the [reference](reference.md#the-log) for every section a log can hold.

## How to check a log yourself

<!-- outcome: ok -->

The skill runs `check-log.py` after it writes a log, and you can run it on any log. This command builds a small, correct log in a folder of its own and checks it:

<!-- expect: every mechanical Log Self-Check gate passed -->
```bash
mkdir -p demo-log
cat > demo-log/2026-12-16_09-00_claude_demo.md <<'EOF'
---
date: 2026-12-16T09:00:00-08:00
type: session-log
machine: example-laptop
repo: example/tally
branch: feature/min-length
summary: Added a minimum word length to Tally
files-changed:
  - tally.py
commit-range: f8010ef..74fbf69
latest-tag: null
---

# Session log: a minimum word length

## Summary

Added the option.

## Waiting on You

Nothing pending.
EOF
python skills/plab-wrap-session/scripts/check-log.py demo-log/2026-12-16_09-00_claude_demo.md --repo-root . --mode quick
```

```text
CLEAN     dashes: gate self-test: PASS (2 canaries matched, 3 anti-canaries correctly ignored)
CLEAN: canary proved, no banned characters in demo-log\2026-12-16_09-00_claude_demo.md
SKIPPED   decisions-count: no Decisions Made section in quick mode
CLEAN     path-citations: gate self-test: PASS (16 canaries flagged, 44 anti-canaries correctly ignored)
CLEAN: canary proved, every in-scope citation in demo-log\2026-12-16_09-00_claude_demo.md resolves
CLEAN     session-fields: no W-07 session fields (a log from before W-07, or from Codex)
CLEAN     summary-length: summary is 36 characters
CLEAN     tier1-frontmatter: all 9 Tier 1 fields present
CLEAN     waiting-on-you: Nothing pending.
CLEAN: every mechanical Log Self-Check gate passed for demo-log\2026-12-16_09-00_claude_demo.md
```
<!-- ran: exit 0, matched -->

Each line starts with a state: `CLEAN`, `FINDINGS`, `SKIPPED` or `BROKEN`. Here, the decisions count is skipped because a quick log has no Decisions Made section.

## How to read a log that fails its check

<!-- outcome: failed -->

Now take the same log, remove two Tier 1 fields, and add a waiting item with no date:

<!-- expect: Tier 1 field 'repo' is missing or empty -->
```bash
sed -i -e '/^repo:/d' -e '/^summary:/d' demo-log/2026-12-16_09-00_claude_demo.md
sed -i 's/^Nothing pending\.$/- Decide whether to push the branch./' demo-log/2026-12-16_09-00_claude_demo.md
python skills/plab-wrap-session/scripts/check-log.py demo-log/2026-12-16_09-00_claude_demo.md --repo-root . --mode quick || echo "exit code: $?"
```

```text
FINDINGS: 4 issue(s) across the Log Self-Check gates.
CLEAN     dashes: gate self-test: PASS (2 canaries matched, 3 anti-canaries correctly ignored)
CLEAN: canary proved, no banned characters in demo-log\2026-12-16_09-00_claude_demo.md
SKIPPED   decisions-count: no Decisions Made section in quick mode
CLEAN     path-citations: gate self-test: PASS (16 canaries flagged, 44 anti-canaries correctly ignored)
CLEAN: canary proved, every in-scope citation in demo-log\2026-12-16_09-00_claude_demo.md resolves
CLEAN     session-fields: no W-07 session fields (a log from before W-07, or from Codex)
FINDINGS  summary-length: summary is missing from the frontmatter
FINDINGS  tier1-frontmatter: Tier 1 field 'repo' is missing or empty
FINDINGS  tier1-frontmatter: Tier 1 field 'summary' is missing or empty
FINDINGS  waiting-on-you: Waiting on You item missing '(blocked since YYYY-MM-DD)': - Decide whether to push the branch.
exit code: 1
```
<!-- ran: exit 0, matched -->

Exit code 1 means the check ran and found real problems. Fix each line it names, and run it again until it ends in `CLEAN`. Exit code 2 would mean something different: a gate could not prove itself, and the log has not been checked at all. Never read a 2 as clean.

## How to file old logs into month folders

<!-- outcome: ok -->

`/plab-wrap-session --organize` files the logs of closed months into `YYYY-MM/` folders. It runs the script twice: once to show the plan, and once, after you say yes, to move the files. This command builds a store of four logs and runs the first of the two. The date is fixed so that the result does not change as the calendar moves:

<!-- expect: Would file 2 log(s) -->
```bash
mkdir -p demo-store
for n in 2026-05-19_14-30_claude_skill-audit 2026-06-02_11-15_codex_guide-pdf-toolchain 2026-07-21_16-05_claude_release 2026-08-18_13-44_claude_marketplace-fix; do touch demo-store/$n.md; done
python skills/plab-wrap-session/scripts/organize-logs.py demo-store --today 2026-08-18
```

```text
Would file 2 log(s) into 2 month folder(s): 2026-05, 2026-06
  2026-05-19_14-30_claude_skill-audit.md -> 2026-05/2026-05-19_14-30_claude_skill-audit.md
  2026-06-02_11-15_codex_guide-pdf-toolchain.md -> 2026-06/2026-06-02_11-15_codex_guide-pdf-toolchain.md
Kept hot (2): the current and previous month are never filed.

Dry run. Re-run with --apply to perform these moves.
```
<!-- ran: exit 0, matched -->

The two oldest logs would move. The July and August logs stay, because the current month and the one before it are never filed. After you confirm, the skill runs it again with `--apply`:

<!-- expect: Filed 2 log(s) -->
```bash
python skills/plab-wrap-session/scripts/organize-logs.py demo-store --apply --today 2026-08-18
```

```text
Filed 2 log(s) into 2 month folder(s): 2026-05, 2026-06
  2026-05-19_14-30_claude_skill-audit.md -> 2026-05/2026-05-19_14-30_claude_skill-audit.md
  2026-06-02_11-15_codex_guide-pdf-toolchain.md -> 2026-06/2026-06-02_11-15_codex_guide-pdf-toolchain.md
Kept hot (2): the current and previous month are never filed.
```
<!-- ran: exit 0, matched -->

Notice that the file names do not change. [`/plab-continue-session`](../plab-continue-session/README.md) reads the flat store and the month folders as one set, so a filed log is still found.

## How to read a run with nothing to file

<!-- outcome: empty -->

Run it a second time, and nothing moves:

<!-- expect: Nothing to file -->
```bash
python skills/plab-wrap-session/scripts/organize-logs.py demo-store --apply --today 2026-08-18
```

```text
Nothing to file. Every log is already filed or still hot.
Kept hot (2): the current and previous month are never filed.
Already filed: 2 log(s) in existing month folders.
```
<!-- ran: exit 0, matched -->

An empty plan is a normal result, and the exit code is 0. The skill says so in one sentence and stops. A wrap that finds this in its own sweep says nothing about it.

## How to read a filing run that skips a log

<!-- outcome: refused -->

The script never overwrites. Here the month folder already holds a file with the same name as a log in the store:

<!-- expect: SKIPPED, target already exists -->
```bash
touch demo-store/2026-05-19_14-30_claude_skill-audit.md
python skills/plab-wrap-session/scripts/organize-logs.py demo-store --apply --today 2026-08-18 || echo "exit code: $?"
```

```text
Nothing to file. Every log is already filed or still hot.
Kept hot (2): the current and previous month are never filed.
Already filed: 2 log(s) in existing month folders.
SKIPPED, target already exists (1): 2026-05-19_14-30_claude_skill-audit.md
exit code: 1
```
<!-- ran: exit 0, matched -->

The log stays where it is, and the exit code is 1. This should not happen, because the file name is the log's identity. Compare the two files by hand and remove the one you do not need. When a wrap's own sweep meets this, it puts the collision in Waiting on You and does not file anything.

## How to read the facts a wrap starts from

<!-- outcome: ok -->

Before it writes anything, the skill runs `derive-log-facts.py` once, and everything it writes about git comes from that. You can run it yourself on any project. This is the start of its output on the Tally copy from the first example, with the machine name and folder left out. The session id is empty because the command ran outside a Claude Code session:

<!-- expect: Frontmatter fields -->
```bash
python skills/plab-wrap-session/scripts/derive-log-facts.py <project folder> --base <first commit>
```
<!-- not run: it holds a placeholder that the reader replaces -->

```text
Frontmatter fields
  repo: <owner>/<repository>
  branch: feature/min-length
  date: 2026-12-16T01:23:11-08:00
  session-id: null (no-session-id)
  commit-range: f8010ef..74fbf69
  latest-tag: None
  files-changed (1), copy verbatim into the frontmatter, never capped:
    tally.py

Evidence Gathering
  newest-log: 2026-12-16_01-20_claude_min-length-option.md
  carry-forward: 2026-12-16_01-20_claude_min-length-option.md (rule newest-overall); copy into carried-from:
  waiting-on-you (1 item(s), verbatim with their dates, never capped):
    - Decide whether to push `feature/min-length` and merge it into `main` [...]
[...]
Hygiene Sweep
  Check 2, working tree and worktrees: dirty=1 stashes=0 worktrees=1
    dirty:
    ?? scratch-notes.txt
  Check 3, release and repo hygiene:
    CHANGELOG.md: missing
  Check 5, session-log store:
    moves: 0  collisions: 0

fetch: not run (pass --fetch in deep and final modes for current remote state)
```

Notice `?? scratch-notes.txt` under Check 2. That is where the first example's second proposal came from. The script only reads. Its one write is the fetch that `--fetch` asks for.
