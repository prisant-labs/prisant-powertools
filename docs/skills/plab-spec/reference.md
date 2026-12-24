# plab-spec reference

Arguments, output, rules and limits of the skill. To use it, see [the guide](README.md). For real output, see the [examples](examples.md). For why a spec is built this way, see [how a spec works](how-a-spec-works.md).

## Synopsis

```text
/plab-spec --effort <id-or-path> [--from-brief <path>] [--target-release vX.Y.Z] [--slug <slug>] [--out <path>] [--revise] [--dry-run]
```

The skill can start itself. It has no `disable-model-invocation` flag, so Claude fires it on an explicit request to write a spec or to turn requirements into acceptance criteria, and typing `/plab-spec` still works. Its description tells Claude not to fire on a passing mention of the word "spec", on a question about an existing spec, or on a request to implement one. It has no scripts and starts no other agent.

## Install

The skill ships with the `prisant-powertools` plugin. In Claude Code:

```text
/plugin marketplace add prisant-labs/agent-plugins
/plugin install prisant-powertools@prisant-labs
```

To use only this skill in one project, link its folder into the project's `.claude/skills/` folder, for example with `ln -s <plugin folder>/skills/plab-spec .claude/skills/plab-spec`.

## Arguments

| Argument | Required | Default | Effect |
|---|---|---|---|
| `--effort <id-or-path>` | Yes | None | An effort id such as `S-04`, or the path to an effort brief. The spec attaches to this effort. If it is missing or does not resolve, the skill asks you, and never invents an id |
| `--target-release vX.Y.Z` | No | None | Writes the spec straight into a release folder. If the release folder does not exist, the skill asks before creating it, because [`/plab-release-plan --create`](../plab-release-plan/README.md) should usually scaffold it first |
| `--slug <text>` | No | Derived from the effort title | The slug in the per-effort folder name, kebab-cased |
| `--from-brief <path>` | No | None | Seeds the criteria and the scope from the Recommendation section of a strategy brief |
| `--out <path>` | No | The computed path | Overrides the output path |
| `--revise` | No | Off | Appends to the Revisions section of an existing spec, and does not overwrite it |
| `--dry-run` | No | Off | Shows what would be written, and writes nothing |

## Output

One file, `spec.md`, inside a folder for the effort:

| When | Path |
|---|---|
| `--target-release` is not given | `docs/internal/release-plans/_unassigned/<id>_<slug>/spec.md` |
| `--target-release vX.Y.Z` is given | `docs/internal/release-plans/plan_NN_<slug>/<id>_<slug>/spec.md` |

The folder is the unit of release scoping. [`/plab-release-plan --promote`](../plab-release-plan/reference.md#promote) and `--demote` move the whole folder between the two places. Before version 1.1.0 the spec was written to `docs/internal/efforts/<id>/<id>_spec.md`. Specs from that time are not migrated.

The skill leaves the file uncommitted, and it never sets `committed`. It also never overwrites an existing spec unless you pass `--revise`. With `--revise` it appends, so a committed criterion is never silently rewritten.

### The shape of a spec

Every spec has these sections, in this order, and an empty section holds `N/A - <reason>` and is never left out. The skill's instructions list Non-Goals as a section of its own. The template, which is what the skill writes, puts it under Scope.

| Section | Holds |
|---|---|
| Frontmatter | The machine-readable fields in the next table |
| `## Task Summary` | A status block that agents update: state, not content. [Its fields](#the-task-summary-block) are below |
| `## Purpose` | Two to four sentences: what the feature does and why |
| `## Scope`, with `### In Scope` and `### Non-Goals` | What is in, and what is deliberately out |
| `## Users / Actors` | Who interacts, and how |
| `## Requirements` | Numbered prose, each with a citation |
| `## Acceptance Criteria` | `AC-1`, `AC-2` and so on, one observable outcome each, each cited |
| `## Behavior / Examples` | Walk-throughs for the criteria that need them |
| `## Non-Functional Requirements` | Only what is actually constrained, such as performance or security |
| `## Revisions` | An append-only table: date, author, type, description. The types are `added`, `superseded`, `clarified` and `closed` |
| `## Sources & Evidence` | The cited sources with a credibility class, then `### Unverified Claims` |
| `## Open Questions / Decisions` | A summary table, and one block for each decision in the [decisions format](../../../references/decisions-section.md) |

### Frontmatter fields

| Field | Required | Holds |
|---|---|---|
| `id` | Yes | The effort id, such as `S-04`. It matches `^[A-Z]{1,2}-\d{2,4}$` |
| `title` | Yes | A short, declarative title |
| `type` | Yes | Always `spec` |
| `status` | Yes | `draft`, `committed`, `fulfilled` or `superseded` |
| `created`, `updated` | Yes | ISO dates |
| `linked-effort` | Yes | A tracked path, or a plain-language description of the source. Never a path into a gitignored folder, because a tracked file must not cite an untracked one |
| `ac-count` | Yes | The number of `AC-N:` entries in the body, superseded ones included |
| `linked-plan` | No | The path to the implementation plan, or `null` until it exists |
| `linked-release` | No | The path to the release plan, or `null` while the effort is in `_unassigned/` |
| `linked-strategy-brief` | No | The path to the upstream strategy brief |
| `gh-issue` | No | A GitHub issue number |
| `source-count` | No | The number of `[Sn]` entries in Sources & Evidence |
| `requires-human-review` | No | `true` when the spec holds a `[model-inference]` marker, or rests mainly on class C sources |
| `spec-dependencies` | No | Other spec ids this one depends on |
| `target-release` | No | The release version, if known |
| `priority` | No | `P1`, `P2` or `P3`. Inherited from the effort when absent |
| `superseded-by`, `supersedes` | No | The id of the replacing spec, and of the replaced one. Write both halves, because `scripts/doc-lifecycle-check.py` enforces the pair across files |

### The status of a spec

| Status | Meaning | Who sets it |
|---|---|---|
| `draft` | Just written, or being revised | The skill, on creation |
| `committed` | Reviewed and frozen. The criteria are now the contract | A person, after review. Never automatic |
| `fulfilled` | Every criterion is verified as met | Whoever closes the effort |
| `superseded` | Replaced by a newer spec, or no longer applicable | A person, by hand |

### The Task Summary block

The block sits directly after the title, before any other section. It holds `Status`, `Last updated` with the date and time in UTC and who wrote it, `Linked plan`, `Open questions` as a count, and `Revisions` as a count. Under them is a checklist with one line for each criterion, and a `Currently In Progress` list.

- Tick a box only with evidence, by adding `fulfilled <date> by <commit, pull request or test suite>`. A bare tick is not allowed.
- Update `Last updated` in the same edit as anything else in the block.
- Keep the counts equal to what the body holds.
- Never delete history. A line that finishes moves to the checklist.
- Never move the block down.

## The rules of a criterion

| Rule | Means |
|---|---|
| Numbered as `AC-N` | The number is stable. `AC-3` stays `AC-3` after a revision |
| One observable outcome | Split a criterion with an "and" between two outcomes |
| Testable | A later reader can say how it would be verified. Words such as "high-quality" or "acceptable" fail |
| Cited | Ends with `[Sn]` or `[model-inference]` |
| Given, When, Then | Optional. Use it where the preconditions and the trigger matter, and keep it shorter than the criterion |
| Not narrative | The text of a criterion appears once, in the criteria section. The Task Summary restates it in one line |

A criterion is not the same as the other things a spec holds. A performance limit is a non-functional requirement. A description of one option's behaviour belongs under Behavior. An implementation step, such as which library to use, belongs in the plan. A test case belongs in the tests.

To change a committed criterion, mark the old one `(superseded YYYY-MM-DD - see AC-8)`, add a new criterion with a fresh number at the end, and append a row to Revisions. Never reuse a number.

Words that mark a weak criterion are multiple clauses, "should ideally" and "aims for", "intuitive" or "elegant", the name of a library or database, and "works correctly". Each is to be rewritten, split or moved.

## Sources and citations

Every requirement and criterion either cites a source or carries `[model-inference]`. A fabricated citation is never allowed.

| Form | Means |
|---|---|
| `[S1]`, or `[S1, S3]` | The claim comes from those entries in Sources & Evidence. The marker goes at the end of the sentence, before the full stop |
| `[model-inference]` | There is no source, and the claim is the skill's own judgment. The frontmatter gets `requires-human-review: true`, and the claim is copied word for word under `### Unverified Claims` |

Where a source covers a whole paragraph, cite it once at the start, such as "Per [S1]:". An acceptance criterion always carries its own marker. Common knowledge needs no citation, such as the fact that Markdown has tables.

The skill looks for sources in this order, and the first four need no further explanation: the linked strategy brief, the effort itself, the linked GitHub issue (through `gh-issue:`), an ADR or decision record, a prior spec, and authoritative external documentation. After them come a named maintainer's or expert's writing, a community reference, and last the model's own knowledge, which is marked `[model-inference]`.

| Class | Is | Examples |
|---|---|---|
| A | Authoritative | A strategy brief, an ADR, an RFC, official documentation |
| B | Credible and secondary | A maintainer's blog post, a talk by a core team member, a well-cited issue |
| C | Community and informal | A Stack Overflow answer, a tutorial |

A spec built mainly on class C sources should set `requires-human-review: true`. Each `[Sn]` in the body must have an entry, and each entry must be cited at least once. Entries that no one cites are not allowed.

## The steps of a run

| Phase | The skill |
|---|---|
| 1. Intake | Resolves the effort, reads it, works out the output path, and checks the size. It confirms that the file does not exist, unless `--revise` is given. With one criterion or fewer, it offers to write the spec inline in the effort. With more than 10, or with more than one type of user, it warns that the spec probably should be split, and asks before it goes on |
| 2. Sources | Reads the effort, the strategy brief, the linked issue, the decision records the brief names, and any earlier spec in the folder. It marks each requirement-shaped statement that has no source |
| 3. Frontmatter | Writes the frontmatter and the Task Summary block, with a placeholder for every criterion |
| 4. Criteria | Writes the requirements and the criteria, each cited, and updates the checklist and `ac-count` |
| 5. The rest | Writes behavior, non-functional requirements, the Revisions stub, the sources and the open questions |
| 6. Gates | Checks the eight conditions below, and stops and tells you if one fails |

The eight conditions of phase 6:

- Every required section is present, and "N/A" lines count.
- The frontmatter has every required field.
- Every requirement and criterion has a citation or `[model-inference]`.
- `ac-count` equals the actual count.
- `source-count` equals the Sources & Evidence section.
- No text from the strategy brief's Approaches section was copied in.
- There are no implementation steps. Each section passes the question "would I write this in a plan?"
- The Task Summary block is at the top, with the checklist and the timestamp.

## Rules that never bend

Deadlines and "just this once" do not relax these.

1. The criteria live in the spec, and never in the plan. If asked to write them into a plan, the skill refuses and redirects.
2. Every claim has a source or a `[model-inference]` marker.
3. The required frontmatter fields are required: `id`, `title`, `type`, `status`, `created`, `updated`, `linked-effort` and `ac-count`.
4. The spec stays in scope: no re-exploring the problem, no implementation steps, no bundling of several features.
5. The Task Summary block stays at the top.
6. Revisions are append-only.

## Files it reads

| File | Purpose | When it is missing |
|---|---|---|
| The effort brief, named by `--effort` | The title, type, status and requirements | The skill asks you |
| The strategy brief, named by `--from-brief` | The criteria and scope to seed | Not read |
| The GitHub issue that `gh-issue:` names in the effort | A source | Not read |
| The decision records that the brief names | A source | Not read |
| `docs/internal/release-plans/` | Where the spec goes, and which release folders exist | The skill creates the folder, and asks first for a release folder |

Its own references, in the plugin, are loaded as needed: `spec-template.md` and `frontmatter-schema.md` when the frontmatter is built, `task-summary-block.md` for the block, `ac-format.md` for the criteria, `source-traceability.md` for the citations, and two worked examples, `example-spec-simple.md` (3 criteria) and `example-spec-complex.md` (7 criteria, with a revision), when the shape is unclear.

## Checks outside the skill

| Check | Reads |
|---|---|
| `scripts/frontmatter-check.py` | Each field of a spec, taken alone, against `docs/internal/schemas/spec.schema.json`: the status value, the dates and the type of each field |
| `scripts/doc-lifecycle-check.py` | Rules across documents, such as supersession written in both directions |

Both run in this repository's CI. The second, `doc-lifecycle-check.py`, also compares `ac-count` with the number of criteria in the body's checklist.

## Limits

- It writes what to build and never how. The implementation plan has its own template, `docs/internal/release-plans/implementation-plan-template.md`.
- It does not explore the problem. If the options are not yet understood, [`/plab-strategy-brief`](../plab-strategy-brief/README.md) comes first.
- A feature that is one sentence and one criterion is better written inline in the effort.
- A request to write a new skill is a job for `/skill-creator`.
- The skill cannot tell whether a source is right. It records where each claim came from, and a person judges the sources.
- Phase 6 is the skill's own reading. A model can miscount, so check the counts yourself, as [the examples](examples.md#how-to-check-a-specs-counts-yourself) show.
- The spec is a draft until a person commits it.
