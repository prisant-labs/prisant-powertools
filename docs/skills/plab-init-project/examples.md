# plab-init-project examples

Real runs with their real output, from 2026-12-16, on a Git copy of a small sample project called Tally. [Tally](../../tutorials/examples/tally/README.md) counts the words in a folder of text files. Nothing here comes from a committed sample, because the skill has none and runs no script. The runs were not interactive, so each message also gave the project name and a one-sentence description, which the skill would otherwise ask for, and passed `--no-onboard`. The skill's reply is shown as the agent printed it. Long text is trimmed, and `[...]` marks each cut. To use the skill, start with [the guide](README.md). For every option, see the [reference](reference.md).

## How to read what the skill creates

<!-- outcome: ok -->

This is what the standard profile left in the copy of Tally in the next example, drawn from the folder on disk. Two of the files Tally already had are shown, and its script and notes are left out. The second part is the start of the `AGENTS.md` that the skill wrote, as it stands in that folder.

````text
tally/
  CLAUDE.md
  AGENTS.md
  DESIGN.md
  README.md                 (Tally's own, untouched)
  CHANGELOG.md
  LICENSE
  .gitignore                (Tally's own, with 14 lines added)
  _local/
    README.md
  docs/
    internal/
      backlog.md
      decisions/
        README.md
        0001-initial-setup.md
      release-plans/
        _unassigned/
    releases/
````

````markdown
# tally

> Counts the words in a folder of text files.

## Project Overview

*Brief description of the project, its purpose, and key technologies.*

## Build and Test Commands

*Commands an agent should know to build, run, and test this project.*

```bash
# Build
# Test
# Run
```

## Code Style

*Coding conventions, formatters, linters.*

## Conventions

- Use conventional commits (`feat:`, `fix:`, `docs:`, `chore:`)
- See `CLAUDE.md` for Claude Code-specific rules
````

The name and the description came from your answers. The italic lines are sections that only you can write, because the skill does not read your code. The conventions below them are fixed text.

## How to set up a project that already has files

<!-- outcome: ok -->

The copy of Tally had a README, a `.gitignore` with one line in it, a script and two sample notes. It had one commit. The message asked for the standard profile, the general type and the MIT licence:

```text
/plab-init-project --no-onboard
```

The skill printed this list:

```text
Initializing agentic development infrastructure...
Profile: standard | Type: general | License: MIT

Created: CLAUDE.md
Exists:  README.md
Created: CHANGELOG.md
Created: LICENSE
Updated: .gitignore (appended 14 entries)
Created: _local/
Created: _local/README.md
Created: AGENTS.md
Created: DESIGN.md
Created: docs/internal/decisions/
Created: docs/internal/decisions/README.md
Created: docs/internal/decisions/0001-initial-setup.md
Created: docs/internal/backlog.md
Created: docs/internal/release-plans/
Created: docs/internal/release-plans/_unassigned/
Created: docs/releases/

Summary: Created 14 files/directories, skipped 1 existing, updated 1.
```

After the list, it said what it had checked and what you may want to change:

```text
What I checked (high confidence, verified):
- No `{{...}}` placeholders are left anywhere in the project.
- Git now ignores `_local/` (confirmed with `git check-ignore`).
- `README.md` is unchanged.
- `.gitignore` keeps your `_output/` line, only gained lines, and still uses Windows (CRLF) line endings.
- The history still has one commit, "Add Tally".

Things you may want to change:
- `DESIGN.md` can go. Tally is a command-line tool with no screens [...]
- Two folders are empty, so git won't track them yet. They are `docs/internal/release-plans/_unassigned/`
  and `docs/releases/`. [...]
- The new files still have placeholder sections. I didn't fill them in because you used `--no-onboard`.
  The sections still to write are the build, test and run commands in `AGENTS.md` and the testing and
  development sections in `CLAUDE.md`. [...]
```

Notice three things. The README is `Exists:` and was not touched. `.gitignore` is the one existing file that changed, and it only gained lines, so the `_output/` line you had is still there. The last note matters: with `--no-onboard`, the build and test sections stay blank, and a later run does not offer to fill them, so you write them yourself.

Nothing was committed. The new files are untracked until you commit them.

## How to add the public files to a project

<!-- outcome: ok -->

The same folder, now with the standard files, needed what an open-source project has. This run asked for the public profile:

```text
/plab-init-project --profile public --no-onboard
```

The skill found everything from the standard profile and added what was missing:

```text
Initializing agentic development infrastructure...
Profile: public | Type: general

Exists:  CLAUDE.md
Exists:  README.md
Exists:  CHANGELOG.md
Exists:  LICENSE
Exists:  .gitignore
Exists:  _local/
Exists:  _local/README.md
Exists:  AGENTS.md
Exists:  DESIGN.md
Exists:  docs/internal/decisions/
Exists:  docs/internal/decisions/README.md
Exists:  docs/internal/decisions/0001-initial-setup.md
Exists:  docs/internal/backlog.md
Exists:  docs/internal/release-plans/
Exists:  docs/internal/release-plans/_unassigned/
Exists:  docs/releases/
Created: CONTRIBUTING.md
Created: CODE_OF_CONDUCT.md
Created: SECURITY.md
Created: .github/PULL_REQUEST_TEMPLATE.md
Created: .github/ISSUE_TEMPLATE/bug_report.yml
Created: .github/ISSUE_TEMPLATE/feature_request.yml
Created: .github/ISSUE_TEMPLATE/config.yml

Summary: Created 7 files/directories, skipped 16 existing.
```

Notice that sixteen items from the standard profile are `Exists:`, and the skill created seven. It lists the issue templates as files, and it does not give `.github/` a line of its own.

One file now says something that is no longer true. `docs/internal/decisions/0001-initial-setup.md` records that the project was set up with the `standard` profile. The skill never edits a file that exists, so it still says that. To record the change, write a new decision record that replaces the first.

## How to run it again

<!-- outcome: empty -->

In the same session, the agent ran the skill a second time with the same arguments:

```text
/plab-init-project --profile public --no-onboard
```

```text
Initializing agentic development infrastructure...
Profile: public | Type: general

Exists:  CLAUDE.md
Exists:  README.md
[...]
Exists:  .github/ISSUE_TEMPLATE/feature_request.yml
Exists:  .github/ISSUE_TEMPLATE/config.yml

Summary: Created 0 files/directories, skipped 23 existing.
```

Nothing was created, and nothing was changed. Seven items created in the second example plus sixteen skipped there make the twenty-three skipped here. The agent also compared a hash of every file before and after the run, and the two matched. `.gitignore` was not marked `Updated:`, because it already held every line of the base template, including `_local/`.

That is the answer to "is it safe to run twice?". Run it again whenever you are unsure, and read the summary line. A run that creates nothing is not a failure.

## How to fill the sections the skill left blank

<!-- outcome: ok -->

The first example passed `--no-onboard`, so the build, test and run sections of `AGENTS.md` stayed as the text above shows. A later run will not offer to fill them, because onboarding changes only files that the same run created. Write them yourself. For Tally, the agent that ran the skill said what belongs there:

```text
Tally already has useful content for them: `python tally.py notes --top 5`, the Python 3.10
requirement, and the `ignore.txt` skip list. [...] `tally.py` reads `ignore.txt` from the folder you run
it in, not from the script's own folder. [...] `AGENTS.md` should mention it when you write the run
commands.
```

Take such a note as a starting point and check it against your code. Without onboarding, the skill has said what to write and has not written it.

## How to read the summary line

<!-- outcome: ok -->

Each run above ended in one line. Put side by side, they show how to tell what happened:

```text
Summary: Created 14 files/directories, skipped 1 existing, updated 1.
Summary: Created 7 files/directories, skipped 16 existing.
Summary: Created 0 files/directories, skipped 23 existing.
```

The first run created fourteen items, skipped Tally's README, and changed `.gitignore`. Only the first line has `updated`, because only that run touched an existing file. The three numbers add up to the item list: fourteen, one and one are the sixteen items of the standard profile, and sixteen and seven are the twenty-three of the public one. When `Created` is not what you expected, read the `Exists:` lines above it. The skill does not say why a file exists, only that it does.
