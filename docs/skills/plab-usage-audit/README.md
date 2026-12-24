# plab-usage-audit

**Version:** 1.1.1
**Source:** [`skills/plab-usage-audit/`](../../../skills/plab-usage-audit/)

Audit one week of your own Claude Code usage against the week before. It shows what the week cost by lane, meaning your main session, its subagents, workflows and the advisor, and by the model that actually ran, whether your routing rules held, whether last week's recommendations happened, what changed in your configuration, and the few changes worth making next. Every number comes from a script, and a verifier checks the bundle before you read it. Every flag, file and rule is in the [reference](reference.md), and real runs are in the [examples](examples.md).

The skill runs only when you type its name. It never commits, pushes or publishes. It keeps a ledger of every week it measures, which is what lets the next audit check whether your changes worked.

## Quick start

If you do not have the plugin yet, [install it](../../../README.md#-quick-start) first.

1. Check what you need. You need Python 3.11 or later and no other dependency. You also need your Claude Code transcripts, which live under `~/.claude/projects` by default.
2. Create the settings file. Copy the example in [`references/settings-example.md`](../../../skills/plab-usage-audit/references/settings-example.md) to `.claude/plab-usage-audit.local.md` in the repository you run the audit from, and keep it out of git. Edit every value. It names your transcript folder, time zone, ledger, decision sources, change register, credential files and private patterns. The [reference](reference.md#the-settings-file) describes each key.
3. In Claude Code, type:

   ```text
   /plab-usage-audit
   ```

4. Answer the one question it asks. It asks for the two percentages that `/usage` shows for your session and weekly plan limits. Reply with two numbers, or skip.
5. Open the bundle it names, `<output_dir>/YYYY-MM-DD_claude-usage/`, and read its `README.md` first. That file holds the five-minute version and the table of recommendations. Each recommendation's id is the audit date plus a number, such as `2026-11-03 R2`, so you can place it in time with no lookup.

For the week that ends on another day, add `--date`:

```text
/plab-usage-audit --date 2026-11-06
```

To reuse the session-log digest that a [`plab-project-pulse`](../plab-project-pulse/README.md) run wrote for the same week, pass it with `--digest`, and no log reader runs:

```text
/plab-usage-audit --digest pulse/2026-11-06/digest.jsonl
```

## When to use it

- Once a week, on a fixed day, to keep a history of what your agent usage cost and whether your changes worked.
- After you change settings, routing rules or models, to see the effect in the next week's numbers.

## When to use something else

| You want | Use |
|---|---|
| What you are spending right now, and how close you are to plan limits | `/usage`. It shows the current session and your plan limits live |
| Per-prompt token forensics, such as the costliest prompts | The `session-report` plugin |
| General advice on Claude Code features | `/insights` |
| Where every project stands, and what waits on you | [`/plab-project-pulse`](../plab-project-pulse/README.md) |
| What is wrong with one repository | [`/plab-audit`](../plab-audit/README.md) |

The three native tools each answer one question about the present, and none keeps history across weeks. This skill keeps it. [`references/positioning.md`](../../../skills/plab-usage-audit/references/positioning.md) compares all four in a table.

## How to tell it worked

- The reply names the bundle folder, gives its five-minute version, lists the recommendations that need you, and ends with the checker's result line, `CLEAN: canary proved, ...`. The word "canary" means the checker first proved that each of its rules can fail.
- The bundle holds `README.md`, five numbered files and a `data/` folder. The [reference](reference.md#what-a-bundle-holds) lists them.
- `data/README.md` ends with a `## Verification` section, and a `## Not measured` section that names every source the run could not read. A gap is written down and never left silent.
- The ledger has one new `audit_run` row for the week.

To check a bundle yourself, from the plugin's `skills/plab-usage-audit/scripts/` folder. The [README](../../../README.md#-quick-start) says where the plugin's folder is.

```bash
python bundle-check.py <bundle folder>
```
<!-- not run: it holds a placeholder that the reader replaces -->

## Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| The skill stops and shows the example settings | The settings file is missing | Create `.claude/plab-usage-audit.local.md` from the example, then run again |
| The skill asks you for `--out` | The output folder is inside a git repository that does not ignore it, and a bundle holds private data | Pass `--out` with a folder outside every repository, or one that the repository ignores. Set `allow_tracked_output: true` only for a private repository |
| `broken: the transcript root is not a folder` | `transcript_root` in your settings is wrong | Fix it, using a full path, and run again |
| The collector exits 1 and names `unpriced_models` | A model that ran is not in the price file, so it adds $0 to every dollar figure | Add its price to `references/pricing.json` in the skill's folder. The bundle reports it until then |
| The collector exits 1 and names `model_drift` | A model family's newest model never ran, while an older one did | Look for a setting that pins an old model. The bundle's usage file explains the effect |
| The checker prints a rule such as `R8` and exit 1 | The bundle holds a private pattern, the home path or a drive-letter path | Run `scrub.py` on the bundle with your private patterns, then run the checker again |
| The checker exits 2 | It could not prove its rules, or the folder is missing or has no `data/` | Treat the bundle as unverified, never as clean |
| The reconciliation says it could not test anything | The ledger has no earlier row for the prior week, which is normal on the first run | Nothing to fix. It tests next week |
| The scorecard is short or empty | It scores only items found in the files named under `decision_sources`, and it lists every source it read | Add the files that record your decisions to `decision_sources` |
| A claim of approval is missing from the bundle | The skill removes any claim that you approved or chose something unless it quotes the record | Add the record to a decision source, then run again |
