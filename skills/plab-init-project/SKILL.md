---
name: plab-init-project
description: "Initialize agentic development infrastructure in a project. Creates standardized
  folders and seed files: AGENTS.md (open standard agent instructions), CLAUDE.md (Claude-specific
  overlay), a private _local/ folder with a routing table, and MADR v4 decision records.
  Three profiles: minimal (experiments), standard (working projects), public (open source).
  Non-destructive and idempotent - safe to run against an existing repository. Use when setting up
  a new project for AI-assisted development, or when adding agent support to an existing repo.
  Explicit invocation only: run /plab-init-project; it does not fire on its own. Pairs with
  /plab-wrap-session and /plab-continue-session, which write and read the session logs in _local/."
argument-hint: "[--profile minimal|standard|public] [--type agent-plugin|desktop-app|editor-plugin|website|cad|writing|data-catalog|general] [--license apache|--no-license] [--dry-run]"
disable-model-invocation: true
license: MIT
metadata:
  version: "1.4.0"
  updated: 2026-12-24
---

# Init Project

Set a repository up for work with coding agents. Look first, ask once, write files that are finished, and report honestly on what was already there.

## Input

| Input | Default | Options |
|-------|---------|---------|
| `--profile` | `standard` | `minimal`, `standard`, `public` |
| `--type` | The skill proposes one and asks | `agent-plugin`, `desktop-app`, `editor-plugin`, `website`, `cad`, `writing`, `data-catalog`, `general` |
| `--license apache` | MIT | An Apache-2.0 `LICENSE` |
| `--no-license` | off | No `LICENSE`, and no question about its holder |
| `--dry-run` | off | Print the report and write nothing |

| Profile | Use it for | What it creates |
|---------|------------|-----------------|
| `minimal` | Experiments | The files an agent and a license need, and `_local/` |
| `standard` | Working projects | The same, plus decision records |
| `public` | Published repositories | The same, plus the files visitors expect |

The exact lists are in `references/folder-spine.md` and `references/project-types.md`.

## Workflow

1. **Check the arguments.** If the `--type`, or the `--profile`, is not in the table above, stop before anything else. Say that it is not valid and list the valid ones. Do not guess what was meant, and write nothing.
2. **Look, and write nothing.** Read the reference files that the table at the end names for this step. Then read what the repository holds, including ignored files. If Git is not set up in the folder, stop and ask the maintainer to run `git init` first.
3. **Sort every path** of the profile and the project type into the four lists under "The report". When `--type` is not given, choose the type to propose.
4. **With `--dry-run`, print the report and stop.** Ask no question. Use the proposed type. Mark each path that needs an answer or a yes to be created or changed with "(asks first)", and after the four lists name every question that a real run would ask. Write nothing at all, inside or outside the repository.
5. **Ask the questions** below in one message, and wait for the answer. When no question applies, go on.
6. **Write `.gitignore` first, on its own,** and wait until that write has finished. Send no other write along with it. Then write the other files in the order of `references/folder-spine.md`, with the text of `references/seed-templates.md` and `references/code-of-conduct.md`. Follow `references/reconciliation-rules.md` for everything that exists.
7. **Make the changes that got a yes,** and no others.
8. **Print the report.** Commit nothing.

## The questions

Ask a question only when this run would create or change a file that needs the answer. Number the questions, so that they can be answered in one line. A condition with no offer is not a question: it belongs in the report. Do not print a report or a preview with the questions, because the report comes at the end. Say what happens with no answer.

| Question | Ask it when | With no answer |
|----------|-------------|----------------|
| Which project type? Propose one | `--type` is not given | `general` |
| What is this project, in one sentence? | `README.md` or `AGENTS.md` is missing | The sentence is left out |
| Which one command checks everything? | `AGENTS.md` is missing, or `CONTRIBUTING.md` will be created | No commands section |
| The facts the project type asks for, in one question | `AGENTS.md` or a tracked file of the type will be created, and the type has some | Those sentences are left out |
| Who holds the copyright? Or: is this stored name still right? | `LICENSE` is missing | No `LICENSE` |
| Who made the decision to keep decision records? | `0001-use-madr.md` will be created | No `decision-makers` field |
| How should someone report a conduct problem? | `CODE_OF_CONDUCT.md` will be created, or holds the 1.3.1 text and could be replaced | No new `CODE_OF_CONDUCT.md`. An old one stays as it is |
| Add `.gitattributes`? Existing files may show as changed | The repository already has work in it | No `.gitattributes` |
| Add `.worktreeinclude`? | It is missing | No `.worktreeinclude` |
| Apply this change? Show the exact lines, one question for each | A "Needs a look" condition has an offer | The file stays as it is |

When the type is proposed, ask for its facts in the same message. If the maintainer picks another type that has facts of its own, ask once more for those.

Never fill in an answer from memory, from Git's user name or from an earlier project. A guess at a name is worse than a missing one. An answer that covers only some questions leaves the others with no answer: do not ask again.

## The stored license holder

Nothing about the maintainer is built into this skill. The holder's name is stored on this computer, in `~/.claude/plab-init-project.local.md`, one line for each GitHub owner:

```text
example-owner: Example Holder
```

- Claude Code and Codex use this same file.
- Read the owner from the `origin` remote.
- With a stored name, show it and ask whether it is still right. Never use it without a yes.
- With no stored name, ask, and store the answer under that owner.
- When the maintainer corrects a stored name, use the new name and replace the stored one. Change no other line.
- With no GitHub owner, ask, use the answer and store nothing.
- Claude Code protects this folder, so it may ask the maintainer to approve the write. If the write is refused, do not try another way: say so, give the line to add by hand, and go on.

## The report

Every run prints four lists, and each path the scaffold covers is in exactly one of them. Folders inside `_local/` may share a line. Do not list a check that passed. Put a path in the first list that fits:

1. It has a condition from the "Needs a look" table, and no accepted change fixed it: **Needs a look**.
2. This run created or changed it, or a real run would: **Added**.
3. It exists: **Already fine**.
4. Otherwise: **Not added, and why**.

When one file has two conditions, name both on its one line.

Before you print the report, check it against these three points, and correct it:

1. **Needs a look** has every condition from its table that is true, whatever the profile is. A condition can be about a setting, or about a file that the scaffold does not cover, and it stays in the list.
2. No path is in two lists. If one is, keep it in the first list that fits.
3. **Added**, **Already fine** and **Not added** hold only paths that this profile, type and language cover.

```text
Added          .gitattributes, AGENTS.md, CLAUDE.md, _local/README.md, _local/ideas/, ...
               .gitignore (5 lines)
Already fine   README.md, CHANGELOG.md
Needs a look   LICENSE names Example Person, and the stored holder is Example Holder
Not added      .worktreeinclude: no answer
```

- **Added** is called **Would add** in a dry run. An existing file that changed is listed here too, with what changed. In a dry run, a file that needs an answer or a yes is listed here with "(asks first)", because nobody has said no yet.
- **Already fine** names what exists and needs nothing.
- **Needs a look** holds only the conditions in `references/reconciliation-rules.md`. Say what is offered.
- **Not added, and why** gives a reason for each path. Leave out every path that the chosen profile or type does not have. With `standard`, for example, do not mention `CONTRIBUTING.md` at all.

After a dry run, close with the command that makes the changes: `/prisant-powertools:plab-init-project`, with the same arguments and without `--dry-run`. After a real run, say that nothing was committed.

## Constraints

- Never change an existing file without a yes, except to add lines to `.gitignore`.
- Never move, rename or delete anything.
- Never commit, push or change a GitHub setting.
- Never leave an empty section, a note to fill something in, or a `{{VARIABLE}}` in a created file.
- Never create application code or a package file.
- Never run a scaffold tool such as `npm init`. Suggest one if the maintainer asks.

## References

| File | Purpose | Load when |
|------|---------|-----------|
| `references/folder-spine.md` | What each profile creates, and the order | Step 2 |
| `references/project-types.md` | What each type and language adds, and how to propose a type | Step 2 |
| `references/reconciliation-rules.md` | How existing files are treated, and the "Needs a look" conditions | Step 2 |
| `references/seed-templates.md` | The text of every created file | Step 2 |
| `references/code-of-conduct.md` | The text of `CODE_OF_CONDUCT.md` | Step 6, only when that file is created |

`scripts/scaffold-check.py` is for people who change this skill. A run never uses it.
