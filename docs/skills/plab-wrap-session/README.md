# plab-wrap-session

**Version:** 1.12.0
**Source:** [`skills/plab-wrap-session/`](../../../skills/plab-wrap-session/)

Document and close agentic coding sessions with structured session logs. Deep mode is the default: a full log with evidence index, a verbose copy-paste-ready continuation prompt, a hygiene sweep (remote divergence, release state, doc drift, working-tree reconciliation) whose numbered proposals are asked in one batch after the log is written, and a mandatory Waiting on You section listing everything blocked on the maintainer, with links.

---

## Getting Started

### Quick Start

Install the plugin first (see Installation below), and add `_local/` to the repository's `.gitignore`, because the log is a local note and should never be committed. Then, at the end of any coding session:

```
/plab-wrap-session
```

The skill gathers evidence (git status, decisions, files changed), selects a mode, and writes a structured session log to `_local/_session-logs/` with a continuation prompt you can paste into the next session. It then tells you in the chat what the session accomplished, what comes next in priority order, and where the log is (see the closing summary under Output Shape).

### Where Logs Go

```
_local/_session-logs/YYYY-MM-DD_HH-MM_<llm>_<brief-kebab-title>.md
```

All agents write to the same centralized directory. The LLM short name in the filename identifies who did the work. The skill creates the directory if it doesn't exist.

`HH-MM` is the local time the wrap ran, not the time the session started. A session left idle for days and wrapped on Monday is named for Monday, so the newest handoff always sorts first; the log records when the session began in `session-start:`.

In a linked git worktree, the log goes to the **main checkout's** `_local/_session-logs/`, so it survives the worktree's removal and the next resume finds it.

Once a month closes, `--organize` files its logs into a `YYYY-MM/` subfolder. New logs are always written flat at the top level, so the path above never changes.

### Parallel and long-idle sessions

Each log records which session wrote it (`session-id:`) and when that session began (`session-start:`), both read from the Claude Code transcript. The wrap carries Waiting on You and Parked items from the log you resumed from, or else from the newest log, and records which in `carried-from:`. When the session began with `/plab-continue-session`, the wrap passes the resumed log's name to `derive-log-facts.py` as `--resumed-from`; a name the script cannot find falls back to the newest log, and the digest says `resumed-from-not-found` so the fallback is visible. The same resume also adds `resumed-from-outcome:`, which records whether the resumed plan survived (see YAML Frontmatter below). When another session wrote a log while this one was running, the wrap names that log in its Summary as parallel work and never proposes archiving it, and `/plab-continue-session` still offers that session's handoff. Codex logs have no transcript lookup, so they omit the session fields and behave as before.

A parallel log appears in the Summary as one sentence naming it by file name, for example: "While this session ran, another session wrote `2026-11-11_15-20_claude_readme-list-layout-shipped.md`; its Waiting on You items were carried into this log." The second clause appears only when that parallel log was also the carry-forward source.

**Which store did it use?** The digest from `derive-log-facts.py` prints a `store:` line with the path and how it was found: `checkout` for this checkout's own `_local/_session-logs/`, `main-checkout` from a linked worktree, or `checkout-fallback` with a reason when the main checkout could not be located. When the main checkout has no `_local/_session-logs/` yet, the wrap creates it there.

**If it fails.** Both session skills load their shared rules from the plugin's `lib/session-logs.py`. If that file is missing, `derive-log-facts.py` stops with exit code 2 and names the path it looked for, and `check-log.py` reports its checks as `broken` rather than clean; the plugin install is incomplete, so update or reinstall the plugin and restart the harness. A missing `session-id` with the reason `no-session-id` means the transcript could not be read, which is normal under Codex; the wrap still writes a valid log without the session fields.

**If the self-check reports the log's times.** Since 1.11.1, `check-log.py`'s session-fields check reports `date ... is not later than session-start ...`, or `the file name's time ... is earlier than carried-from's ...`. Both mean the session's start time was written where the wrap's time belongs. To repair the log, take the time from the `date:` line of `derive-log-facts.py`'s output, put it in the log's `date:` field, and rename the file so its `YYYY-MM-DD_HH-MM` matches; then run `check-log.py` again. Each rule is skipped when a value it needs is missing, so a log with no `session-start`, as under Codex, or with no `carried-from`, as in a repository's first log, is never reported by it.

### Installation

Install via the prisant-labs marketplace:

```bash
/plugin marketplace add prisant-labs/agent-plugins
/plugin install prisant-powertools@prisant-labs
```

---

## When to Use

- End of any coding session (the most common trigger)
- Switching tasks or contexts mid-work
- When you're blocked and need to capture the blocker for the next session
- When you say "wrap up", "end of session", "session log", or "close out"

## When NOT to Use

- Mid-session status checks (just ask "what have we done so far?")
- Documenting design decisions (use ADRs or decision logs)
- Writing project documentation (use docs/ directly)

---

## Four Modes

**Deep is the default.** Every wrap is deep unless the agent records a specific objection in the log justifying a lighter mode (the same comply-or-explain contract that governs continuation-prompt verbosity). You can always override in either direction.

### Quick

**When:** Downgrade with stated objection: short session (< 30 min), few files, trivial fix.

**Output:** Frontmatter + summary + files changed + Waiting on You + continuation prompt (verbose by default; agent may emit a lighter prompt only with a stated objection). No detailed body sections.

### Final

**When:** Downgrade with stated objection: mid-length, low-risk session with nothing autonomous.

**Output:** Full structured log with all sections:

| Section | Content |
|---------|---------|
| **Summary** | 2-4 sentences - what happened and why it matters |
| **Work Completed** | Bulleted accomplishments |
| **Decisions Made** | Each decision with rationale (scaled to significance) |
| **Files Changed** | From git, grouped by purpose |
| **Verification** | What was tested, assumed, or skipped |
| **Outstanding Issues** | Blockers, risks, unfinished work |
| **Hygiene Sweep** | Sweep findings: state found, auto actions, and each numbered proposal with its status |
| **Waiting on You** | Everything blocked on the maintainer, with reasons and file links; "Nothing pending." when empty |
| **What's Next** | Ordered list, most important first; names the single unlocking decision when one exists |
| **Continuation Prompt** | Copy-paste-ready for next session; carries the Waiting on You list |

### Deep (Default)

**When:** Every session, unless a downgrade objection is recorded.

**Output:** Full log + evidence index + detailed verification table. Everything in Final mode, plus forensic-level detail.

Before writing, deep and final modes run the **pre-wrap hygiene sweep** ([`references/hygiene-sweep.md`](../../../skills/plab-wrap-session/references/hygiene-sweep.md)). As of 1.8.0, one call to `scripts/derive-log-facts.py --fetch` returns the detection results for all five checks in a single pass: git fetch and remote comparison (catches parallel work from another checkout), working-tree and worktree state, release hygiene (pending CHANGELOG content, version-vs-tag consistency), documentation drift, and the session-log store. The repo's own validation scripts, when it has any, are still run as a separate step, chained into one shell command so their combined output is read in one call rather than one call per script, and reported, since the script has no way to know what those scripts are. Each finding becomes one numbered proposal. As of 1.9.0 the log is written first; then every proposal is asked in one message, answered in one line such as `H1 y, H2 n`, and the log is amended with the answers and checked again. Three local, reversible actions (deleting a merged branch whose upstream is gone, pruning stale worktree records, filing old logs) run without asking and are recorded. Declined and unanswered proposals stay in the log and the continuation prompt.

### Blocked

**When:** Session ended by an unresolved blocker.

**Output:** Frontmatter + summary + blocker details + continuation prompt. Focuses on capturing the blocker clearly so the next session can resolve it.

---

## Organizing the log store (`--organize`)

A flat session-log directory grows without bound. At roughly four logs a week it passes a hundred files inside a year, and browsing it by hand stops being pleasant.

```
/plab-wrap-session --organize
```

This runs **instead of** a wrap. No session log is written, no hygiene sweep runs. It files logs from closed months into `YYYY-MM/` subfolders:

```
_local/_session-logs/
  2026-05/
    2026-05-19_14-30_claude_skill-audit.md
  2026-06/
    2026-06-02_11-15_codex_guide-pdf-toolchain.md
    2026-06-30_09-40_claude_capture-lite-hook.md
  2026-07-21_16-05_claude_release-v011.md          <- hot, previous month
  2026-08-18_13-44_claude_marketplace-ssh-to-https-fix.md   <- hot, current month
  _capture/                                        <- never touched
```

**The current month and the previous month are never filed.** Recent logs stay flat, which is where resume reads them first. On 2026-08-18 that means 2026-08 and 2026-07 stay put, and 2026-06 and older get filed.

**`--organize` asks before it moves anything.** Run by name, the skill runs the organizer in dry run, shows you exactly which files would move where, and asks once. Declining changes nothing.

**Resume is unaffected.** `/plab-continue-session` 1.3.0+ reads the flat store and the month folders as one pooled set, sorted by filename, so an archived log and a hot log order correctly against each other. Filenames never change when a log is filed.

**You do not have to remember this exists.** Deep and final wraps run hygiene Check 5. As of 1.9.0, when its plan has no collisions, the wrap files the logs without asking, as one of its four auto actions, and records it in the log:

> auto: log-store. `organize-logs.py _local/_session-logs --apply` -> 14 logs from 3 closed months (2026-05, 2026-06, 2026-07) filed into month folders.

### Guarantees

| Situation | Behavior |
|---|---|
| Current or previous month | Never filed |
| Target filename already exists | Skipped and reported, nothing overwritten |
| File that is not a session log | Left in place and reported |
| Subdirectory other than `YYYY-MM` | Never entered |
| Legacy log directories | Never touched |
| Anything | Never deleted; moves only |

Run it twice and the second run does nothing. A full worked example with real command output: [`skills/plab-wrap-session/examples/organize-logs-walkthrough.md`](../../../skills/plab-wrap-session/examples/organize-logs-walkthrough.md).

---

## Output Shape

The skill writes one session log and then sends one closing summary in the conversation.

The closing summary (since 1.11.0) is about fifteen lines copied from the log just written: what the session accomplished, the next three to five steps in priority order with the ones waiting on you marked "(you)", a one-line count of items waiting on you, and the log's path. Every mode sends it. Quick and blocked logs have no Work Completed or What's Next section, so their summary takes what was accomplished from the log's Summary and the next steps from the continuation prompt; a blocked wrap's next steps lead with the blocker and who can unblock it. `--organize` sends no summary, because it writes no log.

When the hygiene sweep (deep and final modes) has numbered proposals, they follow the summary in the same message, and the message ends with the line telling you how to answer them, such as `H1 y, H2 n` or `ok`. The summary describes the log as first written. After you answer, the wrap amends the log with each proposal's outcome, and its last message reports those outcomes and restates the next steps only if an approved proposal changed them.

If the wrap ends without a summary in the chat, the log is still the complete record: open the path it wrote, or ask for the summary, and it will be copied from that log.

The log goes to `_local/_session-logs/YYYY-MM-DD_HH-MM_<llm>_<brief-kebab-title>.md`. Section depth scales to the selected mode (quick / final / deep / blocked). A Final-mode log has YAML frontmatter (see [YAML Frontmatter](#yaml-frontmatter) below), then these sections in order: Summary, Work Completed, Decisions Made, Files Changed, Gitignored Outputs, Verification, Outstanding Issues, Hygiene Sweep, Waiting on You, What's Next, and Continuation Prompt. What each section must contain is defined once, in [`SKILL.md`](../../../skills/plab-wrap-session/SKILL.md), under Body Sections (Final Mode); the Final table under [Four Modes](#four-modes) above gives a one-line summary of each.

Quick mode trims to summary + files + waiting-on + continuation prompt; blocked mode swaps in a `## Blocker` (what / who can unblock / impact); deep mode adds an `## Evidence Index` and a `## Verification Detail` table. Per-mode skeletons live in [`references/session-log-template.md`](../../../skills/plab-wrap-session/references/session-log-template.md).

---

## Examples

### Example 1: Quick Wrap After a Bug Fix

```
/plab-wrap-session
```

**Output:** (~30 lines)

Filename: `_local/_session-logs/2026-04-08_16-45_claude_fix-null-pointer.md`

```yaml
---
date: 2026-04-08T16:45:00-07:00
type: session-log
machine: dev-laptop
repo: my-project
branch: fix/null-check
summary: "Fix null pointer in user lookup when email is missing"
files-changed:
  - src/users/lookup.ts
commit-range: 3f2a1bc..9d8e7f6
latest-tag: v2.3.0
session-type: bugfix
model: claude opus 4.6
model-settings: extended-thinking max
status: completed
---
```

Summary, one file changed, continuation prompt: "The fix is committed but not pushed. Push and verify in staging."

### Example 2: Final Wrap After Feature Work

```
/plab-wrap-session
```

**Output:** (~80 lines) Full log with 6 files changed across 3 commits, 2 decisions documented, verification checklist (tests passing, linting clean, manual QA not done), and a specific continuation prompt naming the next file to implement.

### Example 3: Blocked Wrap

```
/plab-wrap-session
```

**Output:** (~40 lines) Captures the blocker ("CI fails on node 18 - the sharp dependency requires node 20, but the CI image is pinned to 18"), what was tried, and a continuation prompt focused on resolving the blocker.

---

## The Continuation Prompt

This is the single most important output. Requirements:

- **Copy-paste ready** - wrapped in a fenced code block
- **Specific** - names exact files, branches, and next actions
- **Bounded** - one clear immediate action, then ordered secondary steps
- **Self-contained** - readable without the original session

A continuation prompt that says "continue where we left off" has **failed**. It must include enough context for a cold-start session.

### Verbose by default (v1.1.0)

The continuation prompt defaults to the verbose / deep form **in every mode**, including quick. The only path to a lighter prompt is for the agent to state a specific objection in the session log (e.g., "trivial typo fix; no context to carry forward"). This is a comply-or-explain rule: produce the verbose form, or produce a lighter form with the explicit reason recorded.

### Good Example

```
Continue work on acme-service (~/code/acme-service).

Last session deployed the ai-review skill v1.0.0 and pushed to origin.

Current state:
- 4 deployed skills (plab-guide, plab-strategy-brief, plab-wrap-session, plab-ai-review)
- Retry-policy plan doc written with 9 open decisions

Immediate next action:
1. Resolve the retry-policy decisions (D1-D9 in plan_v1_retry-policy.md)
2. Build the retry middleware from the resolved plan
```

### Bad Example

```
Continue where we left off on the project.
```

---

## YAML Frontmatter

Every log carries YAML frontmatter in three tiers: Tier 1 in every log, Tier 2 and Tier 3 when the data exists. The field list, what each field means, and which fields `derive-log-facts.py` fills in are in [`references/frontmatter-schema.md`](../../../skills/plab-wrap-session/references/frontmatter-schema.md), the one list of fields. It is deliberately not repeated here: the table this section carried until 1.12.0 had fallen seven fields behind. `check-log.py` fails a log that is missing a Tier 1 field, and since 1.12.0 a test in CI fails when the template, `SKILL.md` or either skill's scripts disagree with the schema.

`decisions-count` is filled in by the agent once the Decisions Made section is drafted, then checked mechanically by `check-log.py` before the wrap is done, rather than shipping as an uncorrected model estimate.

**Did the resumed plan survive?** Since 1.12.0, a session that began with `/plab-continue-session` records one more field, `resumed-from-outcome`, beside `resumed-from`. Its value is `fulfilled` when the resumed log's next action was done, `superseded` when circumstances changed and the plan was rightly dropped, or `ignored` when the session went its own way without engaging it. A session with no resume writes neither field. The wrapping agent chooses the value from the evidence it already gathers for the log, such as the commits and the work list, and commits to the closest of the three: there is no fourth value for a mixed outcome. You do not run anything to get it. That is all it is: one line per log, with no dashboard or digest behind it, and no skill reads it yet. A run of `ignored` values across logs is the signal that the handoffs are not being used.

A resumed log's frontmatter carries the pair like this:

```yaml
resumed-from: 2026-11-25_21-36_claude_listing-date-v0151-release.md
resumed-from-outcome: fulfilled
```

When the Log Self-Check's `session-fields` gate reports a finding such as `resumed-from is set, so resumed-from-outcome must be one of fulfilled, superseded, ignored; it is missing`, the log carries one of the two fields without the other, or a value outside the three. Add the missing field, or remove the stray one if the session did not begin with `/plab-continue-session`, then run `check-log.py` on the log again.

### Session Types

`bugfix` | `feature` | `refactor` | `research` | `planning` | `review` | `docs` | `autonomous` | `exploration`

---

## Surrounding Document Updates

Before writing the log, the skill checks whether changes warrant updates to README, CHANGELOG, or active plans, and adds each intended edit to the hygiene batch. Rules:

- **README:** Only when user-facing capabilities changed
- **CHANGELOG:** Only when release-worthy (new feature, visible bugfix, breaking change)
- **Plans:** Only when sequence, scope, or assumptions changed

**Never edits a surrounding document** until its numbered proposal is approved.

---

## Reference Files

| File | Purpose | When to Read |
|------|---------|-------------|
| `references/frontmatter-schema.md` | The one list of log fields, in three tiers | When customizing frontmatter or building tooling |
| `references/session-log-template.md` | Output skeletons for all 4 modes | When examining exact output structure per mode |
| `references/hygiene-sweep.md` | The five checks, their commands, the numbered-batch protocol, and the four auto actions | When understanding what the sweep inspects and proposes |
| `references/doc-update-rules.md` | When/how to update README, CHANGELOG, plans, and ADRs | When understanding the surrounding document update rules |
| `scripts/derive-log-facts.py` | One call gathers the frontmatter facts, the session id and start, the store, the carry-forward log and any concurrent logs, the Waiting on You carry-forward, and the detection results of all five hygiene checks. The session-log rules come from the plugin's shared `lib/session-logs.py` | Run once per wrap, before drafting the log |
| `scripts/check-log.py` | Log Self-Check: one call runs the decisions-count, summary-length, Tier 1, session-fields, Waiting on You, and deep-mode-section checks, plus the two detector scripts below. Since 1.11.1 the session-fields check also fails a log stamped with its session's start time instead of the wrap's | After writing the log |
| `scripts/dash-check.py` | No em-dash or en-dash in the drafted log, detector-backed and canary-proven; called by `check-log.py` | After writing |
| `scripts/path-citation-check.py` | Path citations in the drafted log resolve, detector-backed and canary-proven; called by `check-log.py` | After writing |
| `scripts/organize-logs.py` | Files logs from closed months into `YYYY-MM/` folders; dry run by default | Run by `--organize` and by hygiene Check 5 |
| `examples/organize-logs-walkthrough.md` | A worked `--organize` run with real captured output | When you want to see exactly what filing does before running it |

---

## Skill Files

```
skills/plab-wrap-session/
├── SKILL.md                        # Core instructions
├── HISTORY.md                      # Per-version change record
├── references/
│   ├── frontmatter-schema.md       # the one list of log fields (3 tiers)
│   ├── session-log-template.md     # Output templates for all 4 modes
│   ├── hygiene-sweep.md            # The 5 checks, the numbered batch, and the auto actions
│   └── doc-update-rules.md         # README/CHANGELOG/plan/ADR update rules
├── scripts/
│   ├── check-log.py                # Log Self-Check: one call for every mechanical gate
│   ├── dash-check.py               # No em-dash or en-dash, canary-proven; called by check-log.py
│   ├── derive-log-facts.py         # One call: frontmatter facts, session, carry-forward, all 5 hygiene checks
│   ├── organize-logs.py            # Files logs into YYYY-MM/ folders (--organize, Check 5)
│   ├── path-citation-check.py      # Path citations resolve, canary-proven; called by check-log.py
│   ├── test-check-log.py           # Fixture checks for check-log.py
│   ├── test-derive-log-facts.py    # Fixture checks for derive-log-facts.py
│   └── test-organize-logs.py       # 34 fixture checks for the organizer
└── examples/
    └── organize-logs-walkthrough.md  # Worked --organize run with real output
```

---

## Constraints

- Never embeds full transcripts (references the transcript path only)
- Never conflates "completed" with "verified"
- Never auto-commits or pushes; only four local, reversible actions run without asking
- Never asks a hygiene question before the log is written
- Never updates surrounding docs until their proposal is approved
- Summary must be 120 characters or less
- Session log must be self-contained

---

## Tips

- **The continuation prompt is worth the entire skill.** If wrap-session did nothing else, a good continuation prompt would justify its existence.
- **Quick mode is fine for most sessions.** Don't over-document trivial work. A typo fix needs a quick wrap, not a deep forensic record.
- **Verification honesty matters.** "Tests not run" is more useful than silence. Future-you needs to know what was assumed.
- **Let git be the source of truth for files.** The skill runs git commands to ground file changes in reality rather than relying on session memory.
- **Use blocked mode proactively.** When you hit a wall, wrap immediately while the blocker is fresh. Don't try to push through and then forget the details.

---

## Improvement Ideas

- Automatic session duration tracking (start/end timestamps)
- Session log search/index tool across all session logs
- Session chains - link parent/child sessions for multi-session work
- Template customization per project (some projects need different sections)
- Integration with GitHub Issues (auto-link session work to open issues)
- Aggregation view - weekly/monthly summary across all session logs
