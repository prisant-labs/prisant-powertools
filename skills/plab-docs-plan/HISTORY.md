# History - plab-docs-plan

| Version | Date | Release | Type | Summary |
|---|---|---|---|---|
| 1.0.1 | 2026-12-27 | Unreleased | changed | The question about dashes that a cold reader answers from this repository's `AGENTS.md` is replaced by one about prose lines, because the dash rule is gone. |
| 1.0.0 | 2026-12-15 | v0.18.0 | added | First version, specified by DS-01 (docs plan). Grades a repository's documentation against twelve cells, checks that every skill and command has a page, and writes one ranked list of gaps with stable ids. Manual invocation only. |

## 1.0.0 - 2026-12-15

**Added: the skill.** `derive-docs-facts.py` reads the repository once. `build-plan.py` ranks the gaps and writes the plan. `plan-check.py` checks it with thirteen rules, and proves each rule against a committed sample on every run.

A Sonnet helper settles the kind of a page whose headings do not show it. A Haiku helper reads `AGENTS.md` alone and answers the routing questions, and each one it gets wrong is named in a gap.

The kinds of page and the ranking rule are decisions D3 (which kinds of page to use) and D4 (how gaps are ranked) in the DS-01 spec.
