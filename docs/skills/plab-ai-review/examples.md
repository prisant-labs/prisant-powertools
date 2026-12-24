# plab-ai-review examples

Real runs with their real output. One was a live session on 2026-12-16 with a small sample project called Tally, which counts the words in a folder of text files. The others were run on the sample review that the skill ships in `skills/plab-ai-review/examples/`, or on that same file with the skill's script. Long output is trimmed, the reply in the first section is wrapped, and `[...]` marks each cut. To use the skill, start with [the guide](README.md). For every option, see the [reference](reference.md).

## How to ask for a review

<!-- outcome: ok -->

This run used a plan written for Tally. It proposes an option that names the file of ignored words, in 49 lines, and it sat in a Git copy of the Tally project. The request named the plan and the reviewer, and left out `--dispatch`.

```text
/plab-ai-review plan.md --reviewer codex
```

The reply began:

```text
I've written the review request for Codex to `plan_reviewed-by-codex.md`, next to `plan.md`.
Copy the whole file into Codex and paste its findings back into the same file, then run
`/plab-ai-review plan_reviewed-by-codex.md --respond`.

How the document is built:

- Document type: It uses the `plan` preset, because `plan.md` is titled "Plan:" and has a
  work-items table and an order-of-work section. That gives seven review dimensions [...]
- Embedded sources: The full plan is embedded, since it is 49 lines and the skill embeds
  anything under 200. I also embedded `tally.py`, `README.md` and `ignore.txt`, because the
  plan makes factual claims about them. Codex does not need repository access.
[...]
Not done: I did not commit the file, because you did not ask me to. I also did not use
`--dispatch`, so nothing was sent to Codex automatically.
```

These are the headings of the file it wrote, as `grep` listed them. The cuts are the lines of the embedded plan and Tally files, and one heading that names the maintainer.

```text
13:## Reviewer Assessment
24:## Requestor Analysis & Proposed Actions
28:### Recommendations
[...]
47:## Instructions for Reviewer
94:## Document Under Review
96:### `plan.md` (embedded in full, 49 lines)
[...]
150:### `tally.py` (supporting context, embedded in full)
191:### `README.md` (supporting context, embedded in full)
201:### `ignore.txt` (supporting context, embedded in full)
231:## Findings
233:### 1. Plan Traceability
249:### 2. Work Item Completeness
265:### 3. Dependency and Ordering
281:### 4. Decision Log Coherence
297:### 5. File Inventory Accuracy
313:### 6. Success Criteria
329:### 7. Scope Risks
345:## Proposed Actions
```

Notice the seven dimensions. They are the `plan` preset, and each one asks a question about this plan and not a general one. The fourth reads:

```text
**Question for the reviewer:** Using the embedded `tally.py`, what exit status does the existing
`is not a folder` message produce, and what exit status does argparse use for its own usage
errors? Given those answers, is the plan's choice of 1 for a missing file and 2 for conflicting
options consistent with the existing code? [...]
```

Every place that the reviewer fills in still holds a placeholder, and the date reads `YYYY-MM-DD` until someone writes a finding. The file is also longer than the plan, because it carries the plan, three other files and the reviewer's instructions. The reply says so, and the skill's rule that a review is shorter than its source applies to the findings and not to this request.

## How to read a finished review

<!-- outcome: ok -->

The skill ships one complete review. It is a plan for rate limiting an invented API, reviewed by Codex, answered, and decided. It was written with version 1.1.0 of the skill, so its decision table has the older column names `Final Decision` and `Last Updated`, where a file made today has `Resolution` and `Updated`.

The decisions come first. This command lists the table rows:

<!-- expect: D1 | Identity resolution for unauthenticated traffic -->
```bash
grep -n "^| D[0-9]" skills/plab-ai-review/examples/v1.1.0-sample_reviewed-by-codex.md
```

```text
39:| D1 | Identity resolution for unauthenticated traffic | Accepted | Option B | 2026-04-22 |
40:| D2 | Redis-backed vs. in-memory token buckets | Rejected | - | 2026-04-22 |
41:| D3 | Shadow-mode rollout phase | Deferred | - | 2026-04-22 |
42:| D4 | Burst-pattern test coverage | Accepted | Option A | 2026-04-22 |
```
<!-- ran: exit 0, matched -->

Then the list of changes it would apply. These are the rows of the proposed actions table that start with a number:

<!-- expect: Update -->
```bash
grep -n "^| [0-9] | " skills/plab-ai-review/examples/v1.1.0-sample_reviewed-by-codex.md
```

```text
260:| 1 | Update | Sec 2 (Identity Model) | Define unauthenticated identity as `hash(IP + route-family)` per D1 Option B | D1 Blocker |
261:| 2 | Defer  | backlog | Redis-backed shared buckets - Option B (in-memory) rejected; plan stays on Redis per D2 | D2 Major |
262:| 3 | Defer  | backlog | Shadow-mode rollout phase - pending clarification from observability team on log pipeline | D3 Major |
263:| 4 | Update | Sec 4 (Test Plan) | Add two burst-pattern `k6` scenarios per D4 Option A | D4 Minor |
264:| 5 | Update | Sec 1 (Problem) | Rank the three goals: (1) protect origin, (2) prevent abuse, (3) fairness | Problem Definition Minor |
265:| 6 | Update | Sec 2 (Scope)   | Add internal-caller carve-out: signed header bypasses limiter, enforcement external-only | Problem Definition Note |
266:| 7 | Update | Sec 3 (Storage) | Document explicit Redis-unreachable behavior (fail-open vs fail-closed) | Storage Backend Major |
```
<!-- ran: exit 0, matched -->

Rows 1, 4, 5, 6 and 7 say `Update`, so `--close` would apply those five changes to the source document. Only D3 has the status Deferred, so it is the one decision that `--close` would append to the backlog file. D1 and D4 are Accepted and D2 is Rejected, so they are closed and stay in the archive. Row 2 says `Defer`, but its decision is Rejected, and only the decision's status sends it to the backlog. No decision is Rejected or Deferred while its row still says `Update`, so the confirmation prompt would list no divergence.

## How to read a dispatch that cannot reach Codex

<!-- outcome: refused -->

`--dispatch` sends your document to another company's model, so this page never runs it. The script that does the sending can be run safely, with a helper path that does not exist. It then stops before it reads the document and before it starts any job. The result is the same one you get on a computer where the Codex plugin is not installed.

<!-- expect: exit code: 1 -->
```bash
python skills/plab-ai-review/scripts/dispatch.py submit skills/plab-ai-review/examples/v1.1.0-sample_reviewed-by-codex.md --companion no-such-helper.mjs || echo "exit code: $?"
```

```text
{
  "state": "unavailable",
  "message": "No codex-companion.mjs found under ~/.claude/plugins/cache/openai-codex/codex/*/scripts/. Dispatch is unavailable on this machine; use the manual paste path instead."
}
exit code: 1
```
<!-- ran: exit 0, matched -->

The `echo` after `||` prints the exit code of the script, because the script that runs the commands on this page counts only an exit of 0 as a pass. The code is 1, which every state that is a report and not a success uses. The review file is unchanged, and no job exists. The reply from the skill in this case is to say so, and to tell you that you can paste the file into the reviewer by hand.

## How to read a collect with nothing to collect

<!-- outcome: failed -->

The shipped sample was never dispatched, so it has no job number in its frontmatter. Asking the script to collect from it shows what a file that was edited by hand, or never dispatched, does:

<!-- expect: exit code: 1 -->
```bash
python skills/plab-ai-review/scripts/dispatch.py collect skills/plab-ai-review/examples/v1.1.0-sample_reviewed-by-codex.md || echo "exit code: $?"
```

```text
{
  "state": "failed",
  "message": "No 'dispatch-job' field in this document's frontmatter; nothing to collect. Was it dispatched with 'submit'?"
}
exit code: 1
```
<!-- ran: exit 0, matched -->

The script never asks you for a job number. A missing number is a reported failure, and it changes nothing. If you did dispatch the review, the number was removed from the top of the file. Paste the findings by hand, or dispatch again.
