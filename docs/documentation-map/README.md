# How to write a documentation map

This page shows how to write, check and move a documentation map, for anyone who keeps a repository's documentation. The map is one short file, `docs/internal/docs-map.md`. It says which files are documentation and who reads each one, so that the skills check the right pages and leave the rest alone.

Five skills read it: [`/plab-docs-plan`](../skills/plab-docs-plan/README.md), [`/plab-docs-write`](../skills/plab-docs-write/README.md), [`/plab-docs-refresh`](../skills/plab-docs-refresh/README.md), [`/plab-ship`](../skills/plab-ship/README.md) and [`/plab-wrap-session`](../skills/plab-wrap-session/README.md). You need a map only if you use one of them. For every rule of the format, see the [reference](reference.md). To start from a map for a project like yours, see the [examples](examples.md).

## Before you start

- The project is a git repository, and its files are committed or staged. The skills see only files that git tracks.
- For the check, Python 3 is installed, and you know the plugin's folder. In Claude Code it is `~/.claude/plugins/cache/prisant-labs/prisant-powertools/<version>/`. On this page it is `<plugin folder>`.

## Let a skill draft it

This is the easiest way. In Claude Code, inside your repository, type:

```text
/plab-docs-plan
```

When there is no map, the skill drafts one and asks whether to save it. Say yes, then [check it](#check-it). The draft is the built-in patterns, so correct any file that it gives to the wrong reader.

## Write it yourself

1. Create `docs/internal/docs-map.md` with this text. The name is all lowercase. The text suits a project that keeps its pages in `docs/`:

   ```markdown
   ---
   human: README.md, CHANGELOG.md, docs/*
   technical: docs/internal/*, CONTRIBUTING.md
   agentic: AGENTS.md, CLAUDE.md, .claude/CLAUDE.md
   not-docs: docs/internal/plans/*, docs/archive/*, tests/*, */examples/*
   ---

   # Documentation map

   Plans and archived pages are left out, because they are supposed to age.
   ```

2. Change each line to name the files for one kind of reader. Separate them with commas, and keep them all on that one line. You can delete a pattern that names something you do not have, but it does no harm:

   | Line | Put here |
   |---|---|
   | `human:` | Pages for people who use the project |
   | `technical:` | Pages for people who change the project |
   | `agentic:` | Instructions for coding agents |
   | `not-docs:` | Files that no skill should check: plans, specs, roadmaps, old versions, test material |

3. On the `not-docs:` line, name every folder of plans, specs, archives and samples that you have. A single file works too, such as `docs/roadmap.md`. This matters most. `docs/*` also matches folders inside `docs/`, and `/plab-docs-refresh` can correct any page that is left in. Writing this line replaces the built-in one, so nothing is left out for you.

4. Under the second `---`, say why anything surprising is left out. The skills do not read that part. The next person will.

## Check it

The list holds only files that git tracks, so run `git add` on any new page first. The map itself is read either way. Then run the check from the root of your repository:

```bash
python <plugin folder>/lib/docs-map.py --repo . --check
```
<!-- not run: it holds a placeholder that the reader replaces -->

A good map prints one line that starts with `CLEAN`:

```text
CLEAN: `docs/internal/docs-map.md` sorts 4 documents: 2 human, 1 technical, 1 agentic
```

`CLEAN` means that the map can be read. It does not mean that the choices are right, so look at the list too. Run the same command without `--check`:

```text
source: settings, from `docs/internal/docs-map.md`
agentic    AGENTS.md
human      README.md
human      docs/install.md
technical  docs/internal/architecture.md
```

Look for two things: a plan or an old page that is in the list, and a page you care about that is not. The map itself is never in the list. When the list is right, commit the map, so that everyone who works on the repository gets it:

```bash
git add docs/internal/docs-map.md
git commit -m "Add a documentation map"
```
<!-- not run: it commits to the reader's repository -->

## Move an older map

Earlier versions kept the map in `.claude/plab-ship.local.md`. It still works, so there is no hurry. Move it if you want others to have it, because many repositories tell git to ignore `.claude/`.

The skills read the new place only from the version of the plugin that added it, and the [changelog](../../CHANGELOG.md) says which one. Update the plugin before you move a map.

1. See whether git tracks the old file:

   ```bash
   git ls-files .claude/plab-ship.local.md
   ```
   <!-- not run: its answer depends on the reader's repository -->

2. Create the folder `docs/internal/` if you do not have it.

3. Move the file. If step 1 printed the path, use git:

   ```bash
   git mv .claude/plab-ship.local.md docs/internal/docs-map.md
   ```
   <!-- not run: it changes the reader's repository -->

   If step 1 printed nothing, git was not tracking it. Move the file as you would any other, and then run `git add docs/internal/docs-map.md`.

4. If a line of the map names `.claude/plab-ship.local.md` itself, delete that name. The map does not need to list itself.

5. [Check it](#check-it), and commit.

## When it does not work

| What you see | Why | What to do |
|---|---|---|
| `PROBLEM  docs/internal/docs-map.md:2  ...` | Line 2 of the map has a mistake. The rest of the map was still used | Do what the message says. The [reference](reference.md#problems) lists every message |
| `NO MAP: save one as ...` | There is no map in either place | Follow [Write it yourself](#write-it-yourself) |
| `BROKEN: git could not list the tracked files of ...` | The folder is not a git repository | Go to the repository's folder. For a new project, run `git init` and add your files |
| `this older map is not read` | You have a map in both places, and the new one wins | Copy over anything you still need, and then delete the old one. If git does not track it, there is no other copy |
| A page is missing from the list | Git does not track it, it does not end in `.md`, or no line matches it | Run `git add` on it, or add a pattern for it |
| An old plan is in the list | `docs/*` matches it, and `not-docs:` does not | Add its folder to `not-docs:`, such as `docs/plans/*` |
| A technical page is listed as human | It matches only the `human:` line | Add it to `technical:`, which is tried first |
