# plab-init-project examples

Real runs of version 1.4.0 with their real output, from 2026-12-24. Three of them used a Git copy of a small sample project called Tally. [Tally](../../tutorials/examples/tally/README.md) counts the words in a folder of text files. The other one looked at a real public repository. The reports are shown as the agent printed them. Long text is trimmed, and `[...]` marks each cut. To use the skill, start with [the guide](README.md). For every option, see the [reference](reference.md).

## How to see what would happen first

<!-- outcome: ok -->

The copy of Tally had a README, a `.gitignore` with one line in it, a script and two sample notes. It had one commit. This command asks for a preview:

```text
/prisant-powertools:plab-init-project --dry-run
```

The skill printed this report, and wrote nothing:

```text
Would add      .gitignore (14 lines)
               _local/README.md, _local/ideas/, _local/research/, _local/design/,
               _local/plans/, _local/audits/, _local/evidence/
               AGENTS.md, CLAUDE.md, CHANGELOG.md
               docs/internal/decisions/README.md, docs/internal/decisions/0001-use-madr.md
               LICENSE (asks first)
               .gitattributes (asks first)
               .worktreeinclude (asks first)
Already fine   README.md
Needs a look   (none)
Not added      (none)
```

Below the report, it listed the seven questions that a real run would ask: the project type, one sentence about the project, the check command, the copyright holder, who made the decision, `.gitattributes` and `.worktreeinclude`.

Three files are marked "(asks first)". A real run creates them only after your answer. The other answers only add a line to a file. `.gitattributes` is one of them because Tally already has work in it, and the rule in that file can make existing files show as changed.

A comparison of every file before and after the run found no difference, ignored files included.

The count of lines is the agent's own, and it can be off. The real run below added 18 lines to `.gitignore`. Read `git diff .gitignore` when the number matters.

## How to set up a project that already has files

<!-- outcome: ok -->

The same copy of Tally, this time for real:

```text
/prisant-powertools:plab-init-project
```

The skill asked seven questions in one message and stopped. These are three of them:

```text
1. Which project type? I propose `general`. [...] With no answer, I use `general`.
[...]
3. Which one command checks everything? The repository has no tests. With no answer, `AGENTS.md`
   gets no commands section.
4. Who holds the copyright? `LICENSE` is missing. There is no stored name and no GitHub owner, so
   I can't offer one to confirm. [...] With no answer, I create no `LICENSE`, and `README.md` stays
   without a license section.
```

One message answered them all, with a no to `.worktreeinclude`. The skill then wrote the files and printed this:

```text
Added          .gitignore (18 lines), .gitattributes, LICENSE (MIT, Example Holder),
               AGENTS.md, CLAUDE.md, CHANGELOG.md,
               _local/README.md, _local/ideas/, _local/research/, _local/design/,
               _local/plans/, _local/audits/, _local/evidence/,
               docs/internal/decisions/README.md,
               docs/internal/decisions/0001-use-madr.md
Already fine   README.md
Needs a look   (none)
Not added      .worktreeinclude: you said no
```

This is the whole `AGENTS.md` it wrote:

```markdown
# tally

Counts the words in a folder of text files.

## Commands

- Check everything: `python tally.py notes --top 5`

## Where things are

- `_local/` is private to this computer. Git ignores it and most searches skip it, so start at `_local/README.md`, which says what each folder holds.
- A tracked file never cites a file inside `_local/`, because nobody else has that file. Naming the folder is fine.
- Decisions are in `docs/internal/decisions/`. Read them before you change how the project is built, and add a record when you make such a change.
- `CHANGELOG.md` lists what a user would notice. Add to its "Unreleased" section.

## Rules

- Run the check command before you say that work is done.
- Write commit messages in the conventional form: `feat:`, `fix:`, `docs:`, `chore:`.
- Never commit a password, a key or an `.env` file.
```

Notice three things. Nothing in the file is blank or waits for you to fill it in. The first line under "Commands" is the command from the answer. And Tally's own README is untouched, so it has no license section: adding one would be a change to a file that you already had.

Nothing was committed. `git status` shows one changed file, `.gitignore`, and the new ones.

## How to run it again

<!-- outcome: empty -->

The files from the run above were in place, and the skill ran once more in the same folder:

```text
/prisant-powertools:plab-init-project --type general
```

```text
I've checked the repository and have one question before I finish.

1. Add `.worktreeinclude`? It would hold four lines (`.env`, `.env.local`, `CLAUDE.local.md`,
   `.claude/settings.local.json`). Claude Code copies those ignored files into each new worktree.
   If you don't answer, I won't add it.

Nothing else needs your input, so I haven't written anything yet. [...]
```

The only question is about the one file that got a no the first time. The skill does not remember a no, because it stores nothing except the license holder. Everything else was already in place, and a comparison of every file showed no change.

So it is safe to run twice. Run it again after a fresh clone too, because a clone does not carry the `_local/` folders.

## How to check a public repository without changing it

<!-- outcome: ok -->

A dry run is also a quick inspection. This one looked at a clone of a real public repository, [`agent-resource-monitor`](https://github.com/prisant-labs/agent-resource-monitor):

```text
/prisant-powertools:plab-init-project --profile public --dry-run
```

```text
Would add      .gitignore (14 lines: [...])
               .gitattributes (asks first: the repository already has work in it, so existing files may show as changed)
               _local/README.md, _local/ideas/, _local/research/, _local/design/, _local/plans/,
                 _local/audits/, _local/evidence/
               CLAUDE.md
               docs/internal/decisions/0001-use-madr.md (asks first: who made the decision)
               docs/internal/decisions/README.md
               CONTRIBUTING.md (asks first: the one command that checks everything)
               CODE_OF_CONDUCT.md (asks first: how to report a conduct problem)
               SECURITY.md
               [...]
               .worktreeinclude (asks first)
Already fine   README.md, CHANGELOG.md, LICENSE, AGENTS.md
Needs a look   Private vulnerability reporting is off on this public repository.
                 Nothing is offered. The setting is under Settings, then "Advanced Security"
Not added      none
```

"Needs a look" is the list to read first. Here it found that GitHub's private reporting was switched off. The `SECURITY.md` that the skill would add sends people to that feature, so switch it on before you publish the file. The skill never changes a GitHub setting itself. The conditions it looks for are in the [reference](reference.md#needs-a-look).

The skill also asked GitHub whether the owner already shares files such as `CONTRIBUTING.md` for all its repositories. This owner shares none, so the skill would create them.
