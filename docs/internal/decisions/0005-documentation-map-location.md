---
status: accepted
date: 2026-12-31
decision-makers: [jp]
consulted: [claude, codex]
---

# 5. Keep the documentation map in docs/internal/docs-map.md

## Context and Problem Statement

The documentation map says which of a repository's files are documentation, and for which reader. `plab-ship` introduced it as `.claude/plab-ship.local.md`. Four more skills came to read it, and the name and the folder stopped fitting:

- `.local` marks a private file by convention, and the map is a fact about the repository.
- `.claude/` belongs to one agent, and the skills also run in Codex.
- Many repositories tell git to ignore `.claude/`. Of the maintainer's 61 repositories, 13 did. Three of the five repositories that had a map had never committed it.

Where should every repository keep its map?

## Decision Drivers

- The map must be committed by default, with no change to `.gitignore`.
- The place must not belong to one agent or one hosting site.
- Someone who finds the file should be able to tell what it is.
- The root of a repository should not gain another file.

## Considered Options

- `.claude/plab-ship.local.md`, the existing place.
- `.github/docs-map.md`, beside the size limits in `.github/docs-budgets.json`.
- `.docs-map.md` at the root, as many tools do.
- `docs/.docs-map.md`, hidden beside the pages for users.
- `docs/internal/docs-map.md`.

## Decision Outcome

Chosen: `docs/internal/docs-map.md`. That folder holds what the people who change a project need, and `plab-init-project` already creates it. The name can be plain, because no reader looking for a user guide opens that folder.

`.github/` was rejected because the map has nothing to do with GitHub, and 22 of the 61 repositories have no such folder. The root was rejected for its clutter. `docs/` was rejected because every file in it counts as a page for users.

The older place is still read when the new one has no usable map.

### Consequences

- Good: a new map is committed like any other file.
- Good: one name says what the file is, in every repository and for both agents.
- Bad: only 26 of the 61 repositories have `docs/internal/`, so saving a map can create a folder for one file.
- Bad: two places are read, so a repository can hold two maps. `lib/docs-map.py` reports the one it does not read.
- Neutral: the pattern `docs/internal/*` matches the map itself, so the reader leaves that one path out by name.

### Confirmation

`lib/test-docs-map.py` tests both places, both together, and the rule that the map is not a page. Two of its checks remove a rule and confirm that the test then fails.

## More Information

An outside review of the first version, by Codex and by a second model, found that a map with a mistake in it was read wrongly and that nothing said so. The reader has reported mistakes since then. It still does not parse YAML: four fixed names and commas are enough, and a full parser would be a new dependency for every skill that reads the map.

The format is in the [documentation map reference](../../documentation-map/reference.md).
