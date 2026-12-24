# plab-project-pulse

**Version:** 1.1.1
**Source:** [`skills/plab-project-pulse/`](../../../skills/plab-project-pulse/)

Roll every repository you keep into one private weekly pulse. It shows what shipped, what each project says is next, and what waits on you, ranked across projects with the age of each waiting item. It reuses fresh [`plab-current-status`](../plab-current-status/README.md) snapshots instead of reading those repositories again, and it writes a dashboard that opens in any browser. Every flag, file and rule is in the [reference](reference.md), and real runs are in the [examples](examples.md).

The skill runs only when you type its name. It never commits, pushes or publishes, and it changes no repository.

## Quick start

If you do not have the plugin yet, [install it](../../../README.md#-quick-start) first.

1. Check what you need. You need Python 3.11 or later and `git` on your path. The GitHub command line `gh` is optional. Without it, the pulse has no release or pull request counts.
2. Create the settings file. Copy the example in [`references/settings-example.md`](../../../skills/plab-project-pulse/references/settings-example.md) to `.claude/plab-project-pulse.local.md` in the repository you run the skill from, and keep it out of git. Edit every value. The file names your root folders, how deep to search, your commit author pattern, your time zone, the output folder and the state file. The [reference](reference.md#the-settings-file) describes each key.
3. In Claude Code, type:

   ```text
   /plab-project-pulse
   ```

4. Wait for the reply. It gives the run folder, a three-sentence answer, the three oldest waiting items and the checker's result line.
5. Open `dashboard.html` in the run folder `<output_dir>/YYYY-MM-DD/` with a browser, or read `readout.md` beside it.

A full run launches a few model agents to read repositories that have no fresh snapshot. For a run with no agent at all, add `--quick`:

```text
/plab-project-pulse --quick
```

To reuse the session-log digest that [`plab-usage-audit`](../plab-usage-audit/README.md) wrote for the same week, pass it with `--digest`, and no log reader runs:

```text
/plab-project-pulse --digest audits/2026-11-06_claude-usage/data/digest.jsonl
```

## When to use it

- At the weekly review, to see where everything stands and which decisions wait on you.
- When you want the waiting items of every project in one list, oldest first.
- When you want to know which active repository to document next. The readout lists each active repository that has no fresh snapshot, with "run `/plab-current-status` there". A snapshot makes the next pulse cheaper and deeper.

## When to use something else

| You want | Use |
|---|---|
| Where one project stands, and what to do next in it | [`/plab-current-status`](../plab-current-status/README.md). It reads the one repository you are in, in depth, and writes a Markdown file to that repository's `_local/_status/` |
| To answer the waiting decisions | [`/plab-resolve-open-items`](../plab-resolve-open-items/README.md). The pulse offers it and never starts it |
| What the repository contains and what is wrong with it | [`/plab-audit`](../plab-audit/README.md) |
| Your own Claude Code spend and routing | [`/plab-usage-audit`](../plab-usage-audit/README.md) |

The two skills divide the question. "Where is this project?" is `/plab-current-status`. "Where is everything?" is the pulse, which keeps one entry per repository and never writes a snapshot.

## How to tell it worked

- The reply names the run folder and ends with the checker's result line, `CLEAN: canary proved, ...`. The word "canary" means the checker first proved that each of its eleven rules can fail.
- The run folder holds `pulse.json`, `coverage.md`, `readout.md` and `dashboard.html`. The [reference](reference.md#output) lists every file.
- `coverage.md` states what the run could not see, such as repositories without an upstream or failed `gh` calls. A gap is written down and never left silent.
- The dashboard shows one card for each repository the pulse found.

To check a finished folder yourself, from the plugin's `skills/plab-project-pulse/scripts/` folder. The [README](../../../README.md#-quick-start) says where the plugin's folder is.

```bash
python pulse-check.py <run folder>
```
<!-- not run: it holds a placeholder that the reader replaces -->

## Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| The skill stops and shows the example settings | The settings file is missing | Create `.claude/plab-project-pulse.local.md` from the example, then run again |
| The skill asks you for `--out` | The output folder is inside a git repository that does not ignore it, and a pulse is private | Pass `--out` with a folder outside every repository, or add the folder to the repository's ignore file |
| `BROKEN: no configured root is a readable directory` | Not one root in your settings exists | Fix `roots`, using full paths, and run again |
| The report lists gaps about `gh` | `gh` is not installed, not signed in, or timed out | The pulse still ran. Sign in with `gh auth login`, or accept the gap |
| The checker prints `R9` or another rule name and exit 1 | The output broke a rule | The skill fixes each named failure and runs it again. Read the named rule in the [reference](reference.md#the-eleven-rules) |
| The checker exits 2 | It could not prove its rules or could not read the folder | Treat the output as unverified, never as clean |
| A dormant repository shows an old entry | Dormant repositories keep the entry they had when last refreshed, with that date on the card | Nothing is wrong. It refreshes when the repository next has a commit or a session log |
| A waiting item's age restarted | Its wording changed between runs, and the age is matched by repository and text | Nothing to fix. It is a known limit |
| Spend shows as unknown | No `projects.json` from the usage audit was given, or its folders matched no repository | Pass the usage audit's `projects.json` for the same week to `build-pulse.py` with `--spend`. The settings key `usage_projects_json` is not read in this version. Spend that matches no repository is named in the gaps |
