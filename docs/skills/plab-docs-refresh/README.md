# plab-docs-refresh

**Version:** 1.2.0
**Source:** [`skills/plab-docs-refresh/`](../../../skills/plab-docs-refresh/)

Find the statements in your documentation that are no longer true, and correct the ones a script can prove. Every flag, file and limit is in the [reference](reference.md), and real runs are in the [examples](examples.md).

The skill runs only when you type its name. To learn it together with the other two docs skills, on a small sample project, follow the [tutorial](../../tutorials/document-a-repository.md). A [diagram](../plab-docs-plan/README.md#how-to-use-the-three-docs-skills-together) shows how the three fit together.

## Quick start

If you do not have the plugin yet, [install it](../../../README.md#-quick-start) first.

1. Switch to a branch other than your default one, because corrections are committed to the branch you are on:

   <!-- expect: Switched to a new branch -->
   ```bash
   git switch -c docs/refresh
   ```

   ```text
   Switched to a new branch 'docs/refresh'
   ```
   <!-- ran: exit 0, matched -->

2. In Claude Code, type:

   ```text
   /plab-docs-refresh
   ```

3. Wait for the summary. It says what was wrong, what was corrected, and which numbered findings need your answer.

4. Answer in one line. `1 y, 3 n` accepts the first finding and declines the third. `ok` accepts every proposed line. Some findings have no proposed line, because only you know the right words. Answer those with what you want, such as `2 delete` or `4 say it is planned`. A finding you leave out stays open.

5. Review the commits, then merge the branch as you merge any other. `/plab-ship` can do it for you.

## When to use it

- Before a release, so that the documentation describes what you are releasing.
- After you add, rename or remove a skill, a flag or a file that pages mention.
- When you come back to a repository after a few months. Add `--all`, so that the model reads every page and not only the changed ones.

## When to use something else

| You want | Use |
|---|---|
| To check the facts without a model and without changes | `python <plugin folder>/lib/docs-check.py --repo .`, described in the [reference](reference.md#scripts). The [README](../../../README.md#-quick-start) says where the plugin's folder is |
| To know what is wrong with a whole repository | [`/plab-audit`](../plab-audit/README.md) |
| To document, merge and report a finished branch | [`/plab-ship`](../plab-ship/README.md), which runs the same check on the pages your branch changed |
| Better wording, a missing page or a spelling fix | Ask for it directly. This skill looks only for statements that are false |

## How to set up another repository

The skill needs to know which files are documentation. Without a map of its own, a repository gets the default one, and pages that describe some other project can then be reported as false. The skill stops and tells you when there is no map.

Create `docs/internal/docs-map.md` in the repository. Each line lists the files for one kind of reader, and a line you leave out keeps its default:

```markdown
---
human: README.md, docs/*.md, CHANGELOG.md
technical: docs/internal/architecture.md
agentic: AGENTS.md, CLAUDE.md
not-docs: docs/archive/*
---
```

To see which files it selects, run the plugin's map script in that repository. The [README](../../../README.md#-quick-start) says where the plugin's folder is:

```bash
python <plugin folder>/lib/docs-map.py --repo .
```
<!-- not run: it holds a placeholder that the reader replaces -->

The first line reads `source: settings` when the file was found, and each line after it names a reader and a page. Commit the map, so that everyone who works on the repository gets it.

## How to tell it worked

- The reply gives the number of corrections applied and the path of the report.
- The last step runs the check again, and every corrected finding is gone. One that remains is reported as failed.
- `git log` shows one commit per round, named `docs: correct N lines found by the docs check`.

## Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| ``REFUSED: `main` is the default branch, so nothing was applied. Create a branch and run again.`` | Corrections are never committed to the default branch | The report is still written. Let the skill create a branch when it offers, or create one yourself |
| `REFUSED: no branch is checked out, so nothing was applied.` | You are on a detached commit | Run `git switch` to a branch |
| A finding marked Held, with `the file has uncommitted edits` | The skill does not mix its corrections with your work in progress | Commit or undo your edit, then run again |
| A finding marked Held, with `the line has changed since the report` | Someone edited the page after the check read it | Run again |
| A finding marked Held, with `only the maintainer or /plab-ship edits a changelog` | The skill never edits a changelog | Correct the line yourself |
| `BROKEN: ...` | A script could not read its input or could not prove its own rules | Nothing was checked. Fix the cause it names, and do not read it as a clean result |
| Many findings about files that belong to another project | The repository has no documentation map | Follow [How to set up another repository](#how-to-set-up-another-repository) |
