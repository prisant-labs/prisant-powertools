---
type: docs-plan
repo: sample-repo
commit: 0000000000000000000000000000000000000000
generated: 2026-12-15
map-source: detected
ranking: depth-then-evidence
previous: none
cell-count: 12
gap-count: 16
last-gap: 16
inventory-count: 8
---

# Documentation plan: sample-repo

## The Answer

This repository has 16 gaps in its documentation, and 3 of its 12 cells are complete. Start with gap-01, `AGENTS.md`, because question rq-01 `Which skill writes a feature specification?` failed: the expected answer is not in AGENTS.md.

## Gaps

| ID | Cell | Kind needed | Proposed path | Reader | Evidence | Evidence rank |
|---|---|---|---|---|---|---|
| gap-01 | agentic/discover | agent-instructions | `AGENTS.md` | agentic | question rq-01 `Which skill writes a feature specification?` failed: the expected answer is not in AGENTS.md | 4 |
| gap-02 | technical/discover | explanation | `docs/internal/architecture.md` | technical | no page gives an architecture overview | 2 |
| gap-03 | technical/discover | reference | `docs/internal/docs-map.md` | technical | the repository does not have a documentation map, which tells tools which files are documentation | 2 |
| gap-04 | technical/discover | reference | `docs/status.md` | technical | no page gives an index or a status page | 2 |
| gap-05 | human/use | how-to | `docs/skills/two/README.md` | human | the skill `two` has no page with real content | 3 |
| gap-06 | technical/use | how-to | `docs/internal/build-test-release.md` | technical | no page gives the build, test and release commands | 2 |
| gap-07 | technical/use | reference | `docs/internal/configuration.md` | technical | the repository does not have a schema or a page for its settings | 2 |
| gap-08 | agentic/use | agent-instructions | `AGENTS.md` | agentic | no page gives how to use it in both Claude Code and Codex | 1 |
| gap-09 | human/use | how-to | `README.md` | human | no page gives a command or an example to copy | 1 |
| gap-10 | technical/understand | decision-record | `docs/decisions/0001-first-decision.md` | technical | no page gives a decision record with the options that lost | 2 |
| gap-11 | human/understand | explanation | `docs/how-it-works.md` | human | no page gives how it works, why, and when not to use it | 2 |
| gap-12 | agentic/trust | agent-instructions | `AGENTS.md` | agentic | no page gives what remains unproved | 2 |
| gap-13 | human/trust | how-to | `docs/troubleshooting.md` | human | no page gives troubleshooting | 2 |
| gap-14 | human/trust | how-to | `docs/upgrade.md` | human | no page gives what a successful run or an upgrade looks like | 2 |
| gap-15 | agentic/trust | reference | `evals/` | agentic | the repository does not have a check that an agent can run | 2 |
| gap-16 | technical/trust | how-to | `docs/internal/undo-a-change.md` | technical | no page gives how to undo a bad change | 1 |

## Ranking Rule

Gaps are ordered by depth, Discover then Use then Understand then Trust, and within a depth by evidence of need: a question an agent answered wrongly, then a surface with no page, then something missing from an absent cell, then something missing from a partial cell, then path order.

## The Twelve Cells

| Cell | Question | State | Files and evidence | Missing |
|---|---|---|---|---|
| human/discover | Does a person know that it exists? | present | `README.md` (heading Sample); `CHANGELOG.md` (heading Changelog) | - |
| human/use | Can a person use it correctly the first time? | partial | `README.md` (heading Quick start); `docs/skills/one/README.md` (heading Quick start) | a command or an example to copy |
| human/understand | Is the reason recorded for a person who uses it? | absent | - | how it works, why, and when not to use it |
| human/trust | Can a person tell that it worked, and recover when it did not? | absent | - | troubleshooting; what a successful run or an upgrade looks like |
| technical/discover | Can a maintainer find the parts? | absent | - | an architecture overview; an index or a status page; a documentation map, which tells tools which files are documentation |
| technical/use | Can a maintainer build, test and release it? | absent | - | the build, test and release commands; a schema or a page for its settings |
| technical/understand | Is the reason behind each big choice recorded? | absent | - | a decision record with the options that lost |
| technical/trust | Can a maintainer show that it works, and undo a bad change? | partial | `tests/test-tool.py` (tracked file) | how to undo a bad change |
| agentic/discover | Does an agent know what is here? | present | `AGENTS.md` (heading AGENTS.md); `skills/one/SKILL.md` (description of 15 words); `skills/two/SKILL.md` (description of 15 words) | - |
| agentic/use | Does an agent have the exact commands? | partial | `AGENTS.md` (heading Build and validate) | how to use it in both Claude Code and Codex |
| agentic/understand | Does an agent know the rules, and why they exist? | present | `AGENTS.md` (heading Conventions) | - |
| agentic/trust | Can an agent check its own work? | absent | - | a check that an agent can run; what remains unproved |

## Reader Needs

| Need | State | Evidence |
|---|---|---|
| a reader can find what each version changed without leaving the repository | met | CHANGELOG.md |

## Surfaces

2 surfaces, 1 with a page.

- `two` has no page. Proposed: `docs/skills/two/README.md`

## Agent Cold Reader

An agent read `AGENTS.md` and nothing else, and then answered these questions.

| Question | Asked | Result | Reason |
|---|---|---|---|
| rq-01 | Which skill writes a feature specification? | fail | the expected answer is not in AGENTS.md |
| rq-02 | Where do generated artifacts go? | pass | - |
| rq-03 | Which skill closes a session and writes its log? | pass | - |
| rq-04 | How many lines does one paragraph of prose take? | pass | - |
| rq-05 | How does a change reach main? | pass | - |
| rq-06 | What one command runs every test the gate runs? | pass | - |
| rq-07 | Where does plab-ship write its run record? | pass | - |
| rq-08 | Which file is the canonical manifest? | pass | - |

## Mixed-Kind Pages

- `README.md`: how-to in "Quick start"; reference in "Options"

## Inventory

| Path | Layer | Kind | Source | Notes |
|---|---|---|---|---|
| `AGENTS.md` | agentic | agent-instructions | script | - |
| `CHANGELOG.md` | human | changelog | script | - |
| `README.md` | human | how-to | script | - |
| `docs/logo.png` | human | unclassified | script | file is not a prose document |
| `docs/notes.md` | human | unclassified | sonnet | Loose notes that do no page's job. |
| `docs/skills/one/README.md` | human | how-to | script | - |
| `skills/one/SKILL.md` | agentic | skill-reference | script | - |
| `skills/two/SKILL.md` | agentic | skill-reference | script | - |

## Proposed Documentation Map

This repository has no map, so the layers above were detected. To keep them, save this as `docs/internal/docs-map.md` and commit it.

```markdown
---
human: README*, CHANGELOG*, FAQ*, GUIDE*, CONTRIBUTING*, docs/*
technical: docs/internal/*, docs/adr/*, docs/decisions/*, ARCHITECTURE*, DESIGN*, *.schema.json
agentic: AGENTS.md, CLAUDE.md, GEMINI.md, skills/*/SKILL.md, skills/*/references/*, .claude/rules/*, .claude/agents/*, agents/*
not-docs: evals/*, tests/*, test/*, fixtures/*, */examples/*, */fixtures/*, docs/internal/release-plans/*/*, docs/internal/ideas/*
---
```

## Out of Scope

This plan does not report a version number that disagrees with a manifest. The repository's own gates do, such as `scripts/version-parity-check.py`. It does not report a statement that is no longer true. `/plab-docs-refresh` does.

## What I Don't Know

- Whether a page that counts as present is any good. A cell is graded by headings and files, not by reading the prose.
