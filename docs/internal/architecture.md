# Architecture overview

How the parts of `prisant-powertools` fit together, for someone about to change one. It explains structure and reasons. Each skill's version, modes and limits are in [`docs/status-skills.md`](../status-skills.md), the rules an agent must follow are in [`AGENTS.md`](../../AGENTS.md), and the way work is planned is in [`planning-artifact-model.md`](planning-artifact-model.md).

## The shape in one picture

```mermaid
flowchart TD
    H["Claude Code or Codex"] -->|"loads a skill"| S["skills/plab-NAME/SKILL.md<br/>the workflow the model follows"]
    S -->|"reads when a step needs it"| R["references/<br/>in the skill, or shared at the root"]
    S -->|"runs once for facts"| F["facts script<br/>reads, never interprets"]
    F -->|"shared rules"| L["lib/"]
    S -->|"the model judges and writes"| O["output file"]
    O -->|"gated by"| C["checker<br/>exit 0, 1 or 2"]
    C -->|"self-test"| G["CI: the Gate workflow"]
```

A skill is mostly instructions. Scripts do the two jobs a model does badly: collecting facts the same way every time, and checking that the result follows the rules.

## The folders

| Folder | What it holds | Who reads it |
|---|---|---|
| `skills/plab-<name>/` | One skill: `SKILL.md`, `HISTORY.md`, and where needed `references/`, `scripts/`, `examples/`, `assets/` and `agents/` | The harness and the model, at run time |
| `references/` | Guidance more than one skill uses, such as the decisions-section format | The model, at run time |
| `lib/` | Scripts a skill runs from outside its own folder, such as the session-log rules that two skills share | Skill scripts, at run time |
| `scripts/` | Checks on this repository itself | CI and the maintainer, never a skill |
| `evals/` | Cases that test whether each skill fires, or stays quiet, when it should | `claude plugin eval`, run by hand before a release |
| `docs/` | Two pages about the docs skills as a group: how they work, and examples of good pages | People |
| `docs/skills/` | Three pages for each skill: a guide, a reference and examples. A few have a fourth, on why the skill works as it does | People |
| `docs/internal/` | Decision records, schemas, this page, and the specs and plans | People and agents changing the plugin |

The line between `lib/` and `scripts/` is who runs the file. A script a skill runs ships to every user and belongs in `lib/` or in the skill. A script that judges this repository belongs in `scripts/`.

## Facts, judgment, check

The larger skills share one pattern.

1. **One facts script gathers everything.** Examples are `derive-log-facts.py`, `derive-ship-facts.py` and `derive-status-facts.py`. The number of separate calls is what makes a run slow and expensive, so one call reads git, the files and, where the skill needs it, GitHub. A source it cannot read is reported as a named gap, never as an empty result.
2. **The model judges.** It ranks, explains, decides and writes. It does not recount what the script already counted.
3. **A checker gates the output.** Examples are `check-log.py`, `walk-check.py` and `ship-check.py`. A checker tests form and consistency. It cannot tell whether a judgment is right.

The smaller skills, such as `plab-spec` and `plab-strategy-brief`, have no scripts and rely on `SKILL.md` and its references alone.

## Exit code 2 never means clean

Checkers use three exit codes: 0 for clean, 1 for findings, and 2 for broken. The third exists because a check that silently stopped working looks exactly like a check that found nothing. Most checkers therefore prove themselves before they judge anything: they plant a known fault in a sample and confirm that they find it. A checker that cannot find its planted fault exits 2.

## How skills depend on each other

Most skills stand alone. These links are the exceptions, and changing one side means checking the other:

| Shared piece | Used by |
|---|---|
| The session log format, with its rules in `lib/session-logs.py` | `plab-wrap-session` writes the log, and `plab-continue-session` reads it |
| `skills/plab-resolve-open-items/scripts/gather-backlog.py` | `plab-current-status` and `plab-ship` run it to read open decisions |
| The documentation map in `lib/docs-map.py`, whose place is [ADR 5](decisions/0005-documentation-map-location.md) (documentation map location) | `plab-ship`, `plab-wrap-session` and the three docs skills. All of them ask its `layer_of` whether a file is a document, so none may read the patterns itself |
| `references/write-a-documentation-map.md` | `plab-docs-plan`, `plab-docs-refresh` and `plab-ship`, when they offer or correct a map |
| Status snapshots from `plab-current-status` | `plab-project-pulse` reads them instead of sending an agent into the repository |
| `references/decisions-section.md` | `plab-spec`, `plab-strategy-brief`, `plab-release-plan` and `plab-resolve-open-items` |
| The documentation standard in `skills/plab-ship/references/` | `plab-ship`, and `plab-docs-write` for its cold reader |
| `references/documentation-guide.md` and its templates | `plab-docs-write`, and anyone writing a page here |

A script finds a shared file by its position relative to itself, because an installed plugin lives in a versioned cache folder and not in the project it works on. A shared file that moves breaks those lookups.

## Two harnesses, one source

Claude Code and Codex load the same `SKILL.md` files. Three things differ:

- **Manifests.** `library.json` is the source. `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json` and `manifest.generated.json` are generated from it and the skills' frontmatter by the separate `agent-skills-toolkit` repository, and are never edited by hand.
- **Manual-only skills.** Claude Code reads `disable-model-invocation` in `SKILL.md`. Codex reads `policy.allow_implicit_invocation` in the skill's `agents/openai.yaml`. A manual-only skill needs both, and CI fails when only one is present.
- **Project instructions.** Claude Code reads `.claude/CLAUDE.md`, which points to `AGENTS.md`. Codex reads `AGENTS.md` directly and by default stops at 32,768 bytes, which is why that file is kept short.

## From a change to a user

1. A change is made on a branch. Larger work has a spec and a plan first.
2. The Gate workflow runs on the pull request. `python3 scripts/run-tests.py` runs the same checks locally, except the conformance grade, which comes from the separate `agent-skills-toolkit` repository.
3. A release bumps the version in `library.json`, dates the `CHANGELOG.md` section and, after the merge, gets a `v*` tag. The tag makes `publish-release.yml` create the GitHub Release.
4. The `prisant-labs/agent-plugins` marketplace pins a released tag. Until that pin moves, users keep the older version.
5. A user updates the plugin and restarts the harness. A running session keeps the version it started with.

A merge is therefore not a release, and a release is not an install. Release on merge would tag and publish automatically after a merge that carries a version, once the checks pass again on the merged commit. It is built in part and not switched on here; [decision record 0003](decisions/0003-release-on-merge.md) explains it.

## Where output goes

| Location | What | Tracked |
|---|---|---|
| `_output/<skill-name>/` | Generated artifacts, by default | No |
| `_local/` | Session logs, walk records, status snapshots and ship records | No |
| `docs/internal/release-plans/` | Specs, plans and release plans | Yes |
| Beside the source document | Reviews from `plab-ai-review` | As the source is |
| The folder their settings file names | Bundles from `plab-usage-audit` and `plab-project-pulse` | Depends on that folder |

`plab-init-project` and `plab-org-profile-readme` write into the repository they set up or maintain. The "Output lands in" column of [`docs/status-skills.md`](../status-skills.md) has the full list.

These locations are in the repository a skill is working on, which is usually not this one. Tracked files may name the `_local/` folders that skills write to, but they never rely on one particular file there, because nobody else can open it.

## What this page does not cover

Specs and plans record what was intended when they were written, and they are not kept current. Where one disagrees with this page or with the code, the code is right. The documentation map in `docs/internal/docs-map.md` leaves them out for the same reason.
