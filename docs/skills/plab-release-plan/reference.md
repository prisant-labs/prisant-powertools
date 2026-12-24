# plab-release-plan reference

Subcommands, files, rules and limits of the skill. To use it, see [the guide](README.md). For real output, see the [examples](examples.md).

## Synopsis

```text
/plab-release-plan --create vX.Y.Z --theme <text> [--target-date YYYY-MM-DD]
/plab-release-plan --promote --from _unassigned --to vX.Y.Z S-NN [S-NN ...]
/plab-release-plan --demote --from vX.Y.Z [--to _unassigned] S-NN [S-NN ...]
/plab-release-plan --update vX.Y.Z
/plab-release-plan --gate vX.Y.Z
```

The skill is manual-only. Claude Code reads that from `disable-model-invocation: true` in `SKILL.md`, and Codex from `policy.allow_implicit_invocation: false` in `agents/openai.yaml`. It has no scripts and starts no other agent, so it has no exit codes. It reports in its reply, and it commits nothing.

## Install

The skill ships with the `prisant-powertools` plugin. In Claude Code:

```text
/plugin marketplace add prisant-labs/agent-plugins
/plugin install prisant-powertools@prisant-labs
```

To use only this skill in one project, link its folder into the project's `.claude/skills/` folder, for example with `ln -s <plugin folder>/skills/plab-release-plan .claude/skills/plab-release-plan`.

## Subcommands

| Subcommand | Writes | Reads |
|---|---|---|
| `--create` | The release folder and its `plan.md` | `release-checklist.yaml`, if present |
| `--promote` | Moves effort folders, and updates frontmatter on each spec and plan, and on `plan.md` | Each effort's `spec.md` |
| `--demote` | Moves effort folders back, and clears the same fields | The same |
| `--update` | The aggregation table and the computed frontmatter fields of `plan.md` | Every effort folder in the release |
| `--gate` | Nothing | The plan, every effort's spec and plan, and the checklist |

### Create

| Input | Required | Notes |
|---|---|---|
| `vX.Y.Z` | Yes | A semantic version. It is stored as `target-version:` and does not name the folder |
| `--theme <text>` | Yes, in practice | A one-line theme. The folder's slug comes from it, so without it the skill asks and does not invent one |
| `--target-date <YYYY-MM-DD>` | No | A target date for the frontmatter |

The skill:

1. Requires the theme.
2. Takes the next unused two-digit sequence: it scans `docs/internal/release-plans/` for `plan_(\d\d)_`, takes the highest and adds one. Gaps are legal and are never filled.
3. Refuses if another plan already carries this `target-version`, and names it, because two plans claiming one version is the defect the naming scheme exists to prevent.
4. Refuses if `plan_NN_<slug>/plan.md` already exists.
5. Creates the folder and writes `plan.md` with an empty aggregation table, the hygiene gates and the doc-update checklist: the eight built-in rows plus any from `release-checklist.yaml`.
6. Reports the path, the sequence, the slug, the version and the checklist count, and says to run `--promote` next.

### Promote

| Input | Required | Notes |
|---|---|---|
| `--from _unassigned` | Yes | The only source in this version. Moving between releases is out of scope |
| `--to vX.Y.Z` | Yes | The release must exist, so run `--create` first |
| `S-NN ...` | Yes | One or more effort ids. Each must be a folder `_unassigned/<id>_<slug>/` |

The skill moves each whole folder to `plan_NN_<slug>/<id>_<slug>/`, sets the frontmatter below, and runs `--update`. It allows a spec with `status: draft`, because gate (a) catches drafts before the tag. That lets you scope work into a release before its criteria are frozen.

| File | Field | After a promote | After a demote |
|---|---|---|---|
| `spec.md` | `target-release` | `vX.Y.Z` | `null` |
| `spec.md` | `linked-release` | `docs/internal/release-plans/plan_NN_<slug>/plan.md` | `null` |
| `implementation-plan.md`, if present | `linked-release` | The same path | `null` |
| Both | `updated` | Today's date | Today's date |
| `plan.md` | `includes` | The id is added, and the list is sorted | The id is removed |
| `plan.md` | `status` | `draft` becomes `in-progress` on the first promote | `in-progress` becomes `draft` if `includes` is then empty |
| `plan.md` | `updated` | Today's date | Today's date |

A promote is atomic. The whole move and every update complete, or the operation fails and leaves no half-move: the source folder keeps its contents, and the spec and `includes` are unchanged. The skill refuses a whole batch if any one effort cannot be moved. If three of five would succeed, none move, and you either fix the two or run the three on their own.

| Failure | What the skill does |
|---|---|
| The source folder is missing | Refuses, and names the id that has no folder in `_unassigned/` |
| The destination exists | Refuses, and reports the collision |
| A disk error part-way | Moves the folder back, restores the frontmatter, and reports the error with its paths |
| A spec's frontmatter does not parse | Refuses, and names the file. It never skips it quietly |
| `plan.md` does not exist, or `--to` names a release that does not exist | Refuses, and says to run `--create` |

A promote does not change a spec's body or status, an implementation plan's body, or any other release. It does not judge whether a spec is ready, and it commits nothing.

### Demote

| Input | Required | Notes |
|---|---|---|
| `--from vX.Y.Z` | Yes | The source release |
| `--to _unassigned` | No | The only target in this version, and the default. Moving to another release, or to a `_shelved/` folder, is out of scope |
| `S-NN ...` | Yes | Efforts that are in the named release |

It reverses a promote, as the table above shows, and then runs `--update`. A missing effort is refused as it is for a promote.

### Update

`--update vX.Y.Z` walks the release folder and does four things:

1. Reads each effort's `spec.md` for `status`, `ac-count` and `title`, and its `implementation-plan.md` for `status`, `ac-coverage` and `phase-count`.
2. Regenerates the aggregation table.
3. Updates `spec-count`, `plan-count` and `checklist-complete`.
4. Reconciles `includes` with the folders. An id with no folder is removed, with a report, and a folder that is not in `includes` is added, with a report.

It leaves the theme, the context, the decisions, the notes, the text of the checklist, and the hygiene gates section alone, so it is safe to run at any time. It is also the first thing to run when a promote or demote seems to have left something odd. A folder with no `spec.md`, or whose name does not begin with an effort id, is skipped with a warning and gets no row.

### Gate

`--gate vX.Y.Z` is read-only. It walks these in order:

1. **The emptiness check.** If no effort is in scope, the release is `INCONCLUSIVE`, and gates (a) to (e) are reported as unevaluated, not passing. Gate (f) and the checklist are still evaluated, because they do not depend on efforts. A release tracked on purpose outside the spec chain can gate on (f) and the checklist alone, if the plan's Decisions section records that choice. The verdict still reads `INCONCLUSIVE`, and shipping is then your decision.
2. **The six gates** below, each reported as PASS or FAIL with the cause.
3. **The checklist**, counted as checked against total.
4. **The verdict.** `READY` only when at least one effort is in scope, every gate passes, and every checklist item is checked. Otherwise `NOT READY TO SHIP`, or `INCONCLUSIVE` when the release is empty.

The skill never sets `status: complete`. You do that after the tag exists.

## The hygiene gates

| Gate | Passes when | Fails with |
|---|---|---|
| (a) Spec status | Every effort's `spec.md` is `committed` or `fulfilled` | The id and `draft` or `superseded` |
| (b) Coupled plan | Every effort folder has an `implementation-plan.md`, or has a waiver with `gate: b` | The id and "no implementation-plan.md (and not waived)" |
| (c) AC coverage | Every `implementation-plan.md` has `ac-coverage: complete` | The id, the value, and the gaps |
| (d) Phases done | Every phase in each plan's completion table has the status `Done` | The id and each phase that is not done |
| (e) Staleness | No `spec.md` was edited after its sibling plan, by file time | The two dates |
| (f) Manifest version | `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json` both declare the version being gated | The two versions |

A gate whose input is absent is skipped. Gates (c), (d) and (e) skip an effort with no plan, because gate (b) covers that case, so they can pass with "0 of 0 plans". Gate (f) reports `PASS (n/a)` in a repository with no `.claude-plugin/plugin.json`, because it exists for plugin repositories and must not block others. It does not check `marketplace.json`, which legitimately points at the previous release until the tag is pushed.

The template of `plan.md` lists gates (a) to (e). The skill adds a row for (f) when it writes a plan, as [the examples](examples.md#how-to-start-a-release-plan) show.

### Waivers

A waiver is a row in the plan's `gate-waivers:` frontmatter:

```yaml
gate-waivers:
  - id: S-12
    gate: b
    reason: "One-line README fix; no implementation plan needed."
```

- A waiver must have a reason. The skill warns about an empty one and rejects it.
- It applies to one gate for one effort. `gate: b` waives only the coupled-plan gate.
- The report shows it as `PASS (waived: <reason>)`, so that the missing safeguard stays visible.
- `id` must be a real effort, and `gate` one of `a` to `e`.

## The doc-update checklist

A table in `plan.md` with a box for each row. `--gate` counts the checked boxes against all of them, and every box must be checked before the tag. A row marked `[x] N/A - <reason>` counts as checked.

| Doc | Update |
|---|---|
| `CHANGELOG.md` | Move items from Unreleased to the version's section |
| `README.md` | Bump any version references |
| `AGENTS.md` | Reflect new or renamed skills |
| `docs/skills/README.md` | Sync the per-skill version table |
| `skills/*/HISTORY.md` | Append the version's changes, for each affected skill |
| `.claude-plugin/plugin.json` | Bump the plugin `version` |
| `skills/*/SKILL.md` | Bump the per-skill `version`, for each affected skill |
| Git tag `vX.Y.Z` | Create the annotated tag, once everything above is done |

These eight rows are built in. `--create` writes them, and `--update` keeps them. Edit `plan.md` by hand to add a one-off row, such as "update the migration guide". `--update` does not overwrite your text. All it can change in this table is whether a box is ticked, and only in a row whose `doc` it knows.

### Project extensions

If `docs/internal/release-plans/release-checklist.yaml` exists, its `add:` list is appended after the built-in rows:

```yaml
add:
  - doc: "marketplace.json"
    update: "Description text references new version"
```

| Rule | Detail |
|---|---|
| Keys | `add` is the only one in use. `remove` is reserved and ignored |
| Each entry | An object with two required strings, `doc` and `update` |
| Order | Preserved |
| A `doc` that matches a built-in row | The built-in row wins, and the entry is ignored with a warning |
| A file that does not parse | The skill refuses to write the checklist, and reports the error. It never falls back to the defaults, because that would hide the fault |
| No file | The defaults alone |

To drop a built-in row that does not fit, tick it as `[x] N/A - <reason>`. If you make the same manual edit in every release, add it to `release-checklist.yaml` instead.

## The plan file

`plan.md` lives inside its own folder, with the effort folders beside it as peers:

```text
docs/internal/release-plans/
  plan_04_gates-that-cannot-fail-open/        the release folder
    plan.md                                   the release plan
    S-07_retry-policy/                        one folder for each effort
      spec.md
      implementation-plan.md
  _unassigned/                                efforts that have no release yet
    S-09_effort-intake/
      spec.md
  release-checklist.yaml                      optional project rows
```

The release is the closure boundary. When it ships, everything under its folder is frozen together, and the skill never modifies a released folder. The folder is named `plan_NN_<slug>/` by sequence and theme, never by version, because a version in a path is a prediction and semver may invalidate it. That happened twice in eight releases in this repository, and each time forced a folder rename and 358 and then 140 path rewrites.

### Frontmatter

| Field | Required | Holds |
|---|---|---|
| `sequence` | Yes | Two digits, matching the folder name. Never changes |
| `target-version` | Yes | `vX.Y.Z`. A prediction, so edit it freely, and never rename the folder to match |
| `title` | Yes | The template writes `"Release plan NN: <theme>"`, and the schema file shows `"Release plan: v1.4.0"`. Neither form is checked. Quote it, because it holds a colon |
| `type` | Yes | Always `release-plan` |
| `status` | Yes | `draft`, `in-progress` or `complete` |
| `created`, `updated` | Yes | ISO dates |
| `spec-count`, `plan-count` | Yes | The number of effort folders holding a `spec.md`, and an `implementation-plan.md`. Computed by `--update` |
| `checklist-complete` | Yes | Whether every checklist box is checked. Computed |
| `target-date` | No | A target date |
| `includes` | No | The effort ids in scope. Regenerated from the folders |
| `gate-waivers` | No | A list of `{id, gate, reason}` |
| `theme` | No | A short theme |

Do not hand-edit the computed fields, and do not invent new ones. `status` goes `draft`, then `in-progress` on the first promote, then `complete` when you set it after the tag. The schema that CI enforces is `docs/internal/schemas/release-plan.schema.json`.

### Sections

| Section | Written by |
|---|---|
| `## Theme` | You, from `--theme` |
| `## Context` | You. Optional |
| `## Aggregation` | The skill only. Never hand-edit a row |
| `## Hygiene Gates` | A static table that describes the gates. The `--gate` report is the live answer |
| `## Doc-Update Checklist` | The skill writes the rows, and you tick the boxes |
| `## Open Questions / Decisions` | You, in the [decisions format](../../../references/decisions-section.md) |
| `## Notes` | You |

### The aggregation table

| Column | Comes from |
|---|---|
| `id` | The prefix of the effort folder's name |
| `title` | `spec.md` `title`, cut at 60 characters with an ellipsis |
| `spec-status` | `spec.md` `status`: `draft`, `committed`, `fulfilled` or `superseded` |
| `plan-status` | `implementation-plan.md` `status`, or `(none)` |
| `AC-coverage` | The plan's `ac-coverage`: `complete`, `partial` or `unmapped`, or `(none)` |
| `has-plan?` | `yes` or `no` |

Rows are sorted by id. A spec with missing fields gets `(invalid)` in those columns, and `--gate` flags it. The table does not show how far each criterion is met, which commits changed, or who owns the work. The table is generated from the disk so that it is correct by construction: a table written by hand drifts after each promote or status change.

## Naming a release in a command

`--promote --to`, `--demote --from`, `--update` and `--gate` take `vX.Y.Z`. The skill finds the folder by reading `target-version:` in each `plan_*/plan.md`. A sequence such as `05`, or a folder name such as `plan_05_reconcile-at-resume`, is also accepted. A version that matches no folder is refused, and the skill lists what exists. A version that matches more than one is refused as well, and is never quietly disambiguated.

## Files it reads

| File | Purpose | When it is missing |
|---|---|---|
| `docs/internal/release-plans/plan_*/plan.md` | The plan, and its `target-version` | `--promote`, `--demote`, `--update` and `--gate` refuse |
| `docs/internal/release-plans/_unassigned/<id>_<slug>/` | The efforts to promote | `--promote` refuses |
| Each effort's `spec.md` and `implementation-plan.md` | The frontmatter for the table and the gates | A folder with no `spec.md` is skipped with a warning |
| `docs/internal/release-plans/release-checklist.yaml` | Project checklist rows | The defaults alone |
| `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json` | Gate (f) | Gate (f) passes as not applicable, if the first is missing |

The skill's own references, in the plugin, are loaded as needed: `plan-template.md` and `frontmatter-schema.md` for `--create`, `aggregation-table.md` for `--update` and `--gate`, `hygiene-gates.md` for `--gate`, `checklist-extension.md` for the checklist, and `promote-demote.md` for the moves.

## Limits

- The acceptance criteria live in specs. If you ask the skill to add one, it refuses and says to edit the spec or run [`/plab-spec --revise`](../plab-spec/README.md).
- The skill reports readiness and never tags or pushes. A tag is a manual act. It also never auto-sets `status: complete`, because that would let the skill say complete when no tag exists.
- It never promotes by a heuristic. You choose each effort.
- It manages the checklist of what to update, and never the content of the CHANGELOG, README or HISTORY.
- Moves are limited to `_unassigned` and a release. It cannot move an effort from one release to another.
- It writes the files and commits nothing. Commit when you are ready.
- A gate checks what is on the disk and not whether it is true. A spec marked `committed` that nobody reviewed passes gate (a).
- File times decide gate (e), so copying or checking out files can change the answer.
- This repository's own `docs/internal/release-plans/` follows this shape, with a `release-checklist.yaml`, and is a worked example.
