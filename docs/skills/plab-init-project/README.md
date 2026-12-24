# plab-init-project

**Version:** 1.4.0
**Source:** [`skills/plab-init-project/`](../../../skills/plab-init-project/)

Set up a project so that you and your AI agents can work in it from the first day. The skill creates the instruction files that agents read, a private folder for your notes, decision records, and the usual project files such as a changelog and a license. It asks its questions first, so the files it writes are finished. It never changes a file you already have without showing you the change and getting a yes, apart from adding lines to `.gitignore`. Every option and file is in the [reference](reference.md), and real runs are in the [examples](examples.md).

The skill runs only when you type its name. It does not fire when you say "set up my project", because that sentence is common and the skill writes files into your project.

## Quick start

1. Open Claude Code in the folder of your project. A fresh clone is the usual case, and a folder with work in it is fine too. Git must be set up in the folder, so in a new folder run `git init` first.

2. To see what would happen, type the command with `--dry-run`. It prints a report and writes nothing:

   ```text
   /prisant-powertools:plab-init-project --dry-run
   ```

3. Type it again without `--dry-run`:

   ```text
   /prisant-powertools:plab-init-project
   ```

4. Answer the questions. They come in one message, and each says what happens if you skip it. A skipped question never leaves a blank behind: the line or the file is left out.

5. Read the report. It has four lists: what was added, what was already fine, what needs a look, and what was not added and why.

6. Look at the new files, and commit them yourself. The skill never commits.

## Choose a profile

| Profile | Use it for | What you get |
|---|---|---|
| `minimal` | Experiments and throwaway work | `AGENTS.md`, `CLAUDE.md`, a README, a changelog, a license, the Git files and the private `_local/` folder |
| `standard` | Real work in a private repository. This is the default | Everything in `minimal`, plus a folder of decision records |
| `public` | A project that other people will read and contribute to | Everything in `standard`, plus `CONTRIBUTING.md`, a code of conduct, a security policy, and templates for GitHub issues and pull requests |

You can raise the profile later. Run the skill again with `--profile public`, and it adds the new files and leaves the rest. It does not edit the `AGENTS.md` you have, so if it adds decision records, it gives you the line to add. What each profile creates is in the [reference](reference.md#the-profiles).

## Choose a project type

The type says what the project is for, such as `website`, `desktop-app` or `writing`. It adds a few folders, ignore rules and warnings for agents. If you leave it out, the skill looks at your files, proposes one and asks. The eight types are in the [reference](reference.md#the-project-types).

You do not choose a language. The skill sees a `pyproject.toml` or a `package.json` and adds the matching ignore rules.

## When to use it

- You start a project and want agents to find their instructions from the first session.
- You have an older repository with no agent instructions, no decision records or no place for private notes.
- You want to know what is missing from a repository. A dry run tells you and changes nothing.

## When to use something else

| You want | Use |
|---|---|
| To close a work session and keep a log of it | [`/plab-wrap-session`](../plab-wrap-session/README.md) |
| To pick up a session again | [`/plab-continue-session`](../plab-continue-session/README.md) |
| To write down what a feature must do | [`/plab-spec`](../plab-spec/README.md) |
| To find out what is wrong with a repository that already exists | [`/plab-audit`](../plab-audit/README.md) |
| Starter code or a package file | The tool made for it, such as `uv init`, `npm init` or `create-tauri-app`. Run this skill afterwards |
| To tidy a `_local/` folder that is already full | Do it by hand. This skill adds what is missing and never moves a file |

## How to tell it worked

- `git status` lists the new files as untracked. Nothing is committed.
- Git ignores `_local/`. This command prints the rule that does it:

  <!-- expect: _local/ -->
  ```bash
  git check-ignore -v _local/README.md
  ```
  <!-- not run: it checks your own project, which is not this repository -->

- `CLAUDE.md` holds the line `@AGENTS.md`, which is how Claude Code loads your instructions.
- Running the skill again adds nothing.

## Install

The skill comes with the `prisant-powertools` plugin, so there is nothing to install on its own. To get the plugin, type this in Claude Code:

```text
/plugin marketplace add prisant-labs/agent-plugins
/plugin install prisant-powertools@prisant-labs
```

To use only this skill in one project, link its folder into the project instead. Its name is then `/plab-init-project`, without the plugin's name in front:

```bash
ln -s /path/to/prisant-powertools/skills/plab-init-project .claude/skills/plab-init-project
```
<!-- not run: it names a path outside the repository -->

## Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| There is no `LICENSE` | You did not say who holds the copyright, and the skill does not guess | Run the skill again and answer that question |
| There is no `CODE_OF_CONDUCT.md` | The text needs a way to report a problem, and you gave none | Run the skill again with `--profile public` and give a contact |
| A community file is "Already fine", but it is not in your repository | The owner's public `.github` repository has it, and GitHub shows that copy everywhere | Nothing is wrong. To have a different text here, add your own file |
| No community file was added, because "the check did not run" | The skill could not ask GitHub whether the owner shares these files | Sign in with `gh auth login`, and run the skill again |
| "Needs a look" says that `CLAUDE.md` does not load `AGENTS.md` | Claude Code reads `AGENTS.md` by itself only when there is no `CLAUDE.md` | Say yes to the offer, which adds one line |
| `AGENTS.md` was not changed, though it is old | The skill never edits an `AGENTS.md` that exists | Edit the file yourself |
| `.gitignore` changed | The skill adds the lines it needs | Run `git diff .gitignore`. It only adds lines |
| The skill says that a type is not valid | Only the eight types are accepted. The language is detected | Leave out `--type`, and the skill proposes one |
| Nothing happens when you say "set up this project" | The skill runs only when you type its name | Type `/prisant-powertools:plab-init-project` |
