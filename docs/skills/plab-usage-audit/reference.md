# plab-usage-audit reference

Arguments, settings, output, rules, scripts and limits of the skill. To use it, see [the guide](README.md). For real output, see the [examples](examples.md).

## Synopsis

```text
/plab-usage-audit [--date YYYY-MM-DD] [--config <path>] [--digest <digest.jsonl>] [--out <dir>]
```

| Argument | Default | Effect |
|---|---|---|
| `--date` | Today | The audit day. The focus week is the seven local days that end on it, and the prior week is the seven before |
| `--config` | `.claude/plab-usage-audit.local.md` in the current repository | The settings file |
| `--digest` | None | A session-log digest from `plab-project-pulse` for the same window. The practice lane then reads no log |
| `--out` | The settings file's `output_dir` | The parent folder. The bundle is `<out>/YYYY-MM-DD_claude-usage/` |

The skill is manual-only. Claude Code reads that from `disable-model-invocation: true` in `SKILL.md`, and Codex from `policy.allow_implicit_invocation: false` in `agents/openai.yaml`.

## What a run does

| Step | What happens |
|---|---|
| 1 | The skill reads the settings file, and stops with the example if it is missing. It computes the two weeks in your time zone, and the cutoff, which is 09:00 local time on the audit day unless `cutoff_local` says otherwise. It runs `check-placement.py`, and on exit 1 it stops and asks for `--out` |
| 2 | It asks once for the two plan-limit percentages that `/usage` shows, and records the answer and the time. A skipped answer is named under "Not measured" |
| 3 | `collect.py` measures the transcripts. `derive-audit-facts.py` gathers the reconciliation, workflow costs, versions, settings drift and credential presence. `shipped.py` lists what shipped. With `--pulse-facts`, `shipped.py` reuses a pulse run's facts and runs no git command |
| 4 | The practice lane reads the week's session logs for lessons, with at most two log readers. With `--digest`, it copies the digest and launches no reader. A `/insights` report newer than the previous audit is read for its feature suggestions |
| 5 | Three brief workers, usage, scorecard and config, run in parallel and write briefs to `data/briefs/` |
| 6 | The skill writes the bundle from the briefs and the data, corrects a brief wherever the data disagrees, and removes any claim that you approved, chose or declined something unless it quotes the record |
| 7 | A verifier checks every number and claim. Each correction is listed under `## Verification` in `data/README.md`. The bundle is not done before that section exists |
| 8 | `scrub.py` removes private patterns, the home path and every drive letter, and `bundle-check.py` checks the bundle. On exit 1, the skill fixes each named failure and runs both again. Exit 2 means the bundle is unverified |
| 9 | `ledger.py append-run` records the run's own cost, with the plan-limit answer, and `derive-audit-facts.py --commit-state` advances the state file |
| 10 | The skill replies with the bundle path, its five-minute version, the recommendations that need you and the checker's result line. It offers `/plab-resolve-open-items` for the asks, and does not start it |

The focus week stops at the cutoff, and the prior week runs through its whole last day, so those two figures are unequal windows. Compare the focus week with `prior_same_cutoff` in `global.json`, which stops the prior week at the same local time. The reconciliation tests the row that an earlier audit wrote, at that row's own cutoff, and never the row this run appended.

## Rules a run follows

- **Facts, not recall.** Every number comes from the collector, the facts script or the sweep. A number they did not produce is not written.
- **No agent opens a credential file.** The rules block in the skill's `references/workflow.md` goes unchanged into every agent prompt. Only `derive-audit-facts.py` touches credential files, and only for key names and modification dates. It never prints a value.
- **Every agent names a model.** By default it is Sonnet or Haiku, and never Opus. A short return is re-run once on the next tier, with the failure described.
- **Approvals carry their record.** A claim that you decided something quotes the record or names its path.
- **The skill never commits, pushes or publishes.** `check-placement.py` refuses a folder that git would track.

## Agents it starts

At most eight agents plus the verifier run in one audit. Each is recorded in `data/agents.json` and in the `## Agents` table of `data/README.md`.

| Agent | Model | How many | Reads | Escalation |
|---|---|---|---|---|
| Log reader | Sonnet, medium effort | 0 to 2, at most 20 logs each | Session logs in the window | A reader that returns fewer records than logs re-runs once on Opus for the missing logs |
| Usage brief | Sonnet, medium effort | 1 | `global.json`, `sessions.json`, `children.json`, `agent_calls.json`, `workflow_calls.json`, `projects.json`, `audit-facts.json`, and the previous bundle's `01-usage.md` | A brief missing a required section re-runs once on Opus |
| Scorecard brief | Sonnet, high effort | 1 | The previous bundle's `05-recommendations.md`, the decision sources, the change register and `audit-facts.json` | The same |
| Config brief | Sonnet, medium effort | 1 | `audit-facts.json`, the change register, the Claude Code settings file and the changelog entries between versions | The same |
| Verifier | Sonnet, high effort | 1 | The written bundle, every file under `data/` and the decision sources | None. The main loop judges its findings |

## What a bundle holds

One folder for each run, named `YYYY-MM-DD_claude-usage`, where the date is the audit day. A new ledger row and an updated state file are written beside it, and nothing is committed, pushed or published.

| Path | Contents |
|---|---|
| `README.md` | The window, whether there was enough history, the five-minute version, the recommendations table and the reading order |
| `01-usage.md` | Numbers by lane, the reconciliation, the advisor, workflows, depth, the automated population, routing, the model that ran, friction, and spend by project |
| `02-shipped.md` | Release tags and commits from the sweep, with `pre-merge/*` backup tags counted apart. Status beyond git belongs to `plab-project-pulse` |
| `03-scorecard.md` | The previous recommendations scored, decision records, due and overdue open items, the decision pattern, and the smallest set of asks |
| `04-config.md` | Findings, settings against the change register, Claude Code versions and changelog entries, credential presence by key name, and backup health when configured |
| `05-recommendations.md` | The recommendations, the practice lessons and one to-do list |
| `data/README.md` | The method notes, with the required headings below |
| `data/*.json`, `data/*.jsonl` | The collector output, the audit facts, the sweep and the digest |
| `data/briefs/*.md` | The brief workers' returns, kept for the verifier |

### Recommendations

A recommendation is a level-2 heading of the form `## <audit date> R<n> (<handle>): <title>`, such as `## 2026-10-30 R3 (routing-pin): Pin the Sonnet alias`. The date places it in time with no lookup, and no two audits share an id. Inside its own bundle a recommendation may be called `R3` after its first mention. Each one has a line `**Who acts:**` with one of `owner decides`, `owner acts`, `agent` or `agent after a yes`, and a line `**Mechanism:**` with one of `setting`, `rule`, `hook`, `skill`, `script`, `decision` or `habit`.

An audit before version 1.1.0 used a rotating letter, such as `X3`. Map such an id to the date of the bundle that raised it plus its letter, such as `2026-10-09 X3`. An open ask keeps its mapped id and its asked count for as long as it stays open.

### Verdicts in the scorecard

The scorecard scores only items that you were asked to decide or do, found in the configured decision sources, and it lists every source it read. Each verdict carries an evidence entry: a path and line, a command and its output, or a ledger row. A verdict without evidence is not written.

| Verdict | Meaning | Evidence it needs |
|---|---|---|
| Done | Applied and in effect | A file and line, a setting, or a command and its output |
| Partial | Some of it applied | The same, for the applied part |
| Not done | Nothing changed | The unchanged file, or the absence the item named |
| Overtaken | A later decision replaced it | The later decision's record |
| Decided, not applied | You decided, and nobody acted | The decision record and the unchanged target |

Each open ask carries `asked_count`, the number of consecutive audits that raised it. When an ask reaches three, the recommendation changes form. It offers the groundwork that would make the decision easy, such as an explainer, a built tool or a proposal to drop the ask, and does not ask again.

## The nine rules of the checker

`bundle-check.py` runs these on a bundle. Every run first proves each rule can fail, against the committed sample and at least one mutation for each rule. R3 has three, so the self-test counts 11.

| Rule | Fails when |
|---|---|
| R1, files | `README.md`, `01` to `05` or `data/README.md` is missing, or `data/` holds no `.json` file |
| R2, five-minute version | `README.md` has no level-2 heading that starts with `Five-minute version`, or its table lacks `ID` and `Who acts` columns |
| R3, recommendations | `05-recommendations.md` has no recommendation, an id is not in the date form, the ids carry more than one date, or a recommendation lacks a valid `Who acts` or `Mechanism` line |
| R4, method notes | The level-2 headings of `data/README.md` are not exactly these, in this order: `Windows`, `Exclusion method`, `Reconciliation`, `Commands`, `Ledger`, `Agents`, `Verification`, `Not measured` |
| R5, routing table | The `## Agents` table has no `Model` column, or a row has an empty model |
| R6, verification | `## Verification` is missing or empty. It lists each correction, or says `No corrections.` and names the verifier's model |
| R7, JSON | A `.json` file or a line of a `.jsonl` file does not parse |
| R8, privacy | A file holds a configured private pattern, the home path or a drive-letter path. A URL is not a drive-letter path |
| R9, approvals | A sentence in `03-scorecard.md` or `05-recommendations.md` says you approved, chose, decided, declined or said yes, and holds neither a backticked path nor a quotation in double quotes |

## The settings file

`.claude/plab-usage-audit.local.md` in the repository you run the audit from, with YAML frontmatter. Keep it out of git. The scripts read a small subset: scalars, quoted strings, `null`, booleans, numbers, block lists, one-line lists, and one level of mapping. Every path may start with `~`, and a relative path resolves from the repository the audit runs from. The example is in [`references/settings-example.md`](../../../skills/plab-usage-audit/references/settings-example.md).

| Key | Meaning |
|---|---|
| `transcript_root` | The folder that holds one subfolder for each Claude Code project. The default is `~/.claude/projects`. `--base` overrides it |
| `timezone` | An IANA name such as `America/Los_Angeles`, never a fixed offset. The default is the machine's own zone. `--tz` overrides it |
| `cutoff_local` | The local time on the audit day where the focus week stops. The default is `09:00`. Read by the skill |
| `output_dir` | Where bundles are written: `<output_dir>/YYYY-MM-DD_claude-usage/` |
| `allow_tracked_output` | `true` only for a private repository. Without it, the skill refuses a folder that git would track |
| `ledger_path` | The ledger file, one JSON line for each row, never rewritten |
| `ledger_mapping` | A JSON file that maps older ledger rows to period dates |
| `state_path` | The state file: the last Claude Code version, a snapshot of the settings keys, and the last audit date |
| `price_file` | Listed in the example. Not read by any script in this version. The collector prices from the skill's `references/pricing.json`, or from `--price-file` |
| `claude_settings` | The Claude Code settings file to watch for drift. The default is `~/.claude/settings.json` |
| `change_register` | A file of dated rows that record configuration changes. A changed key with no row after the last audit is reported as unregistered |
| `workflow_tolerance_usd` | How far per-workflow costs may exceed the workflow lane total before it is a finding |
| `automated.entrypoints`, `automated.dir_patterns` | What marks a session as automated. `dir_patterns` holds fragments of the transcript folder's name, and the flat key `noise_patterns` also works. No script reads `entrypoints` in this version: background sessions and `sdk-cli` sessions always count as automated |
| `project_aliases` | Patterns that turn transcript folder names into short labels. The key `aliases` also works |
| `decision_sources` | Files that record what you were asked and what you decided. The scorecard reads them |
| `credential_files` | Files checked by key name and modification date only. No agent opens them |
| `private_patterns` | Text that must never appear in a bundle. The skill passes each to `scrub.py` and `bundle-check.py` as `--private-pattern` |
| `sweep.roots`, `sweep.max_depth`, `sweep.exclude`, `sweep.author_pattern` | Where `shipped.py` looks for repositories, how deep, what to skip, and which commit authors count |

## Scripts

The skill runs these for you. Each can also be run alone, from the skill's `scripts/` folder. Exit 2 never means clean.

| Script | Usage | Exit 0 | Exit 1 | Exit 2 |
|---|---|---|---|---|
| `collect.py` | `--start <date> --end <date> [--focus-start <date>] [--cutoff <UTC time>] [--tz <zone>] [--base <folder>] [--out <folder>] [--ledger <file>] [--config <settings>] [--exclude-session <id> ...] [--price-file <file>]`, or `--reproduce <row id> --ledger <file> [--mapping <file>]` | Measured, with no finding | An unpriced model, model drift or a missing child file, and the files are written. Also a period that the `--ledger` file already holds, and then nothing is written | The transcript root is not a folder, or an input is broken |
| `derive-audit-facts.py` | `--config <settings> --data <folder> --ledger <file> --state <file> --out <file>`, or `--config <settings> --state <file> --commit-state --facts <file>` | No finding and no gap | A workflow cost gap over tolerance, a reproduction mismatch or an unregistered settings change | `--data` is missing or unreadable |
| `shipped.py` | `--config <settings> --start <date> --end <date> --prior-start <date> [--out <file>]`, or `--pulse-facts <file> [--out <file>]` | Written | A repository could not be swept, named in `gaps` | No root is readable, or the input file is missing |
| `scrub.py` | `<bundle> [--private-pattern <text> ...]` | Every readable file was scrubbed, even when nothing needed it | Not used | The bundle folder does not exist |
| `bundle-check.py` | `<bundle> [--private-pattern <text> ...]`, or `--self-test` | The self-test passed and every rule passed | The self-test passed and a rule failed | The self-test failed, or the folder or its `data/` is missing |
| `ledger.py` | `append --ledger <file> --row-json <file>`, `append-run --ledger <file> --date <date> --agents <file> [--period-start <date>] [--minutes <n>] [--dollars <n>] [--plan-session <n> --plan-weekly <n> --plan-read-at <UTC time>]`, `latest --ledger <file> --period-start <date> --period-end <date> --population <name> [--mapping <file>]`, `show --ledger <file> --row-id <id> [--mapping <file>]` | Done, or the row was found | A refused duplicate, no matching row, or an agent with no model, after the row was written | Broken |
| `check-placement.py` | `<output-dir> [--allow-tracked]` | The folder is outside any repository, or inside one that ignores it | The folder is inside a repository that does not ignore it | Git could not be run |
| `discover.py`, `sweep.py` | Copies of the scripts of `plab-project-pulse`, used by `shipped.py` | See the [pulse reference](../plab-project-pulse/reference.md#scripts) | | |
| `settings.py` | A module, not a command. It reads the settings file for the other scripts | | | |

`collect.py` with `--ledger` appends one measurement row for each period and population. It refuses to append a row whose period, population and method all match an existing row, and a differing method is appended as a re-measure. `--reproduce` re-runs a row's recorded method against the current price file and compares totals. Within one dollar is exit 0, and otherwise exit 1, naming the price file when its date differs.

`derive-audit-facts.py` writes `audit-facts.json`, and prints it. Its fields are `reconciliation`, `workflows`, `compactions`, `claude_version`, `settings_drift`, `model_pins`, `credentials`, `insights_report`, `previous_bundle`, `settings_snapshot`, `findings` and `gaps`. A model pin's value is printed only when it looks like a model id. A credential's value is never read into the output.

`scrub.py` replaces each private pattern with `<private>`, each form of the home path with `~`, and each remaining drive letter with `<drive>/`, keeping the tail of the path. It redacts every string in a `.json` or `.jsonl` file after decoding it, so a redaction cannot corrupt an escaped quote. A path that holds a private pattern is redacted as a whole.

## The collector's accounting rules

Every rule is proven by a fixture under `scripts/fixtures/collect/` and a test. [`references/accounting-rules.md`](../../../skills/plab-usage-audit/references/accounting-rules.md) gives each in full.

| Rule | What it does |
|---|---|
| Dedup | One usage record for each `(message.id, requestId)`, because Claude Code repeats the usage on every content block of a streamed response. Fields that count responses end in `_dedup`, and counts before the rule end in `_raw` |
| Advisor | Advisor iterations are priced at the advisor's own rate and kept apart. They never fold into executor cost |
| Prices | A model prices against an entry only if its id equals the entry, or equals it plus a run of digits, such as a dated snapshot. An id that matches nothing adds $0 and is listed under `unpriced_models` |
| Cache writes | A 1-hour write prices at 2 times the input rate, and a 5-minute write at 1.25 times. With no breakdown, a write counts as 5 minutes |
| Context depth | The largest executor iteration, never the top-level sum |
| Compactions | Counted only from `compact_boundary` records |
| Copied folders | A transcript folder that copies another is counted once, from its largest copy |
| Task notifications | A background agent's completion notice is not a user prompt |
| Model drift | A family whose newest model has no response while an older one does is listed, and the collector exits 1 |
| Straddling sessions | A session with responses in both halves carries a cost and a count for each half, and no single half label |
| Missing child files | A `.meta.json` with no sibling transcript is a finding |
| Local days | Attributed by the IANA zone, with daylight saving applied per timestamp |

The routing figures are `frontier_share_delegated_executor`, the share of delegated executor spend that went to the frontier models, and `advisor_share_total`, the advisor's share of all spend. The advisor is left out of the first. The target for the first is 25 percent.

## Files it reads

| File | Purpose | When it is missing |
|---|---|---|
| The settings file | Every value above | The skill stops and shows the example |
| Transcripts under `transcript_root` | The measurement | The collector exits 2 |
| The ledger and the state file | Earlier rows to reconcile, and the last audit's state | The reconciliation says `found: false`, and the settings drift check starts from a fresh baseline |
| `claude_settings` and `change_register` | Settings drift | The facts hold a gap |
| `credential_files` | Key names and modification dates only | The facts record that the file does not exist |
| Session logs, or `--digest` | The practice lane | The lane has nothing to read |
| `decision_sources` | The scorecard | The scorecard has nothing to score from that source |
| The previous bundle | The last recommendations and the last usage file | The scorecard has nothing to score |
| `references/pricing.json` | Prices and the order of each model family | The collector exits 2 |

## Limits

- It measures Claude Code transcripts on one machine. It does not read the plan limits itself, and asks you for them.
- It prices from a dated file. A model missing from the file is not priced, and is named.
- Its recommendations are advice. The scorecard shows whether you followed last week's, and does not make you.
- It does not repeat what `/usage`, `/insights` and `session-report` show. See the [guide](README.md#when-to-use-something-else).
- A verifier is a model. It checks each number against a data file, and cannot check what the data files omit.
- `bundle-check.py` does not require a `.jsonl` file or a `data/briefs/` file, because rule R1 names neither.
