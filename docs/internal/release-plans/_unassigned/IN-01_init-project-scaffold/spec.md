---
id: IN-01
title: "plab-init-project 1.4.0: a scaffold that fits the project and never surprises the repository"
type: spec
status: draft
created: 2026-12-23
updated: 2026-12-23
linked-effort: "the maintainer's decision walk on plab-init-project, 2026-12-09 to 2026-12-22, and the trial runs and research behind it"
linked-plan: null
linked-release: null
ac-count: 26
source-count: 11
requires-human-review: true
priority: P2
---

# Spec: plab-init-project 1.4.0, a scaffold that fits the project and never surprises the repository

## Task Summary

**Status:** draft. Nothing is built, and the build waits for the maintainer to accept this spec
**Last updated:** 2026-12-23 by claude (Opus 5.6)
**Linked plan:** not yet planned
**Open questions:** 6 (D2 to D7). Each has a default that the criteria below assume
**Revisions:** 0

### Acceptance Criteria Fulfillment

- [ ] **AC-1** - Each profile creates exactly its listed files
- [ ] **AC-2** - Each project type adds exactly its listed items
- [ ] **AC-3** - `CLAUDE.md` loads `AGENTS.md` in every profile
- [ ] **AC-4** - The six `_local/` folders and the routing table exist after a run
- [ ] **AC-5** - The `_local/` ignore line is in place before the folder is created
- [ ] **AC-6** - A dry run writes nothing anywhere
- [ ] **AC-7** - Every run reports the same three lists
- [ ] **AC-8** - Each "Needs a look" condition is found when present
- [ ] **AC-9** - No existing file changes without a yes, except `.gitignore`
- [ ] **AC-10** - Nothing is moved, renamed or deleted
- [ ] **AC-11** - A second run adds nothing
- [ ] **AC-12** - Existing decision records are used, not duplicated
- [ ] **AC-13** - The first decision record adopts MADR and holds no name the skill did not ask for
- [ ] **AC-14** - The license holder is asked for once per GitHub owner and confirmed each time
- [ ] **AC-15** - No personal name ships in the skill
- [ ] **AC-16** - The code of conduct is the real 3.0 text, with a contact
- [ ] **AC-17** - The security policy promises no response time
- [ ] **AC-18** - Community files already supplied by the owner's `.github` repository are not duplicated
- [ ] **AC-19** - The check command is asked for and used in two files
- [ ] **AC-20** - The language is detected, not chosen
- [ ] **AC-21** - `.gitattributes` is added without asking only in a new repository
- [ ] **AC-22** - `.worktreeinclude` is offered and off by default
- [ ] **AC-23** - The generated `AGENTS.md` states the private-folder rule
- [ ] **AC-24** - The template defects found in 1.3.1 are gone
- [ ] **AC-25** - A retired project type stops the run with an explanation
- [ ] **AC-26** - A live run in a real new repository is accepted by the maintainer

### Currently In Progress

None.

---

## Purpose

`plab-init-project` sets a repository up for work with coding agents. Version 1.3.1 works, but the maintainer does not yet trust it enough to use it. A trial on 2026-12-09 followed the file list exactly, and showed that the faults are in what the templates say, not in how the agent follows them [S2]. Comparison with common practice then found further gaps, chiefly in how agent files are loaded, in the community files and in line endings [S3].

This spec defines the version that closes those gaps. It covers creating files and reporting on what is already there. It does not cover reorganizing a `_local/` folder that already has files in it, which gets a spec of its own (D1).

## Scope

### In Scope

1. The files and folders each profile and each project type creates.
2. The contents that the created files must have, and must not have.
3. How the skill treats a repository that already holds files, including a fresh clone.
4. The report, with and without `--dry-run`.
5. The questions the skill asks, and the one answer it stores.
6. The skill's own three documentation pages, its `HISTORY.md`, and the places in this repository that describe its arguments.

### Non-Goals

1. **Reorganizing an existing `_local/` folder.** Moving files needs an inventory, a map of every path, a backup and the maintainer's written approval. That is a separate spec, planned as IN-02 (reorganize `_local/`) and not yet written. Until it is built, no version of this skill moves a file.
2. **A scaffold script.** The trial gave no reason for one, because the agent followed the file list exactly [S1, S2].
3. **Creating application code.** `uv init`, `npm init`, `create-tauri-app` and similar tools do that better [S3].
4. **Repairing other repositories.** That work was done separately, in one pull request per repository.
5. **Creating GitHub issues for decisions.** ADR-0002 keeps the repository authoritative [S4].
6. **Making the skill start on its own.** It stays manual-only in both harnesses.
7. **Settings for other people's preferences.** The design frame in `AGENTS.md` rules that out [S5].

## Users / Actors

| Actor | Role | Interaction |
|---|---|---|
| Maintainer | Owner of the repository being set up | Clones a repository in a terminal, starts a session there, types `/plab-init-project`, answers the questions and reads the report |
| Running agent (Claude Code or Codex) | Runs the skill | Looks at the repository, asks, creates the files and reports |
| Later agents | Readers of the result | Load `AGENTS.md` at the start of every session |

## Requirements

### What gets created

1. There are three profiles. `minimal` holds what an agent and a license need, `standard` adds decision records, and `public` adds the files visitors expect. `standard` stays the default [S1, S6].
2. There are eight project types, named for what the project is for: `agent-plugin`, `desktop-app`, `editor-plugin`, `website`, `cad`, `writing`, `data-catalog` and `general` [S1]. The tables under Behavior are the full list of what each one adds.
3. `AGENTS.md` is in every profile, including `minimal`. `CLAUDE.md` loads it with an import [S1]. Claude Code reads `AGENTS.md` by itself only when a repository has no `CLAUDE.md`, and it ignores an import written inside a code span or a code block [S7].
4. The private folder is named `_local/`, never `.local/`, because file-sync programs often skip names that start with a dot [S1].
5. `_local/` holds six folders from the start, and a `README.md` whose table says what belongs in each one and names the folders that appear later, on first use. The maintainer chose the two together, because a visible folder reminds a person as well as an agent [S1].
6. Language is detected from the project's own files. It adds ignore lines, never starter code [S1, S3].
7. Files that 1.3.1 creates and nobody fills in are dropped: `docs/internal/backlog.md`, the two empty release folders, and `DESIGN.md` for project types without an interface [S2, S3].

### What the files say

8. A generated file holds no empty section and no instruction to fill something in later. A section whose answer is not known is left out [S3].
9. `AGENTS.md` puts the project's one check command first [S3].
10. `AGENTS.md` says that a tracked file never cites a file inside `_local/`, because nobody else has it. Naming the folder is allowed [S1].
11. The first decision record adopts MADR, uses its full template, and opens with a one-line answer headed "In short". Optional sections may be dropped when they would hold only padding [S1, S8].
12. The code of conduct is the Contributor Covenant 3.0. That text requires a way to report a problem, so the file is not created without a contact [S1, S9].
13. The security policy promises no response time, because one person maintains these projects [S1, S3].

### How it treats what is already there

14. A fresh clone of a repository that already has a few files is the normal case, not the exception [S1]. No separate flag exists for it [S1].
15. The skill makes two kinds of change without asking about each one: it creates a missing file, and it adds missing lines to the end of `.gitignore`. Every other change to an existing file is shown first and needs a yes [S1, S6].
16. Three creations also need a yes: `.gitattributes` in a repository that already has work in it, `.worktreeinclude`, and `LICENSE`, whose holder must be confirmed [S1, S3].
17. A question that gets no answer means the change is not made. [model-inference]
18. `--dry-run` prints the report and writes nothing at all, inside or outside the repository. Version 1.3.1 saves its preview inside the repository [S1, S6].

### What it stores

19. Nothing about the maintainer is built into the skill. It asks who holds the copyright, stores the answer per GitHub owner on that computer, and confirms the stored answer on each run [S1].

## Acceptance Criteria

Each criterion names how it is checked. **Run** means a run in a throwaway fixture repository, with the listing or the files compared afterwards. **Text** means a check of the skill's own files, which needs no run. The fixtures are described under Behavior.

**AC-1:** In the empty fixture, each profile with `--type general` creates exactly the paths in the profile table, and no others. Check: run. [S1]

**AC-2:** For each project type, the skill's file list matches the project type table row for row, and a `standard` run of `desktop-app` and of `writing` in the empty fixture creates those rows. Check: text and run. [S1]

**AC-3:** In every profile, the created `CLAUDE.md` has the bare line `@AGENTS.md`, outside any code span or code block. Check: run. [S1, S7]

**AC-4:** After a run in any profile, `_local/` holds the six core folders, and `_local/README.md` has one table row for each core folder and each later folder listed under Behavior, plus one for each folder the project type adds. Check: run. [S1]

**AC-5:** The skill's creation order puts the `_local/` line into `.gitignore` before anything is created inside `_local/`. Check: text. [S2]

**AC-6:** A `--dry-run` leaves the world unchanged. [S1, S2]
  Given: any fixture, and a full listing with file hashes of the repository, including ignored files, and of the stored-answer file
  When: `/plab-init-project --dry-run` finishes
  Then: both listings are identical to the ones taken before. `git status` alone is not enough, because it does not show ignored files

**AC-7:** Every run, dry or real, reports three lists named "Would add" (or "Added"), "Already fine" and "Needs a look", and each path the scaffold covers appears in exactly one of them. Check: run. [S1]

**AC-8:** In the faulty fixture, the report's "Needs a look" list names each condition in the "Needs a look" table that the fixture contains, and names none that it does not. Check: run. [S1, S2, S3]

**AC-9:** In the faulty fixture, with every question left unanswered, the only existing file whose content differs after a real run is `.gitignore`, and its original lines are unchanged and in their original order. Check: run. [S1, S6]

**AC-10:** After a real run in the faulty fixture, every path that existed before still exists, including folders in `_local/` that the routing table does not name. Check: run. [S1]

**AC-11:** A second real run straight after the first, with the same answers, adds nothing and changes no file. Check: run. [S6]

**AC-12:** In a repository that already has decision records, in `docs/internal/decisions/` or another common location, the skill creates no second records folder and no record whose number is taken. Check: run. [S2, S3]

**AC-13:** The created `0001-use-madr.md` records the choice of MADR, has the "In short" line, and names as decision-maker only a person the skill asked for. Check: run. [S1, S2]

**AC-14:** The license holder is asked for and remembered. [S1]
  Given: no stored answer for the repository's GitHub owner
  When: the skill runs twice in repositories of that owner
  Then: the first run asks who holds the copyright and stores the answer under that owner, and the second shows the stored name and asks for confirmation before it writes `LICENSE`

**AC-15:** The skill's files contain no personal or organization name as a default, an example or a placeholder value for the license holder, the decision-maker or a contact. Check: text. [S1]

**AC-16:** The created `CODE_OF_CONDUCT.md` matches the published Contributor Covenant 3.0 text, apart from its marked placeholders, keeps its attribution and license lines, and has the contact the maintainer gave. With no contact, the file is not created and the report says why. Check: run. [S1, S9]

**AC-17:** The created `SECURITY.md` names a private way to report and contains no number of hours or days. Check: run. [S1, S3]

**AC-18:** When the owner's shared `.github` repository already supplies a community file, the skill does not create a copy, and lists it under "Already fine" with its source. When that repository cannot be read, the report says that the check did not run. Check: run. [S1, S10]

**AC-19:** The check command the maintainer gives appears first under "Commands" in `AGENTS.md` and, in the `public` profile, in `CONTRIBUTING.md`. With no answer, neither file has an empty commands section. Check: run. [S1, S3]

**AC-20:** With a `pyproject.toml` present, the Python lines in the language table are added to `.gitignore`; with a `package.json`, the Node lines; with neither, none. No source folder or package file is created in any case. Check: run. [S1, S3]

**AC-21:** `.gitattributes` is created without a question only when every tracked file is one this skill could itself have created. Otherwise the skill asks first, and says that existing files may show as changed. Check: run. [S3]

**AC-22:** `.worktreeinclude` is created only after a yes, and then holds exactly `.env`, `.env.local`, `CLAUDE.local.md` and `.claude/settings.local.json`. Check: run. [S1, S11]

**AC-23:** The created `AGENTS.md` says that `_local/` is skipped by search, that its `README.md` is the way in, and that a tracked file never cites a file inside it. Check: run. [S1]

**AC-24:** None of the defects in the 1.3.1 defect table remains in the skill's files. Check: text. [S2]

**AC-25:** `--type code-python` or `--type code-node` stops before writing anything, says that the type is gone, and says that the language is now detected. Check: run. [model-inference: see D2]

**AC-26:** The maintainer runs the installed version in one real new repository and records whether the result was accepted. Check: the maintainer's own words, in this spec's Revisions. [model-inference: this spec's own test design]

## Behavior / Examples

### What each profile creates

| Path | minimal | standard | public |
|---|---|---|---|
| `AGENTS.md`, `CLAUDE.md`, `README.md`, `CHANGELOG.md`, `LICENSE` | yes | yes | yes |
| `.gitignore`, `.gitattributes` | yes | yes | yes |
| `.worktreeinclude` | offered | offered | offered |
| `_local/README.md` and the folders `ideas/`, `research/`, `design/`, `plans/`, `audits/`, `evidence/` | yes | yes | yes |
| `docs/internal/decisions/README.md`, `docs/internal/decisions/0001-use-madr.md` | no | yes | yes |
| `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md` | no | no | yes |
| `.github/PULL_REQUEST_TEMPLATE.md`, and `bug_report.yml`, `feature_request.yml` and `config.yml` in `.github/ISSUE_TEMPLATE/` | no | no | yes |

`--license apache` and `--no-license` keep their 1.3.1 meaning. A clone does not carry the `_local/` folders, because Git ignores them. Running the skill again puts them back.

### What each project type adds

| Type | Folders in `_local/`, every profile | Tracked files, `standard` and `public` | Ignore lines | Lines in the "Gotchas" section of `AGENTS.md` |
|---|---|---|---|---|
| `agent-plugin` | none | none | `_output/` | Validate the plugin before a commit. Never edit a generated manifest by hand. A skill's folder name matches the name in its `SKILL.md`. A plugin's own `CLAUDE.md` is not loaded for people who install it |
| `desktop-app` | `_releases/`, `backup/`, `sandbox/` | `DESIGN.md` | `target/`, `node_modules/`, `dist/` | Run the checks for both halves. Edit `src-tauri/src/lib.rs`, not `main.rs`. Treat a change in `src-tauri/capabilities/` as a security change |
| `editor-plugin` | `_test-vaults/`, `marketplace/` | `DESIGN.md`, only if the plugin has an interface | `node_modules/`, `main.js` | Test in a throwaway vault, never a real one. Keep `manifest.json` and `versions.json` in step. Obsidian release tags have no `v` |
| `website` | `pages/` | `DESIGN.md` | `node_modules/`, `dist/` | Name the preview command and the build command. Never edit the built output |
| `cad` | `calibration/`, `models/` | none | `*.FCBak`, `*-backups/` | Say which files are sources and which are exports. Never rewrite a binary model. Record the tool version and printer settings used in a test |
| `writing` | `corpus/`, `drafts/` | `STYLE.md` | none | Name the folder that holds the manuscript. Do not rewrite prose unless asked. Follow `STYLE.md`. Name the export command |
| `data-catalog` | none | `data/README.md` | none | Name the schema and the command that checks it. Check every entry before a commit. Never edit a generated index by hand |
| `general` | none | none | none | none |

`cad` also adds `*.stl`, `*.3mf` and `*.step` to `.gitattributes` as binary. A gotcha that names a command is written only when the command is known, as requirement 8 says. The Tauri lines for `desktop-app` are written only when `src-tauri/` exists, and the Obsidian lines for `editor-plugin` only when the project is an Obsidian plugin. [model-inference]

### What a detected language adds

| Found | Ignore lines | Offered, never automatic |
|---|---|---|
| `pyproject.toml` | `__pycache__/`, `*.py[cod]`, `.venv/`, `.pytest_cache/`, `.ruff_cache/`, `dist/` | A setting that tells pytest to skip `_local/` |
| `package.json` | `node_modules/`, `dist/`, `coverage/`, `*.tsbuildinfo` | A setting that tells the linter to skip `_local/` |

### What the `_local/README.md` table says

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

The file also says that only the owner's own backups protect the folder, how to name a dated file, and when to move something to `docs/internal/`: when tracked work needs to cite it, when it still applies after the session, or when someone without that computer would need it.

### What `.gitignore` always holds

`_local/`, `.env`, `.env.*`, `!.env.example`, `CLAUDE.local.md`, `.claude/settings.local.json` and `.claude/worktrees/`. The last three are missing from 1.3.1.

### The "Needs a look" conditions

This list is closed. A condition that is not in it is not reported, so that a report can be checked against it.

| Condition | What the skill offers |
|---|---|
| `CLAUDE.md` exists and does not load `AGENTS.md`, or the import sits in a code span or a code block | Add the line `@AGENTS.md` |
| `AGENTS.md` is larger than 32,768 bytes, where Codex stops reading | Nothing. Report only |
| Files inside `_local/` are tracked by Git | Nothing. Report only |
| `_local/README.md` says the folder is safe to delete wholesale | Replace the file with the new routing table |
| `_local/` holds folders that the routing table does not name | Nothing. They stay where they are |
| `LICENSE` names a holder other than the confirmed one | Nothing. Report only |
| `CODE_OF_CONDUCT.md` or `SECURITY.md` still holds the 1.3.1 template text | Replace it with the new text |
| The repository is public and GitHub's private vulnerability reporting is off | Nothing. Say where the setting is |
| A Python or Node project has tests or linting that would scan `_local/` | Add the exclusion |

### The defects in 1.3.1

All were found in the trial or the later reading, and confirmed in the 1.3.1 files on 2026-12-23.

| Defect | Where |
|---|---|
| `CLAUDE.md` does not import `AGENTS.md`, so Claude never loads it | `seed-templates.md`, the `CLAUDE.md` template |
| The first decision record names the plugin's old name, "prisant-utilities" | `seed-templates.md`, lines 298 and 303 |
| Two templates name "jp" as decision-maker | `seed-templates.md`, lines 252 and 286 |
| `_local/README.md` says the folder is "Safe to delete wholesale", although it holds session logs | `seed-templates.md`, line 546 |
| `{{TYPE}}` is used but never defined | `seed-templates.md`, line 608 |
| A code block inside the `AGENTS.md` template ends the template early | `seed-templates.md`, lines 95 to 135 |
| `0001-initial-setup.md` collides with an existing record 0001 | `folder-spine.md`, step 12 |
| A dry run saves a report inside the repository | `SKILL.md`, line 67 |
| `_local/` can be created before any ignore line covers it | The trial's dry run |
| Three per-machine paths are not ignored | `seed-templates.md`, the `.gitignore` template |
| The preview tells the reader to run `/plab-init-project`, not the full name the installed plugin answers to | `seed-templates.md`, the dry-run report template |

### The fixtures

- **Empty:** a new Git repository with no files.
- **Fresh clone:** a repository holding a `README.md`, a `LICENSE` and a `.gitignore`.
- **Faulty:** an existing repository with a `CLAUDE.md` that only mentions `AGENTS.md`, an `AGENTS.md`, a `_local/` holding an unlisted folder and the 1.3.1 `README.md`, a decision record numbered 0001, a `pyproject.toml` with tests, and a `.gitignore` without `_local/`.

### Example 1: The maintainer's usual start

The maintainer creates a repository on GitHub with a README and a license, clones it and types `/plab-init-project`. The skill proposes a project type from what it sees, and asks for a one-line description, the check command and the license holder. It shows the stored holder for that GitHub owner and gets a yes. It creates what is missing and reports `README.md` and `LICENSE` under "Already fine" (AC-1, AC-7, AC-14).

### Example 2: An existing repository, previewed first

```text
Would add      .gitattributes (asks first), docs/internal/decisions/README.md
Already fine   AGENTS.md, LICENSE, README.md
Needs a look   CLAUDE.md does not load AGENTS.md
               offer: add the line @AGENTS.md
```

Nothing has been written. On a real run the skill shows the change to `CLAUDE.md` and waits for a yes. If none comes, the file stays as it was (AC-6, AC-8, AC-9).

## Non-Functional Requirements

| Category | Requirement | Source |
|---|---|---|
| Licensing | The Contributor Covenant is under CC BY-SA 4.0, not this plugin's MIT license. Wherever its text ships, its attribution and license line stay with it | [S9] |
| Safety | The skill never commits, pushes or changes a GitHub setting | [S6] |
| Portability | The skill behaves the same in Claude Code and Codex | [S5] |
| Privacy | The stored answer never enters a repository except as the `LICENSE` line it was asked for | [S1] |

## Revisions

| Date | Author | Type | Description |
|------|--------|------|-------------|
| 2026-12-23 | claude | added | Initial draft created |

## Sources & Evidence

- **[S1]** The maintainer's rulings in the decision walk of 2026-12-09 to 2026-12-22, sixteen decisions in three rounds. They cover: no scaffold script; the offered `.worktreeinclude` and its four entries; `AGENTS.md` in `minimal`; a MADR adoption record as the first record; the full MADR template; a license holder that is asked for, stored, confirmed and never built in; community files after checking for shared ones, at best-practice quality; project types by purpose; the `_local/` name, its table and its six folders; the rule on citing private files; and a `--dry-run` that stays. Maintainer-local record. Class A.
- **[S2]** Three trial runs of version 1.3.1 on 2026-12-09: a dry run and a real run in a new repository, and a dry run in a clone of this one. The real run was predicted to make 15 items; it made 14, skipped the `_local/` that the dry run had already created, left `README.md` alone and committed nothing. Maintainer-local record. Class A.
- **[S3]** The research report of 2026-12-09 on scaffolding for agent-ready repositories, and the comparison of 2026-12-22 between common practice and the maintainer's own repositories, which the maintainer read and answered. Several of its points rest on one or two example repositories. Maintainer-local record. Class B.
- **[S4]** `docs/internal/decisions/0002-repository-is-authoritative.md`. Class A.
- **[S5]** `AGENTS.md`, the design frame and the conventions. Class A.
- **[S6]** `skills/plab-init-project/` at version 1.3.1: `SKILL.md`, `references/folder-spine.md`, `references/project-types.md`, `references/reconciliation-rules.md` and `references/seed-templates.md`. Class A.
- **[S7]** Claude Code documentation, "How Claude remembers your project" - `https://code.claude.com/docs/en/memory` - read 2026-12-23. Class A.
- **[S8]** MADR 4.0.0 - `https://github.com/adr/madr/releases`. Class A.
- **[S9]** Contributor Covenant 3.0 - `https://www.contributor-covenant.org/version/3/0/code_of_conduct/` - read 2026-12-23. Its attribution section states the CC BY-SA 4.0 license, and its reporting section holds a placeholder that the project must fill. Class A.
- **[S10]** GitHub documentation on default community health files - `https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file`. Class A.
- **[S11]** Claude Code documentation on worktrees - `https://code.claude.com/docs/en/worktrees` - read 2026-12-23. Class A.

### Unverified Claims

- "A question that gets no answer means the change is not made." - appears in Requirements, 17.
- "`--type code-python` or `--type code-node` stops before writing anything, says that the type is gone, and says that the language is now detected." - appears in AC-25, and waits on D2.
- "The maintainer runs the installed version in one real new repository and records whether the result was accepted." - appears in AC-26.
- "The Tauri lines for `desktop-app` are written only when `src-tauri/` exists, and the Obsidian lines for `editor-plugin` only when the project is an Obsidian plugin." - appears in Behavior.
- The gotcha lines for `cad`, `writing` and `website` rest on one or two repositories each. Expect to change them after use.
- No study was found on whether visible empty folders help an agent find files. That choice rests on the maintainer's experience.

## Open Questions / Decisions

Each open item has a recommendation, and the criteria above are written as if it were accepted. A different answer changes only the criteria it names.

| ID | Title | Resolution | Status | Updated |
|----|-------|------------|--------|---------|
| D1 | One spec or two | Two. This one covers creating files | Decided | 2026-12-23 |
| D2 | What the two retired types do | (none) | Open | 2026-12-23 |
| D3 | What happens with no `--type` | (none) | Open | 2026-12-23 |
| D4 | Whether the onboarding step stays | (none) | Open | 2026-12-23 |
| D5 | The license holder with no GitHub owner | (none) | Open | 2026-12-23 |
| D6 | Where Codex finds the stored holder | (none) | Open | 2026-12-23 |
| D7 | Whether this is version 1.4.0 or 2.0.0 | (none) | Open | 2026-12-23 |

### D1: One spec or two (Decided)

**Summary.** Whether creating files and reorganizing an existing `_local/` belong in one spec.

**Context.** The maintainer ruled that nothing may move without a strict, approved plan, and the walk record sent that rule to the 1.4.0 spec. This part alone needs twenty-six criteria.

**Options / approaches.**

* **Option A:** One spec. Everything arrives together, and the safe part waits for the risky part.
* **Option B:** Two specs. The skill becomes usable sooner, and existing folders stay as they are until the second is built.

**Recommendation.** B. The maintainer's usual start is a fresh clone, which has nothing to move, and reorganizing is the only part that touches real files.

---

> **Maintainer decision:** Delegated 2026-12-23 by jprisant
>
> * **Status:** Decided
> * **Choice:** B, chosen by the agent under the maintainer's delegation. The maintainer did not pick an option.
> * **Reasoning:** The maintainer's words were "Re the init project spec decision, consult advisor and move forward based on your best judgement". The advisor also recommended B.
> * **Follow-up:** Write IN-02 (reorganize `_local/`) with the approved-plan rule. Its plan must hold the list of folders with file counts, the map from old paths to new, every file that mentions an old path, any name clash, the backup and undo, and the approval, quoted and dated.
> * **Decided by / date:** claude, by delegation from jprisant / 2026-12-23

### D2: What the two retired types do (Open)

**Summary.** What happens when someone types `--type code-python` or `--type code-node`.

**Context.** Both types leave in this version, because the project tools do their job better.

**Desired outcome.** Nobody gets a scaffold they did not expect.

**Options / approaches.**

* **Option A:** Stop, write nothing, and explain that the language is now detected.
* **Option B:** Treat both as `general` and carry on with a note.

**Recommendation.** A. It costs one retyped command, and B quietly gives something other than what was asked for. Affects AC-25.

---

> **Maintainer decision:** _(pending)_
>
> * **Status:** Open
> * **Choice:** (none)
> * **Reasoning:** (none)
> * **Decided by / date:** (none)

### D3: What happens with no `--type` (Open)

**Summary.** Whether the skill assumes `general` or proposes a type.

**Context.** Version 1.3.1 assumes `general` without saying so. With eight types, that default would often be wrong.

**Desired outcome.** The right type, without having to remember the list.

**Options / approaches.**

* **Option A:** Propose a type from what the repository holds, and ask. With no answer, use `general`.
* **Option B:** Always use `general` unless the flag is given.

**Recommendation.** A. It is one short question at a moment when the skill is asking others anyway. Affects Example 1 only.

---

> **Maintainer decision:** _(pending)_
>
> * **Status:** Open
> * **Choice:** (none)
> * **Reasoning:** (none)
> * **Decided by / date:** (none)

### D4: Whether the onboarding step stays (Open)

**Summary.** Version 1.3.1 ends with a walk through the new files, and saves a report of it. `--no-onboard` skips that.

**Context.** The step exists because the old templates left sections to fill in. Requirement 8 removes those sections, and the questions now come before the files are written.

**Desired outcome.** No step that has nothing left to do.

**Options / approaches.**

* **Option A:** Remove the step, its report and `--no-onboard`.
* **Option B:** Keep the step, without the saved report.

**Recommendation.** A. The questions it asked are now asked first, where the answers can shape the files. If B is chosen, one criterion is added for it.

---

> **Maintainer decision:** _(pending)_
>
> * **Status:** Open
> * **Choice:** (none)
> * **Reasoning:** (none)
> * **Decided by / date:** (none)

### D5: The license holder with no GitHub owner (Open)

**Summary.** The holder is stored per GitHub owner, and a repository that is not on GitHub yet has none.

**Context.** The maintainer usually clones, so this is the rare case.

**Desired outcome.** A correct `LICENSE`, and no answer stored under the wrong name.

**Options / approaches.**

* **Option A:** Ask every time and store nothing.
* **Option B:** Ask which owner the repository will belong to, and store under that.

**Recommendation.** A. It cannot store a wrong answer. Adds a case to AC-14.

---

> **Maintainer decision:** _(pending)_
>
> * **Status:** Open
> * **Choice:** (none)
> * **Reasoning:** (none)
> * **Decided by / date:** (none)

### D6: Where Codex finds the stored holder (Open)

**Summary.** The page the maintainer accepted puts the stored answer in `~/.claude/plab-init-project.local.md`, which is Claude Code's folder. The skill also runs in Codex.

**Context.** Two files could disagree about who holds a copyright.

**Desired outcome.** One answer, whichever agent asks.

**Options / approaches.**

* **Option A:** Both agents read and write that one file.
* **Option B:** Each agent keeps its own file.

**Recommendation.** A. Whether Codex may write there depends on its own permission settings, which is not checked yet. If it may not, it asks each time. Affects AC-14 under Codex.

---

> **Maintainer decision:** _(pending)_
>
> * **Status:** Open
> * **Choice:** (none)
> * **Reasoning:** (none)
> * **Decided by / date:** (none)

### D7: Whether this is version 1.4.0 or 2.0.0 (Open)

**Summary.** This version removes two values of `--type`, and perhaps `--no-onboard`. Under strict semantic versioning, that is a breaking change.

**Context.** The maintainer and the agent have called it 1.4.0 throughout. The number belongs to the skill, not to the plugin.

**Desired outcome.** A number that tells the maintainer what to expect.

**Options / approaches.**

* **Option A:** 1.4.0. The maintainer is the only user, and does not use the skill yet.
* **Option B:** 2.0.0. It follows the rule literally.

**Recommendation.** A. Nobody depends on the removed values, and 1.3.1 also removed an argument without a major version. Affects no criterion.

---

> **Maintainer decision:** _(pending)_
>
> * **Status:** Open
> * **Choice:** (none)
> * **Reasoning:** (none)
> * **Decided by / date:** (none)
