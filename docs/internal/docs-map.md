---
human: README.md, CHANGELOG.md, docs/*
technical: docs/internal/*, docs/status-skills.md, lib/README.md, references/README.md, evals/README.md, skills/*/HISTORY.md
agentic: AGENTS.md, .claude/CLAUDE.md, skills/*/SKILL.md, skills/*/references/*, references/*
not-docs: evals/*/*, */examples/*, docs/internal/release-plans/*/*, docs/internal/ideas/*
---

# Documentation map

Which files in this repository are documentation, and for which reader. `/plab-ship` and the three docs skills read the lines above. The format is in `skills/plab-ship/references/documentation-standard.md`.

`not-docs` is checked first, then `technical`, `agentic` and `human`. In these globs `*` also matches `/`.

Individual specs, plans, release plans and idea notes are left out, because they record what was intended at the time and are supposed to age. The maintainer decided this on 2026-12-15, as DS-01 D8 (whether planning files are documentation). The release index, the plan template and the README directly under `docs/internal/release-plans/` stay in.

This file is tracked, because the map is a fact about the repository. Until 2026-12-31 it was `.claude/plab-ship.local.md`.
