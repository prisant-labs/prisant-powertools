---
name: plab-docs-refresh
description: "Find documentation that is no longer true, and fix what a script can prove. Checks every page in the repository's documentation map for dead paths, unknown flags and skill names, stale counts and oversized agent files, has a Sonnet judge read the pages changed since the last release, applies only computed fixes, on a branch, and asks about the rest. Use when preparing a release, after adding or renaming a skill, flag or file, or when returning to a repository. Explicit invocation only: run /plab-docs-refresh; it does not fire on its own."
argument-hint: "[--all]"
disable-model-invocation: true
license: MIT
metadata:
  version: "1.2.0"
  updated: 2026-12-27
---

# Docs Refresh

Find the statements in a repository's documentation that are no longer true. A script checks what a script can check, a model judges the little that needs reading, and the maintainer decides everything that is not proven.

## Input

| Input | Default | Notes |
|-------|---------|-------|
| `--all` | Off | The judge reads every documentation page, not only those changed since the last release. The script always checks every page |

## Output

- A report at `_output/plab-docs-refresh/YYYY-MM-DD_<branch>.md` in the repository, with `/` in the branch name written as `-`. If the name is taken, add `-2`.
- On a branch other than the default one, at most one commit of computed fixes, and one more for each round of accepted answers.

If git does not ignore `_output/`, ask before writing there, and offer to add it to `.gitignore`.

## Workflow

`<skill>` is this skill's base directory, and `<temp>` is a new folder outside the repository.

### 1. Gather

```bash
python <skill>/../../lib/docs-check.py --repo <project root> --json > <temp>/facts.json
```

Add `--all` when the maintainer passed it. Exit 1 means there are findings, and is normal. On exit 2, report the cause and stop. Never call a document checked after exit 2.

When `map.source` is not `settings`, or `map.problems` is not empty, stop and say so before going on. Without a sound documentation map, this skill can correct a page that nobody meant it to touch. Show each problem, or offer to write `docs/internal/docs-map.md`, as `../../references/write-a-documentation-map.md` says. After the map is written or corrected, run this step's command again and use only the new facts, because the old ones may name pages that the map now leaves out. Continue without a sound map only if the maintainer says to.

### 2. Judge

Read `references/judge-prompt.md`, then split the documents in scope into batches by size:

```bash
python <skill>/scripts/apply-fixes.py batches --repo <project root> --findings <temp>/facts.json
```

Start one agent per batch with `model: sonnet`, giving it that prompt and its batch. Above four batches, say how many agents it takes and ask first. The maintainer may name fewer documents to judge, and the report then lists the rest as not judged. Where the harness has no agents, judge the documents yourself and say so in the answer.

Join the replies into `<temp>/judged.json` as `{"read": [<every document an agent read>], "findings": [...]}`. Then start the run file:

```bash
python <skill>/scripts/apply-fixes.py combine --repo <project root> --findings <temp>/facts.json --judged <temp>/judged.json --out <temp>/run.json
```

It drops a judged finding whose quote is not on its line, and records which documents nobody read.

### 3. Apply what is proven

```bash
python <skill>/scripts/apply-fixes.py apply --repo <project root> --run <temp>/run.json
```

This applies a fix only when all three hold: a script found it, the new text was computed from the repository, and the line still matches. Nothing is applied on the default branch: the script refuses with exit 1, so report the findings and offer to create a branch.

### 4. Report

Write `<temp>/words.json` as `references/report-format.md` describes. It holds the answer in plain English and the wording of each changelog line, and it is the only part of the report you write. Then build and check the report:

```bash
python <skill>/scripts/build-report.py --run <temp>/run.json --words <temp>/words.json --out <report>
python <skill>/scripts/report-check.py <report> --run <temp>/run.json --repo <project root>
```

Exit 1 names each gap: fix the words and build again, and never edit the report by hand. Exit 2 from the checker means it could not prove itself, so call the report unchecked.

### 5. Ask

Show the answer, then each numbered finding under Asked and Judged by a model: the place, the sentence, why it looks wrong, the proposed line and the confidence. Take one line, such as `1 y, 3 n`, or `ok` for every finding with a proposed line. A finding without one needs a direction, such as `2 delete` or `4 say it is planned`, so say which those are. Silence approves nothing. Mention the unverified findings by number only, and never present one as false.

Turn the reply into `<temp>/answers.json`, with one entry for each finding that was answered and none for the others:

```json
{
  "<id>": "y",
  "<id>": "n",
  "<id>": {"new": "<the whole line, reworded as asked>"},
  "<id>": {"new": null}
}
```

`y` uses the proposed line, `n` leaves the page as it is and records that, and `null` deletes the line. When the maintainer gave a direction and not the exact words, show the lines you wrote before applying them. Then apply, and repeat step 4:

```bash
python <skill>/scripts/apply-fixes.py apply --repo <project root> --run <temp>/run.json --answers <temp>/answers.json
```

Never edit the run file by hand. A correction that reaches beyond the reported line is an ordinary edit: make it, commit it on the branch, and say so in the reply, because the report cannot show it.

### 6. Confirm

Run step 1's command again, into a new file. Every corrected finding must be gone, and one still present is reported as failed. The script cannot recheck a judged finding, so read its line. Reply with the answer, the number applied, what is still open, and the report's path. Do not push. Offer `/plab-ship` to carry the branch.

## Constraints

- **The judge runs on Sonnet,** never on the session's model, because reading for a broken promise does not need more and a run can start several agents.
- **Nothing is applied on the default branch,** because the branch is the way to undo a run.
- **The skill never edits `CHANGELOG.md`.** It drafts lines for `/plab-ship` or the maintainer to use, because one entry often covers several corrections.
- **Facts come from the script, not from recall.** If the script did not report it and no judge quoted it, it is not a finding.
- **An unverified finding is not a false one.** Calling a true statement false costs more trust than missing a stale one.
- **Specs, plans and idea notes are not checked.** They record what was intended and are supposed to age.

## References

| File | Load when |
|------|-----------|
| `references/judge-prompt.md` | Step 2 |
| `references/report-format.md` | Step 4 |
