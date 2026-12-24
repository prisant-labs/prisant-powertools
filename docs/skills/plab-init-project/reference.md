# plab-init-project reference

Arguments, output, rules and limits of the skill. To use it, see [the guide](README.md). For real output, see the [examples](examples.md).

## Synopsis

```text
/plab-init-project [--profile minimal|standard|public] [--type general|code-python|code-node] [--license apache|--no-license] [--no-onboard] [--dry-run]
```

The skill is manual-only. Claude Code reads that from `disable-model-invocation: true` in `SKILL.md`, and Codex from `policy.allow_implicit_invocation: false` in `agents/openai.yaml`. Words such as "init" and "scaffold" are common in any talk about a repository, and the skill writes files into your project, so it never starts from a passing sentence.

## Arguments

| Argument | Values | Default | Effect |
|---|---|---|---|
| `--profile` | `minimal`, `standard` or `public` | `standard` | How much structure to create. See [the profiles](#the-profiles) |
| `--type` | `general`, `code-python` or `code-node` | `general` | Adds the files and ignore rules of a language. See [the project types](#the-project-types) |
| `--license apache` | The word `apache` | MIT | Creates an Apache-2.0 `LICENSE` instead of an MIT one |
| `--no-license` | A flag | Off | Creates no `LICENSE` |
| `--no-onboard` | A flag | Off | Skips the walk through the new files after they are created |
| `--dry-run` | A flag | Off | Walks through everything and creates nothing. See [the dry run](#the-dry-run) |

The skill works in the current folder. The folder must exist and must be writable. If Git is not set up there, the skill warns you and goes on.

The skill also asks for two things that are not options:

| Question | Used for |
|---|---|
| The project name | `{{PROJECT_NAME}}` in the seed files. It is the name you give, or the folder's name when you give none |
| A description | `{{DESCRIPTION}}` in the seed files |

The skill fills each placeholder in a seed file when it creates it. The others are `{{DATE}}` and `{{YEAR}}`, which come from the clock, and `{{PROFILE}}` and `{{LICENSE}}`, which come from your choices.

## The profiles

Each profile holds everything in the one before it. These are the items the skill creates, in the order it creates them, with directories before the files in them.

| Step | Path | Kind | Profiles | What it is |
|---|---|---|---|---|
| 1 | `CLAUDE.md` | file | all | Instructions for Claude Code: project context, rules, conventions, testing, development |
| 2 | `README.md` | file | all | The project overview |
| 3 | `CHANGELOG.md` | file | all | A changelog in the Keep a Changelog layout, with an `Unreleased` section |
| 4 | `LICENSE` | file | all, unless `--no-license` | MIT, or Apache-2.0 with `--license apache` |
| 5 | `.gitignore` | file | all | Common exclusions, the project type's exclusions, and always a `_local/` line |
| 6 | `_local/` | directory | all | Scratch space that Git ignores, for notes that stay on one computer |
| 7 | `_local/README.md` | file | all | A note saying what the folder is for |
| 8 | `AGENTS.md` | file | standard, public | Instructions for any AI agent. It follows the open format at agents.md |
| 9 | `DESIGN.md` | file | standard, public | A design system for agents that build interfaces, in the Google Stitch format. Delete it if the project has none |
| 10 | `docs/internal/decisions/` | directory | standard, public | Where decision records live |
| 11 | `docs/internal/decisions/README.md` | file | standard, public | What a decision record is, when to write one, and how agents use them. The records follow [MADR](https://adr.github.io/madr/) version 4 |
| 12 | `docs/internal/decisions/0001-initial-setup.md` | file | standard, public | The first record, which describes this setup |
| 13 | `docs/internal/backlog.md` | file | standard, public | A table with a header row and no entries |
| 14 | `docs/internal/release-plans/` | directory | standard, public | Where release plans go |
| 15 | `docs/internal/release-plans/_unassigned/` | directory | standard, public | The home of specifications and plans that have no release yet |
| 16 | `docs/releases/` | directory | standard, public | Public notes for each version |
| 17 | `CONTRIBUTING.md` | file | public | How to contribute |
| 18 | `CODE_OF_CONDUCT.md` | file | public | The Contributor Covenant, version 2.1 |
| 19 | `SECURITY.md` | file | public | How to report a vulnerability |
| 20 | `.github/PULL_REQUEST_TEMPLATE.md` | file | public | A template for pull requests |
| 21 | `.github/ISSUE_TEMPLATE/` | files | public | `bug_report.yml`, `feature_request.yml` and `config.yml` |

`docs/internal/` is always tracked by Git, and `_local/` is always ignored. The decision records live in `docs/internal/decisions/`, never in `docs/decisions/` and never in a per-agent `DECISIONS.md`.

The `minimal` profile stops at step 7, with `CLAUDE.md` as its only file of instructions. `AGENTS.md` and the files after it need `standard` or `public`. The full text of every seed file is in `references/seed-templates.md`, and the trees are in `references/folder-spine.md`.

### Three names that are easy to confuse

| Name | What it is | Read by |
|---|---|---|
| `AGENTS.md`, a file | The open format for instructions to AI agents. Its rules are agent-neutral | Any agent, such as Claude, Codex, Cursor and Windsurf |
| `CLAUDE.md`, a file | Claude Code's own instructions for the project. It adds to `AGENTS.md` | Claude Code only |
| `_local/_session-logs/`, a folder | Where session logs go. The skill does not create it. The first skill that writes a log does | Written by [`/plab-wrap-session`](../plab-wrap-session/README.md), read by [`/plab-continue-session`](../plab-continue-session/README.md) |

The skill does not touch `.claude/agents/`, which holds subagent definitions. Earlier versions created an `_agent-context/` folder and a per-agent `CONTEXT.md` and `TODO.md`. The skill no longer creates any of them, and it leaves old ones where they are.

## The project types

A type adds files and ignore rules on top of the profile. The skill does not overwrite anything.

| Type | Adds to the project | Adds to `.gitignore` |
|---|---|---|
| `general` | Nothing | Nothing |
| `code-python` | `src/__init__.py`, `tests/__init__.py`, `pyproject.toml`, `.python-version` | `__pycache__/`, `*.py[cod]`, `*.egg-info/`, `.venv/`, `dist/`, `build/`, `.pytest_cache/`, `.mypy_cache/`, `.ruff_cache/` and a few more |
| `code-node` | `src/`, `package.json`, `.nvmrc` | `node_modules/`, `dist/`, `build/`, `*.tsbuildinfo`, the `.env.*.local` files and `coverage/` |

To add a type, add a section to `references/project-types.md` with the files it creates and the ignore lines it adds. `SKILL.md` needs no change.

## Output

The skill prints one line for each item, and then a summary.

```text
Initializing agentic development infrastructure...
Profile: standard | Type: general

Created: AGENTS.md
Exists:  README.md
Updated: .gitignore (appended 14 entries)

Summary: Created N files/directories, skipped M existing, updated K.
```

| Line | Means |
|---|---|
| `Created:` | The item did not exist, and the skill made it |
| `Exists:` | The item was there, and the skill left it alone |
| `Updated:` | The skill added missing lines to `.gitignore`. It is the only existing file the skill ever changes |
| `would create:` | The same as `Created:`, in a dry run |

`, updated K` appears in the summary only when `.gitignore` changed. The skill does not list a parent folder such as `docs/` on a line of its own. It lists only the folders it creates for a purpose, such as `docs/releases/`.

Where an old layout exists, the line says so. A project with `docs/decisions/` gets `Exists: docs/decisions/ (legacy location)`. One with `AGENTS/` gets `Exists: AGENTS/ (legacy location)`. One with `_agent-context/` gets `Exists: _agent-context/ (legacy location - no longer scaffolded)`.

### The reports

| Report | Where | When |
|---|---|---|
| The dry-run report | `_local/plab-init-project/plab-init-project_dry-run_YYYY-MM-DD.md` | With `--dry-run` |
| The onboarding report | `_local/plab-init-project/plab-init-project_onboard_YYYY-MM-DD.md` | After a normal run, unless `--no-onboard` |

A real run adds `_local/` to `.gitignore`, so both reports stay on your computer. A dry run changes nothing else, so in a new project git does not ignore its report yet. Do not commit it.

## The dry run

With `--dry-run` the skill goes through the whole creation sequence and creates nothing. It prints `would create:` or `Exists:` for each item and saves the same list in the dry-run report.

## Onboarding

Unless you pass `--no-onboard`, the skill walks you through the files it created: the purpose of the project, its conventions, its technology and its design system. It records your answers and what it changed in the onboarding report. It changes only files that it created in this run. A file that already existed is not offered, even when you ask.

## Rules

### What happens to a file that exists

For every item, the skill does one of two things. It creates an item that is missing and prints `Created:`, or it skips one that exists and prints `Exists:`. It never modifies, merges or overwrites existing content, with one exception.

| Item | Rule |
|---|---|
| `.gitignore` | The skill appends every line of the base template and the type's lines that are missing. It never repeats a line and never removes one. It prints `Updated: .gitignore (appended N entries)`. It always makes sure the file holds `_local/`, and that is not optional |
| `AGENTS.md` | Not an exception. An existing `AGENTS.md` is skipped. It holds an agent's highest-priority instructions, and no rule says what a merge would add, or how a second run would avoid adding it twice |
| An old `docs/decisions/` | Left alone. The skill creates `docs/internal/decisions/` beside it when the profile needs it. Move the records yourself, and update their links |
| An old `AGENTS/` | Left alone. Move `AGENTS/session-log/` into `_local/_session-logs/` yourself, and put the per-agent files away, because they repeat `AGENTS.md` and `CLAUDE.md` |
| An old `_agent-context/` | Left alone. Move `_agent-context/session-log/` into `_local/_session-logs/`, and remove `_agent-context/` from Git yourself |

Running again is safe. A second run reports `Exists:` for everything and a summary of `Created 0`. Raising the profile, for example from `standard` to `public`, adds only the new profile's items.

### What the skill never does

- It never commits the files it creates.
- It always reports what it created and what it skipped.
- It uses relative paths in the files it writes.
- It creates a directory before the files in it.
- It never writes `docs/decisions/` or a per-agent `DECISIONS.md`.
- It never writes a session log folder. Logs are local notes and go to `_local/_session-logs/`.

## Files it reads

| File | Purpose | When it is missing |
|---|---|---|
| `references/folder-spine.md`, in the plugin | The trees and the order of creation | The plugin is damaged. Install it again |
| `references/seed-templates.md`, in the plugin | The text of every seed file | As above |
| `references/reconciliation-rules.md`, in the plugin | How to treat what already exists | As above |
| `references/project-types.md`, in the plugin | What each type adds | As above |
| Your project folder | The skill looks for an existing structure before it creates anything | A folder that does not exist or is not writable stops the run |

## Scripts

The skill has no script. Its contract is its text, so there is nothing to run and no exit code.

## Limits

- The skill gives every project the same layout. A project that keeps its agent instructions in another way should not use it.
- It adds `DESIGN.md` to every standard and public project, whether or not the project has a screen.
- It leaves the build, test and run sections of `AGENTS.md` and the testing and development sections of `CLAUDE.md` as placeholders when you skip onboarding. The skill does not read your code to fill them.
- `--license apache` points at the standard Apache-2.0 text at apache.org, with the year and the project name substituted. The skill does not hold the text itself.
- The skill does not commit anything. Review the files and commit them yourself.
