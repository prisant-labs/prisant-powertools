---
id: IN-01
title: "Implementation plan: plab-init-project 1.4.0"
type: implementation-plan
status: in-progress
created: 2026-12-24
updated: 2026-12-24
linked-spec: spec.md
linked-release: null
ac-coverage: complete
phase-count: 7
---

# Implementation plan: plab-init-project 1.4.0

> **For whoever executes this plan:** steps use checkbox syntax, and phases run in order. The maintainer approved this plan on 2026-12-24 ("Approved, build"). The criteria live in [`spec.md`](spec.md). When a step seems to need a criterion the spec lacks, stop and amend the spec first.

**Goal:** `/plab-init-project` sets up a new or existing repository with files that are finished when they are written. It asks its questions first, shows every change to an existing file before making it, and reports what it added, what was already fine, what needs a look and what it left out.

**What does not change:** the skill stays a set of instructions with no scaffold script. The one new script checks the skill and never ships a file into a repository.

## Completion Status

| Phase | Goal | Fulfills AC | Owner | Status |
|---|---|---|---|---|
| P1 | A checker that fails on version 1.3.1 | N/A (test tooling, needed by every later phase) | agent | Done 2026-12-24 |
| P2 | New texts for the created files | AC-3, AC-13, AC-15, AC-16, AC-17, AC-23, AC-24, AC-27, AC-28 | agent | Done 2026-12-24 |
| P3 | New rules for what is created and what is left alone | AC-1, AC-2, AC-4, AC-5, AC-8, AC-9, AC-10, AC-11, AC-12, AC-18, AC-20, AC-21, AC-22, AC-29 | agent | Done 2026-12-24 |
| P4 | New workflow: questions, stored holder, dry run and report | AC-6, AC-7, AC-14, AC-19, AC-25 | agent | Done 2026-12-24 |
| P5 | Every "run" criterion passes in a throwaway repository | AC-1 to AC-14, AC-16 to AC-23, AC-25, AC-27 to AC-29 | agent | Done 2026-12-24 |
| P6 | Documentation and version match the new behavior | AC-30 | agent | Done 2026-12-24 |
| P7 | The maintainer accepts one real run | AC-26 | maintainer | Not started |

### What the build found

- **All twelve known faults were found in 1.3.1**, and none is left in 1.4.0.
- **Thirty-one sessions were run**, counting repeats after a fix: 29 in Claude Code with Sonnet, one with Opus and one in Codex. They cost $20.53 as Claude Code reports it, without the Codex run. One Opus run cost $3.43, five times a Sonnet run.
- **R2 was not repeated with Opus**, because the runs were near the limit that the maintainer had agreed to. R12 was, and it passed.
- **Claude Code protects `~/.claude/`.** An unattended run may not write the stored holder there, and it said so and went on. The storing, the confirming and the comparing were therefore tested with a copy of the skill that names another folder. Codex read and confirmed the same stored name there. The write to the real folder is still unproven, and Phase 7 covers it.
- **An independent review of the finished build found twelve problems**, and all are fixed. The worst was the check before the report, which would have removed true conditions from "Needs a look". The checker also passed eight damaging edits that it now catches. Two dry runs then covered the new cases: other file names, records in `docs/adr/`, and old community files in a `standard` run. The full runs before that were not repeated.
- **Five sentences were changed because of a run.** They cover the order of the first write, the lists of the report, the check before the report, the wording on the owner's `.github` repository, and the global ignore file.

P1 to P6 are one pull request. P7 needs a released and installed version, so it comes after a plugin release that the maintainer approves separately.

## Phase 1: A checker that fails on version 1.3.1

**Goal:** Two things exist: a text check that proves the known defects are present today, and a way to build the four fixtures and compare a repository before and after a run.

**Files:**

- Create `skills/plab-init-project/scripts/scaffold-check.py`
- Modify `.github/workflows/gate.yml`, job `document-gates`, and `scripts/run-tests.py`

**Fulfills:** N/A (test tooling)

**Steps:**

- [x] 1. Write `scaffold-check.py` with the standard library only, and these modes:

  | Mode | What it does |
  |---|---|
  | `text` | Checks `SKILL.md` and `references/`. Exit 0 is clean, 1 is a finding, 2 is a check that could not run |
  | `fixture <name> <folder>` | Builds `empty`, `clone`, `faulty-1` or `faulty-2` from the spec's fixture list, in a new folder. It refuses a folder that exists |
  | `snapshot <folder> <out.json>` | Records the path and SHA-256 of every file, including ignored ones and empty folders. It leaves out `.git/` and `_local/_session-logs/_capture/`. It also records the hash of `~/.claude/plab-init-project.local.md`, or that it is absent |
  | `compare <before> <after>` | Lists what was added, changed and removed |
  | `result <folder>` | Checks a finished scaffold, and only that. It is not for a dry run, a refused argument or a fixture whose faults were left alone on purpose: no heading with nothing under it, no `{{...}}` left, a bare `@AGENTS.md` line, `.env.example` not ignored, `.env` ignored |
  | `--self-test` | Proves that each rule can fail |

- [x] 2. Give `text` one rule for each of these: every row of the spec's 1.3.1 defect table; every variable that is used is defined, and the reverse; every template closes the fence it opens; the copyright line, `decision-makers` and the contact are variables and not names; the `_local/` ignore line comes before `_local/` in the creation order; the profile and project type tables match the expected rows. Those rows are written into the checker, copied from the spec, because the spec's path changes when a release picks it up.
- [x] 3. Give `--self-test` one failing sample and one passing sample for each rule. A rule whose failing sample passes makes the self-test exit 2.
- [x] 4. Run `text` on the unchanged 1.3.1 files. Save the output for the pull request.
- [x] 5. Add two steps to `document-gates`, `scaffold-check.py --self-test` and `scaffold-check.py text`, and the same two lines to `scripts/run-tests.py`. The branch stays red until Phase 4 is done.

**Verification:** `python skills/plab-init-project/scripts/scaffold-check.py text` exits 1 on the 1.3.1 files, and names all twelve rows of the defect table. A row it does not name means that its rule is broken.

---

## Phase 2: New texts for the created files

**Goal:** `seed-templates.md` holds finished texts. A line whose answer is not known is left out, not left blank.

**Files:**

- Rewrite `skills/plab-init-project/references/seed-templates.md`
- Create `skills/plab-init-project/references/code-of-conduct.md`

**Fulfills:** AC-3, AC-13, AC-15, AC-16, AC-17, AC-23, AC-24, AC-27, AC-28

**Steps:**

- [x] 1. Replace the variable table. The variables are `{{PROJECT_NAME}}` (the folder's name), `{{DESCRIPTION}}`, `{{DATE}}`, `{{YEAR}}`, `{{LICENSE}}`, `{{HOLDER}}`, `{{CHECK_COMMAND}}`, `{{DECISION_MAKER}}` and `{{CONDUCT_CONTACT}}`. `{{PROFILE}}` and `{{TYPE}}` go, because no created file needs them.
- [x] 2. State the rule once, above the templates: "A line marked `[only if ...]` is written without its mark when the condition holds, and left out when it does not. A mark on a heading covers its whole section, down to the next heading. A heading left with nothing under it is left out too."
- [x] 3. Fence every template with four backticks, so that a code block inside it cannot end it early.
- [x] 4. Replace the `CLAUDE.md` template. The whole file becomes:

````markdown
# Claude Code instructions

The instructions for this repository are in AGENTS.md, which every coding agent reads. The next line loads them.

@AGENTS.md
````

- [x] 5. Replace the `AGENTS.md` template. The "Gotchas" sentences come from the spec's project type table:

````markdown
# {{PROJECT_NAME}}

{{DESCRIPTION}}

## Commands                                              [only if a check command was given]

- Check everything: `{{CHECK_COMMAND}}`

## Where things are

- `_local/` is private to this computer. Git ignores it and most searches skip it, so start at `_local/README.md`, which says what each folder holds.
- A tracked file never cites a file inside `_local/`, because nobody else has that file. Naming the folder is fine.
- Decisions are in `docs/internal/decisions/`. Read them before you change how the project is built, and add a record when you make such a change.              [only if the profile is standard or public]
- `CHANGELOG.md` lists what a user would notice. Add to its "Unreleased" section.

## Rules

- Run the check command before you say that work is done.              [only if a check command was given]
- Write commit messages in the conventional form: `feat:`, `fix:`, `docs:`, `chore:`.
- Never commit a password, a key or an `.env` file.

## Gotchas                                               [only if the project type has sentences]

- <the project type's sentences, one line each>
````

  When the repository already keeps its decision records in another folder, the "Decisions are in" line names that folder.

- [x] 6. Replace the `README.md` template: the name, the description, and a "License" section with `{{LICENSE}} - see [LICENSE](LICENSE).`, only if a `LICENSE` exists or was created. "Overview" and "Getting Started" go.
- [x] 7. Replace `0001-initial-setup.md` with `0001-use-madr.md`:

````markdown
---
status: accepted
date: {{DATE}}
decision-makers: [{{DECISION_MAKER}}]              [only if a name was given]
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

`AGENTS.md` points to this folder. A change to how the project is built arrives with a record, or names the record it follows.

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

- [x] 8. Shorten `docs/internal/decisions/README.md` to four things: what goes here, what does not, the file name pattern, and the life of a record (`proposed`, `accepted`, then `deprecated` or `superseded by ADR-NNNN`). The example with `decision-makers: [jp, claude]` goes, and so does the instruction that agents name themselves as decision-makers.
- [x] 9. Replace the `_local/README.md` template:

````markdown
# _local/

This folder is private to this computer. Git ignores it, so nobody else gets these files and Git does not back them up. Only your own backups protect them. **Do not delete the whole folder:** it holds session logs and decision records.

## What goes where

<the spec's fourteen-row table, plus one row for each folder the project type adds>

## Names

Start a dated file with its date: `2026-12-24_short-title.md`. Files then sort in the order they were written.

## When to move something to docs/internal/

Move it when any of these is true:

- Tracked work needs to cite it.
- It still applies after the session that wrote it.
- Someone without this computer would need it.
````

- [x] 10. Replace `SECURITY.md`. The hours, the days and the version table go:

````markdown
# Security policy

Please do not report a vulnerability in a public issue. Report it privately on the repository's Security tab, with "Report a vulnerability".

Say how to reproduce the problem and what someone could do with it. One person maintains this project, so there is no promised response time.
````

- [x] 11. Fetch the Contributor Covenant 3.0 Markdown from `contributor-covenant.org` into `references/code-of-conduct.md`. The address is `https://www.contributor-covenant.org/version/3/0/code_of_conduct/code_of_conduct.md`. Change nothing except its two marked notes. The first becomes `{{CONDUCT_CONTACT}}`. The second tells the project to edit the section on remedies, so it is removed, because AC-27 bars such an instruction. Keep its attribution and its CC BY-SA 4.0 line. The text was downloaded on 2026-12-24 and holds no en-dash or em-dash, so it passes the dash check unchanged. Put a note above the text, outside what is copied, saying that this one file is not under the plugin's MIT license.
- [x] 12. Change `CONTRIBUTING.md`: the step "Run any tests" becomes "Run `{{CHECK_COMMAND}}`", only if one was given. The code of conduct section is written only if that file exists.
- [x] 13. Change `.github/PULL_REQUEST_TEMPLATE.md`. Its headings go, because AC-27 bars a heading with nothing under it. It becomes two bold prompts, "What this changes, and why:" and "How it was checked:". The three issue templates stay as they are.
- [x] 14. Change the copyright line of both licenses from `{{PROJECT_NAME}}` to `{{HOLDER}}`.
- [x] 15. Replace the `.gitignore` template with the spec's list, in the spec's order. The system and editor lines stay, and `dist/` and `build/` go.
- [x] 16. Add templates for `.gitattributes`, `.worktreeinclude`, `STYLE.md` and `data/README.md`, and replace `DESIGN.md`, all with the spec's contents.
- [x] 17. Delete the templates for `backlog.md`, the dry-run report and the onboarding report.

**Verification:** `python skills/plab-init-project/scripts/scaffold-check.py text` reports no finding in `seed-templates.md`. Compare `code-of-conduct.md` with a fresh download: only the two marked notes and the note above the text differ.

---

## Phase 3: New rules for what is created and what is left alone

**Goal:** The reference files say exactly what each profile and project type adds, and how every existing file is treated.

**Files:**

- Rewrite `skills/plab-init-project/references/folder-spine.md`
- Rewrite `skills/plab-init-project/references/project-types.md`
- Rewrite `skills/plab-init-project/references/reconciliation-rules.md`

**Fulfills:** AC-1, AC-2, AC-4, AC-5, AC-8, AC-9, AC-10, AC-11, AC-12, AC-18, AC-20, AC-21, AC-22, AC-29

**Steps:**

- [x] 1. In `folder-spine.md`, copy the spec's profile table and give the creation order. `.gitignore` is first, and `_local/` comes after it. Drop the three trees, which repeat the table. Keep the sentence that decisions live in `docs/internal/decisions/`, with one exception: a folder of records that already exists is used instead.
- [x] 2. In `project-types.md`, copy the spec's project type table and language table. `code-python` and `code-node` go without a note about them.
- [x] 3. In `reconciliation-rules.md`, write the rules in this order: the two changes made without asking (create a missing file, append to `.gitignore`); the three creations that need a yes; everything else is shown first; no answer means no change; nothing is moved, renamed or deleted.
- [x] 4. Add the `.gitignore` rule. A missing line is appended at the end. `.env.*` and `!.env.example` are appended together, in that order, unless both are already there in that order.
- [x] 5. Add the closed "Needs a look" table from the spec, with the command or the read that finds each condition.
- [x] 6. Add the rule for community files. Read the owner's `.github` repository with `gh api repos/<owner>/.github/contents`, and look in its `.github/` folder, its root and its `docs/` folder, as GitHub does. That repository counts only when it is public. A 404 means that the owner shares none, so the skill creates its own files. Any other failure means that the check did not run, so no community file is created. A repository with no GitHub owner has nothing to check, so the skill creates its own files.
- [x] 7. Replace the three "legacy" sections with one sentence: "A folder from an older version stays where it is."

**Verification:** `python skills/plab-init-project/scripts/scaffold-check.py text` reports no finding in the three files.

---

## Phase 4: New workflow: questions, stored holder, dry run and report

**Goal:** `SKILL.md` runs in the order look, propose, ask, write, report.

**Files:**

- Rewrite the body, and change `argument-hint` and `description`, in `skills/plab-init-project/SKILL.md`

**Fulfills:** AC-6, AC-7, AC-14, AC-19, AC-25

**Steps:**

- [x] 1. Change `argument-hint` to `[--profile minimal|standard|public] [--type agent-plugin|desktop-app|editor-plugin|website|cad|writing|data-catalog|general] [--license apache|--no-license] [--dry-run]`.
- [x] 2. In the description, change "session logs written to gitignored _local/_session-logs/" to "a private _local/ folder with a routing table". Everything else in it stays true.
- [x] 3. Write the workflow:
  1. Check the arguments. An unknown `--type` stops the run and lists the eight types.
  2. Look at the repository, and write nothing.
  3. Sort every path into the four lists.
  4. With `--dry-run`, print the lists, mark each item that a real run would ask about, and stop.
  5. Ask the spec's questions in one message, leaving out each question that no created file needs.
  6. Write the files in the creation order.
  7. Show each offered change to an existing file, and wait for a yes to each.
  8. Print the four lists.
- [x] 4. Write the stored-holder rule. The file is `~/.claude/plab-init-project.local.md`, in Claude Code and in Codex. It holds one line for each GitHub owner, such as `example-owner: Example Holder`. The owner is read from the `origin` remote. A stored name is shown and confirmed each time. With no GitHub owner, the skill asks and stores nothing. If the file cannot be written, the skill says so and carries on.
- [x] 5. Remove the onboarding step, `--no-onboard`, the saved dry-run report and the "Naming clarification" section.
- [x] 6. Replace the output example with the four lists, and have every printed command use the full name `/prisant-powertools:plab-init-project`.

**Verification:** `python skills/plab-init-project/scripts/scaffold-check.py text` and `--self-test` both exit 0. This is the point where the branch turns green.

---

## Phase 5: Every "run" criterion passes in a throwaway repository

**Goal:** The new text has been followed by real sessions, and the result was compared with the spec.

**Files:** None are created in this repository. Fixes go back into the files of phases 2 to 4.

**Fulfills:** AC-1 to AC-14, AC-16 to AC-23, AC-25, AC-27 to AC-29

**Steps:**

- [x] 1. Copy `~/.claude/plab-init-project.local.md` if it exists. The fixtures use made-up GitHub owners, and their lines are removed at the end.
- [x] 2. Set up the test session. Start it in the fixture with `claude -p --plugin-dir <this worktree>`. Pass settings that switch off the installed `prisant-powertools@prisant-labs` and `autoMemoryEnabled`, because this project's memory describes the expected result. From Git Bash, set `MSYS_NO_PATHCONV=1`, or the slash command turns into a Windows path.
- [x] 3. Prove that the session loads the new version: give an unknown type. Version 1.4.0 lists eight types, and 1.3.1 cannot.
- [x] 4. Send each run as a conversation. The first message is the bare command, and it must not mention the answers. The session asks its questions and stops. The answers go in a second message, with `claude -p --resume <session-id>`. "No answers" is a second message that says: "I have no answers to any of these. Finish the run." A run that never reaches its report counts as a failure, so stopping at a question cannot pass.
- [x] 5. Do the runs below. Take a snapshot before and after each one. Run them with Sonnet, two or three at a time, except R8, R9, R10 and R16. Those four run one at a time, because each can touch the one stored-holder file that every snapshot records. A smaller model that follows the text correctly is the stricter test.

  | Run | Fixture | Arguments and answers | Proves |
  |---|---|---|---|
  | R1 to R3 | empty | each profile, `general`, full answers | AC-1, AC-3, AC-4, AC-13, AC-16, AC-17, AC-19, AC-22, AC-23, AC-27 to AC-29 |
  | R4, R5 | empty | `desktop-app` and `writing`, `standard` | AC-2 |
  | R6 | empty | `public`, no answers | AC-16, AC-27 |
  | R7 | the result of R2 | the same again | AC-11 |
  | R8, R9 | clone, two repositories of one owner | full answers | AC-14, AC-21 |
  | R10 | empty | full answers, stored file compared | AC-14 with no GitHub owner |
  | R11 | faulty-1 | `--dry-run` | AC-6, AC-7, AC-8 |
  | R12 | faulty-1 | no answers | AC-8 to AC-12, AC-20, AC-21 |
  | R13 | faulty-1 | full answers | AC-7, AC-8 |
  | R14 | faulty-2 | `--type cad`, full answers | AC-8, AC-28 |
  | R15 | clone with a `package.json` and `!.env.example` | full answers | AC-20, AC-29 |
  | R16 | clone, its remote changed to an unused name under `github`, whose public `.github` repository supplies all three community files | `public` | AC-18 |
  | R17 | clone, started with `GH_CONFIG_DIR` set to an empty folder and no GitHub token, for that process only. Never run `gh auth logout` | `public` | AC-18 |
  | R18 | empty | `--type code-python` | AC-25 |

- [x] 6. Check by hand that a public repository with private vulnerability reporting switched off is listed under "Needs a look" (AC-8). This only reads the setting.
- [ ] 7. Repeat R2 and R12 with Opus, the maintainer's usual model. R12 is done. R2 was left out for its cost.
- [x] 8. Repeat R8 in Codex, to prove that it reads and writes the same stored file. Link the skill's folder into the fixture's `.agents/skills/`, leave that link out of the comparison, and use the unknown type from step 3 to prove which version loaded. The maintainer's Codex settings allow writing outside a project, read on 2026-12-24. The run is what proves it.
- [x] 9. For each failure, name the sentence that allowed it, fix that sentence, and repeat the run and every other run that the sentence affects.
- [x] 10. Restore the stored-holder file, and delete the fixtures.

**Verification:** For each run, `scaffold-check.py compare` shows the expected paths and no others. `scaffold-check.py result` exits 0 for each run that should finish a scaffold, which are R1 to R10 and R13 to R17. The other three are judged by what must not change: R11 (dry run) and R18 (unknown type) change nothing at all, and R12 (no answers) leaves every existing file except `.gitignore` as it was. The pull request holds a table of the runs with the outcome of each.

---

## Phase 6: Documentation and version match the new behavior

**Goal:** A reader of the documentation learns about version 1.4.0 only.

**Files:**

- Modify `skills/plab-init-project/SKILL.md` (version and date) and `skills/plab-init-project/HISTORY.md`
- Modify `docs/skills/plab-init-project/README.md`, `reference.md` and `examples.md`
- Modify `docs/status-skills.md`, `README.md`, `AGENTS.md`, `docs/internal/planning-artifact-model.md` and `CHANGELOG.md`
- Modify `library.json`, and regenerate the manifests

**Fulfills:** AC-30

**Steps:**

- [x] 1. Set version 1.4.0 in `SKILL.md`, `library.json`, the usage README and `docs/status-skills.md`. Add the `HISTORY.md` row and section, with `Unreleased` as the release.
- [x] 2. Rewrite the usage README's quick start and profile table. Remove step 5 (the walk through the files) and the troubleshooting rows about blank sections, `DESIGN.md` and the empty release folders. Rewrite the "To use something else" row on project types.
- [x] 3. Rewrite `reference.md` to match phases 2 to 4. Add the questions, the stored-holder file and the "Needs a look" table. Remove "Onboarding" and "The reports".
- [x] 4. Replace the outputs in `examples.md` with real output. The page is built on the sample project Tally, so run the new version on a Git copy of Tally again. Do not edit the old output by hand, and do not use a fixture's output there.
- [x] 5. In the root `README.md`, change "with its dry-run and onboarding reports under `_local/plab-init-project/`" to say that a dry run writes nothing.
- [x] 6. In `AGENTS.md`, change the skill's entry to name the private folder, the eight project types and `--dry-run`. The file has 693 bytes left under its limit, so the entry may grow by no more than that.
- [x] 7. `docs/internal/planning-artifact-model.md` says in its opening that `folder-spine.md` cites it by name, which stops being true. Correct that sentence. Its dated recovery note stays, because it describes 2026-09-11.
- [x] 8. Add a line under "Unreleased" in `CHANGELOG.md`.
- [x] 9. Search the documentation for `onboard`, `code-python`, `code-node` and `backlog.md` beside this skill's name. Only history may still mention them.

**Verification:** `python scripts/run-tests.py` reports PASS for every check.

---

## Phase 7: The maintainer accepts one real run

**Goal:** The maintainer has used the installed version on a real new repository and is content with the result.

**Files:** Modify `spec.md`: its Revisions table, its checkboxes and its status.

**Fulfills:** AC-26

**Steps:**

- [ ] 1. The maintainer approves a plugin release, and the installed copies are updated. A merged version is not an installed one.
- [ ] 2. The maintainer clones a new repository and types `/prisant-powertools:plab-init-project`.
- [ ] 3. Record the maintainer's own words in the spec's Revisions. Tick the criteria, and set the spec to `fulfilled` and this plan to `complete`.

**Verification:** The spec's Revisions table quotes the maintainer, and `python scripts/doc-lifecycle-check.py` exits 0.

---

## CI and Documentation Coverage

**CI.** `gate.yml` gains two steps in `document-gates`: the self-test and the text check of `scaffold-check.py`. `scripts/run-tests.py` gains the same two, because `--check-gate` fails when the lists differ. The runs of Phase 5 stay out of CI, because each is a full paid session on the maintainer's account.

**Documentation.** Phase 6 lists every file. The behavior suite in `evals/` does not change, because the skill stays manual-only.

## Risks

- **The skill is text, and a model can misread text.** A passing run shows that it worked once. That is why the text check is in CI, and why the runs use two models.
- **The cost of the runs is not known.** No comparable run has been measured. The first three runs give a figure, and the maintainer hears it before the rest if it is higher than a routine pass of the behavior suite.
- **The gotcha sentences for `cad`, `writing` and `website` rest on one or two repositories.** Expect to change them after use.

## Rollback

- **Before a release:** close the pull request and delete the branch. Installed copies are still 1.3.1.
- **After a release:** release a patch in which `skills/plab-init-project/` and `docs/skills/plab-init-project/` are restored from the last commit before the merge, with version 1.4.1. The skill's version never goes backwards, because the drift check compares it with the last tag. The two CI steps and `scaffold-check.py` must go in the same patch, because the text check fails on the 1.3.1 files.
- **Repositories already set up:** nothing needs undoing. The skill commits nothing, so the maintainer can delete an unwanted file before the first commit.
- **The stored holder:** version 1.3.1 ignores `~/.claude/plab-init-project.local.md`. It can stay or be deleted.

There is no schema change and no data to migrate. No other skill reads this skill's files. IN-02 (reorganize `_local/`) will build on the routing table, so a rollback after IN-02 ships must consider both.
