# History - plab-docs-refresh

| Version | Date | Release | Type | Summary |
|---|---|---|---|---|
| 1.0.0 | 2026-12-15 | Unreleased | added | First version, specified by DS-03 (docs refresh). Finds documentation that is no longer true with a script over every documentation page and a Sonnet judge over the changed ones, applies computed fixes on a branch, and asks about the rest. Manual invocation only. |

## 1.0.0 - 2026-12-15

**Added: the skill.** `lib/docs-check.py` finds the statements a script can disprove. A Sonnet judge reads the pages changed since the last release for two things no script can find: a page that breaks a promise about itself, and two statements that cannot both be true.

A fix is applied without asking only when a script found it, its text was computed from the repository, and the line still matches. `apply-fixes.py` refuses to work on the default branch and never edits a changelog. `build-report.py` generates the report, and `report-check.py` checks it against the run.

The scope and the rule for applying fixes are decisions D1 (default scope of a refresh) and D2 (report only, or apply fixes) in the DS-03 spec.
