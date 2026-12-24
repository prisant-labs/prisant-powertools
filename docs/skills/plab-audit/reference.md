# plab-audit reference

Arguments, output, rules, scripts and limits of the skill. To use it, see [the guide](README.md). For real output, see the [examples](examples.md). For why it checks every candidate against the repository's own decisions, see [how the audit works](how-it-works.md).

## Synopsis

```text
/plab-audit <path> [--appraise|--audit|--roadmap] [--type=agent-plugin|tauri|generic] [--lens=docs] [--out <path>]
```

The skill is manual-only. Claude Code reads that from `disable-model-invocation: true` in `SKILL.md`, and Codex from `policy.allow_implicit_invocation: false` in `agents/openai.yaml`.

## Arguments

| Argument | Values | Default | Effect |
|---|---|---|---|
| `<path>` | A readable folder | None. It is required | The repository to audit. The skill stops when the path is not a readable folder |
| `--appraise` | A flag | All three modes | Write the appraisal: what the repository is and what it is worth |
| `--audit` | A flag | All three modes | Write the findings: what is wrong, with a file path on each |
| `--roadmap` | A flag | All three modes | Write the ranked list of what to do next |
| `--type=<type>` | `agent-plugin`, `tauri` or `generic` | Detected from the files on disk | Use that type's tools and questions instead of the detected ones |
| `--lens=docs` | `docs` | No lens | Judge documentation instead of the whole repository. [The documentation lens](#the-documentation-lens) says what that changes |
| `--out <path>` | A folder | `_output/plab-audit/<repo>_<YYYY-MM-DD>/`, under the folder you start from | Where the bundle is written |

The three modes combine, and giving none of them runs all three.

## Modes and the files they write

| You give | Files written |
|---|---|
| `--appraise` | `appraise.md`, `evidence.md` |
| `--audit` | `findings.md`, `evidence.md` |
| `--roadmap` | `roadmap.md`, `findings.md`, `evidence.md`. The findings file comes along because every roadmap item cites a finding |
| No mode | All five files, including `README.md` |

`evidence.md` is written in every mode. A set of modes written together writes the files of each. `README.md`, the bundle's own index, is written only when you give no mode.

## Repository types

The skill reads the type from the files on disk. `--type` overrides it.

| The folder holds | Type |
|---|---|
| `library.json` or `.claude-plugin/plugin.json` | `agent-plugin` |
| `src-tauri/` or `tauri.conf.json` | `tauri` |
| Neither | `generic` |

Each type has a pack of tools to run first, in order. A tool that is missing, fails or times out is written down as a coverage gap, with its command and exit code. It is never skipped without a word.

| Type | Tools, in the order the pack lists them |
|---|---|
| `agent-plugin` | The conformance check in machine mode; the repository's own gate scripts; a comparison of any vendored toolchain against the commit it was copied from, and against upstream; description scoring; the size of the always-loaded text; a count of components against the files on disk; `claude plugin validate --strict` |
| `tauri` | Which tools are installed, recorded first; the Rust code; the frontend code; the capability files; the content security policy; the updater and its keys; bundling and signing |
| `generic` | Git history and the number of authors; the folder layout and size; hygiene such as the licence, the ignore file and committed secrets; the manifests; whatever checks the repository ships; its CI setup |

The packs are `references/type-packs/agent-plugin.md`, `references/type-packs/tauri.md` and `references/type-packs/generic.md`. The `generic` pack can describe a repository, its history and its hygiene. It cannot say whether the code is any good, and the verdict says so.

## The documentation lens

`--lens=docs` makes the findings file about documentation. It looks for what is missing, for statements that are no longer true, for pages that are hard to read, and for how the repository says it releases.

For the checks a script can make, the lens runs `lib/docs-check.py --repo <target> --json` and reads its report instead of finding them by eye. Those checks are paths that do not exist, flags and skill names that do not exist, a tracked file that cites an ignored one, counts in prose, version claims, and the length of an agent document. When the target has no documentation map, the lens treats the script's findings as candidates to confirm, because the script cannot then tell a path about the target from a path about something else.

Two kinds of problem stay with the reader, because no script judges them: a page that promises something about itself and does not do it, and a change described as coming in one place and done in another. The lens marks those findings as judged.

The lens leaves out version numbers that disagree with a manifest, which the repository's own gates own, along with conformance grading, prose style, and spelling. If the lens keeps finding drift that the gates missed, the lens says to fix the gates and not to widen itself.

## Output

Each audit writes a folder, the bundle. Its default path is `_output/plab-audit/<repo>_<YYYY-MM-DD>/`, under the folder where you started the audit.

| File | What it answers | Holds |
|---|---|---|
| `README.md` | Should I care? | The repository, date, branch, type, and mode; a table of the files; a verdict written as a judgment and not a summary; the order to take the roadmap in; and what the audit did not do |
| `appraise.md` | What is this, and is it healthy? | Seven sections, in order: what it is, current status, recent history, what it is good at, what it declares as next, declared plans against the state found, and "Standing back" |
| `findings.md` | What is wrong? | The published findings, then a table of candidates that were withdrawn |
| `roadmap.md` | What do I do about it? | Ranked items, one horizontal break, then open questions below it |
| `evidence.md` | Can I trust this? | The coverage statement |

`appraise.md` numbers its headings, `## 1. What this is` to `## 7. Standing back`. "Standing back" is always last. It says what kind of thing the repository is beyond its parts, what sets it apart, and what limits it most. In a full run it names the theme that connects the findings.

### Findings

Each published finding has an id such as `F-01`, a severity, one claim, and a file path, with a line number when the finding is about one line. The sections are the evidence observed, why it matters, the likely cause (optional) and the recommended remedy.

Severity is `Critical`, `High`, `Medium`, `Low` or `Informational`. It says what leaving the problem costs, never how hard the fix is.

Findings are ordered by how much they affect the maintainer, not by how easy they are to fix. The table of withdrawn candidates is always present. When nothing was withdrawn, the file says "Nothing was withdrawn" and what the candidates were checked against.

### The roadmap

Every item above the break has a rank, a `Traces to:` line with a finding id that exists in `findings.md`, a `Rung:` line, and a reason for its place. The rung is one of the four in the table below. An item whose honest advice is to do nothing is still an item.

The break is one horizontal rule, `---`, on a line of its own, and it appears nowhere else in the file. Below it are the auditor's own questions. Nothing below the break cites a finding, and the section says so.

### The evidence file

`evidence.md` has nine parts, in this order:

1. The header.
2. A snapshot of the repository, where an absence is a row that says "absent".
3. Every command that was run, with its exit code as a number.
4. The decision records consulted.
5. What was read in full.
6. What was sampled.
7. What was skipped, with the reason for each.
8. Limits and confidence.
9. A cost record, with the counts of candidates, findings and withdrawals.

Part 3 must show any tool that could not run, any command the auditor ran wrongly, and any place where a tool's readable output and its machine output disagreed.

## Rules

### What an audit must do

- **Read-only.** The skill edits no file of the audited repository, and writes only inside the bundle folder. A tool that it runs there can still leave a cache folder, such as `__pycache__/`, and the evidence file says so when it happens.
- **A candidate is not a finding.** Each candidate from the tools or from reading is checked against what the repository has already decided. The outcome is recorded as one of three: publish it, narrow it to the part still open, or withdraw it and say where the answer was.
- **A finding has a file path.** A claim that cannot be traced goes below the roadmap's break, as speculation, or nowhere.
- **A tool's stated consequence is tested before it is repeated.**
- **The record is kept as the audit runs.** Exit codes are written down at the time, because they cannot be rebuilt afterwards.
- **Search the ignored folders by name.** A search of the whole repository skips what git ignores, so the audit names such a folder as the search path.
- **The audit's own mistakes are recorded.** A command run wrongly is kept, marked as the auditor's, with the corrected run beside it.
- **`path-citation-check.py` is never run.** It is the script with which `/plab-wrap-session` looks for paths that a clone does not hold, and it reports false positives on every Markdown link.

### Where the bundle may go

The default folder is relative to where you started, so an audit started inside its own target would write there. Before it writes anything, the skill works out the output folder. If the folder lies inside the target, it runs `git -C <target> check-ignore -q <output-folder>/README.md`. Exit 0 means the target ignores the folder, and the default stands. Any other exit, including 128 for a target that is not a Git repository, makes the skill stop and ask for `--out`.

### Ranking

Items are ranked by these factors, in this order. When two items compete, the one higher on the list wins.

1. The cost of text that is loaded in every session.
2. A rule that a machine checks, over a rule that a person remembers.
3. Documentation that agents read.
4. Evidence and reversibility.
5. Whether the thing survives a move between Claude Code, Codex and other tools.
6. Whether work survives a reset of the session or a handoff.

Three things are not weighted: help for new contributors, growth of a community, and backward compatibility for outside users. An item that rests only on one of them goes below the break. Cost is stated in one step of size: a line, a paragraph, an hour, a day or a project.

Severity and rank are different, and an item says so when they disagree.

| Rung | What it is |
|---|---|
| CI check | Runs on every push or pull request and blocks on failure |
| Committed script | A script in the repository, run by hand |
| Documented convention | Written where the person or agent doing the work will read it |
| Remembered practice | Nothing written, nothing run. Almost never the right answer |

A recommendation for a CI check is incomplete unless it says how the check would be shown to fail when the rule it guards is removed.

## The bundle check

`bundle-check.py` checks a finished bundle against eight rules. Each run first proves its own rules against built-in examples that must fail, so exit 2 means the checker could not vouch for itself, and the bundle was not judged.

| Rule | The bundle fails when |
|---|---|
| R1 | `evidence.md` is missing, in any mode |
| R2 | `evidence.md` does not hold all three of these phrases: "what was read", "what was sampled" and "what was skipped" |
| R3 | `evidence.md` does not hold the phrase "decision record" |
| R4 | A finding in `findings.md` has no path in backticks with a file extension, such as `src/app.py:12`, or the file has no `## F-NN` headings. A name with no extension, such as `Makefile`, does not count |
| R5 | `roadmap.md` has any number of horizontal breaks but one |
| R6 | A roadmap item above the break cites no finding that exists, or the roadmap has no numbered items above the break |
| R7 | A roadmap item below the break cites a finding |
| R8 | `appraise.md` is present and does not end with a non-empty "Standing back" section |

The check infers the mode from the files it finds, and checks each file against its own rules. A `roadmap.md` with no `findings.md` fails, because its items could cite nothing. R8 is skipped when there is no `appraise.md`.

The check looks at structure only. It does not judge whether a finding is true, a verdict reads as a judgment, or "Standing back" could belong to a different repository. Those are reading tasks.

### Exit codes

| Code | Meaning |
|---|---|
| 0 | `CLEAN`. The self-test passed and the bundle satisfies every rule |
| 1 | `FINDINGS`. The self-test passed and at least one rule failed. Each is named |
| 2 | `BROKEN`. The folder does not exist or cannot be read, a file is not valid UTF-8, the self-test failed, or you gave no folder |

Never read 2 as clean.

Messages end in a rule and an `AC-` number. The number points to an acceptance criterion in the skill's design notes, and you can ignore it.

## Files it reads

| File | Purpose | When it is missing |
|---|---|---|
| The audited repository, in full where it is small and in samples where it is large | The material of the audit | The skill stops when `<path>` is not a readable folder |
| The repository's decision records, such as `docs/adr/` and `docs/decisions/` | What has already been decided | Recorded as "absent" in `evidence.md` |
| Suppression and gate configuration, the changelog, prior audits, `AGENTS.md`, `CLAUDE.md` and `CONTRIBUTING.md` | The same, from other places | Recorded as "absent" |
| Ignored working records, such as a decisions register or the newest session log | Often the newest decisions of all | Recorded as "absent" |
| `references/type-packs/<type>.md`, in the plugin | The tools and questions for a type | The plugin is damaged. Install it again |
| `references/output-bundle.md`, `references/coverage-statement.md` and `references/calibration.md`, in the plugin | The shape of each file, and how to rank | As above |
| `references/lenses/docs.md`, in the plugin | The documentation lens | Only read with `--lens=docs` |

## Scripts

The skill runs this for you, from its `scripts/` folder, after it writes a bundle.

| Script | Does | Exit 0 | Exit 1 | Exit 2 |
|---|---|---|---|---|
| `bundle-check.py` | Checks a bundle folder with the eight rules above | Clean | A rule failed | The checker could not vouch for itself, or the folder could not be read |

You can run it yourself on any bundle:

```text
python skills/plab-audit/scripts/bundle-check.py <bundle-folder>
```

The repository's CI runs it against the committed sample in `skills/plab-audit/examples/sample-bundle/`. That sample is not a real audit. Its target does not exist, and it is kept complete so that every rule has something to check.

## Limits

- The skill does not scan dependencies. Use `cargo audit`, `npm audit` or their equivalents. The skill runs such a tool where one exists and records its exit code.
- A missing tool is a recorded gap, never a pass. The audit says what it could not assess.
- The audit reads a repository, and a large one is sampled. The coverage statement names what was read in full, what was sampled and what was skipped, so that nobody has to guess.
- It cannot reconcile against a decision it cannot find. A record that is outside the repository's own files, or only in a place the audit did not search, is not seen.
- Starting the audit inside the target can still leave traces. The harness writes into the folder it starts in, and on one earlier run a `/plugin` command created a settings file inside the audited repository. Start from outside the target.
- A short bundle is a result. A repository with few problems and a roadmap that says "do nothing" has had an honest audit.
