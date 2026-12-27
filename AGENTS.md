# AGENTS.md

Agent navigation entrypoint for the `prisant-powertools` plugin.

## What this is

Eighteen general-purpose agent skills for the work around the work: scaffolding a repository for agent-assisted development, closing and resuming coding sessions, turning raw thinking into a decision-ready brief, producing guide bundles, getting a second model to review a document, auditing a repository and reordering its backlog on evidence, carrying a feature from written specification through to a taggable release plan, walking the maintainer through the questions and decisions a session leaves open, writing a dated, ranked status snapshot of a repository, auditing a week of the owner's own Claude Code usage, rolling every repository the owner keeps into one weekly pulse, shipping finished branches: documented, verified, merged and reported, keeping a GitHub organization's profile README to a standard, and planning, writing and correcting documentation.

Eleven of the eighteen ship with `disable-model-invocation: true` and run only when invoked by name. Codex does not read that field, so the same eleven also carry `agents/openai.yaml` with `policy.allow_implicit_invocation: false`, which Codex reads instead; `scripts/codex-invocation-check.py` fails CI when a skill carries one flag without the other.

The reason each of the eleven is manual-only, and why `plab-spec` no longer is, is recorded in `docs/status-skills.md` under "Why the manual-only skills are manual-only". Read it before changing a skill's invocation.

How the parts fit together, and which skills share code, is in `docs/internal/architecture.md`. Which files count as documentation is in `.claude/plab-ship.local.md`.

## Design frame

**This plugin is built for its maintainer's own use.** The repository is public because there is no reason for it not to be, not because the skills target an adoption curve. Where a general-purpose choice and a personally-useful choice diverge, the personally-useful one wins.

Practical consequences for anyone proposing or changing a skill here:

- Do not add configurability, onboarding affordances, or compatibility shims for hypothetical third-party users.
- Skill descriptions still matter enormously, and arguably more. The description is the trigger mechanism for the one user who matters; a skill that does not fire is a skill that does not exist.
- Always-on context cost is paid by one person in every session, forever. A rarely-used skill should justify its description budget or ship with model invocation disabled so it runs only on explicit command.
- A skill that goes unused has no value at all. There is no second user to rescue it.

Conventions an agent should follow in this repo:

- Every skill name carries the `plab-` prefix and matches its directory name exactly.
- Skills load shared utilities from the plugin root: `references/` for authoring guidance, `lib/` for executable helpers.
- Generated artifacts go to `_output/<skill-name>/`, which is gitignored. Five skills are the exception. The three planning skills write where their artifacts belong: `plab-spec` and `plab-release-plan` into `docs/internal/release-plans/`, and `plab-init-project` into the repository it scaffolds. `plab-resolve-open-items` writes each answer into the document its question came from, and its walk record into gitignored `_local/decisions/`. `plab-ship` writes its run record into gitignored `_local/_shipped/`.
- Before writing or restructuring a documentation page, read `references/documentation-guide.md`: choose one page type, and start from its outline in `references/documentation-templates.md`.
- **Do not hard-wrap prose to a fixed width, in any document.** One paragraph is one line, however long. Where a file is genuinely reviewed line by line, break at sentence boundaries instead of at a column. Tables, code blocks, frontmatter, and ASCII diagrams keep their natural line structure; this rule is about prose. Measured 2026-08-27: a one-word edit inside a 75-column hard-wrapped paragraph produces a 4-line diff, against 1 line for either one-paragraph-per-line or one-sentence-per-line, because the reflow cascades. Fixed-width wrapping therefore loses on the only argument made for it, and additionally makes any grep for a phrase crossing the wrap boundary return nothing. This generalizes the session-log rule that `plab-wrap-session` has carried since v0.4.1; that rule was scoped to one file type, which is why the convention leaked back in elsewhere.

## Engineering discipline

The working rules for any agent making changes here. They are self-contained: they were distilled from the `superpowers` discipline skills when that plugin was disabled on 2026-09-01 as a reversible experiment, and they are the rules whether or not it is enabled.

- **No building before agreement.** For anything larger than a trivial fix, state what is being built and why, and get explicit agreement first. Plan mode covers the light case for code. `/plab-strategy-brief` covers the case where the thinking itself deserves a durable document, and `/plab-spec` the case where the requirements need a contract that survives rewrites of the plan beneath them.
- **No fix without a named cause.** Reproduce the problem, state a hypothesis, test the hypothesis, then fix. A patch that works for unexplained reasons is a finding, not a fix.
- **Every change carries its proof.** Where code has tests, the failing test comes first. Where the artifact is a document, a gate, or a detector, the canary comes first, and it must be proven to fail when the rule it guards is removed. A gate that cannot fail is not a gate. A change with no way to show it worked is not done.
- **Never claim done without running the verification and quoting its output.** Failing tests are reported as failing, with the output.
- **Review feedback is verified before it is applied.** Check each claim against the code, and push back with evidence when it is wrong. Agreement without verification is worthless, and a reviewer who is wrong is more expensive to obey than to answer.
- **Work happens on a branch.** Merge via pull request when CI is green. Never commit to `main` directly. **Enforced mechanically since 2026-09-14**, not left to discipline: `main` carries branch protection requiring a pull request, requiring the Standard and Document-lifecycle checks to pass, blocking force pushes and deletions, and applying to administrators. Approvals are set to zero, because a single-maintainer repository that required one would be unmergeable. Note that the Gate workflow already ran on direct pushes to `main`, so CI was never bypassed; it simply reported after the commit had landed, which made it advisory rather than a gate. Protection is what converts it. Linear history is deliberately **not** required, because PR #8 used a merge commit on purpose so that `scripts/doc-lifecycle-check.py` could keep citing `b6c173a` for invariant 9's canary.

The HOW stage of the pipeline carries a template rather than a skill: `docs/internal/release-plans/implementation-plan-template.md`, distilled from the sixteen implementation plans already tracked in that tree. Those sixteen were written with no plan-authoring skill involved and shipped through every hygiene gate, which is why this stage is served by a template and an exemplar corpus instead of machinery.

## Skills

Each entry says what a skill is for and how it starts. How each one works, its scripts, its output and its limits are in `docs/status-skills.md` and `docs/skills/<name>/README.md`; read those before changing a skill. Keep an entry to three or four sentences, because every byte here loads into every session.

### plab-wrap-session

Close a session with a structured log in `_local/_session-logs/`: deep by default, with a hygiene sweep, a "waiting on you" list and a continuation prompt. The facts come from one call to `derive-log-facts.py`, the log is written before any question is asked, and `check-log.py` checks it. `--organize` files old logs into month folders instead.

**Trigger:** `/plab-wrap-session`, "wrap up", "end of session", "session log", "close out"

### plab-continue-session

Resume from a recorded handoff: list the sessions nobody has taken up, reconcile the chosen log against the live repository, show what changed, and confirm before acting. Status questions such as "where are we" are answered directly, never by this skill.

**Trigger:** `/plab-continue-session`, "continue", "resume", "pick up where we left off"

### plab-strategy-brief

Turn raw, unstructured thinking into a decision-ready analysis document. Not for summarising a structured document, and not for research with no raw thinking supplied.

**Trigger:** `/plab-strategy-brief`, "help me think through", "brain dump", "make sense of this", "strategy primer"

### plab-guide

Generate a guide bundle for a repository URL, a tool or a concept: a Markdown guide, an ADHD-formatted variant, an HTML quick reference and a 1-2 page PDF card.

**Trigger:** `/plab-guide`, "create a guide", "build a cheat sheet", "explain X with a quick reference"

### plab-ai-review

Get a second model to review a document, then turn its findings into decisions. `--review` writes the request (`--dispatch` sends it to Codex), `--collect` fetches the findings, `--respond` synthesises them, and `--close` applies and archives.

**Trigger:** `/plab-ai-review`, "review this with a second model", "get a second opinion", "peer review this"

### plab-spec

Write a feature specification with numbered, source-cited acceptance criteria into `docs/internal/release-plans/`. It defines WHAT to build and refuses to write implementation steps.

**Invocation:** auto-discoverable, on an explicit request to write a spec or turn requirements into acceptance criteria. `/plab-spec`.

### plab-release-plan

Aggregate the specs and plans of one release into a folder, and gate the tag on hygiene checks. Its aggregation table is generated, never hand-edited, and it refuses to add or change acceptance criteria.

**Invocation:** manual only (`disable-model-invocation: true`), provisionally. `/plab-release-plan`.

### plab-init-project

Scaffold `AGENTS.md`, `CLAUDE.md`, a private `_local/` folder and decision records into a repository, in one of three profiles and eight project types. It asks first, shows every change to an existing file, and `--dry-run` writes nothing. `skills/plab-init-project/scripts/scaffold-check.py` gates its text.

**Invocation:** manual only (`disable-model-invocation: true`). `/plab-init-project`.

### plab-audit

Audit a repository into a five-file bundle: what it is worth, what is wrong with it (a file path on every finding), and what to do next. Every candidate finding is reconciled against the repository's recorded decisions before it is published. `skills/plab-audit/scripts/bundle-check.py` gates the output.

**Invocation:** manual only (`disable-model-invocation: true`). `/plab-audit`.

### plab-resolve-open-items

Walk the maintainer through open questions, decisions and tasks, take a one-line answer, and write each answer back to its home document. Silence is never acceptance. `--backlog` sweeps the whole repository and walks at most ten items. `skills/plab-resolve-open-items/scripts/walk-check.py` gates the write-back and the walk record.

**Trigger:** `/plab-resolve-open-items`, "walk me through the pending questions and decisions", "resolve open items"

### plab-current-status

Write a dated, ranked status snapshot of this repository to `_local/_status/`, from one call to `skills/plab-current-status/scripts/derive-status-facts.py`. Each run writes a new file and never edits an old one.

**Invocation:** manual only (`disable-model-invocation: true`). `/plab-current-status`.

### plab-usage-audit

Run the owner's weekly audit of their own Claude Code usage: spend, routing, past recommendations and configuration drift. Credential files are read for key names and dates only. `skills/plab-usage-audit/scripts/bundle-check.py` gates the output.

**Invocation:** manual only (`disable-model-invocation: true`). `/plab-usage-audit`.

### plab-project-pulse

Roll every repository under the owner's configured roots into one private weekly pulse, ranked across projects. It reads `plab-current-status` snapshots and never writes one; for one repository in depth, use that skill.

**Invocation:** manual only (`disable-model-invocation: true`). `/plab-project-pulse`.

### plab-ship

Document, verify, screen and merge finished branches, then report in plain English. It merges only on `VERDICT: merge` from the maintainer's merge check. The documentation bar is `skills/plab-ship/references/documentation-standard.md`. A release needs `--release`, or a repository that releases on merge.

**Invocation:** manual only (`disable-model-invocation: true`). `/plab-ship`.

### plab-org-profile-readme

Keep a GitHub organization's profile README to a standard and true to its public repositories, through one pull request it never merges. Private repositories are handled only as a digest of their names. User accounts are out of scope.

**Invocation:** manual only (`disable-model-invocation: true`). `/plab-org-profile-readme`.

### Docs skills

They share the documentation map (`lib/docs-map.py`), the check (`lib/docs-check.py`) and the writing rules in `references/documentation-guide.md`. `plab-ship` and `plab-wrap-session` run the check read-only.

#### plab-docs-refresh

Find documentation that is no longer true. A script checks every page, a Sonnet judge reads the pages changed since the last release, and only a correction computed from the repository is applied without asking, on a branch. It never edits `CHANGELOG.md`.

**Invocation:** manual only (`disable-model-invocation: true`). `/plab-docs-refresh`.

#### plab-docs-plan

Find what documentation is missing, and rank it. Scripts grade a repository against the twelve cells of `plab-ship`'s documentation standard and write one list of gaps with stable ids to `_output/plab-docs-plan/`. It writes no documentation. `plan-check.py` gates the output.

**Invocation:** manual only (`disable-model-invocation: true`). `/plab-docs-plan`.

#### plab-docs-write

Fill one gap from a plan, or one named target, with up to five pages. Every command runs in a throwaway copy and its real output goes on the page. Only `commit-pages.py` commits, after its checks and its screen for private data. It never pushes.

**Invocation:** manual only (`disable-model-invocation: true`). `/plab-docs-write`.

---

## Build and validate

- Conformance gate: `node <agent-skills-toolkit>/scripts/check.mjs .`
- Build, test and release, step by step: [`docs/internal/build-test-release.md`](docs/internal/build-test-release.md).
- Undo a merged or released change: [`docs/internal/undo-a-change.md`](docs/internal/undo-a-change.md).
- CI runs the same gate automatically: `.github/workflows/gate.yml` grades against the Advanced Skill Library Standard on every pull request and every push to `main`. CI reports; it never fixes or bumps. One workflow tags: in a repository that carries `RELEASING.md` and `.github/release-on-merge.json`, `.github/workflows/release-on-merge.yml` tags and publishes a version that a merged pull request already carries, after rerunning the tests on the merged commit. This repository does not carry them yet; RL-01 (release on merge) adds them in its opt-in phase. The two toolkit-internal scripts it deliberately skips are named and explained in the workflow header.
- One test command: `python3 scripts/run-tests.py` runs every check that the gate's `document-gates` job runs, reports PASS or FAIL for each, and keeps going after a failure. It installs pyyaml as the gate does. `--check-gate`, the last step of `document-gates`, fails when the script's list and that job's steps differ, so a check added to the gate must be added to the script in the same pull request. The release-on-merge workflow planned under RL-01 (release on merge) will rerun this command on the merged commit before it tags.
- `scripts/release-on-merge.py`, whose self-test that workflow also runs, holds every decision the release workflow will make after a merge, so the workflow's YAML only carries it out. `decide` reads the opt-in files, `library.json`'s version, `git tag -l` and `gh release view`, and writes `action` (`none`, `tag-and-release` or `release-only`), `repin` and the values the workflow needs to `$GITHUB_OUTPUT`. A repository that has not opted in gets `action=none` before anything else is read. A Release without its tag, and any `gh` answer other than success or `not found`, is exit 2, never a guess. `workflow-check` reads `.github/workflows/release-on-merge.yml` and the `document-gates` job as text and fails when the workflow could publish before the tests pass, publish from more than one job or without the CHANGELOG notes, publish or repin without the decision's condition, use an action outside the `actions` organization, run without a concurrency group, or interpolate event text into a `run:` line. That workflow lands in RL-01's opt-in phase; until then the check reads `document-gates` alone, and an opted-in repository without the workflow is a finding. The publish command is never written in `gate.yml`, because the maintainer's merge check reads every workflow that runs on a push to `main` for that text.
- `scripts/release-check.py`, also run by that workflow, holds the pull request rules for releasing on merge (RL-01), and does nothing in a repository that lacks `RELEASING.md` and `.github/release-on-merge.json`: it prints `NOT OPTED IN` and passes, which is this repository's state until the opt-in phase. Once a repository opts in, it fails a pull request whose configuration lacks `surfaces`, `test_command` or `plugin`, whose version bump is not the size the conventional titles since the latest version tag call for, whose version has no CHANGELOG section, whose `HISTORY.md` still reads `Unreleased` in a Release cell, or whose change to a skill's description or body carries no `Behaviour evals: N/M passed` line in the pull request body. The pull request title and body reach it through `env:`, never through `${{ }}` in a `run:` line. `scripts/version-parity-check.py` gains location L7 in the same change, which reads the surfaces that configuration lists and fails when one disagrees with `library.json`. Both scripts prove each rule against throwaway fixtures before every run, and exit 2 when they cannot.
- `lib/docs-check.py`, also run by that workflow, reports documentation claims the repository disproves. It blocks only when `AGENTS.md` or `.claude/CLAUDE.md` is over its limit in `.github/docs-budgets.json`: shorten or move text to fit, and never raise a limit without the maintainer's decision.
- `scripts/skill-drift-check.py`, also run by that workflow, mechanizes the hygiene-sweep's Check 4 recipe in CI: a skill whose folder changed since the latest version tag, the nearest one shaped like `v1.2.3` so that the merge check's `pre-merge/*` backup tags are skipped, must have bumped its own version and recorded it in `HISTORY.md`, reported ADVISORY while no release is in progress and ENFORCED once `library.json`'s own version has moved.
- `scripts/skill-size-check.py`, also run by that workflow, fails when a `SKILL.md` is over 20,000 bytes, because a long session can lose the rest. Move detail to the skill's `references/`; never raise the limit.
- `scripts/skill-docs-check.py`, also run by that workflow, holds each skill to three pages in `docs/skills/<name>/`: `README.md`, `reference.md` and `examples.md`. No skill is exempt, so a new skill ships with its three pages.
- `lib/docs-check.py`, also run by that workflow, blocks only when it is broken or an agent document is over its limit in `.github/docs-budgets.json`. Shorten or move text to fit, because Codex stops reading at 32,768 bytes.
- Skill behaviour suite: `claude plugin eval .` runs the cases in `evals/` (trigger and side-effect checks for every skill), with the exact flags in `evals/README.md`. Always pass `--no-publish`, because the default publishes the report to claude.ai. Run it locally before a release; it is deliberately not in CI, because every case is a full Claude session on the maintainer's credential. `evals/README.md` also gives the measured cost and what the suite does not cover.
- A second workflow publishes releases: `.github/workflows/publish-release.yml` fires when a `v*` tag is pushed, asks `scripts/release-notes-from-changelog.py` for that version's CHANGELOG section, and creates the GitHub Release from it. It chooses no version, writes no file, and creates no tag, and in a repository that releases on merge it serves only a tag the maintainer pushes by hand; the tag is the trigger rather than the product, and the notes are the entry the maintainer already wrote. It exists because a hand-cut tag is only a git ref, so thirteen tags sat with zero Releases until the backfill of 2026-09-14. Fixed-width content is stripped, because release notes are read on a web page and in the mobile app where monospace wraps badly, and a tag with no matching CHANGELOG section fails the run rather than publishing an empty release.
- `scripts/codex-invocation-check.py`, also run by that workflow, fails when a skill is manual-only in one harness and not the other: `disable-model-invocation: true` in `SKILL.md` for Claude Code, `policy.allow_implicit_invocation: false` in `agents/openai.yaml` for Codex. A new manual-only skill needs both.
- The canonical manifest is `library.json`. `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json` are generated from it; do not hand-edit them.
- The Codex plugin page reads the `interface` block of `.codex-plugin/plugin.json`: its Website row comes from `websiteURL`, not from the top-level `homepage`. Those fields live in `library.json` under `codex.interface` (website, developer, short and long description, capabilities, suggested prompts), and the generator copies that object into the Codex manifest as written, over the computed display name and category. Claude Code has no such block; its listing reads the top-level `homepage`, `author` and the marketplace entry's `category`. A generator without the `codex.interface` pass-through, which product-on-purpose/agent-skills-toolkit#406 adds, refuses the regeneration rather than drop those fields, so update the toolkit checkout before regenerating.
- Every listing description ends with `Released YYYY-MM-DD.`, because neither harness has a date field: `library.json`'s `description` and `codex.interface.longDescription`, the two generated manifests, and the powertools entry's `description` in `prisant-labs/agent-plugins`'s `.claude-plugin/marketplace.json`. A release pull request restamps it with the date of the new CHANGELOG section and regenerates the manifests; `scripts/version-parity-check.py` location L8 fails a pull request whose date disagrees, but it cannot see the marketplace entry, so the repin pull request restamps that entry by hand.
- Regenerate native manifests: `node <agent-skills-toolkit>/scripts/generators/gen-manifest.mjs . --write --target=all`

### What the checks do not prove

- **That a skill's output is good.** CI checks structure, and the behaviour suite checks only that a skill starts when it should. `evals/README.md`, under "What is not covered", says more. Read the output of a real run before you call a skill change done.
- **That a slash command on a documentation page still works.** Only shell commands are run, and only when someone writes or updates the page, not in CI.
- **That a screen found every secret.** `screen-branch.py` and the docs screens match known shapes, so a clean result is not proof.
- **That your installed copy has the change.** Merged is not installed: a skill loads from the released version in the plugin cache.

## License

MIT. See `LICENSE`.
