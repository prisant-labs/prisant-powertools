# Seed templates

The text of every file this skill creates. Each file is finished when it is written: a line whose answer is not known is left out, never left blank.

## Contents

- [How to use a template](#how-to-use-a-template)
- [Files for agents](#files-for-agents): `CLAUDE.md`, `AGENTS.md`
- [Files for people](#files-for-people): `README.md`, `CHANGELOG.md`, `LICENSE`
- [The private folder](#the-private-folder): `_local/README.md`
- [Decision records](#decision-records)
- [Community files](#community-files)
- [Files a project type adds](#files-a-project-type-adds): `DESIGN.md`, `STYLE.md`, `data/README.md`
- [Git files](#git-files): `.gitignore`, `.gitattributes`, `.worktreeinclude`

## How to use a template

1. Replace each variable with its value.
2. A line marked `[only if ...]` is written without its mark when the condition holds, and left out when it does not. A mark on a heading covers its whole section, down to the next heading.
3. A heading left with nothing under it is left out too.
4. A template that names a file which this repository keeps under another name or in another place names the real one. That covers `CHANGELOG.md`, `LICENSE` and the decision records folder. Leave out the sentence about an "Unreleased" section when the real changelog has none.
5. The text between the two rows of four backticks is the file. The backticks are not part of it.

| Variable | Where the value comes from |
|---|---|
| `{{PROJECT_NAME}}` | The name of the project's folder |
| `{{DESCRIPTION}}` | The maintainer's one sentence about the project |
| `{{DATE}}` | Today, as `YYYY-MM-DD` |
| `{{YEAR}}` | This year |
| `{{LICENSE}}` | `MIT`, or `Apache-2.0` with `--license apache`. For a `LICENSE` that already exists, the license it holds |
| `{{HOLDER}}` | The confirmed copyright holder. Never guess it |
| `{{CHECK_COMMAND}}` | The one command that checks everything, as the maintainer gave it |
| `{{DECISION_MAKER}}` | The person the maintainer named. Never an agent, and never a guess |
| `{{GOTCHAS}}` | The sentences for the project type that apply, from `project-types.md`, one bullet for each |
| `{{CONDUCT_CONTACT}}` | How to report a conduct problem, as the maintainer gave it |

---

## Files for agents

### CLAUDE.md

````markdown
# Claude Code instructions

The instructions for this repository are in AGENTS.md, which every coding agent reads. The next line loads them.

@AGENTS.md
````

The `@AGENTS.md` line must stand alone, outside any code span or code block. Claude Code ignores an import written inside one.

### AGENTS.md

````markdown
# {{PROJECT_NAME}}

{{DESCRIPTION}}    [only if a description was given]

## Commands    [only if a check command was given]

- Check everything: `{{CHECK_COMMAND}}`

## Where things are

- `_local/` is private to this computer. Git ignores it and most searches skip it, so start at `_local/README.md`, which says what each folder holds.
- A tracked file never cites a file inside `_local/`, because nobody else has that file. Naming the folder is fine.
- Decisions are in `docs/internal/decisions/`. Read them before you change how the project is built, and add a record when you make such a change.    [only if the profile is standard or public]
- `CHANGELOG.md` lists what a user would notice. Add to its "Unreleased" section.

## Rules

- Run the check command before you say that work is done.    [only if a check command was given]
- Write commit messages in the conventional form: `feat:`, `fix:`, `docs:`, `chore:`.
- Never commit a password, a key or an `.env` file.

## Gotchas    [only if at least one sentence for the project type applies]

{{GOTCHAS}}
````

When the repository already keeps its decision records in another folder, the "Decisions are in" line names that folder.

---

## Files for people

### README.md

````markdown
# {{PROJECT_NAME}}

{{DESCRIPTION}}    [only if a description was given]

[CHANGELOG.md](CHANGELOG.md) says what changed and when.

## License    [only if a LICENSE exists or was created]

{{LICENSE}}. See [LICENSE](LICENSE).
````

### CHANGELOG.md

````markdown
# Changelog

Changes that a user of this project would notice. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- The project's first files.
````

### LICENSE, for MIT

````text
MIT License

Copyright (c) {{YEAR}} {{HOLDER}}

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
````

### LICENSE, for Apache-2.0

Download the text from https://www.apache.org/licenses/LICENSE-2.0.txt, and do not write it from memory. In its appendix, replace the copyright notice with `Copyright {{YEAR}} {{HOLDER}}`. If the download fails, create no `LICENSE`, and say so under "Not added, and why".

---

## The private folder

### _local/README.md

````markdown
# _local/

This folder is private to this computer. Git ignores it, so nobody else gets these files and Git does not back them up. Only your own backups protect them. **Do not delete the whole folder:** it holds session logs and decision records.

## What goes where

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

## Names

Start a dated file with its date: `2026-12-24_short-title.md`. Files then sort in the order they were written.

## When to move something to docs/internal/

Move it when any of these is true:

- Tracked work needs to cite it.
- It still applies after the session that wrote it.
- Someone without this computer would need it.
````

Add one row to the table for each folder the project type adds. The rows are in `project-types.md`.

---

## Decision records

### docs/internal/decisions/README.md

````markdown
# Decision records

One file for each decision about how this project is built, in the [MADR 4.0.0](https://adr.github.io/madr/) format. [The first record](0001-use-madr.md) says why.

## What goes here

- A choice that shapes the project and is hard to undo.
- A choice between real options, where someone would later ask why.
- A choice that looks like a mistake and is not one.

A small choice that is easy to undo does not need a record.

## File names

Use the next free number and a short title: `0002-use-sqlite.md`.

## The life of a record

A record starts as `proposed` and becomes `accepted` or `rejected`. An accepted record is history, so do not rewrite it. When a decision changes, write a new record, and mark the old one `superseded by ADR-0002`, with the new record's number. A decision that no longer applies and has no replacement is `deprecated`.
````

### docs/internal/decisions/0001-use-madr.md

````markdown
---
status: accepted
date: {{DATE}}
decision-makers: [{{DECISION_MAKER}}]    [only if a name was given]
---

# Record decisions as MADR files

**In short:** Decisions about how this project is built are written down as short Markdown files in this folder, in the MADR 4.0.0 format.

## Context and Problem Statement

People and coding agents both change this project. Neither can tell a deliberate choice from an accident unless the reason is written down. Where and how should decisions be recorded?

## Decision Drivers

- An agent must find the decisions without being told where they are.
- A record must show the options that were turned down, so that they are not proposed again.
- Records must live with the code and need no other service.

## Considered Options

- MADR files in the repository
- An issue for each decision
- No records

## Decision Outcome

Chosen option: "MADR files in the repository", because it is the only option that keeps the reasons beside the code and in a fixed shape.

### Consequences

- Good, because an agent reads the same records as a person.
- Bad, because a record takes a few minutes to write.

### Confirmation

A change to how the project is built arrives with a record, or names the record it follows.

## Pros and Cons of the Options

### MADR files in the repository

- Good, because the records have the same history and backups as the code.
- Bad, because nobody is reminded to write one.

### An issue for each decision

- Good, because a discussion can happen in the same place.
- Bad, because a clone does not carry the issues.

### No records

- Good, because it costs nothing now.
- Bad, because settled questions come back.

## More Information

The format is described at https://adr.github.io/madr/.
````

---

## Community files

`CODE_OF_CONDUCT.md` has its own file, `code-of-conduct.md`, because its text is under a different license.

### CONTRIBUTING.md

````markdown
# Contributing to {{PROJECT_NAME}}

Thank you for helping.

## Make a change

1. Fork the repository and create a branch.
2. Make your change.
3. Run `{{CHECK_COMMAND}}` and fix what it reports.    [only if a check command was given]
4. Commit with a message in the conventional form, such as `fix: handle an empty file`.
5. Open a pull request that says what changed and why.

## Report a bug

[Open an issue](../../issues/new/choose). Say what you did, what you expected and what happened.

## Conduct    [only if a code of conduct exists, was created, or comes from the owner's .github repository]

This project has a code of conduct. The Code of conduct link on the repository's main page has the text.
````

When a line is left out, number the steps again.

### SECURITY.md

````markdown
# Security policy

Please do not report a vulnerability in a public issue. Report it privately on the repository's Security tab, with "Report a vulnerability".

Say how to reproduce the problem and what someone could do with it. One person maintains this project, so there is no promised response time.
````

### .github/PULL_REQUEST_TEMPLATE.md

````markdown
**What this changes, and why:**

**How it was checked:**
````

### .github/ISSUE_TEMPLATE/bug_report.yml

````yaml
name: Bug Report
description: Report a bug or unexpected behavior
labels: ["bug"]
body:
  - type: textarea
    id: description
    attributes:
      label: Description
      description: What happened? What did you expect to happen?
    validations:
      required: true
  - type: textarea
    id: steps
    attributes:
      label: Steps to Reproduce
      description: How can we reproduce this?
    validations:
      required: true
  - type: textarea
    id: environment
    attributes:
      label: Environment
      description: OS, version, relevant tools
````

### .github/ISSUE_TEMPLATE/feature_request.yml

````yaml
name: Feature Request
description: Suggest a new feature or improvement
labels: ["enhancement"]
body:
  - type: textarea
    id: problem
    attributes:
      label: Problem
      description: What problem does this solve?
    validations:
      required: true
  - type: textarea
    id: solution
    attributes:
      label: Proposed Solution
      description: How should this work?
    validations:
      required: true
````

### .github/ISSUE_TEMPLATE/config.yml

````yaml
blank_issues_enabled: true
````

---

## Files a project type adds

### DESIGN.md

````markdown
# Design

Settled design decisions are recorded here. None is settled yet. Work in progress is in the private `_local/design/` folder.
````

### STYLE.md

````markdown
# Style

Settled rules on voice and spelling are recorded here. None is settled yet.
````

### data/README.md

````markdown
# Data

This folder holds the catalog's entries.
````

When the maintainer names a schema, add this sentence with its path: "Each entry follows the schema in `path/to/schema`."

---

## Git files

### .gitignore

````text
# System
.DS_Store
Thumbs.db
Desktop.ini

# Editors
.vscode/
.idea/
*.swp
*.swo
*~

# Private to this computer
_local/
.env
.env.*
!.env.example
CLAUDE.local.md
.claude/settings.local.json
.claude/worktrees/
````

Then the lines for the project type and for each detected language, from `project-types.md`. Write each line once.

### .gitattributes

````text
* text=auto eol=lf
````

With `--type cad`, add these lines:

```text
*.stl binary
*.3mf binary
*.step binary
```

### .worktreeinclude

````text
.env
.env.local
CLAUDE.local.md
.claude/settings.local.json
````

This file lists the ignored files that Claude Code copies into a new worktree. Keep it to these four lines. A longer list would copy private notes into every worktree.
