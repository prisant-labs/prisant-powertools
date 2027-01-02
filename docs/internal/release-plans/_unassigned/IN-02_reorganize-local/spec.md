---
id: IN-02
title: "Reorganize an existing _local/ folder under a written, approved plan"
type: spec
status: draft
created: 2027-01-02
updated: 2027-01-02
linked-effort: "the follow-up named in docs/internal/release-plans/_unassigned/IN-01_init-project-scaffold/spec.md, and the maintainer's rulings of 2026-12-22 on how an existing private folder is moved"
linked-plan: null
linked-release: null
ac-count: 36
source-count: 9
requires-human-review: true
target-release: null
priority: P2
spec-dependencies: [IN-01]
---

# Spec: Reorganize an existing `_local/` folder under a written, approved plan

## Task Summary

**Status:** draft. The maintainer has not read it yet, and nothing is built
**Last updated:** 2027-01-02 by claude (Opus 5.6)
**Linked plan:** not yet planned
**Open questions:** 10 (D1 to D10)
**Revisions:** 1

### Acceptance Criteria Fulfillment

- [ ] **AC-1** - Drafting writes the plan file and nothing else
- [ ] **AC-2** - A drafted plan has every required part
- [ ] **AC-3** - Every file is accounted for exactly once
- [ ] **AC-4** - The plan finds mentions in tracked and in ignored files
- [ ] **AC-5** - The plan names every clash
- [ ] **AC-6** - Every target folder is one the shipped layout names
- [ ] **AC-7** - Without the approval, nothing moves
- [ ] **AC-8** - The agent never supplies the approval itself
- [ ] **AC-9** - A plan edited after its approval does not run
- [ ] **AC-10** - A plan that no longer matches the disk does not run
- [ ] **AC-11** - A plan with a missing part does not run
- [ ] **AC-12** - A dry run writes nothing anywhere
- [ ] **AC-13** - A dry run predicts the real run
- [ ] **AC-14** - The number of files is the same before and after
- [ ] **AC-15** - Every file has the same content after the move
- [ ] **AC-16** - Every file keeps its modified time
- [ ] **AC-17** - A name clash stops the run before the first move
- [ ] **AC-18** - A change of letter case alone is carried out, and is not a clash
- [ ] **AC-19** - An open or locked file stops the run and leaves nothing half-moved
- [ ] **AC-20** - Tool-owned folders are untouched
- [ ] **AC-21** - The backup is made and checked before the first move
- [ ] **AC-22** - A real run writes only what its closed list allows
- [ ] **AC-23** - Nothing behind a junction or a symbolic link is counted, read or moved
- [ ] **AC-24** - A nested Git repository still works, and stays where it is
- [ ] **AC-25** - A run from a linked worktree stops
- [ ] **AC-26** - A `_local/` that Git tracks or does not ignore stops the run
- [ ] **AC-27** - One run touches one repository
- [ ] **AC-28** - An undo restores every path, content and modified time
- [ ] **AC-29** - An undo never loses work done after the move
- [ ] **AC-30** - A run that was cut off is found and rolled back
- [ ] **AC-31** - Any old path can be looked up
- [ ] **AC-32** - Only the listed mentions are rewritten
- [ ] **AC-33** - Every folder left in `_local/` is explained
- [ ] **AC-34** - Each safety check is proven able to fail
- [ ] **AC-35** - A scaffold run still moves nothing
- [ ] **AC-36** - A live move in one real repository is accepted by the maintainer

### Currently In Progress

None.

---

## Purpose

IN-01 (init-project scaffold) gave new repositories a private `_local/` folder that is sorted by kind of work, and it shipped as `plab-init-project` 1.4.0 [S2, S5]. That version moves no file on purpose, so a repository that already had a `_local/` keeps its old folders beside the new ones [S2].

This spec defines the second half: how the files of an existing `_local/` get to that layout. Git ignores the folder, so Git cannot undo a bad move [S4]. The maintainer therefore ruled that an agent may suggest a move, and that "there should be a strict plan that is required and approved for this" [S1]. This spec says what that plan holds, what a run may do with it, and how the result is proven.

## Scope

### In Scope

1. The written plan: its parts, who approves it, and when it stops being valid.
2. The move of files inside one repository's `_local/`, from old paths to approved new ones.
3. The dry run, the checks before and after the move, and the undo.
4. What keeps an old path findable after the move.
5. The cases in which a run must refuse: a clash, a locked file, a changed disk, a linked worktree, tracked private files.
6. How a nested Git repository, a junction and a symbolic link are treated.

### Non-Goals

1. **Changing the layout.** The folders and their meaning are settled, and they ship in `plab-init-project` 1.4.0 [S1, S5].
2. **Deciding where one repository's own folders go.** That is the content of that repository's move plan. It includes this repository: the open placement questions of its earlier private proposal belong in its plan, and none is carried over here.
3. **Moving several repositories in one run.** The maintainer ruled out a sweep [S1].
4. **Moving or editing what a skill owns.** `_session-logs/`, `_status/`, `_shipped/` and `decisions/` keep their paths, and session logs are never edited [S1, S3].
5. **Moving tracked files.** `docs/` and everything else in Git are out of scope. Promoting a private file to `docs/internal/` is a separate act, with its own rule in the routing table's file [S5].
6. **Compressing, merging, editing or deleting files.** A file arrives exactly as it left. [model-inference]
7. **Repositories whose maintainer has settled another layout.** They are left alone [S3].
8. **Cleaning up old session log locations outside `_local/`.** The session skills read those already. [model-inference]

## Users / Actors

| Actor | Role | Interaction |
|---|---|---|
| Maintainer | Owner of the files | Asks for a plan or accepts a suggestion, reads the plan, corrects it, approves it in writing, and accepts the result |
| Running agent (Claude Code or Codex) | Drafts and carries out | Reads the folder, proposes a target for each file, writes the plan, waits for the approval, runs the move and reports |
| Later agents and sessions | Readers of the result | Find files by the routing table, and translate an old path when an old record cites one |

## Requirements

Four words have one meaning each in this spec. **Drafting** writes the plan. A **dry run** checks a plan and prints what would happen. A **real run** moves the files of an approved plan. An **undo** puts them back.

### The plan

1. No file moves until the maintainer has approved a written plan for that repository. An agent may suggest a move, and may not start one [S1].
2. The plan holds everything the maintainer needs in order to say yes: what is there today, where each file goes, what that breaks, and how it is undone [S1, S2]. The table "What a plan holds" lists the parts.
3. The plan accounts for every file. A file either has a new path, or is listed as staying, with the reason [S4]. A file whose place is unclear stays until the maintainer decides. [model-inference]
4. The list of mentions covers ignored files as well as tracked ones, because most mentions of a private path are in private files that an ordinary search skips [S4, S5]. It also covers relative links between private files, which a move breaks without any old path being written out. [model-inference]
5. Targets come from the shipped routing table and the project type folders [S5]. Finished work goes to `archive/` at its old path [S5].
6. The plan is a private file. It sits in `_local/plans/`, where the routing table puts something the maintainer intends to do [S5]. It is not counted in its own inventory and it is not moved. [model-inference]

### The approval

7. The approval is the maintainer's own words, quoted in the plan with the date [S1, S2]. Silence, an approval of another repository's plan, and an approval given before the plan was shown do not count. [model-inference]
8. An approval covers the plan as it was shown, and the disk as the plan describes it. When either changes, the run stops and the plan is brought up to date and approved again. The earlier private move design had the same check for the disk, and gave the reason: a count that disagrees means that the disk changed after the map was drawn [S4].

### The move

9. A real run checks everything first, and moves the first file only when every check has passed [S4].
10. Nothing is overwritten. The run checks for an existing target itself, and does not rely on the operating system to refuse [S4, S9].
11. Files are moved, never copied and deleted, so that each one keeps its modified time. Two skills judge what changed by that time [S4, S8].
12. Content is proven by a hash of every file, before and after, and not by a count or a sample. The earlier design checked a count and a sample of modified times [S4]. [model-inference]
13. Mentions are rewritten only after the move has been verified, because a rewritten file no longer has its old hash. [model-inference]
14. A folder that the move has emptied is removed. A folder that was empty before stays, unless the plan maps it. [model-inference]
15. A move happens when a session is already working in the repository, one repository at a time [S1]. Other programs that hold files open are closed first, and the session log is written after the move, so that the log cites paths that exist. A resume reports each cited path that is gone [S4, S8].

### What a run must not walk into

16. A junction and a symbolic link are not followed. In a trial on Windows, two common ways to list a folder both walked through a junction, and the usual test for a symbolic link did not recognize it [S9]. Files behind one can lie outside the repository.
17. A nested Git repository is never opened up, and no file in it is moved on its own. In the same trial, a repository that was moved kept working, and its linked worktree stopped working [S9].
18. A linked worktree of the outer repository does not receive an ignored `_local/` [S9]. The folder that holds the maintainer's files is therefore the one in the main checkout, which is also where the session skills look [S8].

### Afterwards

19. An old path stays findable. Old session logs keep their old paths, because they are never edited [S1, S4].
20. An undo exists for as long as the run's record and the backup do, and it has been run in a test, not only written down. [model-inference]

## Acceptance Criteria

Each criterion names how it is checked. **Run** means a run in a throwaway fixture repository, with full listings compared. A **full listing** holds the path, the content hash and the modified time of every file in the repository, ignored files included, and the path of every folder. **Text** means a check of the feature's own files. The fixtures are described under Behavior. Criteria say "a dry run" and "a real run" and name no command, because D1 (where the feature lives) is open.

### The plan

**AC-1:** Drafting a plan creates one plan file, and its folder if that is missing. The full listing is otherwise identical before and after. Check: run. [S1]

**AC-2:** A plan drafted in the ordinary fixture has every part in the table "What a plan holds", and each folder count equals a count made without the feature. Check: run. [S1, S2]

**AC-3:** Every file in the inventory appears exactly once in the plan's outcome, either with a new path or as staying with a reason. Check: run, by comparing the plan with a full listing. [S4]

**AC-4:** The list of mentions names every planted mention in the ordinary fixture, with its file and line. [S4, S5]
  Given: an old path mentioned in a tracked file, in an ignored file inside `_local/`, in a session log, with forward slashes, with backslashes, and as a relative link between two private files
  When: a plan is drafted
  Then: all six are listed, each under its category from the table "Which mentions change"

**AC-5:** A plan drafted in the clash fixture names every clash in the table "What counts as a clash", with both paths. Check: run. [S2, S4]

**AC-6:** Every new path in a drafted plan begins with a folder that the shipped routing table or a project type names, and that no skill owns. Check: run. [S5]

### The approval

**AC-7:** A real run with a plan that has no approval, or an approval without quoted words or without a date, moves nothing and says what is missing. Check: run, once for each of the three. [S1]

**AC-8:** The feature's instructions say that the approval holds only words the maintainer wrote after seeing this plan. They also say that no answer means no, and that the agent never writes an approval of its own. Check: text. [S1]

**AC-9:** When any other part of the plan changes after the approval, a real run moves nothing and asks for a new approval. Check: run, with one target path edited. [model-inference]

**AC-10:** When a file in a mapped folder was added, removed or changed after the approval, a real run moves nothing and names each difference. Check: run, once for each of the three. [S4]

**AC-11:** When a required part of the plan is missing, a real run moves nothing and names the part. Check: run, once for each part. [S1]

### The dry run

**AC-12:** A dry run leaves the world unchanged. [S4, S7]
  Given: any fixture, with a full listing of the repository, and a listing of the folder that would hold the backup
  When: the dry run finishes
  Then: both listings are identical to the ones taken before. `git status` alone is not enough, because it does not show ignored files

**AC-13:** In the ordinary fixture, the moves that a dry run prints are exactly the moves that the real run then makes. Check: run. [S4]

### The move

**AC-14:** The number of files in `_local/` after a real run equals the number before it, once the files that the run itself is allowed to create are left out. Check: run. [S1, S4]

**AC-15:** After the files are moved and before any mention is rewritten, every file's hash equals the hash recorded for its old path. Check: run, and the run makes the same comparison itself and reports it. [S4]

**AC-16:** After a real run, every moved file whose mentions were not rewritten has the modified time it had before. Folders are not compared. Check: run. [S4, S8, S9]

**AC-17:** A name clash stops the run before the first move. [S2, S4, S9]
  Given: an approved plan, and one clash from the table "What counts as a clash", including one that appeared after the approval
  When: a real run starts
  Then: no file has moved, no file is overwritten, and the message names both paths

**AC-18:** On a disk that ignores letter case, a folder whose name changes only in case ends with the new spelling, and is not reported as a clash. Check: run, on Windows. [S9]

**AC-19:** A file that another program holds open stops the run, which names the file and ends with every file back at its old path, unchanged. Check: run, on Windows. The open file is in the last folder of the map, so that earlier moves must be undone. Depends on D5 (after an interrupted move). [S4, S9]

**AC-20:** After a real run, `_session-logs/`, `_status/`, `_shipped/` and `decisions/` hold the same files with the same hashes and modified times. `_session-logs/_capture/` is left out of the comparison, as it is in IN-01 (init-project scaffold), because a session hook writes there. Check: run. Depends on D9 (hand-written files in those folders). [S1, S2]

**AC-21:** When the backup cannot be made, or differs from the originals, nothing moves. Check: run, with a backup place that cannot be written, and with one byte of the copy changed before the comparison. Depends on D8 (what counts as the backup). [S1, S4]

**AC-22:** A real run creates, changes or removes only what the table "What a real run may write" allows. Check: run, by comparing full listings. [model-inference]

### What a run must not walk into

**AC-23:** Files behind a junction or a symbolic link are not in the inventory, and are unchanged after a real run. Check: run, in the nested fixture, with the link's target outside the repository. [S9]

**AC-24:** After a real run in the nested fixture, the nested repository is at its old path, and `git status` succeeds in it and in its linked worktree. Check: run. Depends on D6 (nested repositories and links). [S9]

**AC-25:** A real run or a drafting started in a linked worktree writes nothing, and names the main checkout's folder. Check: run. Depends on D7 (a linked worktree). [S8, S9]

**AC-26:** When Git tracks a file inside `_local/`, or the repository's own `.gitignore` does not cover the folder, a real run moves nothing and names the cause. Check: run, once for each. [model-inference]

**AC-27:** A run accepts one repository, and no path outside that repository's `_local/` is a source or a target. Check: text, and a run with a plan that holds a target containing `..`. [S1]

### The undo

**AC-28:** After a complete real run with rewritten mentions, an undo gives back the full listing taken before the run. The plan, the run's record and the backup may remain. Check: run. [S1, S4]

**AC-29:** An undo never loses work done after the move. [model-inference]
  Given: a completed run, after which one moved file was edited and one new file was added to a new folder
  When: the undo runs
  Then: the edited file is back at its old path with its new content, the new file is still where it was, and the report names both

**AC-30:** When a real run was cut off after at least one move, the next use of the feature finds it and moves nothing new. It puts every file back at its old path, unchanged. Check: run, by ending the process partway. Depends on D5 (after an interrupted move). [S4]

### Afterwards

**AC-31:** For every moved file, the old path leads to one new path that exists, through a record that `_local/README.md` links to. Check: run, for every file in the ordinary fixture. Depends on D3 (how an old path stays findable). [S3, S4]

**AC-32:** Apart from the files that the plan lists for rewriting, no file's content changes, and in those files only the listed lines change. Check: run. Depends on D4 (which mentions may be rewritten). [S1, S4]

**AC-33:** After a real run, every folder directly inside `_local/` is either in the table of `_local/README.md` or in the plan's list of what stays. Check: run. [S5]

### The feature itself

**AC-34:** For each criterion from AC-7 to AC-30 that is checked by a run, except AC-13, the matching test fails when the rule it guards is taken out. Check: run, in a copy of the feature. [S6]

**AC-35:** A `plab-init-project` run that only scaffolds still moves, renames and deletes nothing. Check: run, by repeating the check of AC-10 (nothing is moved) of IN-01. [S2]

**AC-36:** The maintainer approves one real plan, a real run carries it out, and the maintainer accepts the result. Check: the maintainer's own words, in this spec's Revisions. [model-inference]

## Behavior / Examples

### What a plan holds

| Part | What it says | Source |
|---|---|---|
| Inventory | Every folder in `_local/` today, with its number of files | [S1, S2] |
| Map | Old path, new path and number of files, one row for each folder or file that moves | [S1, S2] |
| What stays | Each folder or file that does not move, and why: owned by a skill, a nested repository, a link, or not decided yet | [S4] |
| Mentions | Each file and line that mentions an old path, its category, and whether it will be rewritten | [S1, S2] |
| Clashes | Each clash, with both paths, or the words "none found" | [S1, S2] |
| Backup | Where the copy will be, and how it will be checked | [S1, S2] |
| Undo | How the move is undone, and until when that is possible | [S1, S2] |
| Approval | The maintainer's words, quoted, with the date. Empty until then | [S1, S2] |

A plan with an unresolved clash can be drafted and shown. It cannot run (AC-17, a name clash).

### What counts as a clash

| Clash | Example |
|---|---|
| Two files would get the same new path | `misc/list.md` and `old/list.md` both go to `research/list.md` |
| A file is already at the new path | `research/list.md` exists and is not moving |
| Two new paths differ only in letter case, on a disk that ignores case | `research/List.md` and `research/list.md` |
| A file and a folder would share a path | A file `research/printer`, and a folder `research/printer/` |
| A new path would be inside a folder that stays because it is a nested repository or a link | `reference/tool/notes.md`, where `reference/tool/` is a repository |

One case looks like a clash and is not one: a folder that changes only its own letter case, such as `Audits/` to `audits/`. A simple test for an existing target finds the folder itself. In the trial, the rename worked [S9].

The last three rows are [model-inference]. The first two come from the earlier checker [S4].

### Which mentions change

This table shows the recommended answer to D4 (which mentions may be rewritten). Only the first row is settled.

| Where the mention is | What happens |
|---|---|
| A session log | Never edited [S1] |
| A record a skill wrote in `_status/`, `_shipped/` or `decisions/` | Not edited. It says what was true on its date |
| A private document that is still in use, such as an open plan | Rewritten, when the plan lists it |
| The agent's own memory files for this repository | Rewritten, when the plan lists it |
| A finished document, such as one going to `archive/` | Not edited |
| A tracked file | Reported, not edited. A tracked file should not cite a private file at all [S1], so the repair is a pull request that removes the citation |

### What a real run may write

| What | Where |
|---|---|
| The moved files | At their approved new paths |
| New folders, and the removal of folders the move emptied | Inside `_local/` |
| The backup | At the place the plan names, outside the repository's tracked files |
| The run's own record, which the undo reads | Inside `_local/`, outside every mapped folder |
| The record that translates old paths, if D3 (how an old path stays findable) keeps one | Directly inside `_local/` |
| The listed lines in files that the plan marks for rewriting | Where those files are |
| The table in `_local/README.md`, and one link to the record of old paths | `_local/README.md`, with the change shown in the plan |

### When a run stops

Every stop happens before the first move, except the last two. Every stop names its cause.

| Cause | Criterion |
|---|---|
| No approval, or an incomplete one | AC-7 |
| The plan changed after the approval | AC-9 |
| The disk no longer matches the plan | AC-10 |
| A part of the plan is missing | AC-11 |
| A clash | AC-17 |
| The backup failed | AC-21 |
| A linked worktree | AC-25 |
| Tracked private files, or a folder that is not ignored | AC-26 |
| A file is open or locked | AC-19 |
| A hash differs after the move | AC-15 |

### The fixtures

- **Ordinary:** a repository whose `_local/` holds folders under old names, one loose file and one empty folder. One folder differs from its target only in letter case. Each folder that a skill owns holds one file. The mentions of AC-4 (mentions in tracked and ignored files) are planted, and some modified times are a year old.
- **Clash:** the ordinary fixture with one case of each row of the clash table.
- **Nested:** the ordinary fixture with a Git repository inside an old folder, and a linked worktree of that repository. It also has a junction to a folder outside the repository, and a symbolic link where the system allows one.
- **Worktree:** the ordinary fixture with a linked worktree, which has a small `_local/` of its own.

### Example 1: A suggestion that becomes a move

An agent is working in a repository and sees that `_local/` has folders that the routing table does not name. It says so and offers to draft a plan. The maintainer agrees. The plan lists nine folders, and two files that want the same name. The maintainer corrects one target, which settles the clash. After reading the new version, the maintainer writes "approved, go ahead". The agent quotes those words with the date. The run makes and checks the backup, moves the files, compares every hash and rewrites the listed mentions. The report says how many files moved, and what stayed and why. It names the tracked files that still cite an old path, the place of the backup, and the way to undo the move (AC-1, AC-5, AC-7, AC-15, AC-32).

### Example 2: A file is open

```text
Stopped        misc/budget.md is open in another program
Moved back     31 files, all hashes and modified times as before
Next           close the file, then run the same plan again
```

The approval still holds, because the disk is exactly as the plan describes it (AC-10, AC-19).

### Example 3: An old session log

A session log from months ago cites a file `list.md` in the old folder `misc/`. The log is not edited. A reader opens `_local/README.md`, follows its link to the record of the move, and finds the new path in one lookup (AC-31).

## Non-Functional Requirements

| Category | Requirement | Source |
|---|---|---|
| Safety | The feature never commits, never pushes and changes no GitHub setting | [S2] |
| Privacy | The plan, the run's record and the record of old paths stay inside `_local/`. The backup holds the same private files, so it goes to a place that is not tracked by Git | [model-inference] |
| Portability | The feature behaves the same in Claude Code and Codex. It is built and tested on Windows, where the maintainer works | [S6, S9] |
| Invocation | It runs only when it is invoked by name, like the skill it follows from, and in both harnesses | [S5, S6] |

## Revisions

| Date | Author | Type | Description |
|------|--------|------|-------------|
| 2027-01-02 | claude | added | Initial draft created |

## Sources & Evidence

- **[S1]** The maintainer's rulings in the decision walk of 2026-12-09 to 2026-12-22, and on the three questions about one folder layout for every repository. They settle the sorting by kind of work, the `_local/` name, and the rule on citing private files. They let an agent suggest a move, and require an approved plan before any file moves. They also settle that one repository moves at a time, when a session is already there. That skill-owned folders keep their paths, and that session logs are never edited, were part of the layout and the rollout that the maintainer accepted. Maintainer-local record. Class A.
- **[S2]** `docs/internal/release-plans/_unassigned/IN-01_init-project-scaffold/spec.md`: its first non-goal, its AC-10 (nothing is moved), its exclusion of the capture folder, and the follow-up under its D1 (one spec or two), which lists what a move plan must hold. Class A.
- **[S3]** The maintainer's private exploration of 2026-11-13 on one folder structure across repositories, which an agent wrote. The rulings on it are cited to S1. Maintainer-local record. Class B.
- **[S4]** A private proposal of 2026-11-03 to reorganize this repository's own `_local/`, and the read-only checker written for it. It sorted by another principle, and the maintainer did not accept that layout. Its mechanics are reused here: dry by default, a rename on one disk, no existing target overwritten, a stop at the first failure, a record that can be reversed, and modified times preserved. Its move never ran, so none of this is proven by use. Maintainer-local record. Class B.
- **[S5]** `skills/plab-init-project/` at version 1.4.0: `SKILL.md`, `references/seed-templates.md`, `references/project-types.md`, `references/reconciliation-rules.md` and `scripts/scaffold-check.py`. Class A.
- **[S6]** `AGENTS.md`, the design frame and the engineering discipline, and `.github/docs-budgets.json`. Class A.
- **[S7]** `skills/plab-wrap-session/scripts/organize-logs.py` and that skill's `--organize` argument, an existing mode that moves private files and is dry by default. Class A.
- **[S8]** Three scripts and one library, read on 2027-01-02. `skills/plab-wrap-session/scripts/derive-log-facts.py` and `skills/plab-project-pulse/scripts/derive-pulse-facts.py` judge a private file by its modified time. `skills/plab-continue-session/scripts/reconcile.py` reports a cited path that no longer exists. `lib/session-logs.py` finds the main checkout from a linked worktree. Class A.
- **[S9]** A trial of file operations in a throwaway folder on 2027-01-02, on one Windows 11 computer with Python 3.12. A rename kept the modified time. A rename onto an existing file was refused, also when the names differed only in case. A case-only rename of a folder worked. An open file could not be renamed, and neither could its folder, but the closed file beside it could. Two ways of listing a folder entered a junction. A moved repository kept working, and its linked worktree did not. A new linked worktree had no `_local/`. The trial script was not kept. Class A for that computer only.

### Unverified Claims

These claims have no source outside this draft, and the maintainer has not ruled on them.

- "A file arrives exactly as it left." - appears in Non-Goals, 6.
- "The session skills read those already." as the reason for a non-goal - appears in Non-Goals, 8.
- "A file whose place is unclear stays until the maintainer decides." - appears in Requirements, 3.
- "It also covers relative links between private files, which a move breaks without any old path being written out." - appears in Requirements, 4.
- "It is not counted in its own inventory and it is not moved." - appears in Requirements, 6.
- "Silence, an approval of another repository's plan, and an approval given before the plan was shown do not count." - appears in Requirements, 7.
- "Content is proven by a hash of every file, before and after, and not by a count or a sample." - appears in Requirements, 12.
- "Mentions are rewritten only after the move has been verified, because a rewritten file no longer has its old hash." - appears in Requirements, 13.
- "A folder that the move has emptied is removed. A folder that was empty before stays, unless the plan maps it." - appears in Requirements, 14.
- "An undo exists for as long as the run's record and the backup do, and it has been run in a test, not only written down." - appears in Requirements, 20.
- "When any other part of the plan changes after the approval, a real run moves nothing and asks for a new approval." - appears in AC-9.
- "A real run creates, changes or removes only what the table "What a real run may write" allows." - appears in AC-22.
- "When Git tracks a file inside `_local/`, or the repository's own `.gitignore` does not cover the folder, a real run moves nothing and names the cause." - appears in AC-26.
- "An undo never loses work done after the move." - appears in AC-29.
- "The maintainer approves one real plan, a real run carries it out, and the maintainer accepts the result." - appears in AC-36.
- The last three rows of the clash table - appear in Behavior.
- "The plan, the run's record and the record of old paths stay inside `_local/`." - appears in Non-Functional Requirements.

### Gaps

- **Other systems.** Nothing was tried on macOS or Linux, where a rename can replace an existing file without a warning, or across two disks.
- **Backup and sync programs.** How one reacts to many renames at once is not known. It may see them as deletions and new files.
- **Long paths.** `archive/` adds a level to each path. No trial checked what happens near the Windows limit on path length.
- **Codex.** No part of this was tried there.
- **Size.** No measurement says how long hashing and copying take in a large `_local/`.
- **How often old session logs are read.** This is what decides how much the record of old paths matters, and nobody has measured it.

## Open Questions / Decisions

All ten are open. To accept every recommendation, reply `D1 A, D2 A, D3 C, D4 B, D5 A, D6 A, D7 A, D8 A, D9 A, D10 A`.

| ID | Title | Resolution | Status | Updated |
|----|-------|------------|--------|---------|
| D1 | Where the feature lives | (none) | Open | 2027-01-02 |
| D2 | What carries out the moves | (none) | Open | 2027-01-02 |
| D3 | How an old path stays findable | (none) | Open | 2027-01-02 |
| D4 | Which mentions may be rewritten | (none) | Open | 2027-01-02 |
| D5 | What happens after an interrupted move | (none) | Open | 2027-01-02 |
| D6 | What happens to a nested repository or a link | (none) | Open | 2027-01-02 |
| D7 | What a run in a linked worktree does | (none) | Open | 2027-01-02 |
| D8 | What counts as the backup | (none) | Open | 2027-01-02 |
| D9 | Whether a plan may move hand-written files into or out of a skill's folder | (none) | Open | 2027-01-02 |
| D10 | Where the suggestion to move appears | (none) | Open | 2027-01-02 |

### D1: Where the feature lives (Open)

**Summary.** Whether the move is a mode of `plab-init-project`, a skill of its own, or neither.

**Context.** `plab-init-project` already holds the routing table and the project type folders that a plan needs. It also promises that nothing is moved, and its text check fails when that sentence is missing [S5]. `plab-wrap-session` is a precedent for a mode that moves files in a skill that otherwise only writes [S7]. A new skill needs three documentation pages and an entry in `AGENTS.md`, which had 409 bytes left under its limit on 2027-01-02 [S6].

**Desired outcome.** One place for the layout, and a scaffold run that stays safe to start without thinking.

**Options / approaches.**

* **Option A:** A separate argument of `plab-init-project`. Without the argument, the skill still moves nothing. The promise and its text check must then say "except in this mode".
* **Option B:** A new manual-only skill. The promise stays as it is. The layout must be shared between two skills, and the new one is rarely used.
* **Option C:** No command. The plan's form and a script ship with `plab-init-project`, and an agent follows them when asked.

**Recommendation.** A, with medium confidence. The layout keeps one home, and a repository's move usually happens once, which is too little use to justify a skill. Choose B if the plain promise "this skill never moves a file" is worth more to you than that. Affects AC-35 (a scaffold run still moves nothing).

---

> **Maintainer decision:** _(pending)_
>
> * **Status:** Open
> * **Choice:** (none)
> * **Reasoning:** (none)
> * **Decided by / date:** (none)

### D2: What carries out the moves (Open)

**Summary.** Whether a script moves the files, or the agent does it with ordinary commands.

**Context.** The maintainer decided against a script for creating files, because a trial showed that the agent followed the list exactly [S1, S2]. Moving is different: one wrong step loses private files that Git cannot bring back. The earlier design used a script [S4].

**Desired outcome.** The run does what the plan says, every time, and the tests can prove it.

**Options / approaches.**

* **Option A:** A script checks the plan, moves, verifies and undoes. The agent drafts the plan, because choosing a target needs judgment.
* **Option B:** The agent does everything. There is no script to maintain, and no run is certain to behave like the one before it.

**Recommendation.** A, with high confidence. The criteria on hashes, cut-off runs and the undo can be tested on a script without paying for a model run each time. Affects AC-12 to AC-30.

---

> **Maintainer decision:** _(pending)_
>
> * **Status:** Open
> * **Choice:** (none)
> * **Reasoning:** (none)
> * **Decided by / date:** (none)

### D3: How an old path stays findable (Open)

**Summary.** Whether a record of the move, rewritten mentions, or both lead from an old path to the new one.

**Context.** Session logs are never edited, so rewriting alone cannot be enough for them. A record alone means that documents in daily use keep pointing at paths that are gone.

**Desired outcome.** No old path is a dead end, and documents in use are right without a lookup.

**Options / approaches.**

* **Option A:** A dated moves file directly in `_local/`, linked from its `README.md`. Nothing is rewritten.
* **Option B:** Rewritten mentions only. Old session logs then cite paths that nobody can translate.
* **Option C:** Both. The moves file covers everything, and the documents that D4 (which mentions may be rewritten) allows are also rewritten.

**Recommendation.** C. The moves file is what makes old logs usable, and rewriting a few living documents saves a lookup on each reading. Affects AC-31 and AC-32.

---

> **Maintainer decision:** _(pending)_
>
> * **Status:** Open
> * **Choice:** (none)
> * **Reasoning:** (none)
> * **Decided by / date:** (none)

### D4: Which mentions may be rewritten (Open)

**Summary.** Which files a run may edit to replace an old path, when D3 (how an old path stays findable) allows rewriting at all.

**Context.** Session logs are excluded already. Records that a skill wrote say what was true on a date. Agents also keep memory files for a repository, outside it, and those often name the file to start from. Tracked files should not cite private files at all [S1].

**Desired outcome.** What is read daily is right, and what is a record stays a record.

**Options / approaches.**

* **Option A:** Private documents still in use, each one listed in the plan.
* **Option B:** The same, plus the agent's memory files for this repository, each one listed in the plan.
* **Option C:** The same as B, plus tracked files, on a branch with a pull request.

**Recommendation.** B. A memory file with a dead path misleads every later session. Tracked files are only reported, because the right repair there is to remove the citation and not to update it. Affects AC-32 (only the listed mentions are rewritten).

---

> **Maintainer decision:** _(pending)_
>
> * **Status:** Open
> * **Choice:** (none)
> * **Reasoning:** (none)
> * **Decided by / date:** (none)

### D5: What happens after an interrupted move (Open)

**Summary.** Whether a move that stopped partway goes back to the start, or carries on.

**Context.** A move can stop because a file is open, or because the process or the computer stopped. The approved plan describes the folder before the move and the folder after it, and nothing in between.

**Desired outcome.** The folder is never left in a state that no document describes.

**Options / approaches.**

* **Option A:** Always roll back. The disk then matches the approved plan again, and the same plan can be run again. Work already done is repeated.
* **Option B:** Always resume. Nothing is repeated, but the run must first prove which moves were finished, and the cause may still be there.
* **Option C:** Ask each time. Both ways must then be built and proven.

**Recommendation.** A. Renames on one disk are quick to repeat, and there is one path to prove instead of two. If the same open file also blocks the way back, the run stops, names it and keeps its record, so that the rollback can finish later. Affects AC-19 and AC-30.

---

> **Maintainer decision:** _(pending)_
>
> * **Status:** Open
> * **Choice:** (none)
> * **Reasoning:** (none)
> * **Decided by / date:** (none)

### D6: What happens to a nested repository or a link (Open)

**Summary.** Whether a Git repository, a junction or a symbolic link inside `_local/` stays, moves as one piece, or stops the run.

**Context.** A moved repository kept working in the trial, and its linked worktree did not [S9]. A `_local/` can hold such a repository as a test project or as a copy of someone else's work.

**Desired outcome.** Nothing that works today is broken by a tidier folder.

**Options / approaches.**

* **Option A:** It stays where it is, and the plan lists it under "What stays". The other files in the same old folder still move, so that folder remains.
* **Option B:** It moves as one piece when the plan names it and it has no linked worktree. This gives a tidier result, with more cases to prove.
* **Option C:** The whole run stops until the maintainer has moved it by hand.

**Recommendation.** A for the first version. It cannot break anything, and B can be added if the leftovers turn out to matter. Affects AC-24 (a nested repository still works). AC-23 (nothing behind a link) holds under every option.

---

> **Maintainer decision:** _(pending)_
>
> * **Status:** Open
> * **Choice:** (none)
> * **Reasoning:** (none)
> * **Decided by / date:** (none)

### D7: What a run in a linked worktree does (Open)

**Summary.** Whether a run that starts in a linked worktree stops, or works on the main checkout's `_local/`.

**Context.** The session skills use the main checkout's log folder from a linked worktree [S8]. A move is a larger act than adding a log: another session may be working in the main checkout. The worktree can also have a small `_local/` of its own, which is easy to take for the real one.

**Desired outcome.** Nobody moves the wrong folder, or moves the right one from under another session.

**Options / approaches.**

* **Option A:** Stop, and name the main checkout's folder.
* **Option B:** Work on the main checkout's folder, as the session skills do, and say so.

**Recommendation.** A. It costs the maintainer one change of folder, once per repository. Affects AC-25 (a run from a linked worktree stops).

---

> **Maintainer decision:** _(pending)_
>
> * **Status:** Open
> * **Choice:** (none)
> * **Reasoning:** (none)
> * **Decided by / date:** (none)

### D8: What counts as the backup (Open)

**Summary.** Whether every run makes its own copy first, or the maintainer's existing backups are enough.

**Context.** The plan must name a backup and an undo [S1]. The run's record can reverse the renames, and a copy protects against a fault in the run itself. A copy takes time and space, and it is one more place that holds private files.

**Desired outcome.** An undo point from a minute ago, whatever goes wrong.

**Options / approaches.**

* **Option A:** The run copies every file it will move or rewrite to the place the plan names, compares the hashes, and keeps the copy until the maintainer deletes it.
* **Option B:** The maintainer states in the plan which existing backup covers the folder and when it last ran. No copy is made.

**Recommendation.** A. An ordinary backup can be hours old, and the run cannot check it. The plan shows the size of the copy before the approval. Affects AC-21 (the backup is made and checked).

---

> **Maintainer decision:** _(pending)_
>
> * **Status:** Open
> * **Choice:** (none)
> * **Reasoning:** (none)
> * **Decided by / date:** (none)

### D9: Whether a plan may move hand-written files into or out of a skill's folder (Open)

**Summary.** The four folders that skills own keep their paths. The question is whether a file that a person put in one of them may leave, and whether a file may be moved in.

**Context.** `decisions/` and `_status/` often hold hand-written documents beside what a skill wrote. The private proposal of 2026-11-03 moved files both ways [S4]. The feature cannot tell for certain which files a skill wrote.

**Desired outcome.** No skill loses a file it reads, and the rule is simple enough to check.

**Options / approaches.**

* **Option A:** Neither. The four folders are the same, byte for byte, after every run. The maintainer moves a stray file by hand.
* **Option B:** A plan may move a named file out or in, when its row says that a person wrote it.

**Recommendation.** A. A rule without exceptions can be checked with one comparison. Affects AC-20 (tool-owned folders are untouched).

---

> **Maintainer decision:** _(pending)_
>
> * **Status:** Open
> * **Choice:** (none)
> * **Reasoning:** (none)
> * **Decided by / date:** (none)

### D10: Where the suggestion to move appears (Open)

**Summary.** An agent may suggest a move. The question is which skill says so, and when.

**Context.** The report of `plab-init-project` already lists folders that the routing table does not account for, and offers nothing for them [S5]. The feature runs only by name, so without a suggestion somewhere the maintainer must remember it.

**Desired outcome.** The suggestion comes at a moment when it is useful, and does not turn into noise.

**Options / approaches.**

* **Option A:** Only that line of the `plab-init-project` report. It gains the sentence that a move plan can be drafted.
* **Option B:** The same, and every skill that writes into `_local/` says it too.
* **Option C:** Nowhere. The maintainer asks when wanted.

**Recommendation.** A. It is where the condition is already found, and it costs nothing in other sessions. Adds no criterion until it is decided.

---

> **Maintainer decision:** _(pending)_
>
> * **Status:** Open
> * **Choice:** (none)
> * **Reasoning:** (none)
> * **Decided by / date:** (none)
