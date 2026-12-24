# plab-init-project

**Version:** 1.3.1
**Source:** [`skills/plab-init-project/`](../../../skills/plab-init-project/)

Set up a project so that you and your AI agents can work in it from the first day. The skill creates the instruction files that agents read, a folder for decision records, a place for notes that stay on your computer, and the usual project files such as a changelog and a licence. It never overwrites a file you already have, so you can run it on a new folder or on an old project. Every option and file is in the [reference](reference.md), and real runs are in the [examples](examples.md).

The skill runs only when you type its name. It does not fire when you say "set up my project", because that sentence is common and the skill writes files into your project.

## Quick start

1. Open Claude Code in the folder of your project. It can be empty, or it can hold work already.

2. Type:

   ```text
   /plab-init-project
   ```

3. Answer the two questions the skill asks: the name of the project, and one sentence about what it does. The skill uses the standard profile, the general project type and the MIT licence unless you say otherwise.

4. Read the list the skill prints. Each line starts with `Created:`, `Exists:` or `Updated:`, and the last line counts them. A project that already has a README shows `Exists:  README.md`, and the file is untouched.

5. Unless you passed `--no-onboard`, the skill then walks you through the new files and helps you fill in the sections that are still blank.

6. Look at what the skill made, and commit it yourself. The skill never commits.

To see what would happen first, add `--dry-run`. The skill then creates nothing and saves a list of what it would have created.

```text
/plab-init-project --dry-run
```

## Choose a profile

| Profile | Use it for | What you get |
|---|---|---|
| `minimal` | Experiments and throwaway work | `CLAUDE.md`, a README, a changelog, a licence, `.gitignore` and a `_local/` folder |
| `standard` | Real work in a private repository. This is the default | Everything in `minimal`, plus `AGENTS.md`, `DESIGN.md`, decision records, a backlog, a place for release plans and a folder for release notes |
| `public` | A project that other people will read and contribute to | Everything in `standard`, plus `CONTRIBUTING.md`, a code of conduct, a security policy, and templates for GitHub issues and pull requests |

You can raise the profile later. Run the skill again with `--profile public`, and it adds the new files and leaves the rest. What each profile creates is in the [reference](reference.md#the-profiles).

## When to use it

- You start a project and want agents to find their instructions from the first session.
- You have an older repository with no agent instructions, no decision records or no place for notes that stay local.
- You keep several projects and want them to have the same shape.

## When to use something else

| You want | Use |
|---|---|
| To close a work session and keep a log of it | [`/plab-wrap-session`](../plab-wrap-session/README.md) |
| To pick up a session again | [`/plab-continue-session`](../plab-continue-session/README.md) |
| To write down what a feature must do | [`/plab-spec`](../plab-spec/README.md) |
| To find out what is wrong with a repository that already exists | [`/plab-audit`](../plab-audit/README.md) |
| A layout of your own, with agent instructions kept somewhere else | Do not run this skill. It gives every project the same layout |
| A project type that is not `general`, `code-python` or `code-node` | Use `general`, then add your own files. The reference says how to add a type |

Running the skill on a project that already has the structure is safe, and it does nothing new.

## How to tell it worked

- The last line reads `Summary: Created N files/directories, skipped M existing`, and adds `updated K` when it changed `.gitignore`.
- `git status` lists the new files as untracked. Nothing is committed.
- Git ignores `_local/`. This command prints the rule that does it:

  <!-- expect: _local/ -->
  ```bash
  git check-ignore -v _local/README.md
  ```
  <!-- not run: it checks your own project, which is not this repository -->

- The files hold no `{{` placeholders.

## Install

The skill comes with the `prisant-powertools` plugin, so there is nothing to install on its own. To get the plugin, type this in Claude Code:

```text
/plugin marketplace add prisant-labs/agent-plugins
/plugin install prisant-powertools@prisant-labs
```

To use only this skill in one project, link its folder into the project instead:

```bash
ln -s /path/to/prisant-powertools/skills/plab-init-project .claude/skills/plab-init-project
```
<!-- not run: it names a path outside the repository -->

## Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| Every line says `Exists:`, and `Created 0` | The project already has everything this profile makes | Nothing is wrong. For more files, raise the profile |
| `AGENTS.md` was not changed, though it is old | The skill skips every file that exists. It does not merge into `AGENTS.md`, because no rule says what a merge would add | Edit the file yourself |
| The old `docs/decisions/` folder is still there | The skill leaves old layouts alone, and makes `docs/internal/decisions/` beside it | Move the records yourself, and update their links |
| The `AGENTS.md` and `CLAUDE.md` sections for build, test and run are still blank | You passed `--no-onboard`, and the skill fills only the files it makes in the same run, so a later run does not offer to | Fill them in by hand, or add the commands now |
| You do not need `DESIGN.md` | The skill adds it to every standard and public project | Delete it. It is for projects with a screen |
| `docs/releases/` and `docs/internal/release-plans/_unassigned/` are empty | Git does not track an empty folder | They will appear in Git when they hold a file |
| `.gitignore` changed | The skill adds the lines it needs, and always a `_local/` line | Run `git diff .gitignore`. It only adds lines |
| Nothing happens when you say "set up this project" | The skill runs only when you type its name | Type `/plab-init-project` |
