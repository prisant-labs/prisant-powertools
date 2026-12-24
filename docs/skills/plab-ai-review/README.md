# plab-ai-review

**Version:** 1.3.0
**Source:** [`skills/plab-ai-review/`](../../../skills/plab-ai-review/)

Get a second AI model to find the problems in a plan, brief, spec or design document, and turn what it finds into decisions you make. The skill writes a review request that another model can answer without any other context, adds its own analysis when the findings come back, and files the result away when you are done. Every option, file and rule is in the [reference](reference.md), and real runs are in the [examples](examples.md).

## Quick start

Install the plugin first, by typing these two lines in Claude Code:

```text
/plugin marketplace add prisant-labs/agent-plugins
/plugin install prisant-powertools@prisant-labs
```

1. Pick a document with real decisions in it, about 500 words or more. The skill is built to challenge a document, so a note with nothing to decide gives it nothing to find.

2. In Claude Code, name the document and the model that will review it:

   ```text
   /plab-ai-review plan.md --reviewer codex
   ```

3. Find `plan_reviewed-by-codex.md` next to your document. It holds your document, or a summary and the path when the document has 200 lines or more. It also holds a set of questions, and instructions that tell the reviewer to look for faults and not to agree. Nothing was sent anywhere.

4. Copy the whole file into the other model, and paste its findings back into the same file, in the places marked for the reviewer.

5. Ask for the analysis:

   ```text
   /plab-ai-review plan_reviewed-by-codex.md --respond
   ```

6. Open the file and answer each decision it lists, by writing a status and your reason in the response block. The status is `Accepted`, `Rejected`, `Deferred` or `Needs info`. A decision is open until you answer it.

7. Close the review. Your source document is updated, and anything still undecided goes to a backlog file:

   ```text
   /plab-ai-review plan_reviewed-by-codex.md --close --backlog backlog.md
   ```

   It prints what it will do and waits for you to type `y`.

## How to skip the copying

Codex is OpenAI's coding agent. If it is installed through its Claude Code plugin, add `--dispatch` to step 2. The skill sends the request to Codex as a background job, writes the job number into the top of the review file, and returns at once. Later, in this session or another one, run:

```text
/plab-ai-review plan_reviewed-by-codex.md --collect
```

The findings land in the same places a paste would have filled. Step 5 then works as before. If Codex is not installed, or the job is not finished, the skill says so and changes nothing, and the paste path still works on the same file.

## When to use it

- You want an independent critique of a plan, brief, spec, RFC or design document before you commit to it.
- You say "review this with codex", "get a second opinion" or "peer review this".
- A wrong decision is costly, and a quick agreement would be worse than no review.

## When to use something else

| You want | Use |
|---|---|
| A review of code | Your git host's review tools. This skill reviews documents |
| A document checked and approved, not challenged | Read it yourself. The skill is adversarial by design |
| To find statements in your documentation that are false | [`/plab-docs-refresh`](../plab-docs-refresh/README.md) |
| To turn your own rough notes into a document worth reviewing | [`/plab-strategy-brief`](../plab-strategy-brief/README.md) |
| A document with fewer than 500 words and nothing to decide | Ask for the review in plain chat |

## How to tell it worked

- After step 2, the review file exists and every reviewer and analysis placeholder in it is empty.
- After `--respond`, the file has a severity count, a numbered list of decisions, and a table of proposed actions.
- After `--close`, your source document has the accepted changes, an `_archive` folder beside it holds the old copy and the finished review, and, if a decision was left unresolved, the backlog file has one dated heading for this review.

## Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| `"state": "unavailable"` after `--dispatch` | No Codex helper was found on this computer | Paste the file by hand. The file is unchanged |
| `"state": "running"` after `--collect` | Codex has not finished | Run `--collect` again later. Nothing was written |
| `"state": "failed"` with "No 'dispatch-job' field" | The file was never dispatched, or its job number was removed | Paste the findings by hand |
| `"state": "unparseable"` | Codex finished, but its answer did not match the questions in your file | Open the text file the message names, and copy what is useful into the review file |
| `--close` stops and names an `_archive` file | An archive of this document already exists, and the skill never overwrites one | Move or rename the old archive, then run `--close` again |
| `--close` stops before any change and mentions `--backlog` | The review has undecided items and no backlog file was named | Add `--backlog <path>` |
| The confirmation lists a divergence | A decision is rejected or deferred, but its action row still says `Update` | Fix the row or the decision, or type `y` to apply the row as written |

Each state is explained in the [reference](reference.md#states-that-dispatchpy-reports).
