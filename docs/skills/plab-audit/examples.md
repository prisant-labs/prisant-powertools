# plab-audit examples

Real runs with their real output. The audit of a project was run on 2026-12-16 on a Git copy of a small sample project called Tally. [Tally](../../tutorials/examples/tally/README.md) counts the words in a folder of text files. The checks of a bundle were run by `run-commands.py` on a throwaway copy of this repository, against the committed sample bundle in `skills/plab-audit/examples/sample-bundle/`. That sample is not a real audit, and its target does not exist. Long text is trimmed, and `[...]` marks each cut. To use the skill, start with [the guide](README.md). For every option, see the [reference](reference.md).

## How to read what a bundle holds

<!-- outcome: ok -->

This is an excerpt of the committed sample bundle, in `skills/plab-audit/examples/sample-bundle/`. It is the shape every audit has. Its target does not exist, so its paths are illustrations. The first part is from `findings.md`, and the second is from `roadmap.md`.

````markdown
## F-01 - Medium: the CI gate enumerates its checks and globs nothing

`.github/workflows/gate.yml:44-58` lists each check as its own named `run:` step. A check added to
`scripts/` is therefore not run by CI until someone also edits the workflow, and nothing reports the
omission. The failure is silent in the direction that matters: the check exists, passes locally, and
never runs on a pull request.

**Severity rationale.** Medium rather than High because the enumeration is deliberate and legible; the
risk is a future omission, not a present hole.

**Reconciliation.** No decision record addresses this. Not withdrawn.

## Withdrawn candidates

- **"The plugin should pin its Standard version."** Withdrawn. The repository tested a pin and recorded
  the result against it; raising it again would recommend a change already rejected on measured evidence.

## 1. Make the CI gate refuse to skip a check it does not know about

Traces to F-01. **Rung: deterministic enforcement.** Add a step that lists `scripts/*.py` and fails when
one is absent from the workflow's enumerated steps. [...]

Effort: under an hour. Reversible: delete the step.

---

## Below the break: speculation

Nothing here traces to a finding. These are ideas, recorded so that the next audit does not have to
rediscover them, and explicitly not recommendations.
````

Read a finding by its path first, then its reconciliation line. A finding that survived a check against the repository's decisions is stronger than one that never faced it, and the line says which it was. A withdrawn candidate is a result and not waste. Above the break, every roadmap item cites a finding. Below it, nothing does. This sample names its rung "deterministic enforcement", which is a CI check in the [reference's list of rungs](reference.md).

## How to read the result of an audit

<!-- outcome: ok -->

The copy of Tally had one commit and six files. The audit was started from inside it, with no options, so all three modes ran:

```text
/plab-audit .
```

The skill first checked where the bundle would go. The default folder was `_output/plab-audit/tally_2026-12-16/` inside the project, and Tally's own `.gitignore` ignores `_output/`, so the default stood. The run took about eight minutes. This is the reply, trimmed:

```text
Tally works from its own folder and nowhere else. The one finding that matters is F-01 (skip list read
from the working directory). Run from any other folder, the tool either crashes or silently uses a
different `ignore.txt`. The other five findings are small.

The audit is in `<folder>/_output/plab-audit/tally_2026-12-16/`. [...] `bundle-check.py` exited 0, and
a separate check found no em or en dashes in the five files.

| ID | Severity | What is wrong | How I know |
| F-01 (skip list read from the working directory) | High | Line 28 of `tally.py` opens `ignore.txt` relative
  to whatever folder you run from. [...] | Ran it three ways (high confidence) |
| F-02 (README gives no run command) | Low | [...] | Read the README (medium confidence: this is a judgment) |
[...]

I also tested and dropped three suspected problems: a Windows line-ending issue, a `.gitignore` gap, and
capitalised "The" slipping past the skip list. Each turned out fine when run. No suspected problem could
be checked against the maintainer's own reasoning, because the repository records none.

I broke the read-only rule once. Running `python -m py_compile tally.py` created an untracked
`__pycache__/` folder inside the repository. I deleted it about a minute later [...]

What I don't know:
- Whether the README's "Python 3.10 or later" is true, because I only had 3.12.11 to run.
- Whether you always run Tally from the repository folder. [...]
```

The bundle held five files: `README.md`, `appraise.md`, `findings.md`, `roadmap.md` and `evidence.md`. This is the start of `README.md`, which is the file to read first:

```text
## Executive verdict

Tally works correctly when it is run from its own folder, and it breaks or silently gives the wrong answer
from anywhere else. That one defect, F-01 (skip list read from the working directory), is the only finding
with real consequence. It is High because one of its two failure modes produces normal-looking output
computed with someone else's skip list. Everything else is Low or Informational. [...]

The type was not recognised, so this audit covers history, structure, hygiene, and the README's claims tested
against the tool's behaviour. It makes no assessment of code quality as such. The silence about style or
design means that this audit did not look, not that it found nothing.
```

This is the start of finding `F-01` in `findings.md`:

```text
## F-01 - High: the skip list is read from the working directory, not from the repository

Observed evidence. `tally.py:28` calls `ignored("ignore.txt")` with a bare relative path [...] Three runs
show the consequence:

- From inside `notes/`, `PY ../tally.py .` exits 1 with `FileNotFoundError: [Errno 2] No such file or
  directory: 'ignore.txt'`.
[...]
- From a folder holding its own `ignore.txt` with the single word `garden`, the run exits 0 and prints
  `7 the` and `1 and`, while `garden` disappears. The repository's skip list was replaced without any
  message.
```

Notice four things:

- Each finding names a file and a line, and says how the auditor knows. A claim with no path is not published.
- The type was `generic`, because Tally has no manifest. The verdict says what that means: the audit did not judge the code's quality.
- The repository records no decisions, so nothing could be withdrawn on the maintainer's own reasoning. The three withdrawn candidates came from the auditor's own tests, and `findings.md` lists them in a table. The audit says that this makes the findings weaker than ones that survived a recorded decision.
- The auditor broke the read-only rule once, and said so, in the reply and in `evidence.md`. A run that records its own mistake is more believable than one that claims to have made none.

Follow the first item of `roadmap.md`, which sits above the break and cites `F-01`. The questions below the break are the auditor's own, and cite no finding.

## How to read an audit that withdrew its own candidates

<!-- outcome: empty -->

In the same run of Tally, no recorded decision answered any candidate, because the repository holds no decision record, changelog or instruction file. `evidence.md` says so in its table of decision records, with `Absent` on every row but two:

```text
| Source | Typical location | Result |
| Architecture decision records | `docs/adr/`, `docs/decisions/` | Absent |
| Release notes and changelog | `CHANGELOG.md`, `RELEASE-NOTES.md` | Absent |
| Root instruction files | `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md` | Absent |
| Commit messages | `git log --format=%B` | Read. The only commit says "Add Tally" and nothing else |
| `README.md` | root | Read in full. It is the only statement of intent [...] |

No recorded decision withdrew or narrowed any candidate, because no decision is recorded anywhere. Three
candidates were withdrawn on evidence from my own tests instead; `findings.md` lists them.
```

So the count of withdrawals on recorded decisions was zero, and the audit said why. Zero is the expected number for a repository that records no decisions, and an absent record is a result. A run with zero withdrawals and no such explanation would suggest that the step was skipped.

## How to check a bundle

<!-- outcome: ok -->

The skill runs `bundle-check.py` itself before it hands the bundle over. You can run it on any bundle, and the committed sample is a good first one:

<!-- expect: CLEAN: canary proved -->
```bash
python skills/plab-audit/scripts/bundle-check.py skills/plab-audit/examples/sample-bundle
```

```text
gate self-test: PASS (8 rules proved against 11 canaries, including both halves of R6 and three ways for R8's closing section to be wrong, plus four anti-canaries: a well-formed bundle with no appraise.md, a legitimate appraise-only partial, a full bundle with appraise.md, and an unnumbered closing heading; and an absent-directory BROKEN case)
CLEAN: canary proved, skills/plab-audit/examples/sample-bundle satisfies every structural rule.
```
<!-- ran: exit 0, matched -->

```text
gate self-test: PASS (8 rules proved against 11 canaries, including both halves of R6 and three ways for R8's closing section to be wrong, plus four anti-canaries: a well-formed bundle with no appraise.md, a legitimate appraise-only partial, a full bundle with appraise.md, and an unnumbered closing heading; and an absent-directory BROKEN case)
CLEAN: canary proved, skills/plab-audit/examples/sample-bundle satisfies every structural rule.
```

The first line says that the checker proved its own rules against bundles that were built to fail. The second line is the result. A bundle is clean only when both are there.

## How to fix a bundle that the check rejects

<!-- outcome: failed -->

A roadmap item above the break must cite a finding. To see the check catch one that does not, copy the sample, and change the second item so that it cites nothing:

<!-- expect: no output -->
```bash
cp -r skills/plab-audit/examples/sample-bundle broken-bundle
```
<!-- ran: exit 0, matched -->

<!-- expect: no output -->
```bash
sed -i 's/Traces to F-02\./Traces to nothing./' broken-bundle/roadmap.md
```
<!-- ran: exit 0, matched -->

The end of the next command prints the exit code, because a check that fails ends in an error, and an error would stop this page's own check.

<!-- expect: exit code: 1 -->
```bash
python skills/plab-audit/scripts/bundle-check.py broken-bundle || echo "exit code: $?"
```

```text
gate self-test: PASS (8 rules proved against 11 canaries, including both halves of R6 and three ways for R8's closing section to be wrong, plus four anti-canaries: a well-formed bundle with no appraise.md, a legitimate appraise-only partial, a full bundle with appraise.md, and an unnumbered closing heading; and an absent-directory BROKEN case)
FINDINGS: 1 structural rule(s) violated in broken-bundle
  - roadmap item '2. Mark every generated file as generated, in the file' cites no finding that resolves to an entry in findings.md; every item above the break must trace to one (R6, AC-9)
exit code: 1
```
<!-- ran: exit 0, matched -->

Exit 1 means the checker ran and a rule failed. The message names the rule, which is R6, and the roadmap item. The number after the rule, `AC-9`, points to a requirement in the skill's design notes, and you can ignore it. To fix the bundle, put a finding id back on the item, for example `F-02`, and run the check again. If no finding supports the item, move it below the break, where it may cite none.

## How to read a check that could not run

<!-- outcome: refused -->

Name a folder that does not exist:

<!-- expect: BROKEN -->
```bash
python skills/plab-audit/scripts/bundle-check.py no-such-bundle || echo "exit code: $?"
```

```text
BROKEN: no-such-bundle is not a directory; cannot check a bundle that is not there
gate self-test: PASS (8 rules proved against 11 canaries, including both halves of R6 and three ways for R8's closing section to be wrong, plus four anti-canaries: a well-formed bundle with no appraise.md, a legitimate appraise-only partial, a full bundle with appraise.md, and an unnumbered closing heading; and an absent-directory BROKEN case)
exit code: 2
```
<!-- ran: exit 0, matched -->

Exit 2 does not say that the bundle is bad. It says that the check could not look. Here the folder was missing, and the checker said so, and refused to call it clean. It also gives exit 2 when its own rules fail their proof, when a file is not valid UTF-8, and when you give no folder. Fix the cause the message names, and run it again. Never read exit 2 as a pass.
