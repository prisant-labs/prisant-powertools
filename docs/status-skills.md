# Skill Status

The current configuration of every skill in `prisant-powertools`, as declared in the repository. One row per skill, plus the setup each one needs and where its output lands.

**Plugin version:** 0.19.1 **Skills:** 18 (7 auto-discoverable, 11 explicit-invocation only) **Verified against:** `library.json`, `manifest.generated.json`, and each `skills/*/SKILL.md` **As of:** 2026-12-25

> This file describes what the repository declares, not what is installed on any given machine. To check a local install, read `~/.claude/plugins/installed_plugins.json`.

---

## At a glance

| Skill | Version | Invocation | Argument hint | Output lands in |
|---|---|---|---|---|
| `plab-ai-review` | 1.3.0 | Auto + explicit | `<doc.md> [--reviewer codex\|gpt\|gemini] [--dispatch] [--respond] [--collect] [--close]` | Beside the source doc, plus `_archive/` on `--close` |
| `plab-audit` | 1.1.2 | **Explicit only** | `<path> [--appraise\|--audit\|--roadmap] [--type ...] [--lens=docs] [--out <path>]` | `_output/plab-audit/<repo>_<YYYY-MM-DD>/` |
| `plab-current-status` | 1.1.1 | **Explicit only** | `[<byline>] [--no-fetch]` | `_local/_status/YYYY-MM-DD_<model>_<byline>.md` (gitignored) |
| `plab-project-pulse` | 1.1.1 | **Explicit only** | `[--quick\|--week] [--date YYYY-MM-DD] [--config <path>] [--digest <file>] [--out <dir>]` | `<output_dir>/YYYY-MM-DD/`, private, outside any repository or ignored by it |
| `plab-usage-audit` | 1.1.1 | **Explicit only** | `[--date YYYY-MM-DD] [--config <path>] [--digest <file>] [--out <dir>]` | `<output_dir>/YYYY-MM-DD_claude-usage/`; a tracked folder only when the settings allow it |
| `plab-continue-session` | 1.8.0 | Auto + explicit | `[--log <path>]` | Nothing. Displays context only |
| `plab-guide` | 2.3.0 | Auto + explicit | `<topic-or-repo-url> [--type repo-url\|tool\|concept] [--out <dir>] [--force]` | `_output/plab-guide/` |
| `plab-init-project` | 1.4.0 | **Explicit only** | `[--profile minimal\|standard\|public] [--type ...] [--license apache\|--no-license] [--dry-run]` | The target repository root |
| `plab-release-plan` | 1.6.2 | **Explicit only** | `--create \| --promote \| --demote \| --update \| --gate` | `docs/internal/release-plans/plan_NN_<slug>/` |
| `plab-resolve-open-items` | 1.2.0 | Auto + explicit | `[--backlog \| <document>]` | Each item's home document; the walk record and any backlog file in `_local/decisions/` |
| `plab-spec` | 1.3.4 | Auto + explicit | `--effort <id> [--target-release vX.Y.Z] [--revise] [--dry-run]` | `docs/internal/release-plans/_unassigned/` by default |
| `plab-strategy-brief` | 1.1.1 | Auto + explicit | `[paste raw thinking]` | `_output/plab-strategy-brief/` |
| `plab-wrap-session` | 1.13.0 | Auto + explicit | `[mode: quick\|final\|deep\|blocked] [--organize]` | `_local/_session-logs/` (gitignored) |
| `plab-ship` | 1.3.0 | **Explicit only** | `[<branch\|PR> ...] [--release] [--no-fetch]` | `_local/_shipped/YYYY-MM-DD_<byline>.md` (gitignored), plus merges and any release |
| `plab-org-profile-readme` | 1.1.0 | **Explicit only** | `<org> [--setup] ["<instructions>"]` | A branch and one pull request in `<org>/.github`; nothing local |
| `plab-docs-refresh` | 1.1.0 | **Explicit only** | `[--all]` | `_output/plab-docs-refresh/YYYY-MM-DD_<branch>.md`, and commits of corrections on the current branch |
| `plab-docs-plan` | 1.0.0 | **Explicit only** | `[<path>] [--questions <file>]` | `_output/plab-docs-plan/YYYY-MM-DD_<repo>_docs-plan.md` (gitignored) |
| `plab-docs-write` | 1.0.0 | **Explicit only** | `--plan <plan.md> --gap gap-NN`, or `--cell <cell> --kind <kind> --path <path>` | Commits on the current branch, and `_output/plab-docs-write/YYYY-MM-DD_<byline>.md` (gitignored) |

**Explicit only** means the skill carries `disable-model-invocation: true` for Claude Code and `policy.allow_implicit_invocation: false` in `agents/openai.yaml` for Codex. It never fires on its own and is absent from the auto-loaded skill listing. It runs when you type its name and only then. **`plab-init-project`, `plab-audit`, `plab-release-plan`, `plab-current-status`, `plab-usage-audit`, `plab-project-pulse`, `plab-ship` and `plab-org-profile-readme` carry it now.** `plab-release-plan` carried it through 1.3.0, was auto-discoverable from 1.4.0 to 1.5.1, and carries it again from 1.6.0, provisionally. `plab-spec` carried it through 1.2.1 and is now auto-discoverable, using an explicit do-NOT-fire clause in its description instead of the binary flag.

---

## Per-skill detail

### `plab-wrap-session` 1.13.0

The most-used skill in the plugin. Writes a structured session log and hands off to `plab-continue-session`.

| Property | Value |
|---|---|
| Default mode | **deep**. Every wrap produces the full template unless the agent records a specific objection in the log justifying a lighter mode |
| Modes | `deep` (default), `quick`, `final`, `blocked`, plus `--organize` |
| Output | `_local/_session-logs/`, flat, archived into `YYYY-MM/` folders by `--organize`. From a linked worktree, the main checkout's store |
| Scripts | `derive-log-facts.py`, `check-log.py`, `dash-check.py`, `organize-logs.py`, `path-citation-check.py`, plus `test-derive-log-facts.py`, `test-check-log.py`, and `test-organize-logs.py` |
| Setup required | Python 3 on PATH. No other dependency; the dash gate is pure-Python regex, with no `ripgrep` requirement (that applies only to the repository-wide `scripts/check-dashes.py`, a different script) |
| References | 4 files |
| Paired with | `plab-continue-session`; the pairing contract is in the root README, under "How the skills fit together". Both load the session-log rules from the plugin's shared `lib/session-logs.py`, and `references/frontmatter-schema.md` is the one list of log fields |

One call to `derive-log-facts.py` gathers the frontmatter facts, this session's id and start, the Waiting on You items of the log it carries from (the resumed log, or else the newest), the logs another session wrote while this one ran, and the detection results of a pre-wrap hygiene sweep across five checks (remote divergence, working tree, release state, documentation drift, session-log store). The agent judges that output and drafts numbered proposals, runs four auto actions (a pruning fetch first), writes the log, and runs one call to `check-log.py` as the Log Self-Check, which since 1.11.1 also fails a log whose date or file name carries the session's start time instead of the wrap's, and since 1.12.0 a log that carries `resumed-from` and `resumed-from-outcome` apart, or an outcome other than `fulfilled`, `superseded` or `ignored`. It then sends a closing summary in the conversation, copied from the log: what was accomplished and what comes next in priority order. In the same message it asks every proposal in one batch, amends the log with the answers, and runs `check-log.py` again. It runs the two existing canary-proven detector gates (path citations, dashes) exactly as before, plus the decisions-count comparison, summary length, Tier 1 frontmatter completeness, and the Waiting on You rules, and in deep mode the Uncertainty Ledger and What You May Not Realize presence checks. It reports the same three states as the detectors it calls: `clean`, `findings`, `broken`, where `broken` blocks exactly as `findings` does.

### `plab-continue-session` 1.8.0

Finds the session handoffs nobody has taken up, asks which to resume when there is more than one, and replays the chosen log's handoff.

| Property | Value |
|---|---|
| Default behavior | List the waiting sessions and ask when several are waiting, otherwise take the one, reconcile it against the repository, display resumption context led by what changed, confirm before acting, then title the session from the chosen work (Claude desktop app only) |
| Output | **No files.** The output is the displayed context, a derived session title in the Claude desktop app, and the act of starting the chosen work |
| Scripts | `list-candidates.py`, `reconcile.py`, plus `test-list-candidates.py` and `test-reconcile.py` |
| Setup required | Python 3 on PATH and a readable session-log store. Reconciliation runs one non-pruning fetch, with a 20-second timeout |
| References | 4 files |
| Discovery paths | `_local/_session-logs/` (current, including `YYYY-MM/` folders), `_agent-context/session-log/` (legacy), `AGENTS/session-log/` (legacy). From a linked worktree, the main checkout's store |

Deliberately does **not** fire on status questions ("where are we", "what's next"). Those get answered directly. Never auto-executes a continuation prompt without confirmation.

### `plab-ai-review` 1.3.0

Structured peer review of a document by a second model.

| Property | Value |
|---|---|
| Default mode | `--review`, which generates a self-contained review request |
| Modes | `--review` (default, optionally with `--dispatch`), `--collect`, `--respond`, `--close` |
| Output | A review request beside the source doc; `--close` archives the pair into `_archive/` and writes unresolved items to a backlog |
| Scripts | `dispatch.py`, plus `test-dispatch.py`, which CI runs against a fake companion |
| Setup required | **A second model reachable by you.** The handoff is manual by default: you paste the request into a reviewer and bring findings back. With `--dispatch`, the Codex plugin's `codex-companion` helper submits it as a background job, and `--collect` writes the findings back; submit and collect from the same directory |
| References | 6 files, 1 example |
| Reviewers named | `codex`, `gpt`, `gemini` |

`argument-hint` now lists every mode, including `--close`, which it omitted through 1.2.1.

### `plab-guide` 2.3.0

Generates a paired guide bundle from a topic, tool name, or GitHub URL.

| Property | Value |
|---|---|
| Default behavior | Produces the full four-artifact bundle |
| Output | `_output/plab-guide/`, overridable with `--out` |
| Artifacts | Standard Markdown, ADHD Markdown, quick-reference HTML, and a 1-2 page PDF |
| Scripts | 9, including `check-toolchain.sh`, `render-pdf.sh`, `validate-manifest.py`, `regression-test.sh` and the fixture test `test-guide-scripts.py` |
| Setup required | **A Chromium-based browser** (Chrome or Chromium) for PDF rendering. `check-toolchain.sh` detects it during intake and warns without blocking |
| References | 9 files, 1 asset |
| Shared deps | `lib/render-mermaid.py` and `references/diagrams.md` at plugin root |

PDF rendering spends **zero LLM tokens**; the script invokes a local browser binary. The renderer steps `--fit-scale` down from 1.00 to 0.85 until content fits, failing only if it still overflows at minimum scale.

### `plab-strategy-brief` 1.1.1

Turns raw, unstructured thinking into a decision-ready analysis document.

| Property | Value |
|---|---|
| Default behavior | Full structured brief: problem space, analysis, approaches, an 80/20 recommendation, evidence map, open items |
| Output | `_output/plab-strategy-brief/` |
| Scripts | None |
| Setup required | Nothing |
| References | 4 files |

Explicitly not for summarizing already-structured documents, editing polished prose, or pure research queries with no raw thinking supplied.

### `plab-spec` 1.3.4

Writes a feature specification optimized for agent execution.

| Property | Value |
|---|---|
| Invocation | **Auto-discoverable as of 1.3.0.** Fires on an explicit request to write a spec. Do-NOT-fire clause covers passing mentions of "spec", questions about an existing spec, and requests to implement one |
| Default output | `docs/internal/release-plans/_unassigned/<effort>/spec.md` |
| With `--target-release` | Writes straight into `plan_NN_<slug>/` |
| Scripts | None |
| Setup required | Nothing. Creates its folders |
| References | 6 files |

Produces frontmatter, an agent-updated Task Summary block, and numbered acceptance criteria with source citations. Defines **what** to build. The implementation-plan template in `docs/internal/release-plans/` defines how; `/plab-strategy-brief` explores why.

### `plab-release-plan` 1.6.2, explicit only

Manages a version-scoped release plan folder.

| Property | Value |
|---|---|
| Invocation | `disable-model-invocation: true`, from 1.6.0 and provisionally. It was auto-discoverable from 1.4.0 to 1.5.1 |
| Subcommands | `--create`, `--promote`, `--demote`, `--update`, `--gate` |
| Output | `docs/internal/release-plans/plan_NN_<slug>/plan.md`. **Folders are named by sequence and theme, not version**; the version lives in `target-version:` frontmatter |
| Scripts | None |
| Setup required | A `release-checklist.yaml` is optional; project rows merge with built-in defaults, and the built-in wins on collision |
| References | 6 files |

Auto-generates the aggregation table from folder contents and enforces hygiene gates plus a doc-update checklist that gates the tag. **Refuses to invent or modify acceptance criteria**; those live in specs, and the release plan only aggregates.

### `plab-resolve-open-items` 1.2.0

Walks the maintainer through what a session has left open, and writes each answer back to where its question came from.

| Property | Value |
|---|---|
| Invocation | **Auto-discoverable from 1.0.0.** Fires on an explicit request to walk what is pending. Do-NOT-fire clauses cover a code walkthrough, a single standalone decision question, and a status question |
| Default behavior | Gather open items from the conversation and from documents the session touched, present them as D, Q and T, read a one-line answer, write back, and write a walk record |
| Named-document mode | `[<document>]` walks one document's "Open Questions / Decisions" section alone |
| Backlog mode | `--backlog` gathers every pending item from the repository's specs, plans and release plans and the newest session log's Waiting on You list in one script call, sorts them into ready, moot and judgment tiers, writes a dated backlog file, and walks at most ten |
| Output | Each answered item's home document, on the three surfaces of `references/decisions-section.md`; a pointer in every other copy; the walk record in `_local/decisions/` (gitignored) |
| Scripts | `walk-check.py`, run by the skill after each write-back and walk record, and by CI against a committed sample. Eight record rules and five write-back rules. `gather-backlog.py` for `--backlog`, with `test-gather-backlog.py`. From 1.2.0 its `--answered-since` argument also returns recent answers and out-of-vocabulary statuses, for `plab-current-status` |
| Setup required | Python 3 on PATH for the self-check. Without it, the walk still runs and reports its write-backs as unverified |
| References | 5 files, plus the plugin-root `references/decisions-section.md` |

**Silence is never acceptance.** An omitted decision is left exactly as found, an omitted question proceeds on its stated default and is recorded as assumed, and only an explicit "ok" or "accept the rest" applies recommendations. A document on another branch is never written; the intended edit is printed instead. Not built yet: automatic GitHub filing, a Projects board, cross-repository gathering, and a web-page rendering.

### `plab-init-project` 1.4.0, explicit only

Scaffolds agentic development infrastructure into a repository.

| Property | Value |
|---|---|
| Invocation | `disable-model-invocation: true` |
| Profiles | `minimal` (experiments), `standard` (working projects), `public` (open source) |
| Types | `agent-plugin`, `desktop-app`, `editor-plugin`, `website`, `cad`, `writing`, `data-catalog`, `general`. The language is detected |
| Output | The target repository root |
| Scaffolds | `AGENTS.md`, `CLAUDE.md`, a private `_local/` folder with a routing table, MADR v4 decision records |
| Scripts | `scaffold-check.py`, for maintainers and CI. A run never uses it |
| Setup required | Nothing. Non-destructive and idempotent, safe against an existing repo |
| Dry run | `--dry-run` prints the report and writes nothing |
| References | 5 files |

Pairs with `plab-wrap-session` and `plab-continue-session`, which write and read the session logs it scaffolds.

---

### `plab-audit` 1.1.2, explicit only

Audits a repository into a five-file bundle: what it is worth, what is wrong with it, and what to do next.

| Property | Value |
|---|---|
| Invocation | `disable-model-invocation: true` |
| Modes | `--appraise`, `--audit`, `--roadmap`, composable, all three by default |
| Types | `agent-plugin`, `tauri`, `generic`, detected from disk, `--type` overrides |
| Lenses | `--lens=docs` |
| Output | `_output/plab-audit/<repo>_<YYYY-MM-DD>/`, or `--out <path>`. It refuses a location inside the audited repository unless that repository gitignores it |
| Produces | `appraise.md`, `findings.md`, `roadmap.md`, `evidence.md`, `README.md` |
| Scripts | `bundle-check.py`, its own output gate, run by CI against a committed sample. Eight rules, the eighth requiring `appraise.md` to end with its big-picture section |
| Setup required | Nothing. Read-only against the audited repository |
| Dry run | None. It never writes to the repository it audits |
| References | 7 files |

**The deterministic layer produces candidates, not findings.** A candidate becomes a finding only after reconciliation against the repository's own recorded decisions; on the fixture run that specified the skill, that withdrew 7 of 15 candidates including the two highest-ranked. `evidence.md` is produced in every mode, and a tool that is absent or fails is recorded as a coverage gap with its exit code rather than as silence.

---

### `plab-current-status` 1.1.1, explicit only

Writes a dated, ranked status snapshot of the current repository.

| Property | Value |
|---|---|
| Invocation | `disable-model-invocation: true`, from 1.0.0 |
| Output | `_local/_status/YYYY-MM-DD_<model>_<byline>.md`. A new file each run; an existing one is never overwritten. It asks before writing when that folder is not gitignored |
| Sections | The Answer, Changed Since Last Status, Waiting on You, What's Next, Pending Decisions, Recent Decisions, Accomplished, Where the Project Is, What I Don't Know |
| Levels | `git-only`, `logs`, `decisions`, reported by the facts script; each missing source is a named gap |
| Scripts | `derive-status-facts.py`, with `test-derive-status-facts.py`; `status-check.py`, its own output gate, which proves eight rules against the committed sample on every run. It calls `plab-resolve-open-items`'s `gather-backlog.py --answered-since` for decisions |
| Setup required | Python 3. `gh` is optional; with it, each open pull request carries its check state, and without it, pull requests become a named gap |
| References | 1 file |

**A ranked list, not an inventory.** Each ranked section shows at most ten items, each with a `Why here:` clause, and names where the rest are. The frontmatter carries the counts, the level and the previous snapshot, so another tool can read the file without parsing its prose.

---

### `plab-usage-audit` 1.1.1, explicit only

Audits a week of the owner's own Claude Code usage and writes a scrubbed bundle.

| Property | Value |
|---|---|
| Invocation | `disable-model-invocation: true`, from 1.0.0 |
| Output | `<output_dir>/YYYY-MM-DD_claude-usage/`: README, `01` to `05`, `data/`; new ledger rows; an updated state file |
| Scripts | `collect.py`, `ledger.py`, `derive-audit-facts.py`, `sweep.py`, `scrub.py`, `check-placement.py`, `bundle-check.py` (its own output gate, self-testing against the committed sample), with tests for each |
| Agents | At most eight plus a verifier, each with an explicit model; none may open a credential file |
| Setup required | Python 3.11+, and a settings file at `.claude/plab-usage-audit.local.md` |
| References | 8 files |

**What it adds over the native tools.** `/usage`, `/insights` and `session-report` each describe the present. This skill keeps weekly history, prices responses by the model that actually ran, reconciles last week, and scores whether past recommendations happened; `references/positioning.md` has the comparison.

---

### `plab-project-pulse` 1.1.1, explicit only

Rolls every repository under the configured roots into one private weekly pulse.

| Property | Value |
|---|---|
| Invocation | `disable-model-invocation: true`, from 1.0.0 |
| Modes | `--week` (default; log readers and scouts for active repositories without a fresh snapshot), `--quick` (no agents) |
| Output | `<output_dir>/YYYY-MM-DD/`: `pulse-facts.json`, `pulse.json`, `coverage.md`, `readout.md`, `dashboard.html`, and the scout and curation files; an updated state file |
| Scripts | `discover.py`, `sweep.py`, `derive-pulse-facts.py`, `build-pulse.py`, `render.py`, `check-placement.py`, `pulse-check.py` (its own output gate, self-testing against the committed sample), with tests |
| Setup required | Python 3.11+ and git; `gh` optional. A settings file at `.claude/plab-project-pulse.local.md` |
| References | 6 files |

**Reads `plab-current-status`, never writes it.** A repository whose newest snapshot is newer than its last commit takes its status from the snapshot and costs no agent.

---

### `plab-ship` 1.3.0, explicit only

Documents, verifies, screens and merges finished branches in one pass, with an optional release, and writes a checked run record.

| Property | Value |
|---|---|
| Invocation | `disable-model-invocation: true`, from 1.0.0 |
| Output | `_local/_shipped/YYYY-MM-DD_<byline>.md`, appended as each merge lands; merges; a version only with `--release`, except in a repository that releases on merge, where the version travels in the pull request and the release workflow tags it |
| Scripts | `derive-ship-facts.py`; `screen-branch.py`; `ship-check.py`, its own output gate, which proves eleven rules against the committed sample on every run; `test-ship-scripts.py` |
| Setup required | Python 3 and git. `gh` for pull requests, without which they are a named gap. A merge rule with its check in the agent's instructions, without which the skill never merges. Optional documentation map at `.claude/plab-ship.local.md` |
| References | 2 files |

**It decides the version, not the merge.** The merge check decides each merge. With `--release`, the model decides patch, minor or major from what the changes do, and only a repository with no version tag stops to ask. From 1.2.0, in a repository that carries `RELEASING.md` and `.github/release-on-merge.json`, it needs no flag: it decides per branch whether to bump, carries the bump in the branch's own pull request, and pushes no tag, because the repository's release workflow tags and publishes after the merge.

---

### `plab-org-profile-readme` 1.1.0, explicit only

Keeps a GitHub organization's profile README to a standard and true to its public repositories, through one pull request it never merges.

| Property | Value |
|---|---|
| Invocation | `disable-model-invocation: true`, from 1.0.0 |
| Output | A branch named `plab-org-profile-readme/<YYYY-MM-DD>` and one pull request in `<org>/.github`, carrying `profile/README.md` and, after `--setup`, `profile/standard.json`. Nothing when the page is current |
| Scripts | `derive-profile-facts.py`; `write-standard.py`; `scaffold-page.py`; `profile-check.py`, its own output gate, which proves fourteen rules against the committed sample on every run; `test-profile-scripts.py` |
| Setup required | Python 3 and `gh`, signed in with access to the organization. `--setup` once per organization |
| References | 7 files |

**Private repositories stay out of the facts.** Each private name is carried only as a digest, so neither the page, the pull request body nor the standard can name one, and rule R7 rejects any of them if it does.

**A repository can be ignored.** From 1.1.0 each run asks whether to add or ignore a repository new to the page, an instruction can ignore one, and rule R1 fails a page that still lists a repository the standard excludes.

---

### `plab-docs-refresh` 1.1.0, explicit only

Finds documentation that is no longer true, corrects what a script can prove, and asks about the rest.

| Property | Value |
|---|---|
| Invocation | `disable-model-invocation: true`, from 1.0.0 |
| Output | A report at `_output/plab-docs-refresh/YYYY-MM-DD_<branch>.md`; one commit of computed corrections on the current branch, and one for each round of accepted answers |
| Scripts | `lib/docs-check.py` and `lib/docs-map.py`, shared; `apply-fixes.py`; `build-report.py`; `report-check.py`, its own output gate, which proves nine rules against the committed sample on every run; `test-refresh-scripts.py` |
| Agents | One Sonnet judge for each group of at most 12 pages and 120,000 bytes; above four groups it asks first |
| Setup required | Python 3 and git. A documentation map at `.claude/plab-ship.local.md`; without one the skill stops and asks |
| References | 2 files |

**The script decides what is false, and the model only suggests.** A correction is applied without asking only when a script found the statement and computed the new text from the repository. What the judge finds is always asked.

---

### `plab-docs-plan` 1.0.0, explicit only

Finds what documentation a repository is missing, and ranks it.

| Property | Value |
|---|---|
| Invocation | `disable-model-invocation: true`, from 1.0.0 |
| Output | One plan at `_output/plab-docs-plan/YYYY-MM-DD_<repo>_docs-plan.md`, in the current project |
| Scripts | `lib/docs-kinds.py` and `lib/docs-map.py`, shared; `derive-docs-facts.py`, called once a run; `build-plan.py`; `plan-check.py`, its own output gate, which proves thirteen rules against the committed sample on every run; `test-derive-docs-facts.py` and `test-build-plan.py` |
| Agents | One Sonnet helper for the pages whose kind is unclear, at most 40; one Haiku helper that reads `AGENTS.md` alone and answers the routing questions |
| Setup required | Python 3 and git. Without a documentation map it detects the layers and proposes a map |
| References | 5 files |

**A model never words or ranks a gap.** Every gap comes from a script, so two runs on one commit give the same list. A complete cell means that a page with real content exists, and never that the page is good.

---

### `plab-docs-write` 1.0.0, explicit only

Writes or expands the pages for one target, and commits only what it has proved.

| Property | Value |
|---|---|
| Invocation | `disable-model-invocation: true`, from 1.0.0 |
| Output | One commit for each page on the current branch, and a run record at `_output/plab-docs-write/YYYY-MM-DD_<byline>.md` |
| Scripts | `write-run.py` (target, page list, sweep, cold reader prompt, record); `run-commands.py` (every command, in a throwaway copy); `page-check.py`, nine rules proved against the committed sample on every run; `commit-pages.py`, four screen rules proved on every run; `test-write-scripts.py`. It reads plans with `plab-docs-plan`'s scripts and credentials with `plab-ship`'s screen |
| Agents | One Sonnet cold reader, for pages that people discover or use |
| Setup required | Python 3, git and bash. Git for Windows includes bash |
| References | 1 file, and the documentation guide and templates at the plugin's root |

**The model writes prose and nothing else that counts.** A script decides what may be written, writes each command's output, and makes each commit. Nothing proves that the prose is right, and the record says so.

**Nothing is applied on the default branch, and a changelog is never edited.** `apply-fixes.py` enforces both, so neither depends on the model following the text.

---

## Why the manual-only skills are manual-only

Moved here from `AGENTS.md` on 2026-12-15, so that an always-loaded file stays short. Each ruling keeps its original wording, in which "the parent brief" is the planning document the skill was built from. A new manual-only skill adds its reason here.

`plab-init-project` scaffolds files into a repository root, its trigger phrases ("init", "initialize", "set up") are among the most common words in ordinary conversation, and it is run once per repository rather than routinely.

`plab-audit` is gated by maintainer ruling of 2026-09-19: an audit is occasional and explicit, it is expensive to run by accident, and "audit" collides with dependency scanning and with audit logs as a runtime feature. The counter-argument is recorded in the parent brief and is not dismissed: a manual-only skill cannot displace a manual habit, so if the audit habit does not form, a weak description is no longer a candidate explanation and the dogfood gate is the only adoption signal left.

`plab-release-plan` is gated again from 1.6.0 (v0.8.1), by maintainer ruling of 2026-10-17, recorded as provisional pending a review of the wider release plan. The skill has never been run here, it was built for release plans numbered in advance while versions are now assigned at ship time, and its hygiene gate (f) cites two files this repository does not have, so a readiness check it ran unprompted would fail for reasons unrelated to the release. It dropped the flag in 1.4.0 on the argument below; that argument assumed a skill in use, and this one is not yet.

`plab-current-status` ships gated from its first version, 1.0.0 (v0.10.0), under CS-01 (current status skill). `plab-continue-session` and `plab-resolve-open-items` both answer a status question such as "where are we" directly, and a status skill that fired on those phrases would break that contract. The argument that a manual-only skill cannot displace a manual habit is weaker here than for `plab-audit`, because the habit it replaces is the maintainer typing a request for exactly this document.

`plab-usage-audit` ships gated from its first version, 1.0.0 (v0.11.0), under UA-01 (usage audit skill). A weekly run launches up to nine agents and writes ledger rows, so an accidental run costs real money and pollutes the owner's history; and "how much have I spent" is a question `/usage` answers live, which a skill that fired on it would pre-empt.

`plab-project-pulse` ships gated from its first version, 1.0.0 (v0.11.0), under PP-01 (project pulse skill). "What's next?" is an ordinary status question that `plab-continue-session` and `plab-resolve-open-items` answer directly, and a `--week` run launches up to ten agents across every repository.

`plab-ship` ships gated from its first version, 1.0.0, under SH-01 (the ship skill). It merges pull requests and publishes versions, with `--release` or, in a repository that releases on merge, through the version a merged pull request carries, so an accidental run has effects outside the session; and "ship" and "merge" are ordinary words in a conversation about work. Its no-fire eval uses the maintainer's own close-out prompt as its input, because that prompt is the closest thing to a request that is not an invocation.

`plab-org-profile-readme` ships gated from its first version, 1.0.0, under RM-01 (the org profile README skill). It writes to an organization's public `.github` repository and opens pull requests there, and "update the README" is an ordinary request about any repository's own README, which a skill that fired on it would hijack.

`plab-docs-refresh` ships gated from its first version, 1.0.0, under DS-03 (docs refresh). It commits to documents on a branch, so an accidental run changes files, and "docs" and "refresh" are ordinary words in a conversation about work. Its no-fire eval asks whether the docs are still up to date, which is the closest thing to a request that is not an invocation.

`plab-docs-plan` ships gated from its first version, 1.0.0, under DS-01 (docs plan). It reads a whole repository and starts up to two helpers, and "what documentation is missing" is an ordinary question in any session, which a skill that fired on it would hijack. Its no-fire eval uses that question.

`plab-docs-write` ships gated from its first version, 1.0.0, under DS-02 (docs write). It runs commands, starts an agent and commits to the branch, and "write some documentation for this" usually asks for one quick page. Its no-fire eval uses that request.

`plab-spec` carried the same flag through v0.4.3 and no longer does. Its description now carries an explicit do-NOT-fire clause instead, which is the mechanism that took `plab-continue-session` from over-triggering to correct: a narrowed description is a better instrument than a binary gate, because it can distinguish a request from a mention.

---

## Shared plugin-root dependencies

Used by skills rather than duplicated inside them:

| Path | Used by | Purpose |
|---|---|---|
| `lib/render-mermaid.py` | `plab-guide` | Mermaid diagram rendering |
| `references/diagrams.md` | `plab-guide` | Diagram conventions |
| `references/decisions-section.md` | `plab-spec`, `plab-strategy-brief`, `plab-resolve-open-items`, `plab-release-plan` | Shared decisions-section format. Resolves at plugin root, not skill root |
| `scripts/check-dashes.py` | CI | Canary-proven dash detector, invoked by `.github/workflows/gate.yml` |

---

## Conventions in force

| Convention | Value |
|---|---|
| Prefix | `plab-` (org-level, prisant-labs) |
| Output root | `_output/<skill-name>/` |
| Session logs | `_local/_session-logs/`, gitignored, never committed |
| Conformance | Checked in CI by agent-skills-toolkit, 0 errors. House rules S1, S3 and S6 are kept, and U4 is an error. Standard 0.18 |
| Agent targets | `claude`, `codex` |
| License | MIT, on the plugin and every skill |
| Dash rule | No em-dashes or en-dashes anywhere. Enforced in CI and by a local PreToolUse hook |

Every skill carries a `HISTORY.md` and a usage README at `docs/skills/<name>/README.md`. Every usage README states the same version as its skill, and `scripts/version-parity-check.py` fails when one does not.

---

## Keeping this file accurate

Every value above should match `library.json`, `manifest.generated.json`, and the frontmatter of each `skills/*/SKILL.md`. This file is hand-maintained, not generated: `scripts/version-parity-check.py` gates the version claims here and in `README.md` against those sources, but it only reports drift, it does not write the correction. When a skill's version, argument hint, or dormancy flag changes, update this file by hand and re-run the gate.
