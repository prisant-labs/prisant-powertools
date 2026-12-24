# plab-resolve-open-items reference

Arguments, answer grammar, write-back rules, output, scripts and limits of the skill. To use it, see [the guide](README.md). For real output, see the [examples](examples.md).

## Synopsis

```text
/plab-resolve-open-items [--backlog | <document>]
```

| Argument | Default | Effect |
|---|---|---|
| None | Off | Walks what this conversation left open, and the "Open Questions / Decisions" section of each document this session read or wrote before you asked |
| `<document>` | Off | Walks that document's section alone. The conversation is not a source |
| `--backlog` | Off | Sweeps every spec, plan and the newest session log, and walks at most ten items |

The skill can start from "walk me through the pending questions and decisions", "resolve open items", "what do you need me to decide" or "decision sitting". It does not start from a request to walk through code or a file, from a single decision question, or from a status question. It is not manual-only.

## Items

| Series | What it is | Its answer |
|---|---|---|
| **D** | A decision between two to four lettered options (`A` to `D`), with one recommendation and a stated confidence | An option letter, a deferral or a cancellation |
| **Q** | A question only you can answer. It states the default the walk assumes if you skip it | Free text |
| **T** | A task only you can do | `done`, `later` or `drop` |

Approving an outward action, such as a merge, is a D with two options. A clarification the agent needs is a Q. Walk ids are local to the walk, numbered in presentation order within each series, and an item keeps its id in every round. D items come first, then Q, then T. Within a series, items are grouped by home document.

### Sources

| Source | Gathered |
|---|---|
| This conversation | A question that got no answer, a choice nobody ruled on, a choice that needs you, or a task only you can do. A question the agent can answer by reading a file is not an item. Text injected by a hook or a memory file is not conversation |
| A document the session read or wrote before you asked | The items of its "Open Questions / Decisions" section whose status is `Open` or `Needs info`. An unfamiliar status, such as `Proposed`, is presented as open, with the status named |
| A named document | Its section alone. With no section in the decisions format, the skill offers to walk the items anyway, with every answer in the walk record only |

The heading may be `## Open Questions / Decisions`, with a numbered prefix such as `## 7.`, and with `&` or `and` in place of the slash. No other wording counts. Gathering never searches: the skill does not list a folder, open a file or read a memory file to find items.

An item that appears in several documents is shown once, under its **home**: the tracked document closest to the work, so a spec or plan wins over a release plan or README, and a tracked document wins over an untracked one. When two tracked documents tie, the skill asks which is the home, as a Q. Every other copy receives a pointer.

### How an item is shown

```text
### D1: <handle> (from <home document>, <its own id>)

<What this decides and why it matters now.>

- **Option A:** <the option, with its main trade-off>
- **Option B:** <the option, with its main trade-off>

**Recommendation:** A. <Why.> Confidence: <high | medium | low>.
```

A Q reads `### Q1: <handle> (no source document)`, then the question and `**Default if skipped:**`. A T reads `### T1: <handle> (no source document)`, then the task and "Answer `done`, `later` or `drop`." An item from the conversation says "no source document". The walk never invents one. Every id carries a short handle. When a D decides a format or a wording, it shows the before and after of the text it changes. The presentation ends with one line that tells you how to answer.

## The answer line

The reply is read in two passes. The grammar decides which text belongs to which item and whether it starts with a choice. The agent then interprets what is left.

| Part | Rule |
|---|---|
| Splitting | An id is `Q`, `D` or `T` and a number, in either case, followed by a space, colon, period or comma. All text up to the next id belongs to it. An id the walk did not present applies nothing |
| D choice | A single letter `A` to `D` as the first word. A letter the item did not offer is not a choice |
| Q answer | All text after the id, minus a leading colon, kept verbatim |
| T answer | The first word: `done`, `later` or `drop` |
| Acceptance | `ok`, `accept all`, `yes to all`, `go with your recommendations` or `accept the rest` accepts every item not otherwise answered, at its recommendation or default. "Go with your recommendation" inside one item's text accepts that item only |

| You write | It means |
|---|---|
| `D1 A` | D1 is decided as option A |
| `D1 A, but I'm not sure`, `D1 A i guess` | D1 is provisional as option A, and your words are kept |
| `D1 A. Why not B?` | D1 is decided as A, and the skill answers your question in the same reply. A choice beside a question stands |
| `D1: expand this`, `D1: I don't understand this` | D1 is unanswered this round, and comes back with more context, or with the concrete text it changes |
| `D1: Why not use X?` | A proposal with no choice. D1 comes back with X as an option |
| `D3 later`, `defer D3 until the layout work` | D3 is deferred, with the revisit time if you gave one |
| `drop D3`, `D3 is no longer relevant` | D3 is canceled |
| `Q1: the NAS` | Q1 is answered "the NAS" |
| `T1 done`, `T1 later`, `T1 drop` | The task's state |
| An item left out | See below |

| Series | States |
|---|---|
| D | `decided`, `provisional`, `deferred`, `canceled`, `unanswered` |
| Q | `decided`, `provisional`, `assumed` |
| T | `done`, `later`, `drop`, `open` |

Silence is an answer, and never acceptance. An omitted D is `unanswered`, and its document is not written. An omitted Q is `assumed` on its default, marked assumed and not decided, and its document is not written. An omitted T stays `open`. An item omitted in one round can be answered in any later round, and its `Round` is the round it was answered in. An item that was re-presented and omitted again is named once more in the closing report, and is not re-presented a third time. Explicit acceptance makes each item it covers `decided`, and a Q's default is then recorded as decided.

## Write-back

Answers are applied in the same pass that reads them, without asking.

| Item | Written to |
|---|---|
| A sourced D or Q that is `decided`, `provisional`, `deferred` or `canceled` | Its home's three surfaces |
| Every other copy of it | A pointer to the home |
| An `unanswered` D, an `assumed` Q, any T, and any item with no source | The walk record only |

### The three surfaces

1. **The summary-table row.** `Resolution` gets a short outcome, such as `Option A`. `Status` and `Updated` (`YYYY-MM-DD`) change.
2. **The heading's trailing status.** `### D3: <Title> (Open)` becomes `### D3: <Title> (Decided)`.
3. **The maintainer block.** The pending block becomes `Maintainer decision: <Status> <date> by <handle>`, with `Status`, `Choice`, `Reasoning`, `Follow-up` and `Decided by / date`.

The seven statuses are `Open`, `Needs info`, `Decided`, `Provisional`, `Deferred`, `Canceled` and `Superseded`, as defined in [`decisions-section.md`](../../../references/decisions-section.md). A walk writes four of them: `Decided`, `Provisional`, `Deferred` and `Canceled`. A `provisional` answer quotes your words of doubt in `Reasoning`, and the choice stays in force. Every `Decided` or `Provisional` block carries a `Follow-up` that names the next action and where it is tracked, or says `None needed.`

An item's Summary, Context, Desired outcome, Options, Recommendation, Confidence and default text are never edited. The skill chooses one handle before the first write, from the first filled maintainer block in the documents it gathered, in the order the session touched them, and otherwise from `git config user.name`. The walk record names the source.

### Pointers

A copy of an item outside its home gets, on its own three surfaces: `Resolution` reads `See <home path> <id>`, `Status` and the heading mirror the home's, and the block's `Choice` reads `Recorded in <home path> <id>`, with `Reasoning` set to `Answered in the home document.` and no `Follow-up`. Mirroring the status stops a later walk from asking again.

### The branch guard

A document whose working tree is on another branch is never written. The skill prints the full edit, under a line naming the branch. A document in another repository, or in none, needs your yes first.

### What asks first

Only these: deleting, pushing, merging or tagging, posting outside the repository, and editing outside it. Nothing else is asked before your answers are written. Afterwards, the skill may offer once to write a decision record.

### Offers

For a decided item that meets the architectural bar of [`decisions-section.md`](../../../references/decisions-section.md), the skill offers once to write a decision record, and writes nothing unless you accept. A GitHub issue is printed as a `gh issue create` command and a body file beside the walk record, and the skill never runs the command. Tracked files the skill writes cite no `_local/` path and no path outside the repository.

## The walk record

| Property | Value |
|---|---|
| Path | A folder the repository's `AGENTS.md` or `CLAUDE.md` names for decision records, else `_local/decisions/YYYY-MM-DD_walk_<slug>.md`. A second file the same day ends in `-2` |
| When | Every walk that had items. An empty walk writes none |
| Frontmatter | `type: walk-record`, `date`, `repo`, `rounds`, `handle`, `handle-source`, and `backlog-file` for a `--backlog` walk |
| Items table | Under `## Items, answers, and where each landed`, one row for each item, with the columns `Walk ID`, `Home`, `Answer`, `State`, `Round`, `Follow-up` and `Landed` |
| Rounds | One `## Round N` section for each round, with your reply quoted. A closing `## What the walk taught` section is optional |

`Landed` is one of `<path> (three surfaces)`, `<path> (pointer)` after the home's entry, `walk record only`, `not written` with an optional reason, or `reported as text: branch <name>`. `_local/` should be gitignored. If it is not, the closing report says so.

## The backlog sweep

`--backlog` runs `gather-backlog.py` once. It reads two sources: the decisions section of every git-tracked Markdown file whose frontmatter `type` is `spec`, `implementation-plan` or `release-plan`, and the Waiting on You section of the newest session log. Only a status of `Open`, `Needs info` or the old `Proposed` is pending.

| Tier | Holds |
|---|---|
| Ready | A D or Q whose recommendation is small and blocks nothing, so a one-line answer settles it |
| Moot | An item whose premise later work removed, with the checkable fact named. For a decisions item, its home document's `status` is `fulfilled` or `superseded`. For a Waiting on You item, its action is already done |
| Judgment | Everything else |

An item takes the first tier that fits, in that order. A walk shows at most ten items: ready, then moot, then judgment, oldest first within a tier, and an unknown age last. The opening report says how many the snapshot holds and how many are shown. A moot item is a D with two options, **A** cancel it and **B** keep it open. A Waiting on You item is a T, or a D when its bullet names options, and its answer goes in the walk record only, because the session log is never written.

The sweep writes one snapshot, `_local/decisions/YYYY-MM-DD_HH-MM_backlog.md`, with the three tiers as tables (a tier with no items says `None.`). It is written once and never edited. With nothing to gather, the skill says so in one sentence and writes nothing.

## Files it reads and writes

| File | Purpose | When it is missing |
|---|---|---|
| The documents of the walk | The items | Nothing to walk |
| `references/decisions-section.md`, at the plugin root | The format and the seven statuses | The skill cannot write back |
| The newest session log | `--backlog` only: Waiting on You | That source adds nothing |
| `_local/decisions/` | The walk record and the snapshot | Created |

It writes the home documents, the walk record, the snapshot, and, on request, an issue body file. It never writes a session log.

## Scripts

Both are in the skill's `scripts/` folder. Run them with the skill's own folder, wherever the plugin is installed. Exit 2 never means clean.

| Script | Does | Exit 0 | Exit 1 | Exit 2 |
|---|---|---|---|---|
| `walk-check.py record <record>` | Checks a walk record against eight rules: frontmatter, the seven columns, ids, homes, states, follow-ups, landing, and rounds | Clean | A rule is broken, and is named | A file is missing or unreadable, or the checker could not prove itself |
| `walk-check.py writeback <before> <after>` | Compares a document before and after, against five rules: only the three surfaces changed, and they agree | Clean | Something else changed | As above, or the pair has no decisions section |
| `gather-backlog.py` | Gathers every pending item in one call, and writes nothing | The sweep finished, with items or none | Not used | A source could not be read. Nothing is printed to the list, and the source is named |

| Script | Option | Effect |
|---|---|---|
| `gather-backlog.py` | `--repo <root>` | The repository. The default is the current folder |
| | `--json` | Prints the items as a JSON array. Without it, one line gives the count |
| | `--today <YYYY-MM-DD>` | Overrides today's date, for testing |
| | `--answered-since <YYYY-MM-DD>` | Also returns answered items updated on or after the date, and items whose status is outside the vocabulary. Each item then carries a `kind`. The status skill uses it. Without it the output is as before |

Each `walk-check.py` run proves its own rules against planted faults first. CI runs both modes on the committed sample in `skills/plab-resolve-open-items/examples/sample-walk/`. `gather-backlog.py` reuses the heading rule of `walk-check.py`, so a section the sweep gathers from is a section the checker can verify.

## Limits

- It does not file GitHub issues, place items on a project board, gather across repositories or publish a page.
- It does not decide for you. A reply that makes no choice is never recorded as one.
- It cannot find an item that is in no document the session touched, in no conversation and, for `--backlog`, in no tracked spec or plan with the right frontmatter.
- A document whose section is not in the decisions format gets no write-back.
- The checkers prove the shape of an edit, not that your answer was right.
