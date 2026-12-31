# plab-docs-plan reference

Arguments, output, rules, scripts and limits of the skill. To use it, see [the guide](README.md). For real output, see the [examples](examples.md).

## Synopsis

```text
/plab-docs-plan [<path>] [--questions <file>]
```

| Argument | Default | Effect |
|---|---|---|
| `<path>` | The current project | The root of the git repository to read |
| `--questions <file>` | The committed questions, in this plugin's own repository only | Ask these routing questions instead |

The skill is manual-only. Claude Code reads that from `disable-model-invocation: true` in `SKILL.md`, and Codex from `policy.allow_implicit_invocation: false` in `agents/openai.yaml`.

## The twelve cells

A cell is `present` when everything in its row is found, `partial` when some of it is, and `absent` when none is.

| Cell | Needs |
|---|---|
| `human/discover` | A README, and a record of what each version changed |
| `human/use` | A quick start, and a command or an example to copy |
| `human/understand` | How it works, why, or when not to use it |
| `human/trust` | Troubleshooting, and what a successful run or an upgrade looks like |
| `technical/discover` | An architecture overview, an index or a status page, and a documentation map |
| `technical/use` | The build, test and release commands, and a schema or a page for its settings |
| `technical/understand` | A decision record with the options that lost |
| `technical/trust` | Tests, and how to undo a bad change |
| `agentic/discover` | `AGENTS.md`, and a description of at least ten words on every skill, when there are skills |
| `agentic/use` | The exact commands and, in a plugin, how to use it in both Claude Code and Codex. Both in an agent instructions page |
| `agentic/understand` | The rules, in an agent instructions page |
| `agentic/trust` | A check that an agent can run, and what remains unproved |

A need that does not apply, such as skill descriptions in a repository with no skills, counts neither for the cell nor against it, and the plan says so. The exact headings and file patterns are data, in [`cell-probes.json`](../../../skills/plab-docs-plan/references/cell-probes.json).

### What counts as a page

Only a tracked text file with **real content** counts: at least one heading with eight words or more under it. An empty file, a page of bare headings and a folder never count. A picture, a file over 400,000 bytes and a file that cannot be read are listed with the reason.

### Surfaces

| Surface | Its page |
|---|---|
| Each `skills/<name>/SKILL.md` | Any Markdown page with real content in `docs/skills/<name>/`, or `docs/skills/<name>.md` |
| Each `commands/<name>.md` | `docs/commands/<name>.md` |

## Gaps

| Column | Holds |
|---|---|
| ID | `gap-NN`. It belongs to one page in one cell, and stays the same from one plan to the next. The number of a closed gap is never given again, as long as the plan before is still there to read |
| Cell | Which of the twelve questions the page answers |
| Kind needed | One of the eight types in the [documentation guide](../../../references/documentation-guide.md#the-eight-types) |
| Proposed path | Where to write it. Use another place if your repository has one |
| Reader | `human`, `technical` or `agentic` |
| Evidence | Why it is a gap. Two needs for one page are one gap that names both |
| Evidence rank | 4 to 1, described below |

### The order

Depth comes first: discover, use, understand, then trust. Within a depth, the higher evidence rank comes first, and then the path in alphabetical order.

| Rank | Evidence |
|---|---|
| 4 | An agent answered a routing question wrongly, or `AGENTS.md` does not hold the answer |
| 3 | A skill or command has no page |
| 2 | Something is missing from an absent cell, or no change record names a version |
| 1 | Something is missing from a partial cell |

## Output

One file, `_output/plab-docs-plan/YYYY-MM-DD_<repo>_docs-plan.md`, in the project you are in. A second plan on one day ends in `-2`. The name comes from the git remote, or from the folder when the remote gives none.

| Section | Holds |
|---|---|
| The Answer | How many gaps, how many complete cells, and what to write first |
| Gaps | Every page to write, in order |
| Ranking Rule | The order, in words |
| The Twelve Cells | Each cell with its state, the files it counted and what is missing |
| Reader Needs | Whether a reader can find what each version changed |
| Surfaces | How many skills and commands there are, and each one without a page |
| Agent Cold Reader | Each routing question, with pass or fail and the reason |
| Mixed-Kind Pages | Each page that does two jobs, with the headings that do each |
| Inventory | Every documentation page, with its reader, its kind and who decided the kind |
| Proposed Documentation Map | A map to save, when the repository has none |
| Out of Scope | What other tools report |
| What I Don't Know | What was not read, not settled or not run |

## Files it reads

| File | Purpose | When it is missing |
|---|---|---|
| `docs/internal/docs-map.md` | The documentation map: which files are documentation, and for which reader. The [refresh reference](../plab-docs-refresh/reference.md#the-documentation-map) describes it | The skill guesses which files each reader needs, the plan proposes a map, and the missing map is a gap. A map that git ignores still counts, but nobody else gets it |
| `AGENTS.md` | The cold reader's only source | It is a gap, and no question is asked. The same holds for one that cannot be read |
| Earlier plans in `_output/plab-docs-plan/` | The gap ids | Gaps are numbered from `gap-01` |

### Routing questions

```json
{
  "questions": [
    {
      "id": "rq-01",
      "question": "What command runs the tests?",
      "expect": [["npm test", "npm run test"]],
      "cell": "agentic/use"
    }
  ]
}
```

| Field | Meaning |
|---|---|
| `id` | `rq-NN`, named in the gap when the question fails |
| `question` | What the agent is asked |
| `expect` | A list of groups, and each group is a list of words. The answer needs one entry from every group, in any letter case. `[["make"], ["test", "check"]]` needs "make", and either "test" or "check" |
| `cell` | The cell that a failure belongs to, as a reader and a depth. The reader is `human`, `technical` or `agentic`, and the depth is `discover`, `use`, `understand` or `trust` |
| `applies_to` | Optional. The file and the text that mark the repository the questions are for. It is ignored with `--questions` |

A file that breaks one of these rules is refused, and the message names the question.

| Result | When |
|---|---|
| pass | The answer holds the expected words |
| fail, `the expected answer is not in AGENTS.md` | The file does not hold them, so the question was not sent |
| fail, `answered wrongly` | The answer does not hold them |
| fail, `not answered` | There is no answer, or the answer is `NOT FOUND` |

When no agent was asked, the plan still lists each question that `AGENTS.md` cannot answer, and says how many were not asked.

## Scripts

The skill runs these for you, and each can be run alone. The last is in the plugin's `lib/` folder, and the others are in the skill's `scripts/` folder.

| Script | Does | Exit 0 | Exit 1 | Exit 2 |
|---|---|---|---|---|
| `derive-docs-facts.py` | Reads the repository and reports what is there and what is missing | The facts were gathered | Not used | Not the root of a git repository, no commit yet, or one of the plugin's own files is missing |
| `build-plan.py prompts` | Writes the prompts for the helpers that are needed | Written | Not used | An input could not be read |
| `build-plan.py build` | Ranks the gaps and writes the plan | Written | Not used | An input could not be read or has the wrong shape, or the plan exists already |
| `plan-check.py` | Checks a plan with thirteen rules | The plan satisfies every rule | A rule failed | The checker could not prove itself |
| `docs-kinds.py classify` | Says what kind of page a file is | No page mixes kinds | A page mixes kinds | A rule could not be proved, or a file could not be read |

Exit 2 never means clean.

To get a plan without a model, run the first, the third and the fourth. The plan then says which kinds were not settled and how many questions were not asked:

```bash
python <skill>/scripts/derive-docs-facts.py --repo . --plans _output/plab-docs-plan --out facts.json
python <skill>/scripts/build-plan.py build --facts facts.json --repo . --out-dir _output/plab-docs-plan
python <skill>/scripts/plan-check.py <the path it printed> --facts facts.json
```
<!-- not run: it holds a placeholder that the reader replaces -->

Let `--out-dir` name the plan. `--plans` finds an earlier plan by that name, and a plan saved as anything else with `--out` starts the gap ids again.

## Agents it starts

| Agent | Model | Reads | When |
|---|---|---|---|
| The kind helper | Sonnet | The pages whose headings do not show their kind, at most 40, and the documentation guide | At least one page is unclear |
| The cold reader | Haiku | `AGENTS.md` and the questions, and nothing else | The repository has an `AGENTS.md` and questions |

Neither changes a file.

## Limits

- It does not judge whether a page is good, true or well written.
- It matches English headings. A page in another language, or with an unusual heading, can be reported as missing.
- A technical reader's gaps come from what plugin repositories need. In a small project, some will not matter.
- Without a documentation map, it looks for documentation in the root and in `docs/`. It does not see a page such as `packages/api/README.md` until the [map](../plab-docs-refresh/reference.md#the-documentation-map) names it, for example with `packages/*/README.md` and `packages/*/docs/*` on the `human` line.
- It grades the repository as a whole. A package with no documentation is not reported when another package fills the same need. To grade a package on its own, it would have to be a repository of its own.
- It knows eight types of page, and you cannot add one. It lists a page that fits none as unclassified, and that does not create a gap.
- It finds skills and commands only. It does not know a library's functions or a service's endpoints.
- A heading such as "Troubleshooting" in one page completes that need for the whole repository.
- The cold reader tests the questions it is given, and not everything that an agent needs.
