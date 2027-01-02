---
name: plab-wrap-session
description: "Close out a coding session with a structured session log and a copy-paste-ready
  continuation prompt. Use ONLY when the user asks to wrap up or to write a session log: 'wrap up',
  'wrap session', 'end of session', 'session log', 'close out', 'document this session'. Do NOT fire
  because the work looks finished, the user says thanks or goodbye, the task changes, or the session is
  blocked: finish the reply, and at most offer a wrap in one line. Runs a hygiene sweep (remote
  divergence, release state, doc drift, working tree), writes the log first, then asks its numbered
  proposals in one batch, and lists what it is waiting on from the maintainer with links. Companion to
  plab-continue-session, which reads the log."
argument-hint: "[mode: quick|final|deep|blocked] [--organize]"
license: MIT
metadata:
  version: "1.15.1"
  updated: 2026-12-27
---

# Wrap Session

Leave the project in a legible, resumable, evidence-backed state.

**Run this only when the user asked for a wrap.** Finished work, a thank-you, a change of task or a blocker is not a request. In those cases, offer a wrap in one line at most.

## Mode Selection

**Deep is the default.** Every wrap produces the deep template unless the agent records a specific objection in the log justifying a lighter mode (comply-or-explain, the same contract as the continuation prompt's verbosity rule). The user can always override in either direction.

| Mode | When | What to Include |
|------|------|-----------------|
| **deep** | Default for every session | Full template + evidence index + verification detail + hygiene sweep |
| **final** | Downgrade with stated objection: mid-length, low-risk, nothing autonomous | Full template below |
| **quick** | Downgrade with stated objection: < 30 min, < 3 files, trivial fix | Frontmatter + summary + files + waiting-on + continuation prompt |
| **blocked** | Session ended by unresolved blocker | Frontmatter + summary + blocker detail + waiting-on + continuation prompt |

Valid downgrade objections mirror the verbosity rule: "trivial typo fix, clean tree, nothing pending from the maintainer" or "user asked for a quick wrap". Without a recorded objection, wrap deep.

`--organize` runs **instead of** a wrap: it files old logs into month folders and writes no log. Read `references/organize-mode.md` and follow it; the rest of this page does not apply.

## Wrap Order

The log is written before any question is asked, and amended after the answers. A terminal closed while a question is open then still leaves a complete log.

1. Run `derive-log-facts.py` once (Evidence Gathering).
2. Judge the sweep and draft every proposal the wrap will ask about: hygiene findings, the same-arc archive (Evidence Gathering step 6), and surrounding-document updates. Number them `H1` to `Hn`.
3. Run the auto actions the sweep allows, and record each.
4. Write the log. Its Hygiene Sweep section lists every proposal as `- **H1** <action>. Status: unanswered`, and the continuation prompt mirrors the list as pending hygiene actions.
5. Run `check-log.py` (Log Self-Check) and fix every finding.
6. Send the Closing Summary in the conversation. With no proposals, that message ends the wrap. Otherwise the same message continues after the summary with every proposal, numbered, and ends with the answer line: "Answer in one line, such as `H1 y, H2 n`, or `ok` to approve them all."
7. Carry out exactly the approved proposals, nothing adjacent.
8. Amend the log. In the Hygiene Sweep section and the continuation prompt, change each status word: `done` or `failed` with the result for an approved proposal, `declined` for a declined one, and `unanswered` stays for any number the answer left out. A declined proposal that now needs the maintainer also goes in Waiting on You.
9. Run `check-log.py` again on the amended file. This second clean run completes the wrap. The final message reports each proposal's outcome, and restates Next only when an approved proposal changed it.

**Silence approves nothing.** An item the answer line leaves out stays `unanswered`; only `ok`, `all y` or an equivalent explicit phrase approves every proposal.

## Evidence Gathering

Run the script once and read its output once, directly from the call:

```bash
python <skill-dir>/scripts/derive-log-facts.py <project-root>            # quick, blocked
python <skill-dir>/scripts/derive-log-facts.py <project-root> --fetch    # deep, final
```

- `<skill-dir>` is this skill's own installed directory, and `<project-root>` is the project being wrapped. Never assume they share a root.
- If this session resumed with `/plab-continue-session`, add `--resumed-from <that log's file name>`, because the script cannot see what continue resumed.
- Do not redirect the output to a file, re-read it in pieces, or re-run `git` for facts it already carries (remote state, tags, gitignored-modified files).
- **A fact printed as `BROKEN` is unknown, never empty.** Run the command it names once by hand, with a longer time limit, and use that answer. If that fails too, write the gap into the log by name, and make no claim or hygiene proposal from it.
- The default base is the commit on `HEAD` just before this session started. Pass `--base <ref>` when the reported `base` looks wrong.

From that output, the agent does nine things. `references/evidence-gathering.md` gives each in full, under the same number; read it in deep and final modes.

1. Count the decisions made during the session.
2. Separate what was verified from what was assumed. Never conflate "completed" with "tested". The script's `verification` field is a starting point, not a substitute.
3. Check for blockers, outstanding issues, and risks introduced.
4. Inventory work products in gitignored locations, starting from the script's gitignored-modified list.
5. List the skills invoked and any multi-agent workflow runs (run IDs, agent counts, token totals).
6. Deep and final modes: judge whether the `carry-forward` log covers the same arc as this session, and if so draft one proposal to archive it. Never propose this for a log under `concurrent logs`.
7. Carry every unresolved Waiting on You item, and every Parked item, forward from the `carry-forward` log, each verbatim and with its **original date**, never today's. Put that log's file name in `carried-from:`.
8. Name every log under `concurrent logs` in the Summary, and propose nothing about them.
9. After a resume, judge the resumed log's named next action as `fulfilled`, `superseded` or `ignored`, in this log's `resumed-from-outcome:`. Never write into the resumed log.

If the script reports git as unavailable, note that and proceed with session context only.

## Hygiene Sweep (deep and final modes)

Judge from the facts the script already gathered, before writing the log; resolve after it. Read `references/hygiene-sweep.md` for the check catalog, the proposal protocol and the auto actions.

1. **Remote** (`check1-remote`): ahead or behind, unpushed commits, remote branches, tags.
2. **Working tree** (`check2-worktree`): uncommitted changes, untracked files, stashes, worktrees.
3. **Release** (`check3-release`): un-released CHANGELOG content, and version fields vs the latest tag. Also run the repository's own validation scripts, chained into one shell command, and report their results; never fix them silently.
4. **Documentation drift** (`check4-doc-drift`): docs this session made stale, and skills changed with no version bump or `HISTORY.md` entry. When the project has a documentation map (`docs/internal/docs-map.md`, or the older `.claude/plab-ship.local.md`), run `python <skill-dir>/../../lib/docs-check.py --repo <project-root> --json` once, read-only. A finding in a document the session changed, or citing a file it changed, becomes one proposal; any other is one line in the section. Each of `map.problems` becomes one proposal. Exit 2 is a named gap, never clean.
5. **Log store** (`check5-log-store`): logs from closed months sitting unfiled. Silent when there is nothing to file.

**Proposals.** Each finding gets one concrete proposal, `H1`, `H2` and so on, and runs only when the maintainer approves its number. Unanswered and declined proposals stay in the log and in the continuation prompt.

**Auto actions.** Four actions run without asking, in this order: `git fetch --prune origin` (deep and final modes, when a dry run lists a stale ref), `git branch -d` on a branch whose upstream is gone, `git worktree prune`, and `organize-logs.py --apply` on a plan with no collisions. Record each as `auto: <rule>` with its command and output, and each pruned ref's SHA. Every other action asks. Their conditions are in `references/hygiene-sweep.md`; read them before running one.

In quick and blocked modes, run only check 2 and note the skips.

## Session Log Output

Write to `<store>/YYYY-MM-DD_HH-MM_<llm>_<brief-kebab-title>.md`. `<store>` is the path on the script's `store:` line: `_local/_session-logs/`, or the main checkout's in a linked worktree. `HH-MM` is the local time of this wrap, not the session's start. `<llm>` is the short name: `claude`, `codex`, `gpt`, `gemini`, `grok`, `mistral`. Example: `_local/_session-logs/2026-05-28_15-30_claude_deploy-ai-review.md`.

- Create the directory if it doesn't exist. All agents write to the same one.
- Logs are machine-local. `_local/` is gitignored, and logs are never committed.
- Do not hard-wrap prose. One paragraph is one line. Tables, code blocks and frontmatter keep their lines.
- Always write to the current path. If `_agent-context/session-log/` or `AGENTS/session-log/` holds logs, move nothing, and add this after writing:

> **Migration note:** This project has session logs at `<legacy path>`. New logs are written to `_local/_session-logs/`. `/plab-continue-session` reads both, so nothing is lost. To consolidate, move the old files into `_local/_session-logs/` (they leave version control; git history retains them).

### Frontmatter

Include all Tier 1 fields, and Tiers 2 and 3 when available. `references/frontmatter-schema.md` is the one list of fields. `date` and the file name's time are the script's `date` line, never `session-start`. Omit a field the script reports as null, except a Tier 1 field, which stays with the value `null`. Fill `decisions-count` by counting the drafted Decisions Made entries.

```yaml
---
date: # ISO 8601 datetime - from derive-log-facts.py
type: # always session-log
machine: # from derive-log-facts.py; which checkout wrote this log
repo: # from derive-log-facts.py
branch: # from derive-log-facts.py
summary: # max 120 chars, human-scannable
files-changed: # from derive-log-facts.py
commit-range: # from derive-log-facts.py; the base..HEAD short-SHA range it diffed
latest-tag: # from derive-log-facts.py; nearest reachable tag - distinct from the tags: topic-keyword field
session-type: # bugfix|feature|refactor|research|planning|review|docs|autonomous|exploration
model: # full model name, e.g. "claude opus 4.6"
model-settings: # key settings, e.g. "extended-thinking max"
agent: # claude-code|codex-cli|other
status: # completed|interrupted|blocked
decisions-count: # integer - agent counts the drafted Decisions Made section's own entries; check-log.py verifies the count mechanically
skills-used: # skills invoked this session, e.g. [plab-guide, plab-ai-review] - feeds usage telemetry
resumed-from: # written only by an in-session /plab-continue-session resume; never back-filled from memory. See references/frontmatter-schema.md.
resumed-from-outcome: # fulfilled|superseded|ignored, Evidence Gathering step 9; only with resumed-from, else omit both
session-id: # from derive-log-facts.py; omit when it reports null
session-start: # from derive-log-facts.py, ISO 8601 in UTC; omit when it reports null
carried-from: # the file name on the script's carry-forward: line; omit when its rule is none
---
```

### Body Sections

Copy the blocks for the mode from `references/session-log-template.md`. `references/body-sections.md` says what each section holds; read it before writing a deep or final log.

- **Final:** Summary, Work Completed, Decisions Made, Files Changed, Gitignored Outputs, Verification, Outstanding Issues, Hygiene Sweep, Waiting on You, Parked, What's Next, Continuation Prompt.
- **Deep:** the same, plus Evidence Index, Verification Detail, **Uncertainty Ledger** (sorted by blast radius, `(!)` on high-confidence, high-blast-radius rows, each row naming what would settle it) and **What You May Not Realize** (every item cites a source from this session, or is dropped). Write "Nothing material." or "Nothing surfaced." rather than omitting either.
- **Quick:** Summary, files changed, Waiting on You, Continuation Prompt.
- **Blocked:** Summary, blocker detail (what, who can unblock, impact), Waiting on You, Continuation Prompt.

**Waiting on You is required in every mode.** It holds only items blocked on the maintainer's decision or action, one bullet each: what is awaited, why it blocks, `(blocked since YYYY-MM-DD)` with the date it first blocked, and links to the relevant files. Optional items go in Parked, never here. Write "Nothing pending" when it is empty. Mirror the list inside the continuation prompt.

## Continuation Prompt

The single most important output. Must be:

- **Copy-paste ready** - wrapped in a fenced code block, no editing needed
- **Specific** - names exact files, branches, and next actions
- **Bounded** - one clear immediate action, then ordered secondary steps
- **Self-contained** - a cold-start session can resume without re-reading anything. "Continue where we left off" has failed

### Default verbosity

**The prompt is verbose in every mode.** "Verbose" means the task context paragraph, the current state summary, the immediate next action, the ordered secondary actions, the relevant file paths, and the branch name.

The only path to a lighter prompt is a **specific objection**, one short sentence recorded in the log, such as "Session was a trivial typo fix; no context to carry forward" or "User explicitly requested a one-line prompt." Without one, the verbose form is mandatory.

## Log Self-Check (one call, after writing)

```bash
python <skill-dir>/scripts/check-log.py <log-path> --repo-root <project-root> --mode <quick|final|deep|blocked>
```

Fix every finding and re-run until clean, and run it again after an amendment. Exit 0 clean, 1 findings, 2 broken; broken blocks exactly like findings. `references/log-self-check.md` explains each check and what counts as a path citation.

These are judgment calls no script can make, and stay the agent's own check:

- The continuation prompt is readable by a cold-start session with zero other context.
- Deep mode: the Uncertainty Ledger is sorted by blast radius descending, every row names what would settle it, and the `(!)` rows are marked.
- Deep mode: every What You May Not Realize item cites a source from this session. An item with no source is dropped, never softened into a hedge.

## Closing Summary

Every wrap tells the maintainer in the conversation what the session accomplished and what comes next. **Copy it from the log just written.** Do not re-derive anything and do not re-read the file. About fifteen lines, in this order:

1. **Accomplished.** Three to six bullets, each leading with the outcome, from Work Completed (Summary, in quick and blocked logs).
2. **Next, by priority.** The first three to five items of What's Next, numbered in the log's order. Mark an item that waits on the maintainer with "(you)", and name the single unlocking decision when the log does. Quick and blocked logs use the continuation prompt's actions; a blocked wrap leads with the blocker and who can unblock it.
3. **Waiting on you.** One line: the number of items and the date of the oldest `blocked since`, or "Nothing pending."
4. **Log.** The log's path.

Proposals and the answer line follow in the same message, so the answer line stays last.

## Surrounding Document Updates

Before writing the log, check whether changes warrant updates to these. `references/doc-update-rules.md` has the rules.

- **README.md** - only if user-facing capabilities changed
- **CHANGELOG.md** - only if release-worthy (new feature, visible bugfix, breaking change)
- **Active plans** - only if sequence, scope, or assumptions changed
- **Decision records** - if an architectural decision was made this session, propose capturing it as an ADR (MADR, `docs/internal/decisions/` where the repo uses them)
- **Agent memory** - if durable facts or decisions emerged that outlive this session, confirm they are recorded in persistent memory rather than only in the log

Each intended edit is one proposal in the hygiene batch, naming the file and the change. If nothing warrants an update, move on without commenting.

## Constraints

- Never start a wrap the user did not ask for
- Never embed full transcripts - reference the transcript path only
- Never commit, push, or modify anything beyond the session log until the maintainer approves that proposal by its number. The only exceptions are the four auto actions
- Never ask a hygiene question before the log is written
- Never end a wrap without the Closing Summary in the conversation
- Summary must be ≤ 120 characters (for index display)
- The session log must be self-contained - readable without the original session
- Never produce an empty or generic continuation prompt
