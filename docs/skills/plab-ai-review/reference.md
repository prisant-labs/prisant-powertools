# plab-ai-review reference

Arguments, output, rules, scripts and limits of the skill. To use it, see [the guide](README.md). For real output, see the [examples](examples.md).

## Synopsis

```text
/plab-ai-review <doc.md> --reviewer <name> [--type <type>] [--dispatch]
/plab-ai-review <doc>_reviewed-by-<name>.md --collect
/plab-ai-review <doc>_reviewed-by-<name>.md --respond
/plab-ai-review <doc>_reviewed-by-<name>.md --close [--backlog <path>]
/plab-ai-review <doc>_reviewed-by-<name>.md
```

The first form is called `--review` on this page. You do not type that name, because it is what happens to a document that is not a review file. The last form has no flag. It looks at the file you name. If the file holds reviewer findings, the skill asks "This review has findings. Want me to add my response?" and then runs `--respond`. If the file was dispatched and its placeholders are empty, it asks "This review was dispatched to Codex as `<job>`. Want me to check on it?" and then runs `--collect`.

The skill runs when you type its name, and Claude Code can also choose it when you ask for a second opinion or a peer review.

## Arguments

| Argument | Values | Default | Effect |
|---|---|---|---|
| `<doc.md>` | A path | None | With `--review`, the document to review. With the other modes, the `_reviewed-by-` file that `--review` wrote |
| `--reviewer` | `codex`, `gpt`, `gemini`, `claude`, `grok`, `mistral`, `local-<model>` | None | The model that will review. It goes into the file name and into every attribution line. Give it whenever you ask for a new review |
| `--type` | `plan`, `brief`, `spec` (also `prd`), `rfc`, `doc` | Detected from the document | Skips the proposal step and uses that type's review dimensions |
| `--dispatch` | Flag | Off | After writing the file, send it to Codex as a background job and write the job number into the file. Only for `--review` |
| `--collect` | Flag | Off | Fetch the findings of a dispatched job into the reviewer placeholders |
| `--respond` | Flag | Off | Write the requestor analysis, decisions and proposed actions |
| `--close` | Flag | Off | Archive the pair, apply the accepted changes, and file unresolved decisions |
| `--backlog` | A path | None | The file that `--close` appends unresolved decisions to. Required when the review has at least one |

## Modes

### `--review`

Reads the whole document, decides its type, picks 5 to 7 review dimensions, and writes the request file. For type `doc`, the skill proposes the dimensions and asks you to confirm them first. The document is embedded when it has fewer than 200 lines. Otherwise the file holds a summary of its key claims and the path.

Without `--dispatch`, the skill ends by telling you to paste the file into the reviewer, bring the findings back, and run `--respond`. That ending is unchanged from before `--dispatch` existed.

With `--dispatch`, the skill runs [`dispatch.py submit`](#dispatchpy) and reports its state. It reports success only for `submitted`. For any other state it says what the message says, and tells you that the file is untouched and the paste path still works.

### `--collect`

Runs [`dispatch.py collect`](#dispatchpy), which reads the job number from the file's own frontmatter. You are never asked for it. On `collected`, the reviewer assessment, the severity counts and the findings of each dimension are filled in, attributed to Codex with the date of collection. Running the skill with no flag on a dispatched file whose placeholders are empty offers the same step.

### `--respond`

Reads the file with the reviewer's findings, then writes, in this order: the reviewer assessment summary with severity counts, the requestor analysis with agreement and disagreement, an inline response under each finding, one decision section for each decision that needs a human, the top three recommendations, and the table of proposed actions.

The depth of a response follows the severity of the finding:

| Severity | Response |
|---|---|
| Blocker, Major | A full paragraph with evidence and the specific change proposed |
| Minor, Note | One line, such as "Agree. Fix it." or "Noted. Deferring." |

Every Blocker and every Major finding must produce a decision section. A Minor or Note may, when the requestor judges that a person must weigh a trade-off. Run on a file whose first synthesis is done, `--respond` looks for clarification requests that have text and no reply, asks "Found N pending clarification(s). Address them?", and answers only those.

### `--close`

Prints four steps and waits for `y`. Nothing changes before that.

| Step | What happens |
|---|---|
| 1 | The source is copied to `_archive/<basename>_original.md`. The folder is created when missing |
| 2 | Every row of the proposed actions table whose action is `Update` is applied to the source. The table is the source of truth |
| 3 | The review file is moved to `_archive/<basename>_original_reviewed-by-<name>.md` |
| 4 | Each decision whose status is Open, Deferred or Needs info is appended to the `--backlog` file |

Accepted and Rejected decisions are closed. They stay in the archive and never reach the backlog.

Before the prompt, the skill checks each decision against its action row. A decision that reads Rejected or Deferred while its row still says `Update` is listed under step 2 as a divergence. This warns and does not stop the run. A review with no proposed actions table applies no changes and shows a warning.

`--close` stops and changes nothing when `_archive/<basename>_original.md` already exists, and names the path it found. It also stops when `--backlog` is missing and the review has an unresolved decision. With no unresolved decision, `--backlog` is ignored.

## Document types

| Type | Question the review asks | Dimensions |
|---|---|---|
| `plan` | Can this be built as written? | Plan traceability, work item completeness, dependency and ordering, decision log coherence, file inventory accuracy, success criteria, scope risks |
| `brief` | Is the thinking rigorous? | Problem framing, evidence quality, approach viability, recommendation strength, stakeholder coverage, risk assessment, assumptions |
| `spec` | Is this testable and unambiguous? | Requirements completeness, acceptance criteria, scope boundaries, dependency identification, priority coherence, user story coverage |
| `rfc` | Is the proposal correct? | Problem definition, solution architecture, trade-offs, edge cases, integration points, migration path, open questions |
| `doc` | None fixed | Five to seven that the skill proposes, each with one line of reason, for you to confirm |

## Output

| File | Where | Written by |
|---|---|---|
| The review file, `<basename>_reviewed-by-<name>.md` | Beside the source | `--review`, then filled in by `--collect` or by hand, then `--respond` |
| `_archive/<basename>_original.md` | Beside the source | `--close` |
| `_archive/<basename>_original_reviewed-by-<name>.md` | Beside the source | `--close` |
| The backlog file | The path you give | `--close`. Created with a short header when missing, and otherwise appended to under a new heading `## From AI Review - YYYY-MM-DD`, never overwritten |
| `<basename>_reviewed-by-<name>.dispatch-raw-<job>.txt` | Beside the review file | `dispatch.py collect`, when the answer cannot be used |

The review file has one name from the day it is created, and it is never renamed. A review made with `--dispatch` begins with two frontmatter lines. Nothing else is ever written there, and it is never edited by hand:

```text
---
type: review
dispatch-job: <the job number>
---
```

### Sections of the review file

| Section | Holds |
|---|---|
| Header | The document path, its type, the date, and three roles: the requestor, which is Claude in your session, the reviewer, and the human |
| Reviewer Assessment | Two or three sentences from the reviewer, and a count of Blocker, Major, Minor and Note |
| Requestor Analysis and Proposed Actions | The requestor's reply to the reviewer, three recommendations, and a table of decisions with an id, title, resolution, status and date |
| One section for each decision | Context, options, the requestor's recommendation, your response with a status and a reason, and an optional clarification request |
| Instructions for Reviewer | The rules the reviewer follows, the source documents, the finding format and the severity definitions |
| Document Under Review | The source, embedded or summarised |
| Findings | One section for each dimension, with a question, the reviewer's findings and the requestor's response |
| Proposed Actions | One table of `Update` and `Defer` rows, each with its target and the finding that caused it |

The decision statuses are `Open`, `Accepted`, `Rejected`, `Deferred` and `Needs info`. Your response block, and the date in the table, are yours to fill. The skill does not stamp the date.

### Phases

| Phase | Who | What happens |
|---|---|---|
| P2 | `--review` | The request is written, with empty placeholders |
| P3 | The reviewer, or `--collect` | The findings are filled in |
| P4 | `--respond`, first pass | The analysis, responses, decision sections, and actions are written |
| P5 | You | You fill in each response, and may ask a clarification question |
| P6 | `--respond`, second pass | Only the clarification questions are answered |

There is no P1. It was dropped from an earlier draft, and the others were not renumbered.

### Finding format

```text
- [Severity | Confidence] Description with the evidence in it. Source says "X" (Section N) but also "Y" (Section M). -> Recommendation.
```

Severity is Blocker (must be resolved before going on), Major (should be, at some risk), Minor (can wait) or Note (no action needed). Confidence is High, Medium or Low. Each contribution of a model is labelled with its role, name and date, such as `**Reviewer - Codex (2026-04-08):**`.

## Rules the skill follows

- Three roles do three jobs. The reviewer finds problems, the requestor analyses them and proposes actions, and the human decides. No role does all three, which prevents both agreeing by habit and endless analysis.
- The review file is self-contained when the document has fewer than 200 lines. For a longer one, the reviewer also needs the document, because the file holds only a summary and the path.
- Each review section asks a specific question, not "what do you think?"
- Each finding cites evidence: a section, a quote or a file path.
- The reviewer is told to find problems and not to validate, that finding nothing is suspicious, and that disagreement is worth more than agreement. These words are in every file, so that no other context is needed.
- The reviewer assessment and the requestor analysis are separate sections.
- The proposed actions are one table at the bottom, with no update lines in the sections.
- The review is shorter than its source in its findings. The request file as a whole can be longer, because it embeds the source and the instructions.
- The skill does not call the reviewing model and does not build a Codex command line itself. Without `--dispatch`, you carry the file. With it, only `scripts/dispatch.py` talks to Codex, through the installed helper.

## Files it reads

| File | Purpose |
|---|---|
| The source document, or the review file | The input |
| `references/review-template.md` | The template of the review file, with its phases |
| `references/section-presets.md` | The dimensions of each type |
| `references/attribution-guide.md` | The finding format, the severity definitions and the instructions against agreeing by habit |
| `references/file-lifecycle.md` | File names and the archive layout |
| `references/backlog-entry-format.md` | The shape of a backlog entry |
| `references/dispatch.md` | What `--dispatch` and `--collect` run, and what each state means. Read when dispatch behaves in an unexpected way |
| `codex-companion.mjs`, in the cache folder of the Codex plugin | The helper that `dispatch.py` runs. The newest installed version is used. When none is installed, `dispatch.py` reports `unavailable` |

### Backlog entries

Each unresolved decision becomes an entry headed `### D1: <title> - <status>`. The entry names its archived review and the review date, copies the context, lists the options in one line each, gives the requestor's recommendation, and keeps your notes. The options line is left out when there was one option or the decision was yes or no. Your notes line stays, empty, when you wrote nothing, so that an unexplained decision does not look like a decision with no field.

## Scripts

| Script | Does |
|---|---|
| `dispatch.py` | Sends a review file to Codex as a background job, and later writes the findings back into it |

The skill runs it for you, and you can run it alone. `test-dispatch.py` is its test suite.

### `dispatch.py`

```text
dispatch.py {submit,collect} <review-file> [--companion <path>]
```

| Option | Effect |
|---|---|
| `submit` | Builds a prompt from the file, starts a background job with `--effort high` and no model named, and writes the job number to the file's frontmatter once it exists |
| `collect` | Reads the job number from the frontmatter, asks the helper for the result, and writes the findings into the file |
| `--companion <path>` | Use this helper and do not look for one. If the path is not a file, the result is `unavailable`. The option exists for tests |

Both commands print one JSON object with a `state` and a `message`, and the exit code follows the state.

| Exit | Meaning |
|---|---|
| 0 | `submitted` or `collected` |
| 1 | A reported state that is not success: `running`, `failed`, `unavailable` or `unparseable`. The file is as it was |
| 2 | BROKEN: an error the script did not expect. It prints `"state": "broken"`. Argument errors also exit 2 |

Exit 2 never means success.

#### States that `dispatch.py` reports

| State | Command | Meaning | What happens to the file |
|---|---|---|---|
| `submitted` | `submit` | The job was accepted | The two frontmatter lines are written |
| `collected` | `collect` | The findings were written | The reviewer placeholders are filled |
| `running` | `collect` | The job is queued or running | Unchanged |
| `failed` | Both | The file is not found, there is no `dispatch-job` field, no `## Findings` dimension exists, the helper failed or the job failed or was cancelled | Unchanged |
| `unavailable` | Both | No `codex-companion.mjs` was found | Unchanged, and the job number stays for a later try |
| `unparseable` | `collect` | The job finished, but its answer was not the expected JSON, or it answered other dimensions than the file has | Unchanged, and the raw answer is saved beside it |

A file with empty placeholders and one of these states can always be finished by hand. A file that looked like a finished review with nothing in it could not, and the script is built so that it never makes one.

#### Why the job is found again

The helper keeps its jobs by workspace: the top folder of the git repository that holds the file, or the file's own folder when there is no repository. `submit` and `collect` work this out from the file's path, so neither needs to be told. The consequence is that a dispatched review file must stay in the same repository, or in the same folder if it has none, until you collect. Moving it elsewhere makes the job impossible to find.

The script also removes the helper's session variable before `collect`. Checked against the helper's version 1.0.6, a job found by its number is found whatever that variable holds, so this does nothing today, and it stays in case a later helper filters by session.

#### Why the reviewer answers in JSON

The helper's `task` command cannot make a model follow a format. If the reviewer returned the whole document, the skill would have to trust it to repeat every other section without change. The prompt asks instead for one JSON object: an assessment, four severity counts, and one finding for each dimension, named exactly as the file names it. `collect` then writes those into the file itself. If the dimensions answered are not exactly the dimensions in the file, nothing is written.

## Limits

- The skill reads documents. It does not review code.
- A review is one model's opinion. It does not prove that the plan is sound or that the model's findings are right. Check a finding before you act on it.
- `--dispatch` works only with Codex, and only through its Claude Code plugin. For any other reviewer you carry the file.
- A dispatched file sends the whole document, and the files the review embeds, to Codex. Do not dispatch anything you may not share with another company's model.
- The skill cannot tell a good decision from a bad one. It writes the choices down and waits for yours.
