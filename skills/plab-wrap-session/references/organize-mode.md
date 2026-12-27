# Organize Mode

The steps and rules of `/plab-wrap-session --organize`. `SKILL.md` says when to read this page.

`/plab-wrap-session --organize` files old session logs into `YYYY-MM/` month folders. It runs **instead of** a wrap: no session log is written, no hygiene sweep runs, no other check fires.

```bash
python scripts/organize-logs.py _local/_session-logs
python scripts/organize-logs.py _local/_session-logs --apply
```

`scripts/organize-logs.py` resolves against **this skill's own directory**, wherever the plugin is installed. The store argument is relative to the **project** being wrapped. In a linked worktree, pass the main checkout's store instead, because that is where every log lives: `<main checkout>/_local/_session-logs`, where the main checkout is the parent of the folder `git rev-parse --path-format=absolute --git-common-dir` prints. Do not assume the two share a root: when the installed plugin runs, the skill lives in the plugin cache and the project does not.

1. Run the script with no flags. It is dry run by default and prints the plan.
2. If the plan is empty, say so and stop. Nothing else happens.
3. Otherwise show the plan and ask once: "File these N logs into month folders? (y/n)"
4. On yes, re-run with `--apply` and report the result. On no, stop and change nothing.

**The current month and the previous month are never filed.** Recent logs stay flat, where resume reads them first.

**Never run `--apply` without the user confirming that specific plan.** The script moves files and never deletes, so a wrong move is reversible, but the confirmation is the contract.

The script exits non-zero when a target filename already exists in its month folder. Nothing is overwritten; surface the collision rather than retrying.

Store layout, and why discovery reads both the flat store and month folders, are defined once in `plab-continue-session/references/log-discovery.md`. Do not restate those rules here.

**Requires `plab-continue-session` 1.3.0+.** Older readers cannot see month folders, and a store archived for them reads as empty. Both ship in plugin v0.2.0, so an install is never mismatched with itself.
