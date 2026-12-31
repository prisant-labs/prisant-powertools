# History - plab-docs-plan

| Version | Date | Release | Type | Summary |
|---|---|---|---|---|
| 1.1.0 | 2026-12-31 | Unreleased | changed | The proposed documentation map goes to `docs/internal/docs-map.md`, in place of `.claude/plab-ship.local.md`, and the skill says to commit it. A map at the older place is still read. A gap for a missing map keeps its id from an earlier plan. A mistake in the map is named in the plan, and a plan never offers to save over a map that is there. |
| 1.0.1 | 2026-12-27 | v0.19.2 | changed | The question about dashes that a cold reader answers from this repository's `AGENTS.md` is replaced by one about prose lines, because the dash rule is gone. |
| 1.0.0 | 2026-12-15 | v0.18.0 | added | First version, specified by DS-01 (docs plan). Grades a repository's documentation against twelve cells, checks that every skill and command has a page, and writes one ranked list of gaps with stable ids. Manual invocation only. |

## 1.0.0 - 2026-12-15

**Added: the skill.** `derive-docs-facts.py` reads the repository once. `build-plan.py` ranks the gaps and writes the plan. `plan-check.py` checks it with thirteen rules, and proves each rule against a committed sample on every run.

A Sonnet helper settles the kind of a page whose headings do not show it. A Haiku helper reads `AGENTS.md` alone and answers the routing questions, and each one it gets wrong is named in a gap.

The kinds of page and the ranking rule are decisions D3 (which kinds of page to use) and D4 (how gaps are ranked) in the DS-01 spec.
