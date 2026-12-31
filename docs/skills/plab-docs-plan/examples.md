# plab-docs-plan examples

Real runs with their real output, from 2026-12-15. Two used a small sample repository, one used an older version of this repository, and one used a folder that is not a repository. They show the map's earlier place, `.claude/plab-ship.local.md`. The skill now proposes `docs/internal/docs-map.md`. Long output is trimmed and wrapped, and `[...]` marks each cut. To use the skill, start with [the guide](README.md). For every option, see the [reference](reference.md).

## How to plan for a small repository

<!-- outcome: ok -->

The sample repository is a one-file tool that renames photos. It tracks a README with an install section, an empty notes page, a `.gitignore` and the tool itself.

```text
/plab-docs-plan
```

```text
The plan found 17 documentation gaps. Only 1 of the 12 cells is complete: a person can use the
tool from the README. The plan says to write gap-01 (the documentation map) at
`.claude/plab-ship.local.md` first. [...]

| ID | Page to write | Who needs it | Why |
|---|---|---|---|
| gap-01 (documentation map) | `.claude/plab-ship.local.md` | Technical: maintainers and tools | No map file says which files are documentation, so the layers were guessed. |
| gap-02 (agent entry point) | `AGENTS.md` | Agentic | No `AGENTS.md` exists, so an agent cannot find out what is here. |
| gap-03 (version history) | `CHANGELOG.md` | Human | No record says what each version changed. [...] |
[...]

Gaps 06, 09 and 12 also point at `AGENTS.md`. One well-structured `AGENTS.md` would close four
gaps: discovery, exact commands, unwritten rules and what remains unproved.
```

The reply also says which gaps do not fit a project this small:

```text
gap-08 (configuration page) probably does not apply. `src/tidy.py` has no settings at all. The
script cannot tell that a tool has no settings, so it reports the page as missing.
```

Notice that the plan keeps `gap-08` even so. Scripts make the list, so that it is the same every time, and you decide which gaps matter. Seventeen gaps is a list to choose from, and not a list to finish.

The run took 58 seconds and cost $0.60. No helper was needed.

## How to close gaps and run again

<!-- outcome: ok -->

Two of the pages were written and committed: `CHANGELOG.md` and `docs/troubleshooting.md`. Then the same command was run again:

```text
/plab-docs-plan
```

```text
The repository has 15 documentation gaps, and 2 of its 12 cells are complete. [...]

The earlier plan from today, made at commit `bfcf6a3`, listed 17 gaps. Two are now closed:

- gap-03 (changelog) closed when `CHANGELOG.md` was added.
- gap-14 (troubleshooting) closed when `docs/troubleshooting.md` was added.

[...] The gaps kept their ids from the earlier plan, so the missing numbers 03 and 14 are those
closed gaps.
```

Notice the numbers. The first plan's `gap-04` is still `gap-04`, so a note or an issue that names it stays correct.

The run took 63 seconds and cost $0.76. A Sonnet helper settled what kind of page `docs/troubleshooting.md` is.

## How to plan for another repository

<!-- outcome: ok -->

This run was started in one folder and read another: this plugin as it was on an earlier day, with 121 documentation files.

```text
/plab-docs-plan <folder of the older copy>
```

```text
I ran the docs plan on commit 457646d of prisant-powertools: it found 5 gaps, and 8 of the 12
cells are complete. [...] The Haiku cold reader saw only `AGENTS.md` and answered all 8 routing
questions correctly.

| ID | Page to write | Who needs it | Why |
|---|---|---|---|
| gap-01 | `.claude/plab-ship.local.md` | A maintainer, and the tools | The repository has no documentation map telling tools which files are documentation. |
| gap-02 | `docs/internal/architecture.md` | A maintainer | No page gives an overview of the architecture. |
| gap-03 | `docs/internal/build-test-release.md` | A maintainer | No maintainer page gives the build, test and release commands. |
| gap-04 | A section in `AGENTS.md` | An agent | No agent page says what remains unproved. |
| gap-05 | `docs/internal/undo-a-change.md` | A maintainer | No page says how to undo a bad change. |
```

The first two are pages that this repository has added since then. The reply also doubts one gap, and says why:

```text
gap-04 (what remains unproved) is probably a false gap (high confidence, verified).
`evals/README.md` line 45 already has a heading, "What is not covered", that does this job. [...]
The gap stays in the plan, as the skill requires.
```

The plan is saved in the folder where the run started, and the repository that was read is unchanged. The run took 82 seconds and cost $1.10. Sonnet sorted 6 pages for $0.23, and Haiku answered the questions for $0.01.

## What happens outside a repository

<!-- outcome: failed -->

```text
/plab-docs-plan
```

```text
I could not make a docs plan, because the current project is not a git repository. [...]
The script `derive-docs-facts.py` failed on its first step with
`BROKEN: git rev-parse failed: fatal: not a git repository` and exited with code 2.
[...] Nothing was written to `_output/` and no files in the folder changed.
```

The skill stops at the first step and makes no plan. Run `git init`, commit your files, and start again.
