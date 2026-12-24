# plab-release-plan examples

Real runs with their real output, from 2026-12-16, on copies of the small sample project Tally. [Tally](../../tutorials/examples/tally/README.md) counts the words in a folder of text files. The first two sections are one run. The other three are a second run, in which one message asked for three steps. The effort that the second run promoted is the spec that [`/plab-spec` wrote](../plab-spec/examples.md#how-to-write-a-spec-for-one-effort). Long output is trimmed, and `[...]` marks each cut. To use the skill, start with [the guide](README.md). For every option, see the [reference](reference.md).

## What a finished plan looks like

<!-- outcome: ok -->

This is the top of the `plan.md` that `--create` wrote, in the run of the next section.

````markdown
---
sequence: 01
target-version: v0.2.0
title: "Release plan 01: Word counting"
type: release-plan
status: draft                    # draft -> in-progress -> complete
created: 2026-12-16
updated: 2026-12-16
theme: "Word counting"
includes: []                     # list of effort ids (e.g., [S-07, S-05]); grows on promote
spec-count: 0                    # computed by --update
plan-count: 0                    # computed by --update
checklist-complete: false        # computed by --update
---
````

The folder is named by sequence and theme, and never by version, so a change of version number is a one-line edit. `status` starts as `draft`, and the three counts are computed by the skill.

## How to start a release plan

<!-- outcome: ok -->

Tally had no plans and no `docs/` folder. The command gave a version and a theme:

```text
/plab-release-plan --create v0.2.0 --theme "Word counting"
```

The skill derived a sequence number and a folder name, and wrote one file. This is the start of its reply:

```text
The release plan for `v0.2.0` is created at `docs/internal/release-plans/plan_01_word-counting/plan.md`. It has no efforts in it yet, so the next step is to write specs and promote them in.

| Field | Value | Source |
|---|---|---|
| Sequence | `01` | No `plan_NN_` folders existed, and no `docs/` folder existed at all. |
| Slug | `word-counting` | From the theme "Word counting", lowercased and kebab-cased. |
| Target version | `v0.2.0` | From the command. It is stored only in the `target-version:` frontmatter field. |
| Version clash | None | No other plan exists, so no other plan can claim `v0.2.0`. |
| Checklist items | 8, all unchecked | These are the built-in defaults only, because `release-checklist.yaml` does not exist. |
[...]
```

Two things in the reply are worth reading. The skill added a row for gate (f), which checks that a plugin's manifests declare the version. It marked the row not applicable, because Tally is not a plugin. And it raised an open decision in the plan, because six of the eight built-in checklist rows name files that Tally does not have:

```text
### D1: Checklist rows that do not fit Tally (Open)

**Summary.** Six of the eight built-in checklist rows name files that Tally does not have, so they need a deliberate decision rather than a silent tick.
[...]
**Recommendation.** Option A. Tally is about to cut its first tag, so this release is the cheapest moment to start a changelog. The five plugin rows can never apply to a single-script tool, so ticking them N/A with a reason is accurate rather than evasive.
```

The skill did not tick any row. The checklist is a gate, so deciding that a row does not apply is your call. Nothing was committed.

## How to read a gate on an empty release

<!-- outcome: empty -->

The second run was one message that asked for three steps. This is the whole message, as typed:

```text
/plab-release-plan --gate v0.2.0. Then run --promote --from _unassigned --to v0.2.0 S-01, and run --gate v0.2.0 again.
```

The folder already held one effort, `S-01`, in `_unassigned/`, and nothing had been promoted. The first gate said this:

```text
Aggregation: 0 efforts, 0 plans, 0 AC across the release.

INCONCLUSIVE - no efforts in scope for v0.2.0 (plan_01_word-counting).
Gates (a)-(e) evaluate per-effort artifacts and cannot run with zero efforts.
They are NOT passing; they are unevaluated.

  (f) plugin manifests declare v0.2.0 ........... PASS (n/a: no .claude-plugin/plugin.json)

Doc-update checklist: 0 of 8 checked.

NOT READY TO SHIP.
```

Notice that gates (a) to (e) are not marked PASS. With nothing to check, each of them would pass for no reason, and a row of passes would read as a clean bill of health. The skill says that they were not evaluated, and an empty release is never ready. Bring an effort in, and run the gate again.

## How to move an effort into a release

<!-- outcome: ok -->

The second step moved the effort. A move is atomic: either the whole folder and its frontmatter change, or nothing does. This is the skill's account of it:

```text
S-01 (skip short words with a `--min-length` option) is now promoted into `v0.2.0`.

- Folder move: `_unassigned/S-01_skip-short-words-with-a-min-length-option/` now lives under `plan_01_word-counting/`. [...]
- `spec.md` frontmatter:
  - I added `target-release: v0.2.0`, because that field did not exist before.
  - I set `linked-release` to `docs/internal/release-plans/plan_01_word-counting/plan.md`.
  - [...] I left `status: draft` and the spec body unchanged, as the promote rules require.
- `plan.md` frontmatter: `includes` became `[S-01]`. The status went from `draft` to `in-progress`, because this was the first promote. `spec-count` became 1, `plan-count` stayed 0, and `checklist-complete` stayed false.
- Aggregation table: It gained one row: `S-01 | Skip short words with a --min-length option | draft | (none) | (none) | no`.
```

The effort's spec was a draft, and the promote went ahead. That is intended. A promote records that you mean to ship the work, and the gate decides whether the work is ready.

## How to read a gate that says not ready

<!-- outcome: refused -->

The third step ran the gate again, now with one effort in scope:

```text
Aggregation: 1 effort, 0 plans, 10 AC across the release.

Hygiene gates:
  (a) spec status committed/fulfilled .......... FAIL (S-01 is draft)
  (b) every effort has coupled plan ............ FAIL (S-01 has no implementation-plan.md; no gate-waivers)
  (c) implementation plan ac-coverage complete . PASS (0 of 0 plans; nothing evaluated, see gate (b))
  (d) every phase Done ......................... PASS (0 of 0 plans; nothing evaluated, see gate (b))
  (e) no spec edited after plan ................ PASS (0 of 0 plans; nothing evaluated, see gate (b))
  (f) plugin manifests declare v0.2.0 .......... PASS (n/a: no .claude-plugin/plugin.json)

Doc-update checklist: 0 of 8 checked.

NOT READY TO SHIP. Resolve the 2 failed gates and check the 8 doc-update items, then re-run --gate.
```

Two gates failed, and the skill refused to call the release ready. To clear gate (a), answer the spec's three open decisions, and commit the spec so that its status is `committed`. To clear gate (b), write an implementation plan for the effort. Or record a waiver, with a reason, in the plan's frontmatter.

Read the three passes with care. Gates (c), (d) and (e) loop over implementation plans, and there are none, so they passed without checking anything. The skill marked them "0 of 0 plans" so that they do not read as real passes. They become real once gate (b) is cleared. The plan's own Hygiene Gates table still said "N/A (no efforts yet)" after the promote, because the skill never edits that table. The `--gate` report is the live answer.

The skill changed nothing in this step, and committed nothing in any step.
