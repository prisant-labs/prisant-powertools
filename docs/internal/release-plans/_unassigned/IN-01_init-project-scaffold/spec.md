---
id: IN-01
title: "plab-init-project 1.4.0: a scaffold that fits the project and never surprises the repository"
type: spec
status: committed
created: 2026-12-23
updated: 2026-12-24
linked-effort: "the maintainer's decision walk on plab-init-project, 2026-12-09 to 2026-12-22, and the trial runs and research behind it"
linked-plan: implementation-plan.md
linked-release: null
ac-count: 30
source-count: 11
requires-human-review: false
priority: P2
---

# Spec: plab-init-project 1.4.0, a scaffold that fits the project and never surprises the repository

## Task Summary

**Status:** committed. The maintainer accepted this spec on 2026-12-24. Nothing is built yet
**Last updated:** 2026-12-24 by claude (Opus 5.6)
**Linked plan:** `implementation-plan.md`, approved by the maintainer on 2026-12-24
**Open questions:** 0
**Revisions:** 4

### Acceptance Criteria Fulfillment

- [ ] **AC-1** - Each profile creates exactly its listed files
- [ ] **AC-2** - Each project type adds exactly its listed items
- [ ] **AC-3** - `CLAUDE.md` loads `AGENTS.md` in every profile
- [ ] **AC-4** - The six `_local/` folders and the routing table exist after a run
- [ ] **AC-5** - The `_local/` ignore line is in place before the folder is created
- [ ] **AC-6** - A dry run writes nothing anywhere
- [ ] **AC-7** - Every run reports the same four lists
- [ ] **AC-8** - Each "Needs a look" condition is found when present
- [ ] **AC-9** - No existing file changes without a yes, except `.gitignore`
- [ ] **AC-10** - Nothing is moved, renamed or deleted
- [ ] **AC-11** - A second run adds nothing
- [ ] **AC-12** - Existing decision records are used, not duplicated
- [ ] **AC-13** - The first decision record adopts MADR and names only a person the skill asked for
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
- [ ] **AC-25** - An unknown project type stops the run and lists the valid ones
- [ ] **AC-26** - A live run in a real new repository is accepted by the maintainer
- [ ] **AC-27** - No created file has an empty section, a fill-in instruction or an unreplaced variable
- [ ] **AC-28** - `.gitattributes` holds the line-ending rule, and the model lines for `cad`
- [ ] **AC-29** - `.env.example` is never ignored by the lines the skill adds
- [ ] **AC-30** - The skill's documentation describes this version and no retired option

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
11. The first decision record adopts MADR and uses its full template [S1, S8]. It opens with a one-line answer headed "In short" [S3]. Optional sections may be dropped when they would hold only padding [S8]. It is created only when the repository has no decision record at all [S1].
12. The code of conduct is the Contributor Covenant 3.0. That text requires a way to report a problem, so the file is not created without a contact [S1, S9].
13. The security policy promises no response time, because one person maintains these projects [S1, S3].

### How it treats what is already there

14. A fresh clone of a repository that already has a few files is the normal case, not the exception [S1]. The skill needs no separate flag for it [S3].
15. The skill makes two kinds of change without asking about each one: it creates a missing file, where a file under another usual name or in another usual place is not missing, and it adds missing lines to the end of `.gitignore`. Every other change to an existing file is shown first and needs a yes [S1, S6].
16. Three creations also need a yes: `.gitattributes` in a repository that already has work in it [S3], `.worktreeinclude` [S1], and `LICENSE`, whose holder must be confirmed [S1].
17. A question that gets no answer means the change is not made. [model-inference]
18. `--dry-run` prints the report and writes nothing at all, inside or outside the repository [S1, S3]. Version 1.3.1 saves its preview inside the repository [S6]. A dry run asks no questions, and marks each item that a real run would ask about. [model-inference]

### What it stores

19. Nothing about the maintainer is built into the skill. It asks who holds the copyright, stores the answer on that computer, and confirms the stored answer before using it [S1]. The answer is stored per GitHub owner, so that two accounts can differ [S3].

## Acceptance Criteria

Each criterion names how it is checked. **Run** means a run in a throwaway fixture repository, with the listing or the files compared afterwards. **Text** means a check of the skill's own files, which needs no run. The fixtures, and the answers called "full answers" and "no answers", are described under Behavior.

**AC-1:** In the empty fixture, with full answers, each profile with `--type general` creates exactly the paths in the profile table, and no others. Check: run. [S1]

**AC-2:** For each project type, the skill's file list matches the project type table row for row, and a `standard` run of `desktop-app` and of `writing` in the empty fixture creates the folders, tracked files and ignore lines of those rows. Check: text and run. [S1]

**AC-3:** In every profile, the created `CLAUDE.md` has the bare line `@AGENTS.md`, outside any code span or code block. Check: run. [S1, S7]

**AC-4:** After a run in any profile in the empty fixture, `_local/` holds the six core folders, and `_local/README.md` has one table row for each folder listed under Behavior, plus one for each folder the project type adds. Check: run. [S1]

**AC-5:** The skill's creation order puts the `_local/` line into `.gitignore` before anything is created inside `_local/`. Check: text. [S2]

**AC-6:** A `--dry-run` leaves the world unchanged. [S1, S2]
  Given: any fixture, and a full listing with file hashes of the repository, including ignored files, and of the stored-answer file
  When: `/plab-init-project --dry-run` finishes
  Then: both listings are identical to the ones taken before. `git status` alone is not enough, because it does not show ignored files

**AC-7:** Every run, dry or real, reports four lists named "Would add" (or "Added"), "Already fine", "Needs a look" and "Not added, and why", and each path the scaffold covers appears in exactly one of them. Check: run. [S3]

**AC-8:** For each condition in the "Needs a look" table, a run in a fixture that has it lists it, and a run in the empty fixture does not. The condition about GitHub's own setting is checked once by hand, against a repository where the setting is off. Check: run. [S1, S2, S3]

**AC-9:** In the first faulty fixture, with no answers, the only existing file whose content differs after a real run is `.gitignore`, and its original lines are unchanged and in their original order. Check: run. [S1, S6]

**AC-10:** After a real run in the first faulty fixture, every path that existed before still exists, including folders in `_local/` that the routing table does not name. Check: run. [S1]

**AC-11:** A second real run straight after the first, with the same answers, adds nothing and changes no file. Check: run. [S6]

**AC-12:** Existing decision records are left as the only ones. [S1, S3]
  Given: a repository with at least one decision record in `docs/internal/decisions/`, `docs/decisions/`, `docs/adr/` or `doc/adr/`
  When: a `standard` run finishes
  Then: no new record exists, no second records folder exists, and the report says which folder it found

**AC-13:** The created `0001-use-madr.md` records the choice of MADR and has the "In short" line, and its `decision-makers` field holds the name the maintainer gave, or is absent when none was given. Check: run. [S1, S2, S3]

**AC-14:** The license holder is asked for, remembered and used. [S1, S3]
  Given: two repositories of one GitHub owner, neither with a `LICENSE`, and no stored answer for that owner
  When: the skill runs in one and then in the other
  Then: the first run asks who holds the copyright and stores the answer under that owner, the second shows the stored name and asks for confirmation, and both `LICENSE` files name the confirmed holder. In a repository with no GitHub owner, the skill asks, writes the confirmed name into `LICENSE` and leaves the stored-answer file unchanged

**AC-15:** The skill's files contain no personal or organization name as a default, an example or a placeholder value for the license holder, the decision-maker or a contact. Check: text. [S1]

**AC-16:** The created `CODE_OF_CONDUCT.md` matches the published Contributor Covenant 3.0 text, apart from its marked placeholders, keeps its attribution and license lines, and has the contact the maintainer gave. With no contact, the file is not created and the report says why. Check: run. [S1, S9]

**AC-17:** The created `SECURITY.md` names a private way to report and contains no number of hours or days. Check: run. [S3]

**AC-18:** When the owner's shared `.github` repository already supplies a community file, the skill does not create a copy, and lists it under "Already fine" with its source. When that repository cannot be read, the skill creates no community file and says under "Not added, and why" that the check did not run. Check: run, once against an owner who has such a repository and once with GitHub access switched off. [S1, S10]

**AC-19:** The check command the maintainer gives appears first under "Commands" in `AGENTS.md` and, in the `public` profile, in `CONTRIBUTING.md`. Check: run. [S3]

**AC-20:** With a `pyproject.toml` present, the Python lines in the language table are added to `.gitignore`; with a `package.json`, the Node lines; with neither, none. No source folder or package file is created in any case. Check: run. [S1, S3]

**AC-21:** `.gitattributes` is created without a question only when every tracked file is one this skill could itself have created. Otherwise the skill asks first, and says that existing files may show as changed. Check: run, in the fresh clone and in the first faulty fixture. [S3]

**AC-22:** `.worktreeinclude` is created only after a yes, and then holds exactly `.env`, `.env.local`, `CLAUDE.local.md` and `.claude/settings.local.json`. Check: run. [S1, S11]

**AC-23:** The created `AGENTS.md` says that `_local/` is skipped by search, that its `README.md` is the way in, and that a tracked file never cites a file inside it. Check: run. [S1]

**AC-24:** None of the defects in the 1.3.1 defect table remains in the skill's files. Check: text. [S2]

**AC-25:** A `--type` value that is not in the project type table stops the run before anything is written, and the message lists the eight valid types. The two retired types get no message of their own. Check: run. [model-inference: from the answer to D2]

**AC-26:** The maintainer runs the installed version in one real new repository and accepts the result. Check: the maintainer's own words, in this spec's Revisions. [model-inference: this spec's own test design]

**AC-27:** With full answers and with no answers, no created file has a heading with nothing under it, an instruction to fill something in later, or an unreplaced `{{...}}` variable. Check: run. [S3]

**AC-28:** A created `.gitattributes` holds `* text=auto eol=lf`, and with `--type cad` also marks `*.stl`, `*.3mf` and `*.step` as binary. Check: run. [S3]

**AC-29:** After a run, `git check-ignore .env.example` reports nothing and `git check-ignore .env` reports a match, including in a repository whose `.gitignore` already held `!.env.example` alone. Check: run. [S3]

**AC-30:** The skill's three documentation pages, its `HISTORY.md` entry and its row in `docs/status-skills.md` describe the arguments of this version, and none of them offers a retired one. Check: text. [S5]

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

This is the result with full answers. `--license apache` and `--no-license` keep their 1.3.1 meaning. A clone does not carry the `_local/` folders, because Git ignores them. Running the skill again puts them back.

### What each project type adds

| Type | Folders in `_local/`, every profile | Tracked files, `standard` and `public` | Ignore lines | Sentences in the "Gotchas" section of `AGENTS.md` |
|---|---|---|---|---|
| `agent-plugin` | none | none | `_output/` | Run `claude plugin validate .` before a commit. Never edit a generated manifest by hand. A skill's folder name matches the name in its `SKILL.md`. A plugin's own `CLAUDE.md` is not loaded for people who install it, so their instructions belong in a skill |
| `desktop-app` | `_releases/`, `backup/`, `sandbox/` | `DESIGN.md` | `target/`, `node_modules/`, `dist/` | Run the checks for both halves. Edit `src-tauri/src/lib.rs`, not `main.rs`. Treat a change in `src-tauri/capabilities/` as a security change |
| `editor-plugin` | `_test-vaults/`, `marketplace/` | `DESIGN.md`, only if the plugin has an interface | `node_modules/`, `main.js` | Test in a vault under `_local/_test-vaults/`, never a real one. Keep `manifest.json` and `versions.json` in step. Obsidian release tags have no `v` |
| `website` | `pages/` | `DESIGN.md` | `node_modules/`, `dist/` | Never edit the built output. Change the source and rebuild. With an answer: the preview and build commands |
| `cad` | `calibration/`, `models/` | none | `*.FCBak`, `*-backups/` | Never rewrite a binary model. Change its source and export again. Record the tool version and printer settings used in a test. With an answer: which files are the sources |
| `writing` | `corpus/`, `drafts/` | `STYLE.md` | none | Do not rewrite prose unless asked. Follow `STYLE.md`, except in `minimal`. With an answer: the manuscript folder and the export command |
| `data-catalog` | none | `data/README.md` | none | Check every entry before a commit. Never edit a generated index by hand. With an answer: the schema and the command that checks entries |
| `general` | none | none | none | none |

`cad` also adds the three model lines in AC-28 to `.gitattributes`. A sentence marked "with an answer" is left out when the question gets none. The Tauri sentences for `desktop-app` are written only when `src-tauri/` exists, and the Obsidian sentences for `editor-plugin` only when the project is an Obsidian plugin. The ignore lines of a type are always added. [model-inference]

The skill writes these sentences only into an `AGENTS.md` it creates. In a repository that already has one, it adds a type's missing files and ignore lines and leaves `AGENTS.md` alone. [model-inference]

Three tracked files start almost empty, and say so in finished sentences [model-inference]:

| File | What it says at the start |
|---|---|
| `DESIGN.md` | Settled design decisions are recorded here. None is settled yet. Work in progress is in the private `_local/design/` folder. It invents no colors or fonts, as the 1.3.1 file does |
| `STYLE.md` | Settled rules on voice and spelling are recorded here. None is settled yet |
| `data/README.md` | This folder holds the catalog's entries. It adds the schema, when the maintainer names one |

### What the skill asks

A question is asked only when its answer is needed for a file this run would create or change.

| Question | Asked when | With no answer |
|---|---|---|
| Which project type? The skill proposes one | `--type` is not given | `general` (D3) |
| What is this project, in one sentence? | `README.md` or `AGENTS.md` is missing | The sentence is left out |
| Which one command checks everything? | `AGENTS.md` or `CONTRIBUTING.md` is missing | No commands section |
| The facts a project type asks for, in one question | `AGENTS.md` or a tracked file of the type will be created, and the type has some | Those sentences are left out |
| Who holds the copyright? Or: is this stored name still right? | `LICENSE` is missing | No `LICENSE` |
| Who made this decision? | `0001-use-madr.md` will be created | No `decision-makers` field |
| How should someone report a conduct problem? | `CODE_OF_CONDUCT.md` will be created, or holds the 1.3.1 text and could be replaced | No new `CODE_OF_CONDUCT.md` |
| Add `.gitattributes`? | The repository already has work in it | No `.gitattributes` |
| Add `.worktreeinclude`? | It is missing | No `.worktreeinclude` |
| Apply this offered change? One question for each | A "Needs a look" condition has an offer | The file stays as it is |

The rows on what happens with no answer are [model-inference], from requirement 17.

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
| `_status/` | Written by `plab-current-status`. Keep | on first use |
| `_shipped/` | Written by `plab-ship`. Keep | on first use |

The file also says that only the owner's own backups protect the folder, how to name a dated file, and when to move something to `docs/internal/`: when tracked work needs to cite it, when it still applies after the session, or when someone without that computer would need it.

### What `.gitignore` always holds

`_local/`, `.env`, `.env.*`, `!.env.example`, `CLAUDE.local.md`, `.claude/settings.local.json` and `.claude/worktrees/`. Version 1.3.1 has only the first two, and two narrower `.env` lines.

`.env.*` and `!.env.example` are added together and in that order, unless both are already there in that order. Git lets the last matching line win, so adding `.env.*` alone at the end would ignore `.env.example` again.

The system and editor lines of 1.3.1 stay. Its `dist/` and `build/` lines go, because the project type or the language now adds what is needed. [model-inference]

### The "Needs a look" conditions

This list is closed. A condition that is not in it is not reported, so that a report can be checked against it.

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

### The defects in 1.3.1

All were found in the trial, the later reading or the review of this draft, and confirmed in the 1.3.1 files on 2026-12-23.

| Defect | Where |
|---|---|
| `CLAUDE.md` does not import `AGENTS.md`, so Claude never loads it | `seed-templates.md`, the `CLAUDE.md` template |
| `LICENSE` names the project as the copyright holder, not a person or an organization | `seed-templates.md`, lines 510 and 533 |
| The first decision record names the plugin's old name, "prisant-utilities" | `seed-templates.md`, lines 298 and 303 |
| Two templates name "jp" as decision-maker | `seed-templates.md`, lines 252 and 286 |
| `_local/README.md` says the folder is "Safe to delete wholesale", although it holds session logs | `seed-templates.md`, line 546 |
| `{{TYPE}}` is used but never defined | `seed-templates.md`, line 608 |
| A code block inside a template ends the template early, in two templates | `seed-templates.md`, lines 95 to 135 and 201 to 278 |
| `0001-initial-setup.md` collides with an existing record 0001 | `folder-spine.md`, step 12 |
| A dry run saves a report inside the repository | `SKILL.md`, line 67 |
| `_local/` can be created before any ignore line covers it | The trial's dry run |
| Three per-machine paths and most `.env` variants are not ignored | `seed-templates.md`, the `.gitignore` template |
| The preview tells the reader to run `/plab-init-project`, not the full name the installed plugin answers to | `seed-templates.md`, the dry-run report template |

### The fixtures

- **Empty:** a new Git repository with no files and no remote.
- **Fresh clone:** a repository with a GitHub remote, a `README.md` and a `.gitignore`. Example 1 is this case. AC-14 uses two of them.
- **First faulty:** an existing repository with a `CLAUDE.md` that only mentions `AGENTS.md`, an `AGENTS.md`, a `_local/` holding an unlisted folder and the 1.3.1 `README.md`, with those files not tracked, a decision record numbered 0001, a `pyproject.toml` with tests, and a `.gitignore` without `_local/`.
- **Second faulty:** an existing repository with an `AGENTS.md` over 32,768 bytes, a tracked file inside `_local/`, a `LICENSE` naming a different holder from the stored one, the 1.3.1 `CODE_OF_CONDUCT.md` and `SECURITY.md`, a `_local/README.md` with no table, and a `.gitattributes` without the model lines, run with `--type cad`.

**Full answers** means that every question gets an answer and every offer gets a yes. **No answers** means that every question is left unanswered.

A session hook on the maintainer's computer writes to `_local/_session-logs/_capture/` when a session ends. Listings leave that one folder out, because the skill does not write it.

### Example 1: The maintainer's usual start

The maintainer creates a repository on GitHub with a README, clones it and types `/plab-init-project`. The skill proposes a project type from what it sees, and asks for the check command, the decision-maker and `.worktreeinclude`. It shows the license holder stored for that GitHub owner and gets a yes. It creates what is missing and lists `README.md` under "Already fine" (AC-1, AC-7, AC-14).

### Example 2: An existing repository, previewed first

```text
Would add      .gitattributes (asks first), docs/internal/decisions/README.md, ...
Already fine   AGENTS.md, LICENSE, README.md, ...
Needs a look   CLAUDE.md does not load AGENTS.md
               offer: add the line @AGENTS.md
Not added      docs/internal/decisions/0001-use-madr.md
               this repository already has decision records
```

The lists are shortened here. An existing `.gitignore` that gets new lines is listed under "Added", with the number of lines. Nothing has been written. On a real run the skill shows the change to `CLAUDE.md` and waits for a yes. If none comes, the file stays as it was (AC-6, AC-8, AC-9).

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
| 2026-12-23 | claude | clarified | An independent review of the draft found fifteen problems, and all were fixed. The main ones: AC-12 now bars a first record where any exists, as the maintainer ruled; the report has a fourth list; the questions, the second faulty fixture and the `.gitattributes` content are written out; AC-27 to AC-30 are new; and proposals the maintainer never ruled on are no longer credited to the maintainer. |
| 2026-12-23 | claude | changed | The maintainer answered D2, D3 and D7. AC-25 no longer treats the two retired types as a special case. It now covers any unknown type. |
| 2026-12-24 | claude | changed | The maintainer accepted D4, D5, D6 and the spec as a whole, and the status is now `committed`. AC-14 gains the case of a repository with no GitHub owner, from D5. |
| 2026-12-24 | claude | clarified | A review of the finished build found four gaps, and none changes a criterion. A file such as `LICENSE.txt` or `.github/SECURITY.md` counts as there, so no second copy is made (requirement 15). The project facts are also asked for when only `DESIGN.md` or `data/README.md` needs them. A folder of any project type is a known folder in `_local/`. The conduct contact is also asked for when an old code of conduct could be replaced. |

## Sources & Evidence

- **[S1]** The maintainer's rulings in the decision walk of 2026-12-09 to 2026-12-22, sixteen decisions in three rounds. They cover: no scaffold script; the offered `.worktreeinclude` and its four entries; `AGENTS.md` in `minimal`; a MADR adoption record as the first record; the full MADR template; a license holder that is asked for, stored, confirmed and never built in; community files after checking for shared ones, at best-practice quality; project types by purpose; the `_local/` name, its table and its six folders; the rule on citing private files; and a `--dry-run` that stays. Maintainer-local record. Class A.
- **[S2]** Three trial runs of version 1.3.1 on 2026-12-09: a dry run and a real run in a new repository, and a dry run in a clone of this one. The real run was predicted to make 15 items; it made 14, skipped the `_local/` that the dry run had already created, left `README.md` alone and committed nothing. Maintainer-local record. Class A.
- **[S3]** The research report of 2026-12-09 on scaffolding for agent-ready repositories, and the comparison of 2026-12-22 between common practice and the maintainer's own repositories, which the maintainer read and answered in part. A proposal on that page that the maintainer did not rule on by name is cited here and not to S1. Several of its points rest on one or two example repositories. Maintainer-local record. Class B.
- **[S4]** `docs/internal/decisions/0002-repository-is-authoritative.md`. Class A.
- **[S5]** `AGENTS.md`, the design frame and the conventions. Class A.
- **[S6]** `skills/plab-init-project/` at version 1.3.1: `SKILL.md`, `references/folder-spine.md`, `references/project-types.md`, `references/reconciliation-rules.md` and `references/seed-templates.md`. Class A.
- **[S7]** Claude Code documentation, "How Claude remembers your project" - `https://code.claude.com/docs/en/memory` - read 2026-12-23. Class A.
- **[S8]** MADR 4.0.0 - `https://github.com/adr/madr/releases`. Class A.
- **[S9]** Contributor Covenant 3.0 - `https://www.contributor-covenant.org/version/3/0/code_of_conduct/` - read 2026-12-23. Its attribution section states the CC BY-SA 4.0 license, and its reporting section holds a placeholder that the project must fill. Class A.
- **[S10]** GitHub documentation on default community health files - `https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file`. Class A.
- **[S11]** Claude Code documentation on worktrees - `https://code.claude.com/docs/en/worktrees` - read 2026-12-23. Class A.

### Unverified Claims

- "A question that gets no answer means the change is not made." - appears in Requirements, 17, and in the last column of the question table.
- "A dry run asks no questions, and marks each item that a real run would ask about." - appears in Requirements, 18.
- "The ignore lines of a type are always added." - appears in Behavior.
- "In a repository that already has one, it adds a type's missing files and ignore lines and leaves `AGENTS.md` alone." - appears in Behavior.
- The starting contents of `DESIGN.md`, `STYLE.md` and `data/README.md` - appear in Behavior.
- "The system and editor lines of 1.3.1 stay. Its `dist/` and `build/` lines go" - appears in Behavior.
- Four designs were proposed on the comparison page and never ruled on by name: the report's lists, the "In short" line, storing the holder per GitHub owner, and having no flag for existing folders. They are cited to S3. The maintainer accepted them with the spec on 2026-12-24.
- "A `--type` value that is not in the project type table stops the run before anything is written, and the message lists the eight valid types." - appears in AC-25. The maintainer ruled out special handling for the retired types, and this general rule is the agent's reading of what is left.
- "The maintainer runs the installed version in one real new repository and accepts the result." - appears in AC-26.
- "The Tauri sentences for `desktop-app` are written only when `src-tauri/` exists, and the Obsidian sentences for `editor-plugin` only when the project is an Obsidian plugin." - appears in Behavior.
- The gotcha lines for `cad`, `writing` and `website` rest on one or two repositories each. Expect to change them after use.
- No study was found on whether visible empty folders help an agent find files. That choice rests on the maintainer's experience.

## Open Questions / Decisions

All seven decisions are settled.

| ID | Title | Resolution | Status | Updated |
|----|-------|------------|--------|---------|
| D1 | One spec or two | Two. This one covers creating files | Decided | 2026-12-23 |
| D2 | What the two retired types do | No special handling | Decided | 2026-12-23 |
| D3 | What happens with no `--type` | Option A | Decided | 2026-12-23 |
| D4 | Whether the onboarding step stays | Option A | Decided | 2026-12-24 |
| D5 | The license holder with no GitHub owner | Option A | Decided | 2026-12-24 |
| D6 | Where Codex finds the stored holder | Option A | Decided | 2026-12-24 |
| D7 | Whether this is version 1.4.0 or 2.0.0 | Option A, 1.4.0 | Decided | 2026-12-23 |

### D1: One spec or two (Decided)

**Summary.** Whether creating files and reorganizing an existing `_local/` belong in one spec.

**Context.** The maintainer ruled that nothing may move without a strict, approved plan, and the walk record sent that rule to the 1.4.0 spec. This part alone needs thirty criteria.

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

### D2: What the two retired types do (Decided)

**Summary.** What happens when someone types `--type code-python` or `--type code-node`.

**Context.** Both types leave in this version, because the project tools do their job better.

**Desired outcome.** Nobody gets a scaffold they did not expect.

**Options / approaches.**

* **Option A:** Stop, write nothing, and explain that the language is now detected.
* **Option B:** Treat both as `general` and carry on with a note.

**Recommendation.** A. It costs one retyped command, and B quietly gives something other than what was asked for. Affects AC-25.

---

> **Maintainer decision:** Decided 2026-12-23 by jprisant
>
> * **Status:** Decided
> * **Choice:** Neither option as written. The retired types get no special handling, and are treated like any other unknown value.
> * **Reasoning:** The maintainer's words were "no one will... I am pretty much the only person that uses this".
> * **Follow-up:** AC-25 now covers any unknown type. Done in this revision.
> * **Decided by / date:** jprisant / 2026-12-23

### D3: What happens with no `--type` (Decided)

**Summary.** Whether the skill assumes `general` or proposes a type.

**Context.** Version 1.3.1 uses `general` unless told otherwise. With eight types, that default would often be wrong.

**Desired outcome.** The right type, without having to remember the list.

**Options / approaches.**

* **Option A:** Propose a type from what the repository holds, and ask. With no answer, use `general`.
* **Option B:** Always use `general` unless the flag is given.

**Recommendation.** A. It is one short question at a moment when the skill is asking others anyway. Affects the first row of the question table.

---

> **Maintainer decision:** Decided 2026-12-23 by jprisant
>
> * **Status:** Decided
> * **Choice:** A. Propose a type and ask. With no answer, use `general`.
> * **Reasoning:** The maintainer's word was "yep", in answer to the recommendation.
> * **Follow-up:** None needed. The question table already says this.
> * **Decided by / date:** jprisant / 2026-12-23

### D4: Whether the onboarding step stays (Decided)

**Summary.** Version 1.3.1 ends with a walk through the new files, and saves a report of it. `--no-onboard` skips that.

**Context.** The step exists because the old templates left sections to fill in. Requirement 8 removes those sections, and the questions now come before the files are written.

**Desired outcome.** No step that has nothing left to do.

**Options / approaches.**

* **Option A:** Remove the step, its report and `--no-onboard`.
* **Option B:** Keep the step, without the saved report.

**Recommendation.** A. The questions it asked are now asked first, where the answers can shape the files. If B is chosen, one criterion is added for it.

---

> **Maintainer decision:** Decided 2026-12-24 by jprisant
>
> * **Status:** Decided
> * **Choice:** A. Remove the step, its report and `--no-onboard`.
> * **Reasoning:** The maintainer's word was "Yes", in answer to the three recommendations and the draft spec as a whole.
> * **Follow-up:** None needed. AC-30 already bars documenting a retired option.
> * **Decided by / date:** jprisant / 2026-12-24

### D5: The license holder with no GitHub owner (Decided)

**Summary.** The holder is stored per GitHub owner, and a repository that is not on GitHub yet has none.

**Context.** The maintainer usually clones, so this is the rare case.

**Desired outcome.** A correct `LICENSE`, and no answer stored under the wrong name.

**Options / approaches.**

* **Option A:** Ask every time and store nothing.
* **Option B:** Ask which owner the repository will belong to, and store under that.

**Recommendation.** A. It cannot store a wrong answer. Adds a case to AC-14.

---

> **Maintainer decision:** Decided 2026-12-24 by jprisant
>
> * **Status:** Decided
> * **Choice:** A. Ask every time and store nothing.
> * **Reasoning:** The maintainer's word was "Yes", in answer to the three recommendations and the draft spec as a whole.
> * **Follow-up:** AC-14 now covers this case. Done in this revision.
> * **Decided by / date:** jprisant / 2026-12-24

### D6: Where Codex finds the stored holder (Decided)

**Summary.** The comparison page proposes to keep the stored answer in `~/.claude/plab-init-project.local.md`, which is Claude Code's folder. The skill also runs in Codex.

**Context.** Two files could disagree about who holds a copyright.

**Desired outcome.** One answer, whichever agent asks.

**Options / approaches.**

* **Option A:** Both agents read and write that one file.
* **Option B:** Each agent keeps its own file.

**Recommendation.** A. Whether Codex may write there depends on its own permission settings, which is not checked yet. If it may not, it asks each time. Affects AC-14 under Codex.

---

> **Maintainer decision:** Decided 2026-12-24 by jprisant
>
> * **Status:** Decided
> * **Choice:** A. Both agents read and write `~/.claude/plab-init-project.local.md`.
> * **Reasoning:** The maintainer's word was "Yes", in answer to the three recommendations and the draft spec as a whole.
> * **Follow-up:** The build checks whether Codex may write there. If it may not, Codex asks each time.
> * **Decided by / date:** jprisant / 2026-12-24

### D7: Whether this is version 1.4.0 or 2.0.0 (Decided)

**Summary.** This version removes two values of `--type`, and perhaps `--no-onboard`. Under strict semantic versioning, that is a breaking change.

**Context.** The maintainer and the agent have called it 1.4.0 throughout. The number belongs to the skill, not to the plugin.

**Desired outcome.** A number that tells the maintainer what to expect.

**Options / approaches.**

* **Option A:** 1.4.0. The maintainer is the only user, and does not use the skill yet.
* **Option B:** 2.0.0. It follows the rule literally.

**Recommendation.** A. Nobody depends on the removed values, and 1.3.1 also removed an argument without a major version. Affects no criterion.

---

> **Maintainer decision:** Decided 2026-12-23 by jprisant
>
> * **Status:** Decided
> * **Choice:** A. The skill becomes version 1.4.0.
> * **Reasoning:** The maintainer's words were "of the plugin or the skill? 1.4 is fine." The number is the skill's, and the plugin keeps its own.
> * **Follow-up:** None needed.
> * **Decided by / date:** jprisant / 2026-12-23
