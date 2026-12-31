# plab-docs-refresh reference

Arguments, output, rules, scripts and limits of the skill. To use it, see [the guide](README.md). For real output, see the [examples](examples.md).

## Synopsis

```text
/plab-docs-refresh [--all]
```

| Argument | Default | Effect |
|---|---|---|
| `--all` | Off | The model reads every documentation page, not only the pages in its usual scope. The script checks every page either way |

The skill is manual-only. Claude Code reads that from `disable-model-invocation: true` in `SKILL.md`, and Codex from `policy.allow_implicit_invocation: false` in `agents/openai.yaml`.

## What it checks

### Rules a script applies to every page

| Rule | Reports |
|---|---|
| `path-missing` | A cited path that does not exist. A file name without a folder is reported only when git has seen it, and as `false` only when git records that the file was renamed from the top folder. A name inside a longer quotation, such as an error message, is not found |
| `name-missing` | A `plab-` skill that has no folder |
| `flag-missing` | A flag that the named skill does not define |
| `count-stale` | A stated number of skills that is wrong |
| `ignored-cite` | A cited file that git ignores, so that nobody who clones the repository can open it |
| `version-claim` | A skill version in prose that differs from the skill |
| `budget-over` | An agent document over its size limit |
| `fence-unclosed` | A code block that never closes, so that the page shows the text after it as code. Only the first one on a page is reported, because the markers after it can no longer be told apart. In a file under `skills/` it is `unverified`, because templates there nest code blocks on purpose |

Names, flags and paths are read only from code spans and links. Counts are read from prose, in fixed shapes such as "the sixteen skills". Fenced examples, sentences marked as examples, dated statements and released changelog sections are not reported.

### Kinds a model judges

| Kind | Reports |
|---|---|
| `self-promise` | A page that says something about itself and does not do it |
| `tense` | The same change described as still to come in one place and as done in another |

The model reads the pages changed since the latest version tag, and the pages that cite a file changed since then. With no version tag, it reads every page.

### Status of a finding

| Status | Meaning | What happens |
|---|---|---|
| `false` | The repository disproves the statement | Corrected when the new text can be computed, otherwise asked |
| `judged` | A model read the page and found the contradiction | Asked, with a confidence of high, medium or low |
| `unverified` | A script noticed something and cannot tell | Listed only |

## When a correction is applied without asking

All three must hold:

1. A script found the statement, and not the model.
2. The new text was computed from the repository, such as a recounted number.
3. The line still matches the text in the report.

A correction that meets them is still held, with the reason in the report, when its line has changed, when its file has uncommitted edits, when git does not track the file, when another correction changes the same line, or when the file is a changelog.

Nothing is applied on the default branch or with no branch checked out.

## Answers

| Answer | Effect |
|---|---|
| `1 y` | Use the proposed line |
| `1 n` | Leave the page as it is, and record the finding as declined |
| `1 delete` | Delete the line |
| `1 <what you want>` | Write the line your way. You see the new line before it is applied, unless you say not to show it |
| `ok` | Accept every finding that has a proposed line |
| Nothing | The finding stays open |

## Output

| Output | Where | Tracked by git |
|---|---|---|
| The report | `_output/plab-docs-refresh/YYYY-MM-DD_<branch>.md`, with `/` in the branch name written as `-`. A second report on one day ends in `-2` | No |
| Computed corrections | One commit on the current branch | Yes |
| Accepted corrections | One commit for each round of answers | Yes |

The skill never pushes, and never edits `CHANGELOG.md`.

### Sections of the report

| Section | Holds |
|---|---|
| Answer | What was wrong and what needs a decision, in plain English, then the counts |
| Applied | Corrections made, each with its commit and who decided it |
| Asked | Statements the repository disproves, numbered |
| Judged by a model | What the model found, numbered |
| Declined | What you chose to leave as it is, with no changelog line |
| Unverified | What a script could not settle |
| Gate gaps | Findings that an existing check should have caught, with the name of the check |
| Size limits | Each agent document over its limit, or one line saying that none is |
| Changelog draft | One `Fixed` line for each corrected place that a user of the project can read |
| Coverage | The commit, the rules, what the model read and what it did not |

## Files it reads

| File | Purpose | When it is missing |
|---|---|---|
| `docs/internal/docs-map.md` | The documentation map: which files are documentation, and for which reader | The default map applies, and the skill stops to ask first |
| `.github/docs-budgets.json` | Size limits for agent documents, in bytes | No size is checked |
| `skills/*/SKILL.md` | The skills, flags and versions that pages are compared with | Those rules find nothing |

### The documentation map

Frontmatter with up to four lines, each a list of patterns separated by commas. A line replaces the default for that reader.

| Line | Reader |
|---|---|
| `human:` | People who use the project |
| `technical:` | People who change the project |
| `agentic:` | Coding agents |
| `not-docs:` | Files that are not documentation and are never checked |

In a pattern, `*` also matches `/`. By default, specs, plans, release plans and idea notes are not documentation, because they record what was intended and are supposed to age.

Commit the map, because it is a fact about the repository and not about your computer. At this path it is a setting, so the three docs skills never treat it as one of the pages it lists.

Earlier versions kept the map in `.claude/plab-ship.local.md`. A map there is still read when `docs/internal/docs-map.md` does not exist or sets no lines. To move one, run `git mv`, or move the file and commit it if git ignored the old place.

### The size limits

A JSON object whose `budgets` maps a file to its largest size. The size is the file's bytes with LF line endings, plus one byte for each line.

```json
{ "budgets": { "AGENTS.md": 24576, "CLAUDE.md": 1024 } }
```

## Scripts

The skill runs these for you. Each can also be run alone. `lib/` is in the plugin's folder, and the others are in the skill's `scripts/` folder.

| Script | Does | Exit 0 | Exit 1 | Exit 2 |
|---|---|---|---|---|
| `lib/docs-check.py` | Finds the statements a script can disprove, and changes nothing | Nothing is false | At least one statement is false | The check is broken |
| `lib/docs-map.py` | Prints which files are documentation | Printed | Not used | The folder is not a git repository |
| `apply-fixes.py batches` | Splits the model's pages into groups, one for each agent | Printed | Not used | An input could not be read |
| `apply-fixes.py combine` | Joins the model's findings to the script's, and drops one whose quote is not on its line | Written | Not used | An input could not be read |
| `apply-fixes.py apply` | Applies corrections in one commit, and records the answers | It ran, and may have held some | Refused, and nothing was applied | Git failed, and the files are as they were |
| `build-report.py` | Writes the report | Written | Some words are missing, and nothing was written | An input could not be read |
| `report-check.py` | Checks the report against the run, with nine rules | The report is complete | A rule failed | The checker could not prove itself |

Exit 2 never means clean.

### Options of `lib/docs-check.py`

| Option | Effect |
|---|---|
| `--repo <root>` | The repository to read. The default is the current folder |
| `--json` | Print one JSON object |
| `--files <path> ...` | Report only these files. Counts still come from the whole repository |
| `--all` | Put every page in the model's scope |
| `--budgets <file>` | Use these size limits |
| `--baseline <file>` | Report only what an earlier `--json` output does not hold |
| `--report-only` | Exit 0 on findings, except a document over its size limit |
| `--self-test` | Prove the rules against the plugin's sample, and stop |

## Agents it starts

| Agent | Model | How many | May change files |
|---|---|---|---|
| The judge | Sonnet | One for each group of at most 12 pages and 120,000 bytes. Above four groups, the skill asks first | No |

## Limits

- It does not find a missing page, weak wording or a spelling mistake.
- It does not check that an instruction works, or that an external link opens.
- The skill, flag, count and version rules know the layout of a skills repository. In any other repository, only `path-missing`, `ignored-cite`, `budget-over` and `fence-unclosed` are likely to find anything.
- `fence-unclosed` treats a marker with a label, such as `bash`, inside a block as the sign that the block was never closed. A page that shows such a marker on purpose is reported too, until its outer block has a longer fence.
- `fence-unclosed` does not read a code block inside a quotation (`>`). It also misses two unclosed blocks that happen to pair up, when none of the markers after the first carries a label such as `bash`.
- The model can miss a contradiction. The report lists the pages it did not read, and cannot list what it overlooked.
