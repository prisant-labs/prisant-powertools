# plab-init-project reference

Arguments, questions, files, report, rules and limits of the skill. To use it, see [the guide](README.md). For real output, see the [examples](examples.md).

## Synopsis

```text
/prisant-powertools:plab-init-project [--profile minimal|standard|public] [--type <type>] [--license apache|--no-license] [--dry-run]
```

The skill is manual-only. Claude Code reads that from `disable-model-invocation: true` in `SKILL.md`, and Codex from `policy.allow_implicit_invocation: false` in `agents/openai.yaml`. Words such as "init" and "scaffold" are common in any talk about a repository, and the skill writes files into your project, so it never starts from a passing sentence.

## Arguments

| Argument | Values | Default | Effect |
|---|---|---|---|
| `--profile` | `minimal`, `standard` or `public` | `standard` | How much to create. See [the profiles](#the-profiles) |
| `--type` | One of the eight types | The skill proposes one and asks | What the project is for. See [the project types](#the-project-types) |
| `--license apache` | The word `apache` | MIT | Creates an Apache-2.0 `LICENSE` instead of an MIT one |
| `--no-license` | A flag | Off | Creates no `LICENSE`, and does not ask who holds the copyright |
| `--dry-run` | A flag | Off | Prints the report and writes nothing. See [the dry run](#the-dry-run) |

A `--profile` or `--type` that the skill does not know stops the run before anything is written, and the message lists the valid ones. A folder where Git is not set up stops the run too.

## The questions

The skill asks in one message, and only what this run needs. A question you skip is never asked again in that run.

| Question | Asked when | If you skip it |
|---|---|---|
| Which project type? The skill proposes one | `--type` is not given | `general` |
| What is this project, in one sentence? | `README.md` or `AGENTS.md` is missing | The sentence is left out |
| Which one command checks everything? | `AGENTS.md` is missing, or `CONTRIBUTING.md` will be created | No commands section |
| The facts your project type asks for | `AGENTS.md` or a file of the type will be created, and the type has some | Those lines are left out |
| Who holds the copyright? | `LICENSE` is missing | No `LICENSE` |
| Who made the decision to keep decision records? | The first record will be created | No `decision-makers` field |
| How should someone report a conduct problem? | `CODE_OF_CONDUCT.md` will be created, or the one from version 1.3.1 could be replaced | No new `CODE_OF_CONDUCT.md` |
| Add `.gitattributes`? | The repository already has work in it | No `.gitattributes` |
| Add `.worktreeinclude`? | It is missing | No `.worktreeinclude` |
| Apply this change? One question for each | [Something needs a look](#needs-a-look) and the skill has an offer | The file stays as it is |

## The profiles

| Path | minimal | standard | public |
|---|---|---|---|
| `AGENTS.md`, `CLAUDE.md`, `README.md`, `CHANGELOG.md`, `LICENSE` | yes | yes | yes |
| `.gitignore`, `.gitattributes` | yes | yes | yes |
| `.worktreeinclude` | offered | offered | offered |
| `_local/README.md` and the folders `ideas/`, `research/`, `design/`, `plans/`, `audits/`, `evidence/` | yes | yes | yes |
| `docs/internal/decisions/README.md`, `docs/internal/decisions/0001-use-madr.md` | no | yes | yes |
| `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md` | no | no | yes |
| `.github/PULL_REQUEST_TEMPLATE.md`, and `bug_report.yml`, `feature_request.yml` and `config.yml` in `.github/ISSUE_TEMPLATE/` | no | no | yes |

"Offered" means that the skill asks first. Every path is created only when it is missing. A `LICENSE.txt`, a `.github/SECURITY.md` or another usual name or place counts as there, and the new files link to it by its real name.

| File | What it is |
|---|---|
| `AGENTS.md` | Instructions for any AI agent, in the open format of [agents.md](https://agents.md/). The check command comes first |
| `CLAUDE.md` | One line that makes Claude Code load `AGENTS.md`, so that the instructions live in one place |
| `.gitattributes` | A rule that keeps line endings the same on every computer |
| `.worktreeinclude` | A list of four ignored files, such as `.env`, that Claude Code copies into a new worktree |
| `docs/internal/decisions/0001-use-madr.md` | The first decision record. It adopts the [MADR](https://adr.github.io/madr/) format, version 4.0.0 |
| `CODE_OF_CONDUCT.md` | The Contributor Covenant 3.0, with your contact in it. It is under CC BY-SA 4.0, not under your project's license |
| `SECURITY.md` | How to report a vulnerability in private. It promises no response time |

The texts are in [`references/seed-templates.md`](../../../skills/plab-init-project/references/seed-templates.md), and the code of conduct is in [`references/code-of-conduct.md`](../../../skills/plab-init-project/references/code-of-conduct.md). The Apache license is downloaded when you ask for it.

### The private folder

`_local/` is ignored by Git, so its files stay on one computer. Its `README.md` says what belongs where:

| Folder | What goes here | Created |
|---|---|---|
| `ideas/` | Something we might do | at the start |
| `research/` | Something we are finding out | at the start |
| `design/` | How it looks and works: `direction/` for the big picture, `screens/` for whole pages, `details/` for one control or state | at the start; the three inner folders on first use |
| `plans/` | Something we intend to do | at the start |
| `audits/` | A review of work already done | at the start |
| `evidence/` | Proof: test runs, screenshots, measurements | at the start |
| `reference/` | Material someone else made | on first use |
| `tools/` | Scripts that do not ship | on first use |
| `archive/` | Finished work, at its old path | on first use |
| `_tmp/` | Anything here may be deleted | on first use |
| `_session-logs/` | Written by `plab-wrap-session`. Keep | on first use |
| `decisions/` | Written by `plab-resolve-open-items`. Keep | on first use |
| `_status/` | Written by `plab-current-status`. Keep | on first use |
| `_shipped/` | Written by `plab-ship`. Keep | on first use |

A clone does not carry these folders. Run the skill again to put them back.

## The project types

A type adds a few things on top of the profile. It never adds starter code.

| Type | Folders in `_local/` | Tracked files, in `standard` and `public` | Ignore lines |
|---|---|---|---|
| `agent-plugin` | none | none | `_output/` |
| `desktop-app` | `_releases/`, `backup/`, `sandbox/` | `DESIGN.md` | `target/`, `node_modules/`, `dist/` |
| `editor-plugin` | `_test-vaults/`, `marketplace/` | `DESIGN.md`, only if the plugin has an interface | `node_modules/`, `main.js` |
| `website` | `pages/` | `DESIGN.md` | `node_modules/`, `dist/` |
| `cad` | `calibration/`, `models/` | none | `*.FCBak`, `*-backups/` |
| `writing` | `corpus/`, `drafts/` | `STYLE.md` | none |
| `data-catalog` | none | `data/README.md` | none |
| `general` | none | none | none |

Most types also add up to four warnings for agents to the "Gotchas" section of a new `AGENTS.md`. `general` adds none, and those for `desktop-app` and `editor-plugin` appear only in a Tauri project and an Obsidian plugin. For `website`, one of them is "Never edit the built output. Change the source and rebuild." `cad` also marks `*.stl`, `*.3mf` and `*.step` as binary in `.gitattributes`. All of them are in [`references/project-types.md`](../../../skills/plab-init-project/references/project-types.md).

### Languages

The language is detected, and it adds ignore lines only.

| Found | Ignore lines | Offered, never automatic |
|---|---|---|
| `pyproject.toml` | `__pycache__/`, `*.py[cod]`, `.venv/`, `.pytest_cache/`, `.ruff_cache/`, `dist/` | A setting that tells pytest to skip `_local/` |
| `package.json` | `node_modules/`, `dist/`, `coverage/`, `*.tsbuildinfo` | A setting that tells the linter to skip `_local/` |

## The report

Every run prints four lists, and each path is in exactly one of them.

| List | Holds |
|---|---|
| Added, or "Would add" in a dry run | What the skill created, and each existing file it changed, with what changed |
| Already fine | What exists and needs nothing. A community file that comes from the owner's `.github` repository is here too, with its source |
| Needs a look | What exists and has a known problem, with the offer |
| Not added, and why | What the profile or type would add but this run did not, with the reason |

### Needs a look

The skill looks for these conditions and no others:

| Condition | What the skill offers |
|---|---|
| `CLAUDE.md` exists and does not load `AGENTS.md`, or the import sits in a code span or a code block | Add the line `@AGENTS.md` |
| `AGENTS.md` is larger than 32,768 bytes, where Codex stops reading | Nothing. Report only |
| Files inside `_local/` are tracked by Git | Nothing. Report only |
| `_local/README.md` has no routing table, or its table lacks a folder this run creates | Add the table, or the missing rows. When the file is the 1.3.1 template, replace it |
| `_local/README.md` says the folder is safe to delete wholesale | Remove that sentence |
| `_local/` holds folders that neither the routing table, nor any project type, nor 1.3.1's own `plab-init-project/` accounts for | Nothing. They stay where they are |
| `LICENSE` names a holder other than the one stored for this owner | Nothing. Report only |
| `CODE_OF_CONDUCT.md` or `SECURITY.md` still holds the 1.3.1 template text | Replace it with the new text |
| The repository is public and GitHub's private vulnerability reporting is off | Nothing. Say where the setting is |
| A Python or Node project has tests or linting that would scan `_local/` | Add the exclusion |
| The type is `cad` and `.gitattributes` exists without the model lines | Add the lines |

## The dry run

With `--dry-run` the skill reads the repository and prints the report. It asks no questions. It marks each file that would need your answer, and lists the questions a real run would ask. It writes nothing, inside or outside the repository. Version 1.3.1 saved its preview in `_local/`, and this version does not.

## Rules

- A missing file or folder is created, and missing lines are added to the end of `.gitignore`. Nothing else happens without a yes.
- Every other change to an existing file is shown first, and each one needs its own yes.
- Nothing is moved, renamed or deleted. A folder from an older version, such as `AGENTS/` or `_agent-context/`, stays where it is.
- Nothing is committed or pushed, and no GitHub setting is changed.
- The first decision record is created only when the repository has none in `docs/internal/decisions/`, `docs/decisions/`, `docs/adr/` or `doc/adr/`.
- A community file is not created when the owner's public `.github` repository already supplies it.
- A second run with the same arguments adds nothing.

## The stored answer

| | |
|---|---|
| **What** | Who holds the copyright, one line for each GitHub owner, such as `example-owner: Example Holder` |
| **Where** | `~/.claude/plab-init-project.local.md`, for Claude Code and Codex alike |
| **When it is used** | When `LICENSE` is missing. The skill shows the stored name and asks whether it is still right. A correction replaces it |
| **When you are asked to approve it** | Claude Code protects this folder, so it may ask before the skill writes the file. If you refuse, the skill prints the line and goes on |
| **When nothing is stored** | When the repository has no GitHub owner. The skill then asks each time |

Edit or delete the file whenever you like.

## Files it reads

| File | Purpose | When it is missing |
|---|---|---|
| `references/` in the skill's folder | The file lists, texts and rules | The plugin is damaged. Install it again |
| Your project folder, ignored files included | To see what exists | Without Git in the folder, the run stops and asks you to run `git init` |
| The owner's `.github` repository on GitHub, through `gh` | To find shared community files, in the `public` profile | No community file is created, and the report says that the check did not run |
| The repository's private vulnerability reporting setting, through `gh` | One of the "Needs a look" conditions | The condition is not reported |
| `~/.claude/plab-init-project.local.md` | The stored answer | The skill asks |

## Scripts

`scripts/scaffold-check.py` checks this skill for its maintainers. A run of the skill never uses it.

| Mode | What it does |
|---|---|
| `text [skill-folder]` | Checks the skill's own files against 24 rules |
| `--self-test` | Proves that each of those rules can fail |
| `fixture <name> <folder>` | Builds a test repository: `empty`, `clone`, `faulty-1` or `faulty-2` |
| `snapshot <folder> <json>` | Records every path and hash, ignored files included |
| `compare <before> <after>` | Lists what was added, changed and removed between two snapshots |
| `result <folder> [before]` | Checks a finished scaffold for blanks, a missing import and wrong ignore rules |

| Exit code | Meaning |
|---|---|
| 0 | Clean |
| 1 | A finding, or a difference |
| 2 | The check could not run, or a rule cannot fail |

## Limits

- The skill is instructions that an agent follows, not a program. Read the report and the new files before you commit.
- This version was tried in throwaway repositories, so an unusual layout can still surprise it. Start with `--dry-run`.
- The number of lines it reports for `.gitignore` is the agent's own count, and it can be off.
- It does not tidy a `_local/` folder that already has files in it.
- `--license apache` downloads the license text from apache.org. Without a connection, no `LICENSE` is created.
- The warnings for `cad`, `writing` and `website` come from one or two real projects each.
