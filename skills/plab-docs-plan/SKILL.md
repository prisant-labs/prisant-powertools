---
name: plab-docs-plan
description: "Find what documentation a repository is missing, and rank it. Grades the repository against twelve questions, three kinds of reader by four depths, checks that every skill and command has a page, names pages that mix kinds, and tests whether an agent finds its way from AGENTS.md alone. Writes one ranked list of gaps with stable ids, and no documentation. Use when starting or taking over a repository, or when deciding what to write next. Explicit invocation only: run /plab-docs-plan; it does not fire on its own."
argument-hint: "[<path>] [--questions <file>]"
disable-model-invocation: true
license: MIT
metadata:
  version: "1.1.0"
  updated: 2026-12-27
---

# Docs Plan

Say what documentation a repository is missing and what to write first. Scripts read the repository, rank the gaps and write the plan. Two small helpers settle only what a script cannot.

## Input

| Input | Default | Notes |
|-------|---------|-------|
| `<path>` | The current project | The root of the repository to read |
| `--questions <file>` | The committed questions, in the repository they belong to | Routing questions for another repository, in the format of `references/routing-questions.json` |

## Output

One plan at `_output/plab-docs-plan/YYYY-MM-DD_<repo>_docs-plan.md` in the current project. The script names the file, and adds `-2` when the name is taken. Nothing else changes, and no documentation is written.

If git does not ignore `_output/`, ask before writing there, and offer to add it to `.gitignore`.

## Workflow

`<skill>` is this skill's base directory, `<repo>` is the repository to read, and `<temp>` is a new folder outside it.

### 1. Gather, once

```bash
python <skill>/scripts/derive-docs-facts.py --repo <repo> --plans <project root>/_output/plab-docs-plan --out <temp>/facts.json
```

Run it exactly once: every fact in the plan comes from this call. On exit 2, report the cause and stop. `--plans` lets a gap keep its id from one plan to the next.

### 2. Ask the helpers, only where needed

```bash
python <skill>/scripts/build-plan.py prompts --facts <temp>/facts.json --repo <repo> --out-dir <temp>/prompts
```

Add `--questions <file>` here and in step 3 when the maintainer gave one. The script writes a prompt only for a helper that is needed, and says which. Start the helpers together:

| File | Helper | Tell it | Save its reply as |
|---|---|---|---|
| `confirm-kinds.txt` | One agent with `model: sonnet` | "Read this file and do exactly what it says: `<path>`. Change nothing. Reply with the JSON object it asks for and nothing else." | `<temp>/confirmations.json` |
| `cold-reader.txt` | One agent with `model: haiku` | "Read this one file whole and do exactly what it says: `<path>`. Open no other file. Reply with the JSON object it asks for and nothing else." | `<temp>/answers.json` |

Save each reply as it came, and never correct an answer: a wrong one is the result. Where the harness has no agents, or a reply is not JSON after one more try, skip that helper. The plan then says what was not asked. Never answer the cold reader's questions yourself, because you have read more than `AGENTS.md`.

### 3. Build and check the plan

```bash
python <skill>/scripts/build-plan.py build --facts <temp>/facts.json --repo <repo> --confirmations <temp>/confirmations.json --answers <temp>/answers.json --out-dir <project root>/_output/plab-docs-plan
python <skill>/scripts/plan-check.py <plan> --facts <temp>/facts.json
```

Leave out the option of a helper that did not run. When the build exits 2 and names a reply, run it again without that reply's option, and say so in the report. When it names the maintainer's questions file, stop and say what it needs. `<plan>` is the path that the first command prints. Never choose the name yourself, because the next run finds this plan by it. Exit 1 from the checker names what is wrong: report it, and never edit the plan by hand. Exit 2 means that the checker could not prove itself, so call the plan unchecked.

### 4. Report

Open the plan and reply with:

- Its answer, in one sentence: how many gaps, how many of the twelve cells are complete, and what to write first.
- The first five gaps, each with its id, the page to write, who needs it and why.
- Any gap that looks wrong to you, with the reason. A script matches headings, so a page can do the job under a heading it does not know. Say so, and do not remove the gap.
- The plan's path.

When `map.source` in the facts is `detected` and `map.exists` is false, offer to save the map the plan proposes as `docs/internal/docs-map.md`. When the facts command printed a `PROBLEM` line, show it and offer to correct that line instead: the file is there, so never write over it. For either, follow `../../references/write-a-documentation-map.md`. Write only on a yes, and then say to commit it. Do not offer to add it to `.gitignore`.

## What this does not do

- It writes no documentation. The maintainer, or a skill that writes pages, works from the gap ids.
- It does not say that a statement is out of date. `/plab-docs-refresh` does.
- It does not compare version numbers with a manifest. The repository's own gates do.
- It does not judge style, spelling or whether a page is good. A complete cell means that the page exists.

## Constraints

- **The plan is generated.** A model settles page kinds and answers the routing questions. It never words, ranks or removes a gap, so two runs on one commit give the same list.
- **The helpers run on Sonnet and Haiku,** never on the session's model. One reads at most 40 pages to sort them, and the other stands in for an agent that knows nothing.
- **The cold reader sees `AGENTS.md` and nothing else.** A question whose answer is not in that file fails without being sent, because a model could only guess.
- **The kinds of page are defined in one place,** `references/documentation-guide.md` at the plugin's root. Point to it, and do not restate it.

## References

| File | Load when |
|------|-----------|
| `references/cell-probes.json` | Someone asks why a cell has its grade |
| `references/surface-sources.json` | Someone asks what counts as a surface |
| `references/routing-questions.json` | Writing questions for another repository |
