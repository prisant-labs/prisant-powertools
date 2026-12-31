# Documentation map examples

Five whole maps for five kinds of repository, and one map full of mistakes, each with the real output of the command. Copy the one that is closest to your project. To write and check a map step by step, see [the guide](README.md). For every rule, see the [reference](reference.md).

The maps, the files each one was run on, and the output are in [`lib/examples/docs-maps/`](../../lib/examples/docs-maps/README.md). A test runs all six on every change to this plugin, so the output here is what the tool prints today.

| Your repository | Start from |
|---|---|
| A README and little else | [A small tool](#a-map-for-a-small-tool) |
| Pages in `docs/`, with plans or old versions among them | [An application](#a-map-for-an-application-with-plans-and-an-archive) |
| A website built from Markdown files | [A documentation website](#a-map-for-a-documentation-website) |
| More than one package | [Several packages](#a-map-for-several-packages-in-one-repository) |
| Skills or prompts for agents | [A plugin](#a-map-for-a-plugin-of-agent-skills) |
| A map that does not do what you expected | [A map with mistakes](#how-to-read-a-map-with-mistakes) |

Each output below is from two runs: first the command alone, which prints the list, and then with `--check`, which prints the last line.

## A map for a small tool

A command-line tool with a README, a changelog, a contributing guide, and no pages in `docs/` for users.

```markdown
---
human: README.md, CHANGELOG.md
technical: CONTRIBUTING.md
agentic: AGENTS.md, .claude/CLAUDE.md
not-docs: tests/*
---
```

```text
source: settings, from `docs/internal/docs-map.md`
agentic    .claude/CLAUDE.md
agentic    AGENTS.md
human      CHANGELOG.md
technical  CONTRIBUTING.md
human      README.md
CLEAN: `docs/internal/docs-map.md` sorts 5 documents: 2 human, 1 technical, 2 agentic
```

Notice that `tests/samples/README.md`, which describes sample data, is not in the list. `README.md` on the `human:` line means only the one at the root.

## A map for an application with plans and an archive

An application with user guides, architecture notes, plans, and the pages of an old version.

```markdown
---
human: README.md, CHANGELOG.md, docs/*
technical: docs/internal/*, CONTRIBUTING.md
agentic: AGENTS.md, .claude/CLAUDE.md
not-docs: docs/internal/plans/*, docs/archive/*, tests/*
---
```

```text
source: settings, from `docs/internal/docs-map.md`
agentic    .claude/CLAUDE.md
agentic    AGENTS.md
human      CHANGELOG.md
technical  CONTRIBUTING.md
human      README.md
human      docs/guides/export.md
human      docs/install.md
technical  docs/internal/architecture.md
technical  docs/internal/decisions/0001-use-sqlite.md
CLEAN: `docs/internal/docs-map.md` sorts 9 documents: 4 human, 3 technical, 2 agentic
```

Notice that no plan or archived page is in the list, such as `docs/internal/plans/2026-q3.md` or `docs/archive/v1/install.md`. Both match `docs/*`. If they were in the list, `/plab-docs-refresh` could "correct" a plan to match the code, and the record of what you planned would be gone. Decision records stay in, because a decision is still in force.

## A map for a documentation website

A project whose user pages are the content of a website, in `site/src/content/docs/`.

```markdown
---
human: README.md, CHANGELOG.md, site/src/content/docs/*
technical: site/README.md, docs/internal/*
agentic: AGENTS.md, .claude/CLAUDE.md
not-docs: site/src/content/docs/blog/*, site/vendor/*
---
```

```text
source: settings, from `docs/internal/docs-map.md`
agentic    .claude/CLAUDE.md
agentic    AGENTS.md
human      CHANGELOG.md
human      README.md
technical  docs/internal/architecture.md
technical  site/README.md
human      site/src/content/docs/guides/first-run.md
human      site/src/content/docs/index.md
CLEAN: `docs/internal/docs-map.md` sorts 8 documents: 4 human, 2 technical, 2 agentic
```

Notice that the page `guides/colours.mdx` is not in the list, although the `human:` line matches it. The tool lists only files that end in `.md`, so check an `.mdx` page by hand. The blog is left out, because a dated post is a record.

## A map for several packages in one repository

A repository with an `api` and a `web` package. Each has its own README, and `api` has more.

```markdown
---
human: README.md, CHANGELOG.md, packages/*/README.md, packages/*/docs/*
technical: docs/internal/*, packages/*/ARCHITECTURE.md
agentic: AGENTS.md, .claude/CLAUDE.md, packages/*/AGENTS.md
not-docs: packages/*/vendor/*, packages/*/test/*
---
```

```text
source: settings, from `docs/internal/docs-map.md`
agentic    .claude/CLAUDE.md
agentic    AGENTS.md
human      CHANGELOG.md
human      README.md
technical  docs/internal/release.md
agentic    packages/api/AGENTS.md
technical  packages/api/ARCHITECTURE.md
human      packages/api/README.md
human      packages/api/docs/errors.md
human      packages/web/README.md
CLEAN: `docs/internal/docs-map.md` sorts 10 documents: 5 human, 2 technical, 3 agentic
```

Notice that `packages/api/vendor/yaml/README.md` is not in the list. The pattern `packages/*/README.md` does match it, because `*` also matches folders inside folders. The `not-docs:` line is what keeps other people's pages out.

## A map for a plugin of agent skills

A plugin whose skills are written for agents, with separate guides for people.

```markdown
---
human: README.md, CHANGELOG.md, docs/*
technical: docs/internal/*, lib/README.md, skills/*/HISTORY.md
agentic: AGENTS.md, .claude/CLAUDE.md, skills/*/SKILL.md, skills/*/references/*
not-docs: evals/*, */examples/*, docs/internal/release-plans/*/*
---
```

```text
source: settings, from `docs/internal/docs-map.md`
agentic    .claude/CLAUDE.md
agentic    AGENTS.md
human      CHANGELOG.md
human      README.md
technical  docs/internal/architecture.md
technical  docs/internal/release-plans/INDEX.md
human      docs/skills/greet/README.md
technical  lib/README.md
technical  skills/greet/HISTORY.md
agentic    skills/greet/SKILL.md
agentic    skills/greet/references/tone.md
CLEAN: `docs/internal/docs-map.md` sorts 11 documents: 3 human, 4 technical, 4 agentic
```

Notice that one skill's files go to three readers. `SKILL.md` and its references are for agents, its history is technical, and its guide in `docs/skills/` is for people. The index directly inside `release-plans/` stays in, and the plans in the folders below it do not.

## How to read a map with mistakes

Every line of this map is wrong, and each one looks reasonable to someone who knows YAML.

```markdown
---
Human: README.md
technical:
  - docs/internal/*
agentic: "AGENTS.md"
not-docs: tests/
---
```

Both runs print the problems, so each one is here twice:

```text
source: settings, from `docs/internal/docs-map.md`
human      README.md
human      docs/install.md
human      docs/internal/architecture.md
PROBLEM  docs/internal/docs-map.md:2  `Human` is not one of `human`, `technical`, `agentic` and `not-docs`, so this line was not read
PROBLEM  docs/internal/docs-map.md:4  a list with one item on each line is not read. Put every pattern on one line after the name, with commas between them
PROBLEM  docs/internal/docs-map.md:5  `"AGENTS.md"` has quotes, which are read as part of the name. Remove them
PROBLEM  docs/internal/docs-map.md:6  `tests/` is a folder, and a pattern names files. Write `tests/*`
PROBLEM  docs/internal/docs-map.md:2  `Human` is not one of `human`, `technical`, `agentic` and `not-docs`, so this line was not read
PROBLEM  docs/internal/docs-map.md:4  a list with one item on each line is not read. Put every pattern on one line after the name, with commas between them
PROBLEM  docs/internal/docs-map.md:5  `"AGENTS.md"` has quotes, which are read as part of the name. Remove them
PROBLEM  docs/internal/docs-map.md:6  `tests/` is a folder, and a pattern names files. Write `tests/*`
```

Notice what went wrong in the list. The architecture page is listed as human, because the `technical:` line has nothing after its colon, which means "none". `AGENTS.md` is not listed at all, because of the quotes. With `--check` the command also exits with code 1, so a script can stop on it.

Each message says what to write. The corrected map is:

```markdown
---
human: README.md, docs/*
technical: docs/internal/*
agentic: AGENTS.md
not-docs: tests/*
---
```
