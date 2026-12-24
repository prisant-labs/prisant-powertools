# History - plab-init-project

| Version | Date | Release | Type | Summary |
|---|---|---|---|---|
| 1.4.0 | 2026-12-24 | Unreleased | feature | IN-01 (init-project scaffold). Files are finished when written, `CLAUDE.md` loads `AGENTS.md`, every change to an existing file needs a yes, eight project types, a stored license holder, a four-list report, and a dry run that writes nothing. |
| 1.3.1 | 2026-10-30 | v0.11.0 | fix | Two contradictions from the 2026-08-29 audit. The inert `--agents claude,codex` argument is removed, and so is the undefined instruction to append to an existing `AGENTS.md`; `.gitignore` is again the only existing file the skill changes. |
| 1.3.0 | 2026-08-24 | v0.3.0 | migrated | First release in prisant-utilities. Migrated from a private upstream at version 1.3.0; prior history remains there. |

## 1.4.0 - 2026-12-24

Implements IN-01 (init-project scaffold), the spec in `docs/internal/release-plans/_unassigned/IN-01_init-project-scaffold/`. A trial of 1.3.1 on 2026-12-09 showed that an agent follows this skill's text exactly, so the faults were in what the text said.

**Changed**

- `CLAUDE.md` is an import of `AGENTS.md`. The 1.3.1 file only mentioned it, so Claude Code never loaded it. `AGENTS.md` is now in every profile.
- The questions come before the files, and a line whose answer is missing is left out. No file has an empty section or a note to fill something in.
- Every change to an existing file, apart from new lines in `.gitignore`, is shown first and needs its own yes.
- The report has four lists: added, already fine, needs a look, and not added and why. "Needs a look" is a closed list of eleven conditions.
- `--dry-run` writes nothing. 1.3.1 saved its preview in `_local/` before any rule ignored that folder.
- There are eight project types, named for what a project is for, and the language is detected.
- The license holder is asked for, stored for each GitHub owner in `~/.claude/plab-init-project.local.md`, and confirmed each time. 1.3.1 wrote the project's name into the copyright line.
- `_local/` starts with six folders and a table that says what goes where.
- The first decision record adopts MADR, and it is created only in a repository that has no records.
- The code of conduct is the Contributor Covenant 3.0, in `references/code-of-conduct.md` under its own license. The security policy promises no response time. Neither is created when the owner's `.github` repository supplies it.
- A file under another usual name or place, such as `LICENSE.txt` or `.github/SECURITY.md`, counts as there, so no second copy is made.
- `.gitattributes` is new, and `.worktreeinclude` is offered.

**Removed**

- The onboarding step, `--no-onboard` and both saved reports.
- `--type code-python` and `--type code-node`. They get the same message as any unknown type, because the maintainer is the only user.
- `docs/internal/backlog.md`, the empty release folders, and `DESIGN.md` for projects without an interface.

**Checked by** `scripts/scaffold-check.py`, which CI runs. It holds 24 rules, found all twelve known faults in 1.3.1, and proves on each run that every rule can fail.

## 1.3.1 - 2026-10-30

Documentation only: no script ships with this skill, so its contract is its text, and the text contradicted itself in two places. Both were found by the 2026-08-29 audit and re-confirmed on 2026-10-30.

- **`--agents claude,codex` did nothing.** The argument hint advertised it, but the input table, the workflow and every reference ignored it. It is removed rather than wired in, because removing it leaves every run's behavior unchanged. The audit's wider remedy, a Codex-only minimal profile that creates `AGENTS.md` instead of `CLAUDE.md`, is new behavior and is not part of this fix.
- **The skill both promised and broke "never modify existing files".** `SKILL.md`'s constraints allow one exception, the `.gitignore` merge, and the description says the skill is non-destructive. Workflow step 5 also said "append to AGENTS.md", `references/reconciliation-rules.md` promised "two exceptions" while documenting one, and its Reporting section counted `AGENTS.md` as a possible update. No text said what the append would add or how a re-run would avoid adding it twice. The append is removed, the rules now name the single exception and say explicitly that an existing `AGENTS.md` is skipped, and the summary line counts only `.gitignore`.

**Also: manual-only in Codex.** Codex ignored the skill's manual-only flag. `disable-model-invocation: true` is a Claude Code field, so in Codex the skill sat in the model's skill list and could fire on its own. The 2026-08-29 audit found this for every manual-only skill here. The new `agents/openai.yaml` sets `policy.allow_implicit_invocation: false`, which Codex reads instead: it hides the skill from the model and keeps it callable by name. `scripts/codex-invocation-check.py` fails CI when a skill carries either flag without the other.

## 1.3.0 - 2026-08-24

First public release. The three profiles (`minimal`, `standard`, `public`), the seeded files, and
the non-destructive reconciliation behavior are unchanged from the last private version. The skill
is still idempotent and still safe to run against an existing repository. This entry records the
move, not a feature change.

**Why it moved.** The skill scaffolds `_local/_session-logs/` and writes AGENTS.md guidance that
names the session-wrap pair. Both of those already ship in this plugin as `plab-wrap-session` and
`plab-continue-session`. Initialising a project and then closing sessions in it is one workflow, and
it was split across a public plugin and a private one.

**Invocation is manual only, and this is a behavior change.** The skill ships with
`disable-model-invocation: true`. Privately it auto-triggered on "init", "initialize", "set up
project" and "scaffold". It no longer does. It runs when invoked as `/plab-init-project`. Those
trigger words are among the most common in ordinary conversation about a repository, and a skill
that writes files into a project root should not fire on an ambiguous match. Project initialisation
happens once per repository; it does not need to be discoverable mid-sentence.

**References repointed.** The AGENTS.md and CLAUDE.md seed templates named `jp-wrap-session` and
`jp-continue-session`. They now name `plab-wrap-session` and `plab-continue-session`, which are the
skills a reader of a newly initialised project can actually install. Those references were dangling
for anyone outside the maintainer's machine; the move fixes them.

**Decision-record provenance line.** Generated MADR records recorded that they were created by the
`jp-library init-project` skill. They now name `prisant-utilities plab-init-project`, so the
provenance line in someone's committed decision record points at an installable plugin.

**Not carried over.** The prior HISTORY file is not reproduced here; it referenced private-repo
layouts, an `_LOCAL/` scratch convention this plugin does not use, and a retired `_jp-library/`
output namespace.
