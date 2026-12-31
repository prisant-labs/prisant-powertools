# History - plab-docs-write

| Version | Date | Release | Type | Summary |
|---|---|---|---|---|
| 1.0.1 | 2026-12-31 | Unreleased | changed | The documentation map is read from `docs/internal/docs-map.md`, and from the older `.claude/plab-ship.local.md` when that is missing. |
| 1.0.0 | 2026-12-15 | v0.18.0 | added | First version, specified by DS-02 (docs write). Fills one documentation gap with up to five pages, runs every command they show in a throwaway copy, has a newcomer agent try the pages for people, and commits each page behind a screen for private data. Manual invocation only. |

## 1.0.0 - 2026-12-15

**Added: the skill.** `write-run.py` checks the target, the page list, what the pages changed elsewhere, and the report. `run-commands.py` runs every command a page shows in a throwaway copy, with an empty home folder and only the system's own variables, and puts the real output on the page. `page-check.py` checks each page with nine rules. `commit-pages.py` screens each page and commits it with its link.

A Sonnet helper reads the pages written for people who discover or use something, and nothing else, and follows their steps. Each problem it finds is fixed or recorded.

Committing behind a screen, choosing which pages get the cold reader, and the limit of five pages are decisions D1, D2 and D3 in the DS-02 spec.
