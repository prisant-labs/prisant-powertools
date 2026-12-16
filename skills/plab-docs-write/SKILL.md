---
name: plab-docs-write
description: "Write or expand the documentation for one target, up to five pages. Takes a gap from a plab-docs-plan file, or a cell, a kind and a path. Runs every command a page shows in a throwaway copy and puts the real output on the page, checks each page, has a newcomer agent test pages for people, links each page where readers look, and commits each one behind a credential and personal-data screen. Never pushes. Explicit invocation only: run /plab-docs-write; it does not fire on its own."
argument-hint: "--plan <plan.md> --gap gap-NN | --cell <cell> --kind <kind> --path <path>"
disable-model-invocation: true
license: MIT
metadata:
  version: "1.0.0"
  updated: 2026-12-15
---

# Docs Write

Fill one documentation gap with pages that are true. You write the prose. The scripts decide what may be written, run every command, and commit only what passes.

## Input

| Input | Notes |
|-------|-------|
| `--plan <plan.md> --gap gap-NN` | One gap from a `/plab-docs-plan` file. Both are needed, because two plans can use one id for different pages |
| `--cell <cell> --kind <kind> --path <path>` | A target the maintainer names, such as `--cell human/use --kind how-to --path docs/backup.md` |

Never choose a plan or a gap yourself. When neither form is complete, say what is missing and stop.

## Output

- One commit for each page on the current branch, with the link that leads to it. Nothing is pushed, merged or tagged.
- One record at `_output/plab-docs-write/YYYY-MM-DD_<byline>.md`. If git does not ignore `_output/`, ask before writing there.

## Workflow

`<skill>` is this skill's base directory, `<repo>` is the repository's root, and `<run>` is a new folder outside it. Exit 1 from any script is a refusal or a finding: its text says what to do. Exit 2 means the script could not do its work, so report it and stop.

### 1. Start

```bash
python <skill>/scripts/write-run.py start --repo <repo> --run <run> --plan <plan.md> --gap gap-NN
```

It checks the branch, reads the gap, and confirms that the repository still needs it. On a refusal, write nothing and report the reason. For `on-default-branch`, offer a branch name and create it on a yes.

### 2. Learn the subject, then list the pages

Read what the page is about: the code, its tests, its settings, and the documents beside it. A sentence you cannot trace to something you read or ran does not go on the page.

Read the entry for the page's kind in `references/documentation-guide.md` and its outline in `references/documentation-templates.md`, both at the plugin's root. One page does one job. When the subject needs content of another kind, such as a table of every option in a how-to, plan a second page for it.

Write `<run>/pages.json`, a list with the target first. `references/page-list.md` shows every field. Then:

```bash
python <skill>/scripts/write-run.py pages --repo <repo> --run <run>
```

It prints the pages. Show that list to the maintainer in your next message and go on. More than five pages is refused before anything is written: propose the split that the script prints, and stop.

### 3. Write

Write each listed page, and no other file. Do not add the links yourself; they are added with the commit. The first page must link to every page split off it.

Put each command in a `bash` block of its own, with a line before it that says what the output will hold:

````markdown
<!-- expect: 3 passed -->
```bash
python tests/run.py
```
````

The phrase must be in the output exactly as you write it, spaces and letter case included. Choose one that shows the command worked, and that would be missing if it had not. Use `no output` when silence is the result. Do not write the output yourself. A command that ends in an error always fails the check, so describe an error in a table and say in your report how you saw it. When a command cannot be run, put `<!-- not run: <reason> -->` after its block.

### 4. Run and check

```bash
python <skill>/scripts/run-commands.py --repo <repo> --run <run>
python <skill>/scripts/page-check.py --repo <repo> --run <run>
python <skill>/scripts/write-run.py sweep --repo <repo> --run <run>
```

The first runs the commands in a throwaway copy, with an empty home folder and none of the maintainer's settings or variables, and puts the real output on the page. A command that needs one of those cannot be run: say so on the page. When a command fails, find out whether the page or the program is wrong. Fix the page, or tell the maintainer about the program. Never weaken the expected phrase to make it pass.

The second checks each page with nine rules. The third looks for what the new pages made untrue elsewhere: fix each `FIX NOW`, and leave each `REPORT` for the record. Repeat until all three exit 0.

### 5. Test it on a newcomer

```bash
python <skill>/scripts/write-run.py reader --repo <repo> --run <run>
```

When it writes `cold-reader.txt`, start one agent with `model: sonnet` and tell it: "Read `<path>` and do exactly what it says. Reply with the JSON list it asks for and nothing else." Save the reply as `<run>/cold-reader.json`.

For each problem, fix the page and add `"fixed": true`, or add a `reason` why it stays. After a fix, run step 4 again. Where the harness has no agents, say so in step 7 with `--no-reader "<why>"`. Never answer for the reader, because you know the project.

### 6. Commit

```bash
python <skill>/scripts/commit-pages.py --repo <repo> --run <run> --trailer "<the session's attribution line>"
```

It checks every page again, screens each one for credentials, `_local/` paths, email addresses and home folders, adds its link, and commits it alone. A held page stays uncommitted, and so does any page that links to it. To correct a page after its commit, edit it and run steps 4 and 6 again with the same run folder. Never commit a held page yourself, and never edit the screen. Say which rule held it and on which line.

### 7. Record and report

```bash
python <skill>/scripts/write-run.py report --repo <repo> --run <run> --out-dir <repo>/_output/plab-docs-write --byline <short-name>
```

Then reply with:

- What a reader can now do, in one sentence, and each page with its commit.
- Anything held, any command that was not run, and any cold-reader problem that stays, each with its reason.
- Pages elsewhere that are now untrue, and that `/plab-docs-refresh` can fix them.
- The draft changelog lines. The maintainer or `/plab-ship` adds them.
- The record's path.

## Constraints

- **Real output only.** Every result on a page came from `run-commands.py`. Typing one yourself is a false claim, and the checker compares them.
- **One target for each run.** A page joins the list only because the target's content needed splitting, never because another gap was near.
- **Only listed pages and their links change.** `CHANGELOG.md` is never edited, and neither is a page the sweep reports.
- **The agent that tests the page runs on Sonnet,** sees a throwaway copy, and is told which pages to read.
- **The guide and the templates live in one place.** Point to them, and do not copy them here.

## What this does not do

- It does not decide what is missing. `/plab-docs-plan` does.
- It does not correct old pages. `/plab-docs-refresh` does.
- It does not write specs, plans or release plans, which are not documentation here.
- It does not push, open a pull request, merge or release. `/plab-ship` does.

## References

| File | Load when |
|------|-----------|
| `references/page-list.md` | Writing `pages.json`, or a step refuses the list |
