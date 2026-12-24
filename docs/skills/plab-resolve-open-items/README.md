# plab-resolve-open-items

**Version:** 1.2.0
**Source:** [`skills/plab-resolve-open-items/`](../../../skills/plab-resolve-open-items/)

Settle everything a session left open in one sitting. The skill shows each open question, decision and task, takes your answers in a single line, and writes each answer into the document the question came from. It also keeps a local record of the walk, so the conversation that produced an answer can be found again. Every option, rule and script is in the [reference](reference.md), and real output is in the [examples](examples.md).

An item is one of three kinds. A **Q** is a question that only you can answer. A **D** is a decision between lettered options, with a recommendation. A **T** is a task that only you can do.

## Quick start

If you do not have the plugin yet, [install it](../../../README.md#-quick-start) first.

1. Ask for a walk, in your own words or by name:

   ```text
   Walk me through the pending questions, decisions, and needed clarifications.
   ```

   ```text
   /plab-resolve-open-items
   ```

2. Read the items. Decisions come first, then questions, then tasks. Each decision has options and a recommendation, and each question says what the walk assumes if you skip it.
3. Answer in one line:

   ```text
   D1 A, D2 B, Q1: the NAS, T1 later
   ```

   `ok` accepts every recommendation and default. Silence accepts nothing.
4. Read the report. It says what was written where, what is still open, and where the walk record is.

To settle one document only, give its path. To sweep the whole repository and not just this session, add `--backlog`:

```text
/plab-resolve-open-items docs/specs/sync.md
/plab-resolve-open-items --backlog
```

The sweep reads the specs, the plans and the newest session log's Waiting on You list. It walks at most ten items and keeps the rest in a dated snapshot. Items that are ready to decide come first, and the oldest of those lead.

## When to use it

- A session raised several questions or decisions, and you want to settle them together.
- You say "walk me through the pending questions and decisions", "resolve open items", "what do you need me to decide" or "decision sitting".
- You want one document's open items settled, such as a spec's "Open Questions / Decisions" section.

## When to use something else

| You want | Use |
|---|---|
| An explanation of code, such as "walk me through `bundle-check.py`" | Ask for the explanation. It is not a walk |
| One recommendation on a single choice | Ask the question. You get a direct answer |
| To know where things stand, or what is next | Ask in the chat. If items are open, the answer says so and offers a walk |
| To start from the last session's log | [`/plab-continue-session`](../plab-continue-session/README.md) |
| To close a session and record what it left open | [`/plab-wrap-session`](../plab-wrap-session/README.md) |

## What a walk changes

An answered decision or question changes its home document in exactly three places: its row in the summary table, the status in its heading, and its decision block, which gains a `Follow-up` line. Nothing else in the item changes. A skipped decision stays as it was, a skipped question proceeds on its stated default, and a skipped task stays open. The walk record, in `_local/decisions/`, holds every answer, including the ones that never reach a document.

## How to tell it worked

- Each answered item shows its new status in the document it came from, in the table and in the heading, with your choice and a `Follow-up` in its block.
- The report names each document it wrote, and says what it printed as text instead.
- A walk record is in `_local/decisions/`, or in the folder that your `AGENTS.md` or `CLAUDE.md` names for decision records, and the walk ended with a clean `walk-check.py` result. [An example](examples.md#how-to-check-a-walk-record) shows it.
- You can run the same check on any document the walk wrote to, as [an example](examples.md#how-to-check-that-a-write-back-stayed-inside-the-lines) shows.

## Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| "Nothing is open", and no walk | No item is open in the conversation or in the documents this session read | Name a document, or add `--backlog` |
| The walk lists items you did not expect, or misses one | A walk gathers only from this conversation and from documents the session read or wrote before you asked. It never searches | Name the document, or use `--backlog` |
| An item comes back in a second round | Your reply asked for more, asked a question with no choice, proposed another option, or said it was not understood | Answer it in the new round. An item you leave out is not asked a third time |
| The report prints an edit as text | The document is on another branch, and the skill never writes there | Apply the edit on that branch yourself |
| `FINDINGS` from `walk-check.py writeback` | An edit changed something outside the three places | The skill undoes it. See [the example](examples.md#how-to-read-a-write-back-that-changed-too-much) |
| `FINDINGS` from `walk-check.py record` | The walk record breaks one of its rules | The skill fixes the record and checks again |
| Exit code 2 from `walk-check.py` or `gather-backlog.py` | The check could not run, or a source could not be read | It is never a clean result. The skill reports the work as unverified, or stops. See [the example](examples.md#how-to-read-a-sweep-that-could-not-read-a-source) |
| An item you decided is asked again by a later walk | A copy of it elsewhere still says `Open` | A copy should hold a pointer to the item's home. Fix the copy |

The skill does not file GitHub issues, use a project board, gather across repositories or publish a web page. It prints a `gh issue create` command when you ask for one, and never runs it.
