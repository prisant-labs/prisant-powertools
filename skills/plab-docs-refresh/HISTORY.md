# History - plab-docs-refresh

| Version | Date | Release | Type | Summary |
|---|---|---|---|---|
| 1.2.0 | 2026-12-31 | Unreleased | changed | The skill reads the documentation map from `docs/internal/docs-map.md`, and offers to write a missing one there. A map at the older `.claude/plab-ship.local.md` is still read. It stops and asks when the map has a mistake, because the map decides which pages it may correct. A correction is held when the map leaves its page out by the time it is applied. |
| 1.1.1 | 2026-12-27 | v0.19.2 | removed | The documentation check loses its `dash-excluded` rule, which only watched the files that this repository's own dash check skipped. That check is gone (H-05, retire dash enforcement). |
| 1.1.0 | 2026-12-24 | v0.19.0 | feature | The report names a code block that never closes. |
| 1.0.0 | 2026-12-15 | v0.18.0 | added | First version, specified by DS-03 (docs refresh). Finds documentation that is no longer true with a script over every documentation page and a Sonnet judge over the changed ones, applies computed fixes on a branch, and asks about the rest. Manual invocation only. |

## 1.1.0 - 2026-12-24

**Added: a finding for a code block that never closes.** Such a block hides the text after it. `lib/docs-check.py` finds it as `fence-unclosed`, and the report now lists it under its own words. The skill's steps did not change.

## 1.0.0 - 2026-12-15

**Added: the skill.** `lib/docs-check.py` finds the statements a script can disprove. A Sonnet judge reads the pages changed since the last release for two things no script can find: a page that breaks a promise about itself, and two statements that cannot both be true.

A fix is applied without asking only when a script found it, its text was computed from the repository, and the line still matches. `apply-fixes.py` refuses to work on the default branch and never edits a changelog. `build-report.py` generates the report, and `report-check.py` checks it against the run.

The scope and the rule for applying fixes are decisions D1 (default scope of a refresh) and D2 (report only, or apply fixes) in the DS-03 spec.
