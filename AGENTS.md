# AGENTS.md

Agent navigation entrypoint for the `prisant-powertools` plugin.

## What this is

Fifteen general-purpose agent skills for the work around the work: scaffolding a repository for agent-assisted development, closing and resuming coding sessions, turning raw thinking into a decision-ready brief, producing guide bundles, getting a second model to review a document, auditing a repository and reordering its backlog on evidence, carrying a feature from written specification through to a taggable release plan, walking the maintainer through the questions and decisions a session leaves open, writing a dated, ranked status snapshot of a repository, auditing a week of the owner's own Claude Code usage, rolling every repository the owner keeps into one weekly pulse, shipping finished branches: documented, verified, merged and reported, and keeping a GitHub organization's profile README to a standard.

Eight of the fifteen ship with `disable-model-invocation: true` and run only when invoked by name. Codex does not read that field, so the same eight also carry `agents/openai.yaml` with `policy.allow_implicit_invocation: false`, which Codex reads instead; `scripts/codex-invocation-check.py` fails CI when a skill carries one flag without the other.

`plab-init-project` scaffolds files into a repository root, its trigger phrases ("init", "initialize", "set up") are among the most common words in ordinary conversation, and it is run once per repository rather than routinely.

`plab-audit` is gated by maintainer ruling of 2026-09-19: an audit is occasional and explicit, it is expensive to run by accident, and "audit" collides with dependency scanning and with audit logs as a runtime feature. The counter-argument is recorded in the parent brief and is not dismissed: a manual-only skill cannot displace a manual habit, so if the audit habit does not form, a weak description is no longer a candidate explanation and the dogfood gate is the only adoption signal left.

`plab-release-plan` is gated again from 1.6.0 (v0.8.1), by maintainer ruling of 2026-10-17, recorded as provisional pending a review of the wider release plan. The skill has never been run here, it was built for release plans numbered in advance while versions are now assigned at ship time, and its hygiene gate (f) cites two files this repository does not have, so a readiness check it ran unprompted would fail for reasons unrelated to the release. It dropped the flag in 1.4.0 on the argument below; that argument assumed a skill in use, and this one is not yet.

`plab-current-status` ships gated from its first version, 1.0.0 (v0.10.0), under CS-01 (current status skill). `plab-continue-session` and `plab-resolve-open-items` both answer a status question such as "where are we" directly, and a status skill that fired on those phrases would break that contract. The argument that a manual-only skill cannot displace a manual habit is weaker here than for `plab-audit`, because the habit it replaces is the maintainer typing a request for exactly this document.

`plab-usage-audit` ships gated from its first version, 1.0.0 (v0.11.0), under UA-01 (usage audit skill). A weekly run launches up to nine agents and writes ledger rows, so an accidental run costs real money and pollutes the owner's history; and "how much have I spent" is a question `/usage` answers live, which a skill that fired on it would pre-empt.

`plab-project-pulse` ships gated from its first version, 1.0.0 (v0.11.0), under PP-01 (project pulse skill). "What's next?" is an ordinary status question that `plab-continue-session` and `plab-resolve-open-items` answer directly, and a `--week` run launches up to ten agents across every repository.

`plab-ship` ships gated from its first version, 1.0.0, under SH-01 (the ship skill). It merges pull requests and publishes versions, with `--release` or, in a repository that releases on merge, through the version a merged pull request carries, so an accidental run has effects outside the session; and "ship" and "merge" are ordinary words in a conversation about work. Its no-fire eval uses the maintainer's own close-out prompt as its input, because that prompt is the closest thing to a request that is not an invocation.

`plab-org-profile-readme` ships gated from its first version, 1.0.0, under RM-01 (the org profile README skill). It writes to an organization's public `.github` repository and opens pull requests there, and "update the README" is an ordinary request about any repository's own README, which a skill that fired on it would hijack.

`plab-spec` carried the same flag through v0.4.3 and no longer does. Its description now carries an explicit do-NOT-fire clause instead, which is the mechanism that took `plab-continue-session` from over-triggering to correct: a narrowed description is a better instrument than a binary gate, because it can distinguish a request from a mention.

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
- Never write em-dashes (U+2014) or en-dashes (U+2013). Use " - " or restructure.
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

### plab-wrap-session

Document and close agentic coding sessions with structured session logs. Deep mode is the default: a full log with an evidence index, a pre-wrap hygiene sweep (remote divergence, release state, doc drift, working-tree reconciliation, unfiled session logs; the log is written first, then every proposal is asked in one numbered batch and the log amended with the answers), a mandatory "waiting on you" section with file links, an uncertainty ledger pairing confidence against blast radius so that a high-confidence high-impact assumption cannot hide between the two, a source-cited "what you may not realize" section, and a verbose copy-paste-ready continuation prompt in every mode. Every wrap closes with a summary in the conversation, copied from the log, of what was accomplished and what comes next in priority order. The facts and the sweep's detection results come from one call to `skills/plab-wrap-session/scripts/derive-log-facts.py` rather than from model recall and one command at a time, because the number of calls sets a wrap's cost. That call also reports this session's id and start time, which the log records as `session-id` and `session-start`, and names the log the wrap carries Waiting on You from: the log the session resumed from, else the newest one, recorded as `carried-from`. Another session's log written while this one ran is named as concurrent and never archived; a wrap may still carry its items, under the W-07 D7 rule (newest log overall), but carrying from it does not consume it, so continue still offers it. After a `/plab-continue-session` resume, the log also records whether the resumed plan survived, as `resumed-from-outcome` (`fulfilled`, `superseded` or `ignored`); `check-log.py` fails a log that carries `resumed-from` without the outcome, or the reverse, so a run of `ignored` values is a real signal that handoffs go unused. Every log field is listed once, in `skills/plab-wrap-session/references/frontmatter-schema.md`, and `test-check-log.py` fails when the template, a SKILL.md or a script disagrees with it, because the old copies had drifted by up to seven fields. Writes to `_local/_session-logs/`, which is expected to be gitignored; from a linked worktree, it writes to the main checkout's store. The session-log rules both skills share live in `lib/session-logs.py`. `--organize` runs instead of a wrap and files logs from closed months into `YYYY-MM/` subfolders via `skills/plab-wrap-session/scripts/organize-logs.py`, leaving the current and previous month flat.

**Trigger:** `/plab-wrap-session`, "wrap up", "end of session", "session log", "close out"

---

### plab-continue-session

Resume an interrupted work session by replaying its recorded handoff. The read-side companion to `/plab-wrap-session`. `skills/plab-continue-session/scripts/list-candidates.py` lists the session handoffs nobody has taken up from the last seven days, one per session; when more than one is waiting it asks which to resume, and when none is, it offers the newest log. It then reads the chosen log, reports what is blocked on the maintainer, surfaces the outstanding work and the named next action, and confirms before acting. Before presenting the handoff, it reconciles the log against live repository state via `skills/plab-continue-session/scripts/reconcile.py` (commits locally and on the remote, tags, branch existence, cited paths, next-action overlap) and leads the display with what changed since the log; a check that cannot complete names itself rather than reading as clean. Discovery pools the flat store with its `YYYY-MM/` month folders and the legacy locations, and from a linked worktree it reads the main checkout's store. Once the maintainer chooses what to work on, it titles the session in the Claude desktop app with a name the model derives from that work, because the app's own title comes from the first prompt, which for a resume is only the skill command; where no title tool exists, the step is skipped. Does not fire on status questions; those get answered directly.

**Trigger:** `/plab-continue-session`, "continue", "resume", "pick up where we left off"

---

### plab-strategy-brief

Transform messy thinking into a structured, decision-ready analysis document. Use when someone provides raw, unstructured thoughts and wants them organised, expanded, and turned into an actionable artifact. Not for summarising already-structured documents or for pure research queries with no raw thinking supplied.

**Trigger:** `/plab-strategy-brief`, "help me think through", "brain dump", "make sense of this", "strategy primer"

---

### plab-guide

Generate a paired guide bundle for any topic: a standard Markdown guide, an ADHD-formatted variant, a quick-reference HTML page, and a 1-2 page PDF operator card. Accepts a repository URL, a tool name, or a concept.

**Trigger:** `/plab-guide`, "create a guide", "build a cheat sheet", "explain X with a quick reference"

---

### plab-ai-review

Generate and synthesise structured peer reviews across models. Three modes: `--review` produces a self-contained review request for a second LLM, optionally dispatching it to Codex in the background with `--dispatch` instead of waiting for a manual paste; `--respond` adds requestor synthesis once the reviewer has filed findings; and `--close` archives the source and review, applies accepted changes, and writes unresolved decisions to a backlog. `--collect` fetches a dispatched job's findings into the document, by itself or through the no-flag auto-detect. Designed to be run in a different harness from the one that produced the document under review.

**Trigger:** `/plab-ai-review`, "review this with a second model", "get a second opinion", "peer review this"

---

### plab-spec

Create a feature specification: the contract between intent and implementation. Writes a `spec.md` into a per-effort folder under `docs/internal/release-plans/`, carrying frontmatter, an agent-updated Task Summary block, numbered acceptance criteria each cited to a source, and links to the related effort and plan. Lands in `_unassigned/` by default, or straight into a release folder with `--target-release vX.Y.Z`. Defines WHAT to build; the implementation-plan template under `docs/internal/release-plans/` defines HOW and `/plab-strategy-brief` explores WHY. Refuses to write implementation steps.

**Invocation:** auto-discoverable as of 1.3.0. Fires on an explicit request to write a spec or turn requirements into acceptance criteria. Its description carries a do-NOT-fire clause for passing mentions of the word "spec", questions about an existing spec, and requests to implement one.

---

### plab-release-plan

Aggregate every spec and implementation plan in scope of a release into one self-contained folder, and gate the tag on hygiene checks plus a doc-update checklist. Five subcommands: `--create` scaffolds the release folder and plan document, `--promote` and `--demote` move whole per-effort folders between `_unassigned/` and a release, `--update` regenerates the aggregation table from disk, `--gate` reports readiness read-only. The aggregation table is generated, never hand-edited. Refuses to add or modify acceptance criteria; those live in specs.

**Invocation:** manual only (`disable-model-invocation: true`) from 1.6.0, provisionally; see the paragraph near the top of this file. `/plab-release-plan`. It was auto-discoverable from 1.4.0 to 1.5.1.

---

### plab-init-project

Initialize agent development infrastructure in a repository: `AGENTS.md`, `CLAUDE.md`, gitignored `_local/_session-logs/`, and MADR v4 decision records. Three profiles: `minimal`, `standard`, `public`. Non-destructive and idempotent, so it is safe to run against a repository that already has some of this. Pairs with `plab-wrap-session` and `plab-continue-session`, which write and read the session logs it scaffolds.

**Invocation:** manual only (`disable-model-invocation: true`). `/plab-init-project`.

---

### plab-audit

Audit a repository and produce a five-file bundle: what it is and is worth, what is wrong with it with a file path on every finding, and what to do next ranked and traceable. Three composable modes, `--appraise`, `--audit` and `--roadmap`, defaulting to all three. Detects repository type from disk (`agent-plugin`, `tauri`, `generic`) and runs that type's deterministic tools first, recording every command and exit code in a coverage statement naming what was read, sampled and skipped, so a missing tool becomes a recorded gap rather than a silence. Every candidate finding is reconciled against the repository's own recorded decisions before it is published; on the fixture run that specified the skill, that step withdrew 7 of 15 candidates including the two highest-ranked. Its own output is gated by `skills/plab-audit/scripts/bundle-check.py`, which CI runs against the committed sample under `skills/plab-audit/examples/sample-bundle/`.

**Invocation:** manual only (`disable-model-invocation: true`). `/plab-audit`.

---

### plab-resolve-open-items

Walk the maintainer through the open questions, decisions and tasks a session has raised, take a one-line answer such as `D1 A, Q1: the NAS`, and write each answer back to its home document. Items are gathered from the conversation and from the "Open Questions / Decisions" sections of documents the session has touched, or from one document the maintainer names. Each answer lands on the three surfaces `references/decisions-section.md` defines, with a `Follow-up` line naming the work the decision causes, and every other copy of the item gets a pointer to its home. Silence is never acceptance: an omitted decision is left as found, and an omitted question proceeds on its stated default, recorded as assumed. Every walk writes a local walk record. Both the write-back and the record are checked by `skills/plab-resolve-open-items/scripts/walk-check.py`, which CI runs against the committed sample under `skills/plab-resolve-open-items/examples/sample-walk/`. `--backlog` sweeps the whole repository instead: `skills/plab-resolve-open-items/scripts/gather-backlog.py` returns every pending item from the specs, plans and release plans and the newest session log's Waiting on You list in one call, the agent sorts them into ready, moot and judgment tiers, writes a dated backlog file to `_local/decisions/`, and walks at most ten.

**Invocation:** auto-discoverable from 1.0.0. Fires on an explicit request to walk what is pending: "walk me through the pending questions and decisions", "resolve open items". Its description carries do-NOT-fire clauses for a code walkthrough, a single standalone decision question, and a status question.

---

### plab-current-status

Write a dated, ranked status snapshot of the current repository to `_local/_status/YYYY-MM-DD_<model>_<byline>.md`: the answer first, what changed since the previous snapshot, what waits on the maintainer, what is next, pending and recent decisions each with a `Why here:` reason, what was accomplished, where the project is, and what is unknown. Every repository fact comes from one call to `skills/plab-current-status/scripts/derive-status-facts.py`, which reports a level (`git-only`, `logs`, `decisions`) and names every missing source as a gap, so the skill works in any git repository. Decisions come from `plab-resolve-open-items`'s `gather-backlog.py --answered-since`. Each snapshot is checked by `skills/plab-current-status/scripts/status-check.py`, whose self-test CI runs against the committed sample under `skills/plab-current-status/examples/sample-status/`. Each run writes a new file and never edits an old one.

**Invocation:** manual only (`disable-model-invocation: true`). `/plab-current-status`.

---

### plab-usage-audit

Run the owner's weekly audit of their own Claude Code usage and write a dated, scrubbed bundle: spend by lane and by the model that actually ran, routing against the owner's rules, a reconciliation of last week against its published figure, a scorecard of past recommendations with the number of audits each open ask has waited, configuration drift against the owner's change register, lessons from the window's session logs, and ranked recommendations each tagged with who acts and a mechanism. `scripts/collect.py` measures transcripts with fixture-proven accounting rules and flags a model family whose newest model never ran; `scripts/derive-audit-facts.py` gathers every other fact in one call and reads credential files for key names and dates only; every agent names a model and receives a shared rules block that forbids opening a credential file; a verifier checks every number and every claim of an approval before the bundle is done. `references/positioning.md` sets out what it adds over `/usage`, `/insights` and the `session-report` plugin. Its output is gated by `skills/plab-usage-audit/scripts/bundle-check.py`, whose self-test CI runs against the committed sample under `skills/plab-usage-audit/examples/sample-bundle/`.

**Invocation:** manual only (`disable-model-invocation: true`). `/plab-usage-audit`.

---

### plab-project-pulse

Roll up every repository under the owner's configured roots into one private weekly pulse: what shipped, what each project says is next, and what waits on the owner, ranked across projects with the age of each waiting item. `scripts/derive-pulse-facts.py` runs discovery, a read-only git sweep, optional `gh` enrichment, activity classification, carry-forward of dormant repositories, and the reading of fresh `plab-current-status` snapshots in one call, so a repository with a current snapshot costs no agent. Scouts read only the remaining active repositories, with a count check and one-tier escalation. `scripts/build-pulse.py` assembles `pulse.json` and writes the state file only after validation. In `--week`, `scripts/readiness.py` and one judge agent then rank the active repositories' work by readiness for a long autonomous run against seven criteria, three of them scored without a model. `scripts/render.py` writes a self-contained dashboard. Output is checked by `skills/plab-project-pulse/scripts/pulse-check.py`, whose self-test CI runs against the committed sample under `skills/plab-project-pulse/examples/sample-pulse/`. For one repository in depth, `plab-current-status` is the tool; the pulse reads its snapshots and never writes one.

**Invocation:** manual only (`disable-model-invocation: true`). `/plab-project-pulse`.

---

### plab-ship

Carry finished branches over the line in one pass, then stop. For each branch: document it on the branch against `references/documentation-standard.md` (twelve cells, three layers by four depths, each naming the file updated, the file already correct, or why it does not apply, plus a Sonnet cold reader for a feature or behaviour change), verify it, screen it with `scripts/screen-branch.py` for tracked `_local/` files and credential shapes, then merge only on `VERDICT: merge` from the maintainer's merge check. In a repository that releases on merge (`release.on_merge` in the facts), the skill needs no flag, decides per branch whether to bump by the default rule in its step 3, carries the version in the branch's own pull request, and pushes no tag, because the release workflow tags it. The skill names the solo-repo merge rule rather than a path to the check, and it does not merge when the rule or the check is missing. Facts come from one call to `scripts/derive-ship-facts.py`, which reads the latest version by listing and sorting version-shaped tags, because `git describe` returns the merge check's backup tags. `--release` is this run's approval to publish, takes no number and no size, and the model decides patch, minor or major from what the changes do; only a repository with no version tag stops to ask. Each run writes a record to gitignored `_local/_shipped/`, appended as each merge lands, and `scripts/ship-check.py`, whose self-test CI runs against the committed sample under `skills/plab-ship/examples/sample-run/`, compares the record's documents list with the real commits. The closing report opens in plain English, split into end-user value and technical value, and the checker rejects a record without both.

**Invocation:** manual only (`disable-model-invocation: true`). `/plab-ship`.

---

### plab-org-profile-readme

Keep a GitHub organization's profile README, `<org>/.github/profile/README.md`, to a standard and true to the organization's public repositories. `--setup` establishes the standard, `profile/standard.json` beside the page: one of three built-in standards (Catalog, Compact, Showcase) with seven options, the existing page adopted, or a custom one. Every later run reads the organization in one call to `skills/plab-org-profile-readme/scripts/derive-profile-facts.py`, which carries each private repository only as a SHA-256 digest of its name, updates the page from those facts or from a quoted instruction, and opens or updates one pull request whose branch starts `plab-org-profile-readme/`. It never merges. The page and the pull request body are gated by `skills/plab-org-profile-readme/scripts/profile-check.py`, fourteen rules whose self-test CI runs against the committed sample under `skills/plab-org-profile-readme/examples/sample-run/`. A user account is refused: user pages are out of scope.

**Invocation:** manual only (`disable-model-invocation: true`). `/plab-org-profile-readme`.

---

## Build and validate

- Conformance gate: `node <agent-skills-toolkit>/scripts/check.mjs .`
- CI runs the same gate automatically: `.github/workflows/gate.yml` grades against the Advanced Skill Library Standard on every pull request and every push to `main`, and runs `scripts/check-dashes.py` repo-wide. CI reports; it never fixes or bumps. One workflow tags: in a repository that carries `RELEASING.md` and `.github/release-on-merge.json`, `.github/workflows/release-on-merge.yml` tags and publishes a version that a merged pull request already carries, after rerunning the tests on the merged commit. This repository does not carry them yet; RL-01 (release on merge) adds them in its opt-in phase. The two toolkit-internal scripts it deliberately skips are named and explained in the workflow header.
- One test command: `python3 scripts/run-tests.py` runs every check that the gate's `dash-check` and `document-gates` jobs run, reports PASS or FAIL for each, and keeps going after a failure. It needs `rg` on the path, and it installs pyyaml as the gate does. `--check-gate`, the last step of `document-gates`, fails when the script's list and those jobs' steps differ, so a check added to the gate must be added to the script in the same pull request. The release-on-merge workflow planned under RL-01 (release on merge) will rerun this command on the merged commit before it tags.
- `scripts/release-on-merge.py`, whose self-test that workflow also runs, holds every decision the release workflow will make after a merge, so the workflow's YAML only carries it out. `decide` reads the opt-in files, `library.json`'s version, `git tag -l` and `gh release view`, and writes `action` (`none`, `tag-and-release` or `release-only`), `repin` and the values the workflow needs to `$GITHUB_OUTPUT`. A repository that has not opted in gets `action=none` before anything else is read. A Release without its tag, and any `gh` answer other than success or `not found`, is exit 2, never a guess. `workflow-check` reads `.github/workflows/release-on-merge.yml` and the `document-gates` job as text and fails when the workflow could publish before the tests pass, publish from more than one job or without the CHANGELOG notes, publish or repin without the decision's condition, use an action outside the `actions` organization, run without a concurrency group, or interpolate event text into a `run:` line. That workflow lands in RL-01's opt-in phase; until then the check reads `document-gates` alone, and an opted-in repository without the workflow is a finding. The publish command is never written in `gate.yml`, because the maintainer's merge check reads every workflow that runs on a push to `main` for that text.
- `scripts/release-check.py`, also run by that workflow, holds the pull request rules for releasing on merge (RL-01), and does nothing in a repository that lacks `RELEASING.md` and `.github/release-on-merge.json`: it prints `NOT OPTED IN` and passes, which is this repository's state until the opt-in phase. Once a repository opts in, it fails a pull request whose configuration lacks `surfaces`, `test_command` or `plugin`, whose version bump is not the size the conventional titles since the latest version tag call for, whose version has no CHANGELOG section, whose `HISTORY.md` still reads `Unreleased` in a Release cell, or whose change to a skill's description or body carries no `Behaviour evals: N/M passed` line in the pull request body. The pull request title and body reach it through `env:`, never through `${{ }}` in a `run:` line. `scripts/version-parity-check.py` gains location L7 in the same change, which reads the surfaces that configuration lists and fails when one disagrees with `library.json`. Both scripts prove each rule against throwaway fixtures before every run, and exit 2 when they cannot.
- `scripts/skill-drift-check.py`, also run by that workflow, mechanizes the hygiene-sweep's Check 4 recipe in CI: a skill whose folder changed since the latest version tag, the nearest one shaped like `v1.2.3` so that the merge check's `pre-merge/*` backup tags are skipped, must have bumped its own version and recorded it in `HISTORY.md`, reported ADVISORY while no release is in progress and ENFORCED once `library.json`'s own version has moved.
- Skill behaviour suite: `claude plugin eval .` runs the cases in `evals/` (trigger and side-effect checks for every skill), with the exact flags in `evals/README.md`. Always pass `--no-publish`, because the default publishes the report to claude.ai. Run it locally before a release; it is deliberately not in CI, because every case is a full Claude session on the maintainer's credential. `evals/README.md` also gives the measured cost and what the suite does not cover.
- A second workflow publishes releases: `.github/workflows/publish-release.yml` fires when a `v*` tag is pushed, asks `scripts/release-notes-from-changelog.py` for that version's CHANGELOG section, and creates the GitHub Release from it. It chooses no version, writes no file, and creates no tag, and in a repository that releases on merge it serves only a tag the maintainer pushes by hand; the tag is the trigger rather than the product, and the notes are the entry the maintainer already wrote. It exists because a hand-cut tag is only a git ref, so thirteen tags sat with zero Releases until the backfill of 2026-09-14. Fixed-width content is stripped, because release notes are read on a web page and in the mobile app where monospace wraps badly, and a tag with no matching CHANGELOG section fails the run rather than publishing an empty release.
- `scripts/codex-invocation-check.py`, also run by that workflow, fails when a skill is manual-only in one harness and not the other: `disable-model-invocation: true` in `SKILL.md` for Claude Code, `policy.allow_implicit_invocation: false` in `agents/openai.yaml` for Codex. A new manual-only skill needs both.
- The canonical manifest is `library.json`. `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json` are generated from it; do not hand-edit them.
- The Codex plugin page reads the `interface` block of `.codex-plugin/plugin.json`: its Website row comes from `websiteURL`, not from the top-level `homepage`. Those fields live in `library.json` under `codex.interface` (website, developer, short and long description, capabilities, suggested prompts), and the generator copies that object into the Codex manifest as written, over the computed display name and category. Claude Code has no such block; its listing reads the top-level `homepage`, `author` and the marketplace entry's `category`. A generator without the `codex.interface` pass-through, which product-on-purpose/agent-skills-toolkit#406 adds, refuses the regeneration rather than drop those fields, so update the toolkit checkout before regenerating.
- Every listing description ends with `Released YYYY-MM-DD.`, because neither harness has a date field: `library.json`'s `description` and `codex.interface.longDescription`, the two generated manifests, and the powertools entry's `description` in `prisant-labs/agent-plugins`'s `.claude-plugin/marketplace.json`. A release pull request restamps it with the date of the new CHANGELOG section and regenerates the manifests; `scripts/version-parity-check.py` location L8 fails a pull request whose date disagrees, but it cannot see the marketplace entry, so the repin pull request restamps that entry by hand.
- Regenerate native manifests: `node <agent-skills-toolkit>/scripts/generators/gen-manifest.mjs . --write --target=all`

## License

MIT. See `LICENSE`.
