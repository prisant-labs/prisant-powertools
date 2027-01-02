# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

- **A wrap no longer reports a failed git command as an empty result.** When git was slow, `/plab-wrap-session` could say that the working tree was clean, that no file had changed, or that every skill had changed since the last release. Version 1.15.1 marks each fact it could not read as `BROKEN`, names the command and the reason, and tells the agent to run it again or to record the gap. A failed fetch is no longer labelled as current remote state, and a wrap in a linked worktree says when it could not find the main checkout's log folder.
- **Listing the files that git ignores has 40 seconds, not 20.** On a busy disk, a large `_local/` could take longer than the old limit, and the wrap then listed none of them without saying so.

## [0.20.0] - 2027-01-01

A minor release. The documentation map, the short file that tells the docs skills which files are documentation, moves to `docs/internal/docs-map.md`, and a mistake in it is now reported and not ignored. Your existing maps keep working where they are. Update if you use the docs skills, `/plab-ship` or `/plab-wrap-session`.

### Added

- **Mistakes in a documentation map are reported.** The map is not YAML, so a YAML list, quotes around a name, or `Human:` with a capital used to be ignored without a word, and the skills then checked the wrong pages. Now each mistake is named with its line and what to write. `/plab-docs-refresh` stops when it finds one. To check a map yourself, run `python <plugin folder>/lib/docs-map.py --check` in your repository.
- **A guide to the documentation map.** [How to write a documentation map](docs/documentation-map/README.md) shows how to write, check and move one. The [examples](docs/documentation-map/examples.md) have a map for five kinds of repository, and the [reference](docs/documentation-map/reference.md) has every rule.

### Changed

- **Patterns in a documentation map mean the same on every computer.** On Windows, `docs/*` also matched `Docs/`, and a backslash worked. Neither did on Linux, and now neither does anywhere.
- **The documentation map has a clearer home: `docs/internal/docs-map.md`.** The map is the short file that says which files are documentation, and for which reader. It was `.claude/plab-ship.local.md`, a name that looked private and belonged to one tool, in a folder that many repositories tell git to ignore. The three docs skills, `/plab-ship` and `/plab-wrap-session` read the new place first. **Your existing maps keep working**, because the old place is still read. `/plab-docs-plan` and `/plab-docs-refresh` now offer the new place, and tell you to commit the file.

### Fixed

- **`/plab-docs-refresh` 1.2.0 leaves alone a page that you have just left out.** After you correct the map during a run, the skill checks again, and it holds a correction to a page that the map now leaves out.
- **`/plab-ship` 1.4.0 no longer counts the map as a documentation page** when it checks a record.
- **`/plab-docs-plan` 1.1.0 never offers to save a map over one that is there,** and a gap keeps its id when an earlier plan named both places.

## [0.19.2] - 2026-12-27

A patch release. It fixes known gaps in the skills you use most. A wrap now starts only when you ask for one, and its instructions are short enough to survive a long session. Resuming works after a branch is merged and deleted, and `/plab-usage-audit` prices the current models. Update if you use any of these.

### Changed

- **A wrap starts only when you ask for one.** `/plab-wrap-session` 1.14.0 no longer starts because work looks finished, the task changes or the session is blocked. Say "wrap up" or type its name.
- **The wrap skill's instructions are half as long.** They went from 35,467 to 17,127 bytes, because Claude Code can drop what comes after about 20,000 in a long session, which is when a wrap runs. The detail moved to reference files, and the wrap works as before. A new CI check, `scripts/skill-size-check.py`, holds every skill under the limit.

### Fixed

- **`/plab-usage-audit` 1.1.2 prices the current models.** Opus 5.6, Opus 4.5, Sonnet 5.6, Fable 5.2 and Mythos 5.2 had no price, so their use added $0 to every figure. The cache-read price of Sonnet 5.5 goes from 0.20 to the published 0.10 dollars for a million tokens.
- **The plugin passes Claude Code's strict validator.** `CLAUDE.md` moved to `.claude/CLAUDE.md`, where Claude Code still loads it. The release guide now includes the validator and a price check.
- **Each core skill has at least three behaviour tests.** Four new cases check that a wrap does not start by itself, that "What's next?" gets a direct answer, and that `/plab-ship` starts when typed and never on a plain request to merge.
- **Resuming works after a branch is merged and deleted.** `/plab-continue-session` 1.8.1 now says the branch was merged and counts what landed on the default branch since the log. It used to report BROKEN, or, when an old local copy of the branch remained, to say that nothing was new. After a squash merge it still cannot tell, and says so.
- **A session that deleted a file can be wrapped.** The path check in `/plab-wrap-session` 1.13.1 skips the log's frontmatter, so the list of changed files no longer fails its own check.
- **Version tags without a `v` are read.** `/plab-wrap-session` 1.13.1 and `/plab-current-status` 1.1.2 see a tag such as `0.5.0` as the latest release.
- **A ship record may explain its undo point.** `/plab-ship` 1.3.1 accepts a note after the commit or tag.

### Removed

- **Long dashes are no longer checked in this repository or in session logs.** The rule was one person's preference, and enforcing it cost more than it was worth. The two checkers, `check-dashes.py` and the wrap skill's `dash-check.py`, are gone with their CI job, and so is the rule in `AGENTS.md`. `lib/docs-check.py` loses `dash-excluded`, which only watched the files that check skipped. Running the tests no longer needs `ripgrep`. `/plab-guide` still keeps long dashes out of the guides it writes.

## [0.19.1] - 2026-12-25

A patch release. The plugin no longer carries a quality tier, because agent-skills-toolkit, the tool that checks how it is built, is retiring its tiers. CI still checks every change. All 18 skills behave as they did in 0.19.0, so there is no hurry to update.

### Changed

- **The plugin no longer declares a quality tier.** `library.json` and `manifest.generated.json` lose their `tier` fields, and the Standard edition moves from 0.14 to 0.18. CI now checks with agent-skills-toolkit v1.24.0, instead of v1.16.2, and still runs its core rules. The new [`askit.config.json`](askit.config.json) keeps the house rules S1, S3 and S6, and keeps U4 (a skill's name equals its folder name) as an error. The skills behave the same, because no skill file changes.

## [0.19.0] - 2026-12-24

A minor release. `/plab-init-project` 1.4.0 is rebuilt: it asks its questions first, writes finished files, and shows every change to an existing file before making it. If an earlier version set up your repository, run it again with `--dry-run` to see what it would correct, because the old `CLAUDE.md` did not load `AGENTS.md`. One option and two project types are removed, as "Removed" says. `/plab-docs-refresh` 1.1.0 also finds a code block that never closes.

### Added

- **Three diagrams for the docs skills.** The [`/plab-docs-plan` guide](docs/skills/plab-docs-plan/README.md#how-to-use-the-three-docs-skills-together) shows how planning, writing and correcting documentation feed each other. The [`/plab-docs-write` reference](docs/skills/plab-docs-write/reference.md#a-run-from-start-to-finish) shows every way a run can end. The [documentation guide](references/documentation-guide.md#choose-the-type) shows how to choose a type of page.
- **A guide to building, testing and releasing the plugin.** [`docs/internal/build-test-release.md`](docs/internal/build-test-release.md) gives the steps in order, for someone changing this repository.
- **An explanation of the docs skills.** [How the docs skills work](docs/how-the-docs-skills-work.md) says what they count as good documentation, why they are built as they are, how they treat unusual pages and nested folders, and what they cannot promise.
- **Examples of good documentation.** The [examples page](docs/documentation-examples.md) shows one page of each type from this repository, says what to notice in it, and links a full sample of what each docs skill produces.
- **A guide to undoing a bad change.** [`docs/internal/undo-a-change.md`](docs/internal/undo-a-change.md) shows how to take a merged or released change back out, for someone changing this repository.
- **The documentation check finds a code block that never closes.** Such a block hides the text after it, and one had hidden the last section of a published page. `lib/docs-check.py` reports it as `fence-unclosed`, so `/plab-docs-refresh` lists it and `/plab-docs-write` refuses to commit a page that has one. A longer fence around a shorter one is still correct. In a skill's own files, which nest blocks on purpose, the finding is only `unverified`.

### Changed

- **`/plab-init-project` 1.4.0 writes finished files and never surprises the repository.** It asks its questions first, so nothing is left to fill in, and it shows every change to an existing file before making it. `CLAUDE.md` now loads `AGENTS.md`, which it did not do before. The report says what was added, what was already fine, what needs a look and what was left out. There are eight project types, named for what a project is for, and the language is detected. It asks who holds the copyright and remembers the answer on your computer. `--dry-run` writes nothing at all.

### Removed

- **`/plab-init-project` no longer walks you through the new files, and the Python and Node project types are gone.** The questions come first now, and the language is detected. The option that skipped the walk is gone too. For starter code, use `uv init` or `npm init` and then run the skill.

### Fixed

- **The guides answer more of a newcomer's questions.** Five readers who had never seen the project read the guide, reference and examples of every skill, and their findings are corrected. Every guide now says how to get the plugin. The README says where the plugin's folder is, which the commands you run by hand need. Pages that contradicted each other now agree, and one examples page no longer shows its last section as program output.
- **The README describes the docs skills throughout.** Its opening paragraph left them out, its folder map said that each skill has one guide when it has three pages, and it said that older guides were still waiting to be converted.
- **Release notes keep their links and their placeholders.** `scripts/release-notes-from-changelog.py` copied relative links as they were, and GitHub does not resolve them on a Release page, so the notes for v0.14.0, v0.15.0, v0.16.0 and v0.17.0 were published with dead links. Each one now points at the file in that version's tag, so this file can use ordinary relative links. The script also removed the backticks around code and left the contents unprotected, so `docs/skills/<name>/` lost its placeholder and `pre-merge/*` lost its asterisk. Both now read as written. The twelve published Releases with either fault have been corrected.

## [0.18.0] - 2026-12-16

A minor release. Three new skills look after a repository's documentation: `/plab-docs-plan` finds what is missing, `/plab-docs-write` writes a page and tries its commands, and `/plab-docs-refresh` finds and corrects what is no longer true. Every skill now has a guide, a reference and worked examples. `/plab-ship` 1.3.0 also fixes two cases in which its screen missed a credential, so update if you use it. One thing is removed: `/plab-guide` 2.3.0 no longer renders PDFs with Microsoft Edge, and needs Chrome or Chromium.

### Added

- **`/plab-docs-refresh` finds documentation that is no longer true.** A script checks every documentation page, and a Sonnet model reads the pages changed since the last release. It corrects what the script can prove, in one commit on your branch, and asks you about the rest with a proposed line. It drafts a changelog line for each correction. Run it by name. Its [guide](https://github.com/prisant-labs/prisant-powertools/blob/v0.18.0/docs/skills/plab-docs-refresh/README.md) comes with a [reference](https://github.com/prisant-labs/prisant-powertools/blob/v0.18.0/docs/skills/plab-docs-refresh/reference.md) and [real runs](https://github.com/prisant-labs/prisant-powertools/blob/v0.18.0/docs/skills/plab-docs-refresh/examples.md).
- **`/plab-docs-plan` finds what documentation is missing.** It grades a repository against twelve questions, three kinds of reader by four depths, checks that every skill and command has a page, and tests whether an agent finds its way from `AGENTS.md` alone. It writes one ranked list of pages to write, each with its reason and an id that stays the same from one plan to the next. It changes no documentation. Run it by name. Its [guide](https://github.com/prisant-labs/prisant-powertools/blob/v0.18.0/docs/skills/plab-docs-plan/README.md) comes with a [reference](https://github.com/prisant-labs/prisant-powertools/blob/v0.18.0/docs/skills/plab-docs-plan/reference.md) and [real runs](https://github.com/prisant-labs/prisant-powertools/blob/v0.18.0/docs/skills/plab-docs-plan/examples.md).
- **`/plab-docs-write` writes documentation that has been tried.** Give it a gap from a plan, or say which page you want. It runs every command the page shows in a throwaway copy, away from your settings and sign-ins, and puts the real output on the page, has an agent that has never seen the project follow the page, links the page where readers look, and commits it on your branch. It holds back a page with a credential, an email address or a home folder in it, and it never pushes. Run it by name. Its [guide](https://github.com/prisant-labs/prisant-powertools/blob/v0.18.0/docs/skills/plab-docs-write/README.md) comes with a [reference](https://github.com/prisant-labs/prisant-powertools/blob/v0.18.0/docs/skills/plab-docs-write/reference.md), [real runs](https://github.com/prisant-labs/prisant-powertools/blob/v0.18.0/docs/skills/plab-docs-write/examples.md), and an explanation of [the newcomer agent](https://github.com/prisant-labs/prisant-powertools/blob/v0.18.0/docs/skills/plab-docs-write/cold-reader.md).
- **A tutorial for the three docs skills.** [Document your first repository](https://github.com/prisant-labs/prisant-powertools/blob/v0.18.0/docs/tutorials/document-a-repository.md) takes you from an undocumented sample project to a tested README, and corrects it after the project changes.
- **A guide to writing documentation.** [`references/documentation-guide.md`](https://github.com/prisant-labs/prisant-powertools/blob/v0.18.0/references/documentation-guide.md) explains the eight types of documentation page, how to choose between them, how to structure each one, and what makes one good. [`references/documentation-templates.md`](https://github.com/prisant-labs/prisant-powertools/blob/v0.18.0/references/documentation-templates.md) has a starting outline for each type. The docs skills write and judge pages by them.
- **A script that finds documentation that is no longer true.** `python lib/docs-check.py` reads every documentation file and reports dead paths, unknown flags and skill names, stale skill counts, citations of ignored files, stale version claims, and agent documents over their size limit. It uses no model and changes nothing. CI runs it on every pull request and blocks only when `AGENTS.md` or `CLAUDE.md` is over the limit in `.github/docs-budgets.json`.
- **The documentation guide shows its best examples.** Each of the eight page types in [`references/documentation-guide.md`](https://github.com/prisant-labs/prisant-powertools/blob/v0.18.0/references/documentation-guide.md) now links to this repository's best page of that type, and says what to notice in it.

### Changed

- **Every skill has a guide, a reference and worked examples.** Each of the eighteen skills has its own folder under `docs/skills/` with three pages: how to use it, every option and file, and real runs with their real output, including runs that were refused or failed.
- **`/plab-ship` 1.3.0 and `/plab-wrap-session` 1.13.0 run the documentation check.** In a repository with a documentation map (`.claude/plab-ship.local.md`), each runs `lib/docs-check.py` and acts on findings in the documents you changed. The check only reads. `/plab-audit` 1.1.2 uses the same script for its documentation lens.
- **`/plab-ship` 1.3.0 no longer counts planning files as documentation.** In a repository with no `.claude/plab-ship.local.md`, specs, plans, release plans and idea notes under `docs/internal/` are left out of its documentation map, because they record what was intended and are supposed to age. The map's rules moved to `lib/docs-map.py`, so the documentation check reads the same ones.
- **`/plab-guide` 2.3.0 no longer renders PDFs with installed Microsoft Edge.** `render-pdf.sh` and `check-toolchain.sh` now look for Google Chrome or Chromium only, and the "no browser found" message names only those two. On Windows, installed Edge can sign a fresh headless profile in to the Windows user's Microsoft account and sync their browser data into it, so the scripts avoid it. The fixture test now fails if an Edge binary reappears in either script's browser list, and the skill's docs list Chrome and Chromium only.

### Fixed

- **`/plab-ship` 1.3.0 no longer misses credentials in two places.** Its screen stopped reading a file after an added line that starts with `++ `, and it skipped files with an accented letter in their name. Both are read now. The screen also knows five more shapes: GitLab, Stripe and npm tokens, AWS secret keys, and bearer tokens. A branch that an earlier version passed may be worth screening again.
- **`derive-ship-facts.py` accepts a relative folder.** `--repo demo` stopped with "not a git repository", because the folder was applied twice. A folder that does not exist is now named as such.
- **Several skill guides no longer show invented output.** The examples for `/plab-release-plan`, `/plab-init-project`, `/plab-ai-review` and `/plab-strategy-brief` were written by hand, and some of their counts and file names were wrong. They now come from real runs.

## [0.17.0] - 2026-12-12

A minor release. `/plab-ship` 1.2.0 can now release through a repository that releases on merge: where `RELEASING.md` and `.github/release-on-merge.json` both exist, it decides per branch whether to bump the version and leaves the tag and the GitHub Release to the workflow. This repository has not opted in yet, so `/plab-ship --release` works here exactly as before. The release decision itself is now a tested script, `scripts/release-on-merge.py`, which the planned release workflow will call. Existing use keeps working; no skill other than `plab-ship` changed.

### Fixed

- **Two documents no longer describe a carry-forward rule the maintainer replaced.** `AGENTS.md` said a concurrent session's log is "named but never inherited", and the W-07 (session-aware logs) plan told its live check to expect the same. The rule decided on 2026-11-10 as W-07's D7 carries from the newest log overall, even a concurrent one, and only stops that log being archived or consumed. A check of a real overlap on 2026-12-12 found the released code following the decided rule, so only the wording changed.

### Added

- **The release decision, as a tested script.** `python3 scripts/release-on-merge.py decide` works out what the planned release workflow should do after a merge to `main`: create the tag and the GitHub Release together, create only the Release for a tag that already exists, or do nothing because the version is already released. It reads the tag with git and the Release with `gh`, and it stops with an error rather than guessing when `gh` fails or a Release exists without its tag. `python3 scripts/release-on-merge.py workflow-check` reads that workflow and fails it when it could publish before the tests pass, publish from two jobs or without the CHANGELOG notes, ask the marketplace to repin without a Release, use an action from outside GitHub's own `actions` organization, or let two runs race. A new Gate step runs the script's self-test on every pull request. A repository without `RELEASING.md` and `.github/release-on-merge.json`, which includes this one for now, gets `action=none`. This is the fourth phase of [the RL-01 plan](docs/internal/release-plans/_unassigned/RL-01_release-on-merge/implementation-plan.md); the workflow itself arrives in the opt-in phase.

### Changed

- The pass/fail tests of the three draft docs-skill specs now close five gaps a Codex review found, so a future docs skill cannot pass its own tests while doing the wrong thing. A command example must show its exit status and expected result (DS-02, docs write). The fresh reader also follows the quick start (DS-02). A gap request names the plan file it came from and re-checks the gap's evidence (DS-02). A cell counts as present only with proof, never for an empty file or folder (DS-01, docs plan). The refresh ignores made-up examples and dated history (DS-03, docs refresh). The old text and the reason are in each spec's revision history, and no spec decision was answered.
- **`/plab-ship` can release through a repository that releases on merge.** In a repository that carries both `RELEASING.md` and `.github/release-on-merge.json`, the skill needs no `--release` flag. It decides for each branch whether to bump the version, by a stated rule: bump for a change to what users run, not for internal material only. It carries the bump, the CHANGELOG section and the filled `HISTORY.md` cells in the branch's own pull request, and pushes no tag, because the repository's release workflow tags and publishes after the merge. A bump it holds back is named in its report, and its run record accepts `release: on merge`. In every other repository it behaves as before. `AGENTS.md`'s rule that CI never tags now names the one workflow that does. `plab-ship` 1.2.0, the fifth phase of [the RL-01 plan](docs/internal/release-plans/_unassigned/RL-01_release-on-merge/implementation-plan.md).

## [0.16.0] - 2026-12-04

A minor release. In the Claude desktop app, a session started with `/plab-continue-session` now titles itself from the work it takes up, instead of every resume sharing a title taken from the skill command. A session log written after a resume records whether the plan it resumed was followed, and the session-log fields are listed in one place that CI holds every other copy to. Existing use keeps working.

### Added

- **`plab-continue-session` 1.8.0: a resumed session gets a title that names its work.** The Claude desktop app titles a session from its first prompt, and for a resume that prompt is only the skill command, so resumed sessions piled up under names like "Prisant Powertools next steps". Once you answer whether to resume, the model now derives a short title from the next action, or from the work you named instead, and sets it on the session. It never asks you for a title. The terminal and Codex have no tool for this, so there the step is skipped silently.
- **`plab-wrap-session` 1.12.0: a resumed session's log records whether the plan it resumed survived.** After `/plab-continue-session`, the wrap writes `resumed-from-outcome` beside `resumed-from`: `fulfilled` when the resumed log's next action was done, `superseded` when circumstances changed and it was rightly dropped, or `ignored` when the session went its own way. A run of `ignored` is the signal that the handoffs are not being used. A session with no resume writes neither field, and the Log Self-Check fails a log that carries one without the other. Nothing else reads the field; it is one line per log. Specified as C-04 (consumption disposition).

### Fixed

- **`plab-wrap-session` 1.12.0: a wrap that follows the template now passes its own self-check.** The template's frontmatter blocks lacked `commit-range` and `latest-tag`, two fields the Log Self-Check requires.
- **Six settled decisions no longer read as open.** [W-02 (derived log facts)](docs/internal/release-plans/_unassigned/W-02_derived-log-facts/spec.md) D6 to D9 shipped exactly as recommended and are now recorded as Decided, each naming the function in `derive-log-facts.py` that implements it. [Release plan 04](docs/internal/release-plans/plan_04_gates-that-cannot-fail-open/plan.md) D3 (SARIF upload) and [D-11 (three-state gate canaries)](docs/internal/release-plans/plan_04_gates-that-cannot-fail-open/D-11_three-state-gate-canaries/spec.md) D1 had a settled table row under a heading and block that still said Open. The backlog sweep counted all six as waiting on the maintainer.

### Changed

- **`plab-wrap-session` 1.12.0 and `plab-continue-session` 1.7.1: the session-log fields are listed in one place.** `plab-wrap-session`'s `references/frontmatter-schema.md` is the one list of fields, and a test in CI fails when the template, either skill's instructions, `check-log.py`, or the scripts continue reads logs with disagree with it. The copies had drifted: the template lacked two required fields, the wrap README's table lacked seven, and continue's own list lacked three. The READMEs no longer carry their own field tables or field counts. Specified as D-10 (log-format contract).
- **The draft documentation-skill specs now carry an adversarial review and the decisions it raised.** Codex reviewed [DS-01 (docs plan)](docs/internal/release-plans/_unassigned/DS-01_docs-plan/spec.md), [DS-02 (docs write)](docs/internal/release-plans/_unassigned/DS-02_docs-write/spec.md) and [DS-03 (docs refresh)](docs/internal/release-plans/_unassigned/DS-03_docs-refresh/spec.md) on 2026-11-25, and [the review record](docs/internal/ideas/2026-11-25_docs-skills-codex-review.md) gives each of its nine findings a verdict, the evidence checked and where it lands. DS-01 gains D5 (what its first run's "releases folder" check means), DS-02 gains D3 (how a request that needs a second page is handled), and DS-03's default-scope recommendation moves from "since the last tag" to "script checks everywhere, the model judge since the last tag", because the first option missed the `AGENTS.md` skill count. Each contested decision says so in its own block. No acceptance criterion changed: the accepted fixes wait for the maintainer's ruling. [The approach note](docs/internal/ideas/2026-11-24_docs-skills-approach.md)'s table, which mapped a reply on the 2026-11-22 decision page to an option, is corrected: a reply now approves only what it names, so no earlier reply approves the refresh mode. Nothing is built.

## [0.15.1] - 2026-11-25

A patch release that changes no skill. The plugin listings in Claude Code and Codex now end their description with the date the current version was released, because neither has a field for one. Existing use keeps working.

### Added

- **The plugin listings now show the release date.** Neither Claude Code nor Codex has a field for a release date, so each description the listings display now ends with `Released YYYY-MM-DD.`, the date of the current version's CHANGELOG section. The line is in the plugin's description, which Claude Code shows, and in the Codex long description, which the Codex plugin page shows. The Codex page shows it once `codex plugin marketplace upgrade prisant-labs` installs this version, because Codex reads the copy at the release tag; Claude Code shows it once `claude plugin marketplace update prisant-labs` reads the marketplace entry, which carries the same line. `scripts/version-parity-check.py` gains location L8, which fails when a listing's date disagrees with the CHANGELOG date for `library.json`'s version, including a generated manifest that was not regenerated, and exits 2 when a listing carries the line zero or two times. A release therefore restamps the line in `library.json` and regenerates the manifests in the same pull request.

## [0.15.0] - 2026-11-25

A minor release that changes no skill. The Codex plugin page now shows a website, a developer, descriptions and suggested prompts. One command runs every repository check, the version check can read the files a release must update, and new pull request checks guard a release, though this repository has not yet opted in to them. Draft specifications and a plan for releasing on merge and for documentation skills are added. Existing use keeps working.

### Added

- **The Codex plugin page now shows a website, a developer, descriptions and suggested prompts.** Codex builds that page from the `interface` block of `.codex-plugin/plugin.json`, which carried only a display name and a category, so its Website row read "Unavailable". `library.json` now carries a `codex.interface` object with the website (this repository), the developer (Prisant Labs), a short and a long description, the capabilities `Interactive`, `Read` and `Write`, and three suggested prompts, and the generator copies it into the Codex manifest. The Codex category moves from `Engineering`, which 1 of 187 Codex plugins uses, to `Developer Tools`. The author in both manifests gains a link to the Prisant Labs organization, and the plugin description now names the org profile README skill, which the marketplace entry already did. To see it, run `codex plugin marketplace upgrade prisant-labs` after this release and open the plugin's page in Codex: the Website row links to this repository. Regenerating needs the generator change in product-on-purpose/agent-skills-toolkit#406, which adds `codex.interface`; an older generator stops with a refusal naming each `interface.` field it would drop, and changes no file.

- **A draft specification for releasing on merge, and the decision record behind it.** [RL-01 (release on merge)](docs/internal/release-plans/_unassigned/RL-01_release-on-merge/spec.md) sets out seventeen acceptance criteria for a pipeline in which `/plab-ship` stays the one command and scripts do the tag, the GitHub Release and the marketplace repin request. [ADR-3 (release on merge)](docs/internal/decisions/0003-release-on-merge.md) records why that pipeline was chosen over releasing by hand, letting `/plab-ship` perform every step, or a release bot. Nothing changes for users yet: releases stay manual until the pipeline is built.
- **An implementation plan for releasing on merge.** [The RL-01 plan](docs/internal/release-plans/_unassigned/RL-01_release-on-merge/implementation-plan.md) builds the pipeline in eight phases: one test command, the version checks, the pull request checks, the release decision as a tested script, the `/plab-ship` changes, one last release by hand, the switch-on, and a first release through the pipeline. The last three wait on steps only the maintainer can take.
- **One command runs every repository check.** `python3 scripts/run-tests.py` runs the same checks as the Gate workflow's dash and document jobs, one line of PASS or FAIL each, and does not stop at the first failure. A new gate step, `run-tests.py --check-gate`, fails a pull request that adds a check to the workflow without adding it to the script, or the reverse. This is the first phase of [the RL-01 plan](docs/internal/release-plans/_unassigned/RL-01_release-on-merge/implementation-plan.md): the release workflow will rerun this command before it tags, so it can never test less than the pull request did.
- **The version check can read the files a release must update.** `scripts/version-parity-check.py` gains a sixth location, L7. When a repository carries `RELEASING.md` and `.github/release-on-merge.json`, the check reads every file that configuration lists as a version surface and fails, naming the file, when one disagrees with `library.json`. It fails with an error rather than passing when a listed file is missing, a key is absent, or a pattern finds no version or finds two. This repository has neither file yet, so the check behaves as before. This is the second phase of [the RL-01 plan](docs/internal/release-plans/_unassigned/RL-01_release-on-merge/implementation-plan.md).
- **Pull request checks for a release.** `python3 scripts/release-check.py` fails a pull request that raises the version in the wrong size for the changes since the last tag, that has no CHANGELOG section for the new version, that leaves a skill history row reading `Unreleased`, or that changes a skill's description or text without a `Behaviour evals: N/M passed` line in its body. It also fails a configuration file that lacks the version files, the test command or the plugin setting. A new step in the Gate workflow runs it on every pull request, and the Gate now reruns when a pull request's title or body is edited. In a repository without `RELEASING.md` and `.github/release-on-merge.json`, which includes this one for now, it prints `NOT OPTED IN` and passes. This is the third phase of [the RL-01 plan](docs/internal/release-plans/_unassigned/RL-01_release-on-merge/implementation-plan.md).
- **Draft specifications for documentation skills.** Three specs define the planned docs modes: [DS-01 (docs plan)](docs/internal/release-plans/_unassigned/DS-01_docs-plan/spec.md) maps a repository's documentation gaps against `plab-ship`'s twelve-cell standard and the Diátaxis kinds, [DS-02 (docs write)](docs/internal/release-plans/_unassigned/DS-02_docs-write/spec.md) writes or expands one page of one kind, and [DS-03 (docs refresh)](docs/internal/release-plans/_unassigned/DS-03_docs-refresh/spec.md) finds documentation that is no longer true. [The approach note](docs/internal/ideas/2026-11-24_docs-skills-approach.md) records the research, the order of work and every open question. Nothing is built, and how the modes are packaged is still an open decision. The release index gains the `DS` series.

## [0.14.1] - 2026-11-17

A patch release. `/plab-ship` no longer stops a merge because the branch edited a document that also holds an open decision. It stops only when the branch changes that decision's own entry. Existing use keeps working.

### Fixed

- **`plab-ship` 1.1.0: an open decision blocks a merge only when the branch changes that decision.** Before, any edit to the document holding an open decision stopped the merge, so updating a count in a project plan blocked a branch that passed every check. The facts now report, for each branch and pull request, which open decisions sit in a changed document and whether the change touched each one's own entry. Only a touched decision blocks, and the agent still reads the changed lines once before merging past an untouched one.

## [0.14.0] - 2026-11-12

A minor release. The session pair now knows which session wrote each log: a log records its session's id and start, carries waiting items from the log you resumed, names logs another session wrote in parallel, and saves to the main checkout from a worktree. When several sessions left handoffs, `/plab-continue-session` asks which to resume. Every wrap ends with a summary in the conversation. `plab-org-profile-readme` ships for the first time, and several readers stop mistaking the merge check's backup tags for releases. Existing logs and existing use keep working.

### Changed

- **The README lists skills as "name - what it does", grouped by stage.** The three-column table wrapped every skill name and description into narrow, ragged columns. Each skill is now one line, under six stage headings from Sessions to Weekly review, and a hand marks the eight manual-only skills. The page also gains a table of contents, badges, a quick start with a first run, and a project status section. The README no longer states per-skill versions; [`docs/status-skills.md`](docs/status-skills.md) carries them, so a version-only release no longer touches the README. `scripts/version-parity-check.py` stops reading the README (location L1 is retired), and a new self-test case proves it stays unread.

### Added

- **`plab-wrap-session` 1.11.0: the wrap tells you what happened and what is next.** Before, a wrap could end on the log's path or on a hygiene question, and you had to open the log to learn what the session did. Every wrap now closes with a short summary in the conversation: what was accomplished, the next steps in priority order with the ones waiting on you marked, how many items wait on you, and where the log is. The summary is copied from the log, so the two always agree. Any hygiene questions follow it in the same message.
- **`plab-continue-session` 1.7.0: it asks when more than one session is waiting.** If sessions ran in parallel and each left a handoff nobody has picked up in the last 7 days, `/plab-continue-session` lists them, with branch, how long each session ran and how many items wait on you, and asks which to resume. With one waiting session it resumes exactly as before.
- **`plab-wrap-session` 1.10.0: a log knows which session wrote it.** Each log records its session id, when the session started, and which earlier log it carried your waiting items from. A log another session wrote while this one ran is named in the Summary and never proposed for archiving. The file name still carries the wrap time, so a session left idle for days still sorts as the newest handoff.
- **`plab-org-profile-readme` 1.1.0, a new manual-only skill.** Its 1.0.0 was never released, so 1.1.0 is the first version you can install. `/plab-org-profile-readme <org>` keeps a GitHub organization's profile page to a standard and true to its public repositories. `--setup` picks one of three built-in standards, Catalog, Compact or Showcase, with seven options such as badges and recent releases, or adopts the page you already have as the standard. Each later run updates the page from what changed in the repositories, or from an instruction you quote, checks it with a fourteen-rule checker, and opens or updates one pull request. A pull request still waiting from an earlier run is updated in place, so the page never stalls behind it. Private repositories never appear: the facts carry only a digest of each private name, and the checker rejects any page, pull request body or standard that names one. A repository you do not want shown, such as a scratch repository, can be ignored: each run asks whether to add or ignore a repository new to the page, and an instruction such as "ignore scratch-repo" records it, with its reason, in the standard. The skill never merges.

### Fixed

- **`plab-wrap-session` 1.11.1: a log stamped with its session's start time fails the self-check.** A wrap that copied the session's start into the log's date and file name made the log sort before the log it carried from, so continue offered the older handoff as a separate session. `check-log.py` now requires the date to be later than the session start and the file name to be no older than the log it carried from; each rule is skipped when the log has no session start or no carried-from log. The wrap's guide says how to repair a log the check reports.
- **`plab-wrap-session` 1.10.0 and `plab-continue-session` 1.7.0: worktree sessions share one log store.** A wrap in a linked git worktree wrote its log into the worktree's own `_local/`, which the next resume never read and which vanished with the worktree. Both skills now use the main checkout's store.
- **`plab-usage-audit` 1.1.1: the reconciliation can now fail.** It re-ran the row the same run had just appended, so it always agreed. It now tests the row an earlier audit wrote, at that row's own cutoff, including a row from before schema 2 read through the mapping file.
- **`plab-usage-audit` 1.1.1: a like-for-like prior figure.** The focus week stops at the cutoff and the prior week ran through its whole last day, which read as a false fall. `prior_same_cutoff` holds the prior week stopped at the same local time, and the usage brief compares against it.
- **`plab-usage-audit` 1.1.1: no live bundle could pass rule R8.** Its pattern matched the end of every `https://`. A URL now passes, and `scrub.py` removes every plain drive letter R8 would flag, with one shared pattern.
- **`plab-usage-audit` and `plab-project-pulse` 1.1.1: `pre-merge/*` backup tags no longer count as releases.** They are counted apart in `pre_merge_tags_in_window`.
- **The skill drift gate diffs against the last release again.** `scripts/skill-drift-check.py` took the nearest tag, which is almost always one of the merge check's `pre-merge/*` backup tags, so it compared HEAD with itself and passed without checking anything. It now takes the nearest tag shaped like `v1.2.3`, which also skips a floating `v1`, and a repository whose only tag is a backup is reported as broken.
- **`plab-wrap-session` 1.9.1: fewer false alarms from the path-citation gate.** The log self-check flagged home paths, site routes, git ranges, backup tags such as `pre-merge/2026-11-04-release-3.12.0.0`, and commands in backticks as missing files, which made six wraps reword correct logs. Those shapes are now excluded, and the path inside a backticked command is checked on its own, including a command with arguments, which was never checked before.
- **`plab-wrap-session` 1.9.1: the session log's latest tag is the last release.** `derive-log-facts.py` took the nearest tag, which is almost always one of the merge check's `pre-merge/*` backup tags, so a log's `latest-tag` named a backup and the hygiene sweep's documentation-drift check missed skills changed since the release without a version bump. It now takes the nearest tag shaped like `v1.2.3`, the same rule as the skill drift gate, and the sweep's recipe does the same.
- **`plab-current-status` 1.1.1: the snapshot's latest tag is the last release.** `derive-status-facts.py` took the nearest tag, which is almost always one of the merge check's `pre-merge/*` backup tags, so a snapshot named a backup as the newest tag, counted commits since it, and, with no earlier snapshot, started its accomplishments window at its date. It now takes the nearest tag shaped like `v1.2.3`, the same rule as the skill drift gate and `plab-wrap-session`.
- **`plab-project-pulse` 1.1.1: `--spend` now works.** It joins `plab-usage-audit`'s `projects.json` onto the repositories by path, and names spend that matches no repository in `gaps`.

## [0.13.0] - 2026-11-06

A minor release that adds one skill, `plab-ship`, and changes no existing skill. It replaces the close-out prompt with a manual-only command that documents, verifies, screens and merges finished branches in one pass. Until your merge rule says `--release` answers the merge check's `release` ask, `--release` stops at that ask and names it, so nothing publishes by accident.

### Added

- **`plab-ship` 1.0.0, a new manual-only skill.** `/plab-ship` carries finished branches over the line in one pass and stops. It documents each branch against a twelve-cell standard (human, technical and agentic docs, at four depths), runs a Sonnet cold reader on a feature or behaviour change, verifies the branch, screens it for tracked `_local/` files and credential shapes before the merge, and merges only on `VERDICT: merge` from your merge check. `--release` approves one release for that run; it takes no number, and the model decides patch, minor or major from what the changes do. Each run writes a record to `_local/_shipped/`, and its closing report opens in plain English, explaining everything the session accomplished and the ship delivered as end-user value and technical value, then lists the documents updated per layer. `ship-check.py` compares that list with the real commits, so the report cannot overclaim. The skill does not merge when your merge rule or its check is missing.

## [0.12.0] - 2026-11-03

A minor release that builds six decided items across five skills. The wrap now writes its log before it asks any hygiene question, and a resume no longer reports a pull request merged during the wrap as new work. The usage audit dates its recommendation ids, the project pulse ranks work by readiness for a long autonomous run, and the current-status snapshot reports each open pull request's CI state.

### Changed

- **`plab-wrap-session` writes the log before it asks any hygiene question.** It then asks every proposal in one numbered batch, answered in one line such as `H1 y, H2 n`, amends the log with the answers, and checks it again. A terminal closed while a question is open now still leaves a complete log. Pruning remote-tracking refs whose branch is gone from origin, deleting a merged branch whose upstream is gone, pruning stale worktree records, and filing old logs run without asking and are recorded in the log, with each pruned ref's SHA so it can be restored. Parked items are now carried from one log to the next, as Waiting on You items already were. Specified as W-05 (wrap hygiene order). `plab-wrap-session` 1.9.0.
- **`plab-usage-audit` recommendation ids carry the audit's date.** An id now reads like `2026-11-03 R2` in place of a rotating letter that repeated across audits. The bundle checker requires the new form, and an id from an older audit is cited as its bundle's date plus its letter, such as `2026-10-09 X3`. Decided as UA-01 D1 (recommendation id scheme). `plab-usage-audit` 1.1.0.

### Added

- **`plab-current-status` reports each open pull request's CI state.** The facts script asks GitHub for the check results in the call it already makes, and reduces them to passing, failing, pending or none, naming any failing check, so a snapshot can rank a failing pull request as work. The CS-01 spec also records that the decisions sweep never reads an unmerged branch. Both were decided in the 2026-11-01 walk. `plab-current-status` 1.1.0.
- **`plab-project-pulse --week` ranks work by readiness for a long autonomous run.** A script scores three of seven criteria from git and the file system, and one Sonnet judge scores the other four, so the weekly run costs one more agent within the existing cap of ten. The dashboard and readout show the ranking, and the checker validates it as rule R11. The owner had ranked readiness by hand twice. Decided as PP-01 D2 (readiness ranking in v1). `plab-project-pulse` 1.1.0.

### Fixed

- **A pull request merged during a wrap no longer reads as new work at the next resume.** `plab-continue-session`'s reconciliation counted commits since the log by date, because it read only a `commit-sha` field that no wrap writes, and a log's date is taken when the wrap starts. It now anchors on the end SHA of the log's `commit-range`, which every log from `plab-wrap-session` 1.8.0 onward carries. Its detail line also stops calling remote commits "not yet reflected" when the local branch already has them. Specified as C-02 OQ7 (`reconcile.py` ignores `commit-range`). `plab-continue-session` 1.6.2.

## [0.11.1] - 2026-11-01

A patch release of fixes in four skills. The session pair lists the newest tags correctly again, two tests stop depending on the machine and the date they run on, and `plab-release-plan` names its final status with the word the schema accepts. CI now also runs four test suites it skipped. Nothing from the 2026-11-01 decision walk's feature decisions ships here; those builds follow in their own pull requests.

### Changed

- **CI now runs the session pair's four test suites.** `test-check-log.py`, `test-derive-log-facts.py` and `test-organize-logs.py` for `plab-wrap-session`, and `test-reconcile.py` for `plab-continue-session`, existed and passed locally but were never named in `.github/workflows/gate.yml`, which globs nothing. That gap is how the tag-sort defect below shipped past a green CI. They run in the Document lifecycle job, because branch protection requires that job by name. The first CI run found one defect: `test-derive-log-facts.py` amended a commit without `--no-edit`, so it failed on a runner with no editor. That fix is part of `plab-wrap-session` 1.8.2, and no skill's behaviour changed.

### Fixed

- **Session tooling listed the wrong "recent" tags from v0.10.0 onward.** `plab-wrap-session`'s hygiene sweep and `plab-continue-session`'s reconciliation both took the last five lines of a plain `git tag -l`, which sorts tag names as text, so `v0.10.0` sorted before `v0.7.0`. At tag v0.11.0 both reported v0.7.0 to v0.9.0 as the newest tags. Both scripts and the documented Check 1 command now use `git tag -l --sort=v:refname`, and each skill's fixture suite carries a case that fails on the old command. `plab-wrap-session` 1.8.2 and `plab-continue-session` 1.6.1.
- **A `plab-project-pulse` test began failing on 2026-10-31 and blocked CI on every pull request.** Its AC-15 fixture wrote files at the real time of the run, outside the test's fixed window, so the unprotected-work check found nothing and the session-log exclusion check passed without testing anything. The fixture now pins the files' modification times inside the window, and a canary proves the exclusion check can fail. No change to the skill's behaviour. `plab-project-pulse` 1.0.1.
- **`plab-release-plan` named a release plan's final status `released`, which CI rejects.** The schema and `doc-lifecycle-check.py` call that status `complete`, so a maintainer who followed the skill would have failed the frontmatter check. The skill's `SKILL.md`, `references/frontmatter-schema.md` and `references/plan-template.md` now say `complete` in all seven places. `plab-release-plan` 1.6.2.

## [0.11.0] - 2026-10-30

Two new manual-only skills, `plab-usage-audit` and `plab-project-pulse`, and fixes for the defects the 2026-08-29 audit found in `plab-guide`, `plab-init-project` and `plab-spec`. It ships as a MINOR release because it adds two skills. The six manual-only skills are now manual-only in Codex as well as in Claude Code.

**Shipped before their first live runs.** Both new skills are fully tested against fixtures and CI, and their specs stay `committed` rather than `fulfilled`: UA-01 (usage audit skill) still needs its first live weekly run (AC-24), and PP-01 (project pulse skill) still needs a live `--week` run (AC-16, AC-19 and AC-26). Both are manual-only, so an untried skill cannot run unless you invoke it. Their eleven design decisions run on working defaults that are not yet ratified.

### Added

- **`plab-usage-audit` 1.0.0, a new manual-only skill.** It runs the owner's weekly audit of their own Claude Code usage and writes a dated, scrubbed bundle: spend by lane and by the model that actually ran, routing against the owner's rules, a reconciliation of last week, a scorecard of past recommendations, configuration drift, lessons from session logs, and ranked recommendations. A fixture-proven collector flags a model family whose newest model never ran; a facts script reads credential files for key names and dates only; every agent names a model and may not open a credential file; a verifier checks every number and every claimed approval before the bundle is done. A self-testing bundle checker gates the output, and CI runs its self-test. Specified by UA-01 (usage audit skill), whose six design decisions are built on working defaults and await ratification.
- **`plab-project-pulse` 1.0.0, a new manual-only skill.** It rolls every repository under the configured roots into one private weekly pulse: what shipped, what is next, and what waits on the owner, ranked with the age of each waiting item. One script gathers every deterministic fact, reads fresh `plab-current-status` snapshots instead of scouting, and carries dormant repositories forward; a self-testing checker validates `pulse.json`, the coverage statement and the dashboard's card count, and CI runs its self-test. Specified by PP-01 (project pulse skill), whose five design decisions are built on working defaults and await ratification.

### Fixed

- **The six manual-only skills are now manual-only in Codex too.** `disable-model-invocation: true` is a Claude Code field that Codex ignores, so in Codex `plab-init-project`, `plab-audit`, `plab-release-plan`, `plab-current-status`, `plab-usage-audit` and `plab-project-pulse` could fire on their own. Each now carries `agents/openai.yaml` with `policy.allow_implicit_invocation: false`, which hides it from the Codex model and keeps it callable by name. A new CI gate, `scripts/codex-invocation-check.py`, fails when a skill carries either flag without the other. `plab-audit` 1.1.1, `plab-release-plan` 1.6.1 and `plab-current-status` 1.0.1; the other three fold the change into their unreleased versions.
- **`plab-guide` 2.2.3 fixes five defects from the 2026-08-29 audit, and a sixth that its own CI found.** `render-pdf.sh` could report success when the browser wrote no PDF; it now exits 5 unless a fresh PDF exists. `regression-test.sh` printed PASS for a page count it never checked, and exited 0 when no bundle was found; both now count as skips, and a run that verifies nothing exits 2. `validate-manifest.py` rejected `low-confidence draft`, the value the skill tells the agent to write for a guide with no sources. `SKILL.md` claimed four templates where three ship, and required a `CREATION_NOTES.md` that does not ship. A new `.gitattributes` keeps shell scripts LF on Windows checkouts, and the skill's scripts are now executable in git, which they never were, so on Linux and macOS the regression test could not run the renderer at all. A new fixture test covers the scripts, and CI runs it.
- **`plab-init-project` 1.3.1 removes two contradictions from the 2026-08-29 audit.** The argument hint advertised `--agents claude,codex`, which no step used; it is removed. Workflow step 5 also said to append to an existing `AGENTS.md`, while the skill's constraints allow exactly one change to an existing file, the `.gitignore` merge, and no text defined what the append would add. The append is removed, and the reconciliation rules now say an existing `AGENTS.md` is skipped like any other file.
- **`plab-spec` 1.3.4 brings its reference examples up to date.** Six reference files still showed the `docs/internal/efforts/` layout the skill retired in v1.1.0, and the template named the output `<id>_spec.md`. Every example now uses the per-effort folder the skill writes, `docs/internal/release-plans/_unassigned/<id>_<slug>/spec.md`, so an agent reading a reference for the output's shape gets the current one.

## [0.10.1] - 2026-10-30

A metadata-only release: the plugin is now credited to Prisant Labs and named Prisant Power Tools. No skill changed.

### Changed

- The plugin's author is now "Prisant Labs" rather than "JP", in `library.json` and both generated manifests. `library.json` also declares `displayName: "Prisant Power Tools"`, which the Codex manifest now carries in place of the computed "Prisant Powertools". Claude Code listings already show the new name and author, because the `prisant-labs/agent-plugins` marketplace entry sets both and entry display fields take precedence. The Claude `plugin.json` does not yet carry `displayName`, because the agent-skills-toolkit manifest generator does not emit that field for Claude.

## [0.10.0] - 2026-10-28

A new manual-only skill, `plab-current-status`, writes a dated, ranked status snapshot of any git repository. It ships as a MINOR release because it adds a skill and adds an argument to `plab-resolve-open-items`; no existing behaviour changes.

### Added

- **`plab-current-status` 1.0.0, a new manual-only skill.** It writes a dated, ranked status snapshot of the current repository to `_local/_status/YYYY-MM-DD_<model>_<byline>.md`: the answer first, what changed since the previous snapshot, what waits on you, what is next, pending and recent decisions each with a reason for its rank, what was accomplished, where the project is, and what is unknown. One script call gathers every repository fact and names each missing source, so it works in any git repository, with or without session logs and specs. A self-testing checker verifies every snapshot, and CI runs its self-test. Run it with `/plab-current-status`; it never fires on its own. Specified by CS-01 (current status skill), whose four design decisions are built on working defaults and await ratification.
- **`plab-resolve-open-items` 1.2.0: `gather-backlog.py --answered-since YYYY-MM-DD`.** With the argument, the sweep also returns answered decisions updated on or after the date and decisions whose status is outside the vocabulary, each tagged with a `kind`. `plab-current-status` uses it for Recent Decisions. Without the argument, the output is byte-identical to 1.1.0, so walks and `--backlog` are unchanged.

### Fixed

- **The document lifecycle check passes again after the v0.9.0 tag.** Release plan 08 is still a draft whose `target-version` is v0.9.0, and v0.9.0 shipped as the rename instead, so invariant 10 of `scripts/doc-lifecycle-check.py` flagged it once the tag existed. The release pull request could not catch this, because its CI ran before the tag was pushed. Plan 08 joins plans 05 to 07 in the dated baseline. It is the last plan with a version assigned in advance, so no later tag can trip the same check.

## [0.9.0] - 2026-10-19

The plugin is renamed from `prisant-utilities` to `prisant-powertools`. The rename changes the name only: no skill's behaviour, version or files change, and `AGENTS.md` keeps its design frame. It ships as a MINOR release because every skill's invocation namespace changes with the plugin name.

### Changed

- **The plugin, its GitHub repository and its marketplace entry are now `prisant-powertools`.** The new install key is `prisant-powertools@prisant-labs`, and every skill now runs under the `prisant-powertools:` prefix, for example `/prisant-powertools:plab-wrap-session`. The repository moved from `prisant-labs/prisant-utilities` to `prisant-labs/prisant-powertools`, and GitHub redirects the old URL, so old links and clones keep working. `library.json` carries the new name and repository URLs, and the three generated manifests were regenerated from it. The README, the status page, every skill usage README, the eval suite's README, `references/decisions-section.md` and the release checklist now name the new plugin.
- **An existing install moves by installing the new key, then uninstalling the old one.** In Claude Code, run `claude plugin marketplace update prisant-labs`, then `claude plugin install prisant-powertools@prisant-labs`, then `claude plugin uninstall prisant-utilities@prisant-labs`, and restart. In Codex, run `codex plugin marketplace upgrade prisant-labs`, then `codex plugin add prisant-powertools@prisant-labs`, then `codex plugin remove prisant-utilities@prisant-labs`. A permission rule, a hook, or a Codex `[[skills.config]]` entry that names a skill with the `prisant-utilities:` prefix needs the same rename.

### Added

- **The repository's first decision records, in `docs/internal/decisions/`.** ADR-1 (the rename), `0001-rename-to-prisant-powertools.md`, records the three choices behind this release: the name-only charter, the MINOR version, and renaming the maintainer's local checkout folder. ADR-2 (the repository is authoritative), `0002-repository-is-authoritative.md`, records that the repository's files, not GitHub issues or milestones, settle what a release contains, and that no Decision issue type is added. The folder's README follows the MADR v4 seed that `plab-init-project` scaffolds.

## [0.8.1] - 2026-10-19

A small release, cut before the plugin's rename so that the rename has a clean point to roll back to. It ships the work merged after v0.8.0 and makes `plab-release-plan` manual-only.

### Added

- **Three CI drift gates, after documentation reviews found drift no gate caught.** `scripts/version-parity-check.py` now reads six claim locations instead of four, adding the per-skill section headings in `docs/status-skills.md` and `library.json`'s `components.skills[].version`. New `scripts/skill-drift-check.py` runs the hygiene sweep's documentation-drift recipe in CI: a skill whose folder changed since the latest tag, other than its `HISTORY.md`, must bump its own version and record that version in its `HISTORY.md`. It only advises while `library.json`'s version is unchanged since the tag, because effort pull requests here land without version bumps, and it enforces once that version moves, which is the closing release pull request; `--strict` enforces on demand. `scripts/doc-lifecycle-check.py` gains invariant 10: a release plan still `draft` or `in-progress` whose `target-version` is already tagged. Plans 05, 06 and 07 are baselined as known violations until the maintainer decides how to retire version-named plans now that versions are assigned at ship time; any new violation fails.

### Fixed

- **`plab-wrap-session` 1.8.1: an indented sub-bullet under a Waiting on You item was counted as its own item** (W-02 follow-up, derived log facts). `derive-log-facts.py`'s `extract_waiting_on_you()` matched any line whose stripped text started with `- `, so a top-level item's own indented sub-bullets, prose elaborating on what the item would do, were extracted as separate, undated items and handed straight to the next wrap's carry-forward. Found on a real log where one item carried six such sub-bullets. Now requires a top-level list item, `-` or `*`, with no leading indentation, the same rule `count_decisions()` already applies to Decisions Made; `check-log.py`'s Waiting on You gate inherits the fix.
- **`plab-wrap-session` 1.8.1: `derive-log-facts.py` crashed on Windows on a non-cp1252 byte, on both the read and write sides** (W-02 follow-up). `run_git()` and `check5_log_store()` decoded git's UTF-8 output with no explicit `encoding`, which on this machine's default locale is cp1252 and cannot represent several byte values; one such byte killed `subprocess`'s background reader thread. Reproduced live during a real wrap on 2026-10-16. Both call sites now pass `encoding="utf-8", errors="replace"`; `main()` in `derive-log-facts.py` and `check-log.py` now also reconfigures stdout and stderr to UTF-8 before printing, closing the symmetric write-side crash when a Waiting on You item or commit message carries a character cp1252 cannot encode. Proven with a canary forcing non-UTF-8 mode (`-X utf8=0`, `PYTHONUTF8=0`, `LC_ALL=C`) so the fix does not depend on this machine's ambient locale.
- **`plab-wrap-session` 1.8.1: `check4_doc_drift` flagged a skill as drifted when only its own `HISTORY.md` had changed** (W-02 follow-up). The detection call carried no pathspec exclusion for the skill's own `HISTORY.md`, so recording a prior change there counted as "this skill changed since the tag", which then produced a false "changed but not bumped" finding. Live on this repository's `main` branch on 2026-10-16: `plab-resolve-open-items` had changed only its `HISTORY.md` since `v0.8.0` and was flagged anyway. Now excludes `HISTORY.md` via pathspec, matching the independent fix in the CI gate `scripts/skill-drift-check.py` (PR #41), which ships in this release too.
- **`plab-wrap-session` 1.8.1: the digest's own budget held against this repository's fixtures but not against two real repositories** (W-02 follow-up). A live run on 2026-10-16 measured the first version of the digest at 20,304 characters on this repository and 43,782 on `pm-skills`, both over budget: `pm-skills` carried a 45-entry dirty list at roughly 100 characters each, and one verification fact alone printed 19 lines and 3,782 characters, because a Bash command's embedded newlines survived straight into the rendered text. The shared render cap on unpushed commits, commits behind, remote branches, dirty files, and gitignored paths drops from 40 to 10. Verification facts get their own rule: the full command is now kept untruncated in the underlying data for `--json`, and only the text digest collapses each fact's newlines to spaces, caps it at 200 characters with a `...(truncated)` marker, and shows at most the 20 newest. The stress fixture in `test-derive-log-facts.py` was rebuilt with realistic sizes (paths around 100 characters, Waiting on You items around 450) and now measures 15,589 characters.
- **`plab-wrap-session` 1.8.1: `run_git()` stripped the leading space from the first line of multi-line git output** (W-02 follow-up). `git status --short`'s porcelain format uses a literal leading space as a meaningful status code (" M" is an unstaged modify); `proc.stdout.strip()` trimmed it from the whole string's start, turning " M path" into "M path". Found live in the `pm-skills` digest measured above. Both return values now use `.rstrip()` instead, which only trims the trailing newline git leaves and never a character git put first.

### Changed

- **`plab-release-plan` 1.6.0: manual-only again, provisionally.** `disable-model-invocation: true` is back, so the skill no longer fires on release talk and runs only when typed as `/plab-release-plan`. It has never been run in this repository, it was built for release plans numbered in advance while versions are now assigned at ship time, and its readiness gate (f) cites two files this repository does not have, so a check it ran unprompted would fail for reasons unrelated to the release. The maintainer's ruling of 2026-10-17 is provisional until a review of the wider release plan decides whether the flag comes off again or the skill is retired. `AGENTS.md`, the README, the skill's usage doc and the status page now list three manual-only skills instead of two.
- **The eval suite follows that change.** `plab-release-plan`'s should-fire case becomes a manual-only case asserting the skill never fires, and its should-not-fire case is removed as redundant: a skill absent from the model's skill list cannot fire on any prompt. The suite now holds 18 cases.
- **`.claude/worktrees/` is gitignored** (PR #42), so the worktrees Claude Code creates for subagents never show up as untracked files.
- **`plab-wrap-session` 1.8.1: the Log Self-Check becomes one call instead of several** (W-02, derived log facts). `scripts/check-log.py` runs the two existing canary-proven detectors (`path-citation-check.py`, `dash-check.py`) exactly as they are, plus a mechanical decisions-count comparison, summary length, Tier 1 frontmatter completeness, and the Waiting on You rules, and in deep mode the Uncertainty Ledger and What You May Not Realize presence checks, all in one invocation run after the log is written. `references/frontmatter-schema.md` now documents the two fields 1.8.0 added, `commit-range` and `latest-tag`. The hygiene sweep's own-validation-scripts step now chains into one shell command instead of one call per script, and `derive-log-facts.py --help` now describes the `--base` default the shipped code actually uses.
- **`plab-wrap-session` 1.8.1: `derive-log-facts.py`'s default text output is now a complete wrap digest, not a sparse summary** (W-02 follow-up). Two real 1.8.0 wraps ran 14 and 15 assistant calls against a 12-call baseline (AC-11 target 6) because the old text mode left out the Waiting on You text, the gitignored-modified paths, and the verification facts, and rendered two checks as Python dict reprs, so both wraps redirected `--json` to a file and sliced it across several calls instead. The default output now carries every field the frontmatter block and the five sweep checks need, held well under a 20,000-character budget on every section this revision controls by capping only the lists a log does not copy verbatim, each with an explicit "N more, see `--json`" line; files-changed and Waiting on You are never capped, because the frontmatter and the carried-forward log copy both verbatim, and a budget cannot bind a field whose correctness depends on being complete. That is a design target, not an absolute guarantee: a session that changes several hundred files (`pm-skills`, 239 files, measured at 34,004 characters with the real base its own wrap used) exceeds 20,000 on `files-changed` alone. `SKILL.md`'s Evidence Gathering command drops `--json` and now says to read the tool result once, never redirect it to a file or re-run `git` or re-inventory `_local/` for a fact the output already reports. `--json` stays available for a program.

### Documentation

- **Two review passes landed after v0.8.0.** PR #38 (user and agent onboarding review) added Codex install and update commands to the README, described `derive-log-facts.py` in the wrap-session usage README, and corrected status-page and count errors. PR #39 (technical review) brought the release checklist in line with the real release procedure, including the eval suite, the marketplace repin, and the Claude Code and Codex install-upgrade steps, and fixed stale counts.

## [0.8.0] - 2026-10-15

Six efforts, built on 2026-10-15 under the maintainer's instruction to complete them. Design choices the maintainer had not made were built on their written recommendations and stay `Open` in each spec's decisions section, marked as working defaults, so a walk can ratify or overturn them.

### Added

- **`plab-wrap-session` 1.8.0: one script call gathers what a wrap used to collect in about ten steps** (W-02, derived log facts). `scripts/derive-log-facts.py` returns the frontmatter's environment fields, `files-changed`, the new `commit-range` and `latest-tag` fields, the previous log's Waiting on You items with their original dates, capture records from sessions that were never wrapped, recently modified gitignored files, and the detection results of all five hygiene checks. A 2026-10-01 measurement of 293 wraps found that the number of calls, not the length of the log, sets a wrap's cost. `decisions-count` now comes from a mechanical count of the drafted Decisions Made section. In Claude Code, the script also reads the session's own transcript, to start `files-changed` where the session began and to list the most recent verification commands. Its fetch never prunes. The four judgment sections stay entirely agent-written.
- **`plab-continue-session` 1.6.0: a resume first checks the log against the repository** (C-02, reconcile at resume). `scripts/reconcile.py` leads the resumption display with "What changed since this log": commits on the log's branch, locally and on the remote; tags cut since; whether the log's branch still exists; continuation-prompt paths that no longer exist, with a rename hint; and a warning when recent commits touch the files the next action names. Each check reports `ok`, `finding` or `broken`, so a check that could not run is never shown as clean. The fetch never prunes and times out after 20 seconds.
- **`plab-ai-review` 1.3.0: `--dispatch` sends a review request to Codex in the background** (A-02, programmatic review dispatch). The request goes through the Codex plugin's `codex-companion` helper at high effort, with no model named. The job id is written into the review document's frontmatter, so `--collect` can fetch the findings in a later session. A reviewer that cannot be reached is reported, and the placeholders stay empty for the manual path. Without the flag, nothing changes. `scripts/dispatch.py` carries the transport, and CI runs its tests against a fake companion. `docs/internal/schemas/review.schema.json` covers the new frontmatter. `argument-hint` now lists `--close` too.
- **A `claude plugin eval` suite for skill behaviour** (review 17's R5). `evals/` holds 19 cases: should-fire and should-not-fire prompts for the eight auto-invocable skills, a check that the two manual-only skills never fire on their own, and a side-effect case proving an empty walk does not go looking for items. The first run scored 18 of 19 for $2.10. The one miss, `plab-ai-review` not firing on a request for a second opinion from Codex, passed on an immediate re-run; `evals/README.md` records it. Run the suite locally before a release; it is not in CI.
- **`plab-resolve-open-items` 1.1.0: `--backlog` walks the whole repository's open items** (WD-02, the backlog sweep). One call to `scripts/gather-backlog.py` returns every item still `Open`, `Needs info` or `Proposed` in the repository's specs, plans and release plans, plus the newest session log's Waiting on You list, each with its home and its age. The agent sorts them into three tiers, ready for a yes or no, probably moot, and needing judgment, and writes a dated backlog file. It then walks at most ten, quick answers first and oldest first within a tier, with the same answer line and write-back as the in-session walk. A moot item is offered for cancellation with its evidence. A session log is never written. This answers the aging problem the walk was built for: items that needed a yes had waited 17 to 31 days regardless of size. On this repository on 2026-10-15 it finds 53 pending items.

### Fixed

- **`plab-resolve-open-items` 1.0.2: three findings from the Phase 6 live walk.** `walk-check.py` now accepts the numbered and `&` or `and` heading variants the skill itself gathers from, so a section the walk reads is a section the checker can verify. One maintainer handle is chosen per walk and recorded in the walk record, where one trial walk had written two. An item skipped in one round can be answered in a later round.

### Not yet verified

- **W-02's claim that a wrap now takes half the steps.** Its AC-11 needs at least ten completed wraps on this version, measured against the 2026-10-01 baseline median of 12 calls. Until then the W-02 spec stays `committed`.
- **`--respond` on a dispatched review.** A-02 checked that a collected document has the same structure as a hand-pasted one, but no `--respond` pass has run on one yet.
- **The working defaults.** W-02, C-02, A-02 and WD-02 each hold design choices built on a recommendation and still `Open` for the maintainer to ratify. `/plab-resolve-open-items --backlog` lists them.

## [0.7.1] - 2026-10-13

The patch release that the 0.7.0 entry promised. The live-walk trial that 0.7.0 shipped ahead of ran on 2026-10-12, against the fix below, and proved all 20 of the skill's acceptance criteria; its specification is now fulfilled.

### Fixed

- **`plab-resolve-open-items` 1.0.1: a walk with nothing open no longer searches for items.** The v0.7.0 install check gave the walk request to a fresh headless session that had read nothing. Instead of saying nothing was open, the skill listed `_local/` folders and read memory files, and ran out of turns still searching. The cause was the definition of a touched document, one the session "has read or written": reading a file while gathering made it a source. A document now counts only if the session read or wrote it before the walk was requested, gathering never lists a folder or opens a file to find items, and text injected by a hook or a memory file is not an item. The spec's Requirement 2 is amended to match.

## [0.7.0] - 2026-10-09

Adds a tenth skill, `plab-resolve-open-items`, and ships `plab-audit` 1.1.0. The new skill ships before its live-walk trial, by maintainer ruling of 2026-10-09: the plugin's only user chose to run that trial against the installed release. A defect it finds ships as a patch release, as 0.6.1 did for `plab-audit`.

### Added

- **`plab-audit` 1.1.0: every appraisal ends with a big-picture section, "Standing back".** By maintainer ruling of 2026-10-06, `appraise.md` gains a seventh, closing section that says what the repository is beyond its parts, what most distinguishes it and what most constrains it, and in a full run names the theme connecting the findings. `bundle-check.py` rule R8 fails an `appraise.md` that does not end with it. Before the committed sample was rewritten, R8 failed both that sample and the real bundle from the skill's 2026-10-06 run on `nonfiction-studio`, which is the canary.

- **`plab-resolve-open-items` 1.0.0: walk through what a session has left open, and write each answer back.** Ask "walk me through the pending questions and decisions" and the skill gathers the open items of the conversation, and of every document the session touched, or of one document you name. It presents them as D (a decision between lettered options, with a recommendation), Q (a question only you can answer, with the default it assumes if skipped) and T (a task only you can do), and takes one line such as `D1 A, Q1: the NAS, T1 later`.
  - Each answer is written to its item's one home document, on the three surfaces of `references/decisions-section.md`, with a `Follow-up` line naming the work the decision causes. Every other copy gets a pointer.
  - Silence is never acceptance: an omitted decision is left as found, and an omitted question proceeds on its default, recorded as assumed. A reply with doubt is recorded as `Provisional`. A reply that asks for more comes back in a further round.
  - A document on another branch is never written; the intended edit is printed instead.
  - `scripts/walk-check.py` checks every write-back and every walk record, and CI runs it against a committed sample. Sixteen canaries proved each rule can fail, two of them against a real spec rather than a synthetic one.
  - Not built yet: the `--backlog` sweep across every spec, plan and log, automatic GitHub filing, a GitHub Projects board, gathering across repositories, and a published web page.

### Changed

- **The shared decisions format has seven statuses, by maintainer ruling of 2026-10-08.** `references/decisions-section.md` now lists Open and Needs info before an answer, then Decided, Provisional, Deferred, Canceled and Superseded. `Canceled` replaces `Withdrawn`. It also defines the optional `Follow-up` line. Neither change alters any existing document: a search of every tracked Markdown file found no item using `Withdrawn`, and no skill restates the vocabulary.

### Fixed

- **`library.json` listed `plab-audit` at 1.0.1 after its `SKILL.md` moved to 1.1.0.** No gate reads per-skill versions in `library.json`, so the drift went unnoticed from PR #20 until the WD-01 implementation plan's parity loop flagged it.

## [0.6.1] - 2026-10-06

The patch release that the 0.6.0 entry promised. The first full run of `plab-audit` on another repository found three defects in the skill itself, and this release fixes them.

### Fixed

- **`plab-audit` 1.0.1: the default output folder could land inside the audited repository.** The default `_output/plab-audit/<repo>_<YYYY-MM-DD>/` is relative to the working directory, so an audit started from inside its target wrote its bundle there, against the skill's own read-only rule. The 2026-10-06 run on `nonfiction-studio` avoided this only because the operator redirected the bundle by hand. Step 1 now resolves the output folder before anything is written, and refuses a location inside the target unless `git -C <target> check-ignore -q <output-folder>/README.md` exits 0.

  **The check names a file inside the folder, not the folder itself.** For a folder that does not exist yet, `check-ignore` cannot tell that a directory pattern such as `_output*/` applies, so it returns 1 for a folder that would in fact be ignored. Canary: the file-path form exits 0 in this repository, which ignores `_output*/`, and 1 in `nonfiction-studio`, which does not.

- **`plab-audit` 1.0.1: the vendored-copy comparison asked one question and reported another.** Step 3 of the agent-plugin pack diffed the target against the toolkit's current files. That comparison measures how stale a vendored copy is, but the pack read its result as evidence of local edits. This is how the 2026-09-20 fixture audit's highest-ranked finding, "vendored spine modified", came to be wrong. The step now runs two labelled comparisons, each against its own baseline: against the pinned commit to find edits, and against upstream `HEAD` to measure staleness.

  **Canary.** Against its pin, `nonfiction-studio`'s vendored `checks/` and `lib/` folders show 0 content differences. Against `HEAD`, `checks/` shows 22. Without `--strip-trailing-cr`, the comparison against the pin reports 49 false differences on a Windows checkout, so the flag is part of the command.

- **`plab-audit` 1.0.1: `effectiveSeverity: "off"` was misattributed.** The pack called "off" a tier-ceiling marker, and a note added on 2026-10-05 said the marking varied with the toolkit version. Both claims are wrong. On one toolkit commit, `549eb32`, this repository returned its 35 above-tier findings at `"error"`, and `nonfiction-studio` returned 150 at `"off"`. The difference is the profile: `nonfiction-studio` sets `plain-plugin`, which switches the toolkit's house conventions off. The tier ceiling marks nothing per finding under either profile. The pack now says so, and the audit records `config.profile` from the JSON.

- **Seven `HISTORY.md` rows read "unreleased" for versions that had shipped.** Each now names the tag that shipped it, derived from `library.json` at every tag rather than recalled. `plab-release-plan` 1.4.0 never shipped under its own number, so its row reads `v0.5.0 (as 1.5.0)`. No script reads this column, which is how the drift built up across five skills.

### Added

- **`plab-audit` 1.0.1: the first-party plugin validator is agent-plugin pack tool 7.** `claude plugin validate --strict <target>` ships with Claude Code, so unlike the third-party validators the pack already names, it is a required step. The pack records that this validator does not read `settings.json`. That is how the run's F-01 (an unquoted plugin path in the status-line command) stayed invisible to it while the same pattern in `hooks.json` was caught.

### Verified

- **AU-01 (audit skill) Phase 7 steps 2 and 3, waived before 0.6.0, have now run.** The run on `nonfiction-studio` detected `agent-plugin` from `library.json` and `.claude-plugin/plugin.json` and wrote all five bundle files, and `bundle-check.py` reported the bundle clean. Compared with the hand-run Phase 2 fixture, the bundle has the same five files and every section the output specification requires. The degradation run with `cargo` hidden and the dogfood gate are still to come.

## [0.6.0] - 2026-10-06

### Added

- **`plab-audit` 1.0.0: audit a repository into a five-file bundle.** What it is and is worth, what is wrong with it with a file path on every finding, and what to do next ranked and traceable to those findings. Three composable modes (`--appraise`, `--audit`, `--roadmap`), repository type detected from disk with an override, and a coverage statement recording every command with its exit code so that a tool which is absent or fails becomes a recorded gap rather than a silence. Ships with `disable-model-invocation: true`, the second skill to do so; `/plab-audit` runs it.

  **The step that makes the output worth acting on is reconciliation.** The deterministic layer produces candidates, not findings. A candidate becomes a finding only after it has been checked against the repository's own recorded decisions. On the fixture audit that specified this skill, that step withdrew 7 of 15 candidates, including the two highest-ranked, and one of the withdrawn candidates recommended a change the target had already tested and rejected with measured evidence.

  **Validated against two bundles, both real.** The Phase 2 fixture is a hand-run audit of a working repository, produced before the skill existed and used as the output specification rather than written to match one. The committed sample under `skills/plab-audit/examples/sample-bundle/` is trimmed from it, genericized so that a public repository does not carry another repository's findings or machine-specific paths, and kept complete rather than minimal so that every rule stays exercised.

- **`skills/plab-audit/scripts/bundle-check.py`, run by CI.** Seven structural rules over a finished bundle, on the repository's three-state exit convention (`0` clean, `1` findings, `2` broken), with a self-test that runs on every invocation so a checker which cannot prove itself refuses to report. `.github/workflows/gate.yml` runs it against the committed sample, because the workflow enumerates its checks and globs nothing, so a script not named there never runs at all.

  **Rule R6 was wrong when it was written, and a canary is what found it.** It checked that every finding citation present in a roadmap resolves, which is a per-file property, where AC-9 states that every item above the break must carry one, which is a per-item property. Stripping a single item of its citation left seven valid siblings and the checker returned clean on a direct violation. The rule now slices each rank-numbered item and requires a resolvable citation inside it. **The embedded self-test passed throughout**, because its fixture was written by the same author at the same time against the same misreading of the criterion. That is the argument for canarying against a real artifact rather than a synthetic one, and it is recorded here rather than quietly fixed because the mistake is available to anyone extending the checker.

### Deliberately omitted

- **`--lens=publish-readiness`** was cut. Its source proposal is not in this repository, so the lens had no specification to build against.
- **`--deep` and `--ideate`** are deferred. Neither has an executable design yet, and a flag that cannot say what it does differently is a name rather than a feature.

### Not yet verified

- **Released without the planned dogfood runs.** Before release the skill was exercised in `--appraise` mode on this repository, where it wrote exactly two files and `bundle-check.py` reported the bundle clean. A full five-file audit of another repository, the shape comparison with the hand-run fixture, and the degradation run with `cargo` hidden (AC-12, honest degradation when a tool is missing) run after release against the installed version. A defect they find ships as a patch release.

## [0.5.5] - 2026-09-20

### Changed

- **`plab-continue-session` 1.5.0: Phase 3 no longer dumps the continuation prompt.** It renders the prompt's immediate action as ordinary markdown, gives the log path on one line, and prints the full prompt verbatim only when asked.

  **The rationale for verbatim display did not survive inspection.** The verbatim form exists so a prompt can be pasted into a cold-start session that has not read the log. Phase 3 is the opposite case by construction: the skill has just read the entire log, so reprinting it carries no information the agent does not already hold and none the user cannot `cat`. Meanwhile the cost is real, because inside a fenced block none of the prompt's own markdown renders, so a hundred lines or more of `**bold**` and backtick noise arrive as literal source. It was the longest thing on screen and the least readable. Verbatim stays available on request, because someone resuming in a different tool still needs to copy it.

  **A second defect is fixed in the same change: the display format had two sources of truth that disagreed.** `references/handoff-display.md` specified a `### What's next (from last session)` section that the SKILL.md Phase 3 template omitted, so an agent following SKILL.md silently dropped it. The template now carries it. Both files moved together along with the Constraints line that independently mandated verbatim display, because the three had to change at once or the skill would contradict itself.

  Reported by the maintainer, who watched raw markdown fill a terminal on a real resumption.

### Fixed

- **Two stale version headings in `docs/status-skills.md`.** The `plab-wrap-session` section heading read 1.6.2 and the `plab-continue-session` section heading read 1.4.0, two bumps and one bump behind what those skills declare in their own `SKILL.md` metadata, which is 1.7.0 and 1.5.0. Both drifted the same way: the change that bumped each skill updated the At a glance table and the usage README and left the section heading alone.

  **`scripts/version-parity-check.py` passes on both, by design.** It checks four locations and a section heading is not one of them, because version-shaped strings outside those four are presumed historical, which is the rule that keeps it from firing on every HISTORY row. These two headings are the counter-example: the convention in this file is that the heading states the current version, so a stale one is a false claim rather than a historical record. Whether to add a fifth location is a gate change and is left to its own decision rather than folded into a release.

## [0.5.4] - 2026-09-15

### Added

- **`.github/workflows/publish-release.yml`, and `scripts/release-notes-from-changelog.py` behind it.** Pushing a `v*` tag now publishes the GitHub Release for it, with the notes taken from that version's section of this file. Thirteen tags existed with zero Releases before this, because a hand-cut tag is only a git ref and nothing was promoting it; those thirteen were backfilled by hand on 2026-09-14 and this stops the gap reopening on the next tag.

  **It does not weaken `AGENTS.md`'s "CI reports; it never fixes, bumps, or tags".** The workflow chooses no version, writes no file, and creates no tag. The tag is its trigger rather than its product, and the notes are the entry the maintainer already wrote.

  Extraction lives in a committed script rather than inline in the workflow, matching the rule `gate.yml` states in its own header, which also makes any version dry-runnable locally. Three-state like every other script in `scripts/`: 0 printed, 1 no section for that version, 2 broken. A self-test proves five properties against a fixture and the workflow runs it **before** extracting, so nothing is published under the maintainer's name on the word of an unproven script. A tag whose version has no section here **fails the run**, because a release with no notes reads as a release that had nothing to say rather than one whose extraction broke. Fenced blocks are dropped whole and inline code spans become plain text, because release notes are read on a web page and in the GitHub mobile app where monospace wraps badly.

- **`plab-wrap-session` 1.7.0: deep-mode logs now record what they do not know.** Two sections, placed immediately after Verification Detail so that what was proven is followed at once by what was not.

  **The Uncertainty Ledger merges two questions that turn out to be one list sorted two ways.** "What am I least confident about" sorts by confidence; "which assumption would change the outcome most if wrong" sorts by blast radius. Those orderings disagree, and the row that matters most sits exactly where they do: high confidence and high blast radius, an assumption comfortable enough that nobody thought to check it. Asked as two separate questions those rows fall into the gap, because they neither feel uncertain nor read as remarkable. One table carrying both axes forces them into view, marked `(!)`.

  The failure mode is this repository's own. C-1, C-2 and C-4 were each held confidently, were each load-bearing, and were each wrong; every one would have been a `(!)` row before it was found.

  **What You May Not Realize is separate because its source differs, not its items.** It records the asymmetry between what a session saw, meaning every file read and command output, and what the maintainer saw, meaning the conversation. Every item must cite a source from that session; an item with no source is dropped rather than softened. That rule is what keeps the section from becoming a horoscope.

  Both are uncapped by an explicit decision rather than an oversight: nothing has measured how long either runs, and pre-constraining an unmeasured thing inverts the pruning rule of removing what went unconsulted. Both require "Nothing material." or "Nothing surfaced." to be written rather than the section omitted, because an empty section and a skipped one are indistinguishable. Two Log Self-Check items enforce presence and the source rule. Deep mode only.

- **Lifecycle invariant 9: a spec's `status` and its acceptance-criteria checkboxes must agree.** A `fulfilled` spec must have every AC checkbox ticked, and a `draft` spec must have none. `scripts/doc-lifecycle-check.py` now enforces mechanically what the corpus had been maintaining by discipline alone: measured immediately before the rule was written, 8 fulfilled specs stood at 52 of 52 ticked and 8 draft specs at 0 of 61. The record was already perfect and guarded by nothing, which is the reason to build the fixture while it still is rather than after the first drift.

  `committed` and `superseded` are deliberately unchecked. `committed` is the one status a spec legitimately holds while its implementation plan is mid-execution, so a partial tick count there is the correct state and not a defect; a rule that flagged it would fire falsely on the first effort that ticks a criterion before flipping status, and would be removed the week it shipped.

  Invariants 8 and 9 share one regex rather than two. The checkbox pattern gained a capture group for the state character, so invariant 8 counts the lines and invariant 9 reads their state, and the two cannot drift into disagreeing about what an acceptance criterion is.

  Proved the way this repository requires: dropping the check from `run_all_checks()` makes the wiring self-test fail naming the missing marker, unticking one criterion in a real fulfilled spec makes the gate exit 1 naming that spec, and ticking one in a real draft spec does the same. A gate that cannot fail is not a gate.

- **`scripts/version-parity-check.py`, and a CI step that runs it.** Every version a tracked document claims must equal the version the repository declares: a skill's `metadata.version` in `skills/<name>/SKILL.md`, and the plugin's `version` in `library.json`. Four structured claim locations are read, and only those four: the root `README.md` Skills table, the `docs/status-skills.md` At a glance table, each `docs/skills/<skill>/README.md` `**Version:**` line, and the `**Plugin version:**` line on the status page.

  This closes the gap v0.5.3 exposed, and the gap was wider than the record of it suggested. The "bidirectional drift check" believed to cover this is Check 4 of `skills/plab-wrap-session/references/hygiene-sweep.md`, a bash recipe inside a skill reference. **CI has never run it**, because it is not a committed script and no workflow invokes it, so a stale version reference could sit on `main` through any number of green pull requests until somebody happened to wrap a session. And it asks a different question anyway: it compares each skill's own version against its value at the last tag, and never reads the version numbers written in the documentation. Check 4 is unchanged and still useful; this gate covers what Check 4 was mistakenly believed to cover.

  Deliberately structural rather than a version-string sweep. D-12 (path-citation precision) measured what happens when a prose rule is mechanized literally: 13 flags, 11 false positives. Version-shaped strings in these documents are overwhelmingly historical and correct precisely because they do not match the current version, so a fixture asserts that a `0.9.0` in a history table is ignored.

  A claim location that yields no claims at all is **BROKEN**, not clean. If the table shape or the `**Version:**` label changes, the matcher goes blind, and a gate that reports clean because it can no longer see is the failure this repository has already hit twice, with the empty `git tag -l` in v0.5.2 and with `AGENTS.md` never loading.

  Proved against the real defect: bumping `plab-spec`'s `metadata.version` and touching no documentation makes the gate exit 1 naming all three stale claims, which is the v0.5.3 defect verbatim. Blinding the README table makes it exit 2 rather than 0. Dropping a check from `run_all_checks()` makes the self-test fail naming the dropped location.

### Fixed

- **Four dangling citations in two shipped skills.** `skills/plab-spec/SKILL.md` lines 71 and 73, and `skills/plab-init-project/references/folder-spine.md` lines 35 and 123, all pointed at `docs/internal/planning-artifact-model.md`, which did not exist in this repository. The document had been written in a private library and never migrated, and the broken pointers survived the migration unnoticed. It is recovered here and amended for this repository rather than copied: every path, skill name and layout that described the old library is corrected, the HOW stage is named as the implementation-plan template rather than a skill that does not exist here, and D1 gains an as-built table recording three implementation notes that describe a flat `specs/` split superseded by per-effort folders. The decision itself is unchanged and the table is appended rather than edited, because a decided record is append-only.

  Landing the file at the cited path makes all four citations resolve **without editing any file under `skills/`**, so no skill version moved and no drift check was tripped.

- **The series legend did not say that three things are numbered with a D.** `D-07` is an effort, `D1` is a decision record inside `planning-artifact-model.md`, and MADR records scaffolded by `/plab-init-project` are numbered separately again. One line in `docs/internal/release-plans/README.md` now distinguishes them: an effort ID always carries a hyphen and a slug, an in-document decision never does.

- **The spec frontmatter reference omitted a field the gate enforces, and two things claimed to be authoritative.** `skills/plab-spec/references/frontmatter-schema.md` did not document `linked-release`, which is in `docs/internal/schemas/spec.schema.json` and therefore checked by CI, and its `linked-plan` example still used the pre-D1 `docs/internal/efforts/` path. Both corrected. The implementation-plan template called the prose file "the authoritative field list" while CI validates against the JSON Schema; the template now names the schema as authoritative and the prose file as its human-readable companion, so only one thing claims the title.

### Changed

- **`main` is protected, so the branch rule is now a mechanism rather than a discipline.** `AGENTS.md` has always said work happens on a branch and never commit to `main` directly. That is now enforced: a pull request is required, the Standard and Document-lifecycle checks must pass, the branch must be up to date, force pushes and deletions are blocked, and the rules apply to administrators.

  Worth recording precisely, because the obvious description of the gap is wrong: **CI was never bypassed by a direct push.** The Gate workflow already triggered on `push: branches: [main]`, so it ran either way. It simply ran after the commit had landed, which made it a report on something that had already happened rather than a gate on something about to. Protection is what converts it.

  Approvals are set to zero, because a single-maintainer repository requiring one would be unmergeable. Linear history is deliberately **not** required: PR #8 used a merge commit on purpose so `scripts/doc-lifecycle-check.py` could keep citing `b6c173a` for invariant 9's ninth canary, and requiring linear history would have quietly outlawed that.

## [0.5.3] - 2026-09-01

### Fixed

- **The library no longer references a plugin it does not ship with.** `plab-spec` (1.3.3) and `plab-release-plan` (1.5.1) both pointed at `/superpowers:writing-plans` for the implementation-plan stage, on the assumption that a separate plugin would be installed. A sweep found fourteen live pointers across nine files: both skills' descriptions and when-not-to-use lists, `plab-spec`'s task-summary reference, `plab-release-plan`'s stale-plan gate **failure message**, `AGENTS.md`, the root `README.md`, both usage READMEs, `docs/status-skills.md`, and the generated manifest.

  All now name `docs/internal/release-plans/implementation-plan-template.md`, which is in this repository. The failure-message instance was the worst of them: a gate that fires and then instructs the reader to run a command that does not exist has not really fired.

  The same sweep confirmed `/superpowers:writing-plans` was the **only** external plugin referenced anywhere in the library, so this closes the category rather than one instance of it. The standing rule it establishes: a skill here names no skill it does not ship beside.

- **A retracted rationale removed from `docs/skills/plab-spec/README.md`.** It still claimed `superpowers` owns the default spec-writing triggers, a justification `skills/plab-spec/HISTORY.md` recorded as not surviving inspection when 1.3.0 removed the flag it was defending. The sentence also sat directly beneath a paragraph explaining that the flag was gone.

### Added

- **`docs/internal/release-plans/implementation-plan-template.md`.** The shape all sixteen tracked implementation plans already share, written down: `Completion Status`, numbered phases, `CI and Documentation Coverage`, `Rollback`. Derived by counting sections across the sixteen rather than by preference. Its frontmatter block is fenced so the schema gate skips the template rather than validating it as a document.

- **An `Engineering discipline` section in `AGENTS.md`,** and a one-line `CLAUDE.md` importing it. `AGENTS.md` is the cross-harness convention but Claude Code does not read it, so the repository's own working rules were reaching Codex and not Claude.

## [0.5.2] - 2026-08-28

### Added

- **Document lifecycle gates, the half nothing checked before.** Three deterministic checks now run in CI, cost nothing per run, and report `clean`, `findings`, or `broken` rather than passing quietly when they cannot do their job.

  `scripts/frontmatter-check.py` validates every spec, implementation plan, and release plan against a committed JSON Schema. The schemas live in `docs/internal/schemas/` and are plain draft 2020-12 documents, so they are the durable artifact: any conforming validator can read them, and the Python checker is replaceable without touching them.

  `scripts/doc-lifecycle-check.py` covers the eight invariants a per-file schema fundamentally cannot see, because they need two or more files or the git state: supersession symmetry, target-version and sequence uniqueness, a spec still unfinished for a version that already shipped, link resolution, folder-to-id agreement, release-plan counts, and acceptance-criteria counts.

  `scripts/gen-release-index.py` generates `docs/internal/release-plans/INDEX.md`, the first view of every effort across every release. It is derived from frontmatter and never authored, and CI fails if the committed copy is stale.

- **An effort-series legend** in `docs/internal/release-plans/README.md`. Six series letters had been in use with nothing anywhere saying what any of them meant, which is the most likely thing "the folder is hard to navigate" actually referred to. A new letter must be registered there before use; the index generator refuses to emit a blank legend cell.

### Fixed

- `plab-wrap-session` 1.6.2: three false-positive classes in the path-citation gate, plus line-anchored citations such as `file.md:42`, which are now stripped to the underlying path before resolution. The proof corpus grew from 11 entries to 40. Against a real session log the gate reports 9 findings where it reported 13, and all 9 are genuine.

### Changed

- `plab-spec` 1.3.2: supersession is documented as symmetric. A superseded spec carries `superseded-by`, the replacing spec carries `supersedes` pointing back, and the new cross-file gate enforces the pair. Documentation only; no skill behavior changes.

### Notes

Every gate added here was built, then attacked by independent reviewers, then repaired. That pass found a blocker worth naming: the released-but-unfulfilled check was silently vacuous whenever `git tag -l` returned nothing, which is exactly what a default `actions/checkout` produces. It would have passed in CI forever while looking healthy locally. The check now refuses to run against an empty tag list unless `--allow-no-tags` is passed, and the CI job fetches full history for the same reason.

## [0.5.1] - 2026-08-28

### Fixed

- **Tracked specs no longer cite gitignored files.** Every spec pointed at working notes under `_local/`, which is never committed, so 102 links across 21 files resolved for nobody who cloned the repository and for the author only on one machine. Each citation is replaced by a plain-language description of what the source was and what it said, following the convention Kubernetes KEPs, Rust RFCs and Python PEPs share: the rationale lives inside the document. The Sources and Evidence entries already carried that substance; they simply also carried a path.

  Runtime paths are deliberately untouched. `_local/_session-logs/`, its `_capture/` and `_superseded/` subdirectories, and the capture filename pattern are the product's own interface rather than private content, and a spec about session-log archiving has to name the directory it archives into. 54 such references remain and are correct.

- **A machine path containing the maintainer's username** was published in `CI-01`'s spec. Replaced with a description of the hook it named. Found by the repository's own PII gate.

- `plab-spec` 1.3.1: `linked-effort` is documented as a string rather than a path, and the schema now states the rule that was previously only implicit: a tracked artifact must not cite an untracked one. Documentation only; no skill behavior changes.

## [0.5.0] - 2026-08-27

### Changed

- **`plab-spec` (1.3.0) and `plab-release-plan` (1.5.0) no longer carry `disable-model-invocation`.** Both are now auto-discoverable. Their descriptions carry explicit trigger phrases and explicit do-NOT-fire clauses in place of the binary gate, which is the mechanism that took `plab-continue-session` from over-triggering to firing correctly. A description can distinguish a request from a passing mention; a boolean cannot.

  The flag had a measured cost: an approved invocation was refused twice in one session, and because neither skill had ever run in this repository, the misfire risk the flag guarded against was never actually observed. `plab-spec` 1.2.1's stated rationale also did not survive inspection: it cited superpowers owning the spec-writing triggers, but the installed superpowers plugin ships seventeen skills and none of them is a spec skill.

  **`plab-init-project` keeps its flag.** It writes into a repository root and its triggers ("init", "set up") are genuinely ambiguous.

  Typing `/plab-spec` or `/plab-release-plan` still works and is still the precise way to invoke either. No skill body, subcommand, gate, or contract changed. Always-on description cost rises by roughly 385 tokens per session, the price of two descriptions that were previously not loaded.

- **Release-plan folders are named by sequence and theme, not by version** (`plab-release-plan` 1.5.0). `plan_v0.5.0/plan_v0.5.0.md` becomes `plan_05_reconcile-at-resume/plan.md`; the version moves to a `target-version:` frontmatter field beside a new immutable `sequence:`. A version in a path is a prediction semver is free to invalidate: two unplanned minors in eight releases each forced a folder rename plus a cascade of rewrites, 358 references then 140. Under the new scheme both are a one-line edit. The CLI is unchanged: `--create vX.Y.Z --theme "..."` still takes a version and now derives the folder from it, and every subcommand still resolves `vX.Y.Z` by reading `target-version:`. Two new refusals guard the invariant: `--create` refuses a version another plan already claims, and resolution refuses a version matching more than one folder.

- **The no-hard-wrap rule now covers every document class, not just session logs** (`AGENTS.md`). Measured: a one-word edit inside a 75-column hard-wrapped paragraph produces a 4-line diff against 1 for either one-paragraph-per-line or one-sentence-per-line, because the reflow cascades, and any grep for a phrase crossing the wrap boundary returns nothing. Fixed-width wrapping loses on the only argument made for it. `docs/status-skills.md` is unwrapped to match.

## [0.4.3] - 2026-08-26

### Changed

- Install instructions in the root README and all eight skill usage docs now name the marketplace
  `prisant-labs` rather than `agent-plugins`. The marketplace manifest at
  `prisant-labs/agent-plugins` was renamed so its registered name matches the organisation instead
  of the repository, which is the convention the sibling `product-on-purpose` marketplace already
  used. The repository slug is unchanged, so `/plugin marketplace add prisant-labs/agent-plugins`
  still reads the same; only the install target changes, to
  `/plugin install prisant-utilities@prisant-labs`. An existing install registered under the old
  name must be removed and reinstalled, because a marketplace is keyed by its manifest name.

### Added

- `docs/status-skills.md`, a status reference covering all eight skills: version, invocation mode,
  argument hint, default behaviour, output location, and the setup each one requires, plus the
  shared plugin-root dependencies and the conventions in force. Every value is derived from
  `library.json`, `manifest.generated.json`, and skill frontmatter rather than authored, so the
  file is regenerable and should not be hand-maintained.

## [0.4.2] - 2026-08-25

### Fixed

- CI's SARIF upload step moved from `github/codeql-action/upload-sarif@v3` to `@v4`. The v3 action
  targets Node 20, which GitHub runners now force onto Node 24 with a deprecation warning, and the v3
  line itself is scheduled for deprecation in December 2026. Both warnings appeared on this
  repository's first successful CI run. No skill changes; the plugin surface is untouched.

## [0.4.1] - 2026-08-25

### Fixed

- Session-log body prose is no longer hard-wrapped. Nothing ever asked for it: no rule existed in the
  skill, the template, or the repository, and logs written a week apart drifted from 800-character
  paragraphs to a hard wrap near 100 columns. Hard wrapping makes an edit reflow the whole paragraph
  so diffs show paragraph-sized churn, makes the continuation prompt arrive ragged when pasted into a
  chat box, and makes any grep for a phrase longer than the wrap width silently fail. The rule is
  stated once and is deliberately not a self-check gate, because nothing can mechanically tell a
  wrapped line from a short sentence.
- The CI pin moved from `agent-skills-toolkit@v1.16.1` to `v1.16.2`. The v1.16.1 Action failed before
  it graded anything: its `Set up Node` step pointed `cache-dependency-path` at an absolute path
  outside the workspace, which `setup-node` treats as an error, so the composite step failed and
  skipped the gate. The first CI run this repository ever made hit it. Fixed upstream in v1.16.2.

## [0.4.0] - 2026-08-25

### Added

- The repository has continuous integration for the first time. `.github/workflows/gate.yml` runs on
  every pull request and every push to `main`, grading against the Advanced Skill Library Standard
  via the pinned toolkit Action (with SARIF uploaded to the Security tab) and running a repo-wide
  em-dash and en-dash check. Until now the conformance gate was a command in `AGENTS.md` that a human
  had to remember, and the dash rule was enforced only by a hook on one machine, which a copy-based
  migration bypassed once at 31 dashes. CI reports; it never fixes, bumps, or tags.
- `plab-wrap-session` now notices when the newest existing log covers the same arc as the session
  being wrapped. The new log declares the supersession in Summary and offers to archive the older
  file to `_local/_session-logs/_superseded/`, under the same per-action confirmation the hygiene
  sweep uses. Two real logs five hours apart previously covered the same work with nothing noticing.
  Discovery already excluded the directory, so resume is unaffected.
- Capture-lite records are now read, not just written. A SessionEnd hook has been writing JSONL
  records that nothing consumed. `plab-wrap-session` now reports how many sessions since the last log
  were never wrapped, in Outstanding Issues; `plab-continue-session` surfaces a one-line orientation
  on its no-log-found and stale-log paths. Both stay silent when the capture store is absent, which
  it will be on any machine without the optional hook.
- Both detector-backed `plab-wrap-session` Log Self-Check gates now run committed, canary-verified
  scripts that report one of three states: clean, findings, or broken. `scripts/dash-check.py` and
  `scripts/path-citation-check.py` each prove their detector against a canary corpus before scanning,
  and a gate reporting broken blocks the log exactly as findings does. They replace improvised checks
  that silently failed open three times in one week, each reporting success while structurally
  incapable of detecting anything.

### Fixed

- The Waiting on You section is an enforced contract again. It had diluted into a suggestion list:
  one real log carried five items, four prefixed "Optional:", with a genuine blocker open since July
  hidden among them, and it passed every self-check. Only items blocked on the maintainer belong
  there now, each carrying a `(blocked since YYYY-MM-DD)` marker, with two new gates rejecting the
  observed failure. Optional context moves to a new Parked section. Unresolved items carry forward
  across wraps with their original dates, so a blocker's age no longer resets every session, and
  `plab-continue-session` displays them oldest-blocked-first.
- `plab-wrap-session` `resumed-from:` is now written only when `/plab-continue-session` performed the
  resume in the current session, never back-filled from memory, and omitted rather than guessed when
  no resume occurred. Both real logs in this repository carried an unresolvable cross-repo value from
  back-filling.
- The `plab-wrap-session` pre-wrap hygiene sweep's documentation-drift check now looks in both
  directions. It caught a version bumped with a stale usage doc, but not the inverse, content changed
  with no version bump, which is the drift that actually shipped in this repository. It now also
  reports a skill whose `HISTORY.md` has no entry for the version it currently ships.
- The `plab-wrap-session` path-existence Log Self-Check gate flagged bare filenames mentioned in
  prose as missing paths. In one observed wrap 6 of its 7 flags were false positives. It now checks
  only citations that assert a location: one carrying a path separator must exist as written, and a
  backtick-wrapped citation with no separator is resolved against the repo root and passes silently
  when it does not resolve.

## [0.3.0] - 2026-08-24

Three skills arrive from a private library, and the documentation correctness pass that preceded them.

**What changes for you.** The plugin now covers the whole path from an empty repository to a taggable
release. `plab-init-project` 1.3.0 scaffolds agent infrastructure into a repo, `plab-spec` 1.2.1
writes the acceptance criteria a feature is judged against, and `plab-release-plan` 1.3.0 aggregates
effort folders into a release and decides whether it can ship. All three were previously private, so
`docs/internal/release-plans/` in this repository documented a skill nobody could install; that is now
fixed. Five skills becomes eight.

**All three are manual-invocation only.** They ship with `disable-model-invocation: true` and never
fire on their own: type `/plab-spec`, `/plab-release-plan` or `/plab-init-project`. Two of them
auto-triggered in the private library and no longer do, which is a deliberate behavior change.
"spec", "init", "set up project" and "plan the release" are ordinary words in conversation about a
repository, and all three skills write files into it.

**What does not change.** The five existing skills are untouched by the migration. No skill gained or
lost a capability, and `plab-guide` 2.2.2 remains correctness only.

### Added

- `plab-spec` 1.2.1, migrated from a private upstream. Writes a `spec.md` into a per-effort folder
  under `docs/internal/release-plans/`, with frontmatter, an agent-updated Task Summary block,
  numbered acceptance criteria each cited to a source, and an append-only Revisions section.
- `plab-release-plan` 1.3.0, migrated from a private upstream. Five subcommands (`--create`,
  `--promote`, `--demote`, `--update`, `--gate`) over a release folder whose aggregation table is
  generated from disk rather than hand-edited. Refuses to add or modify acceptance criteria.
- `plab-init-project` 1.3.0, migrated from a private upstream. Three profiles (`minimal`, `standard`,
  `public`), non-destructive and idempotent. Pairs with the session skills already in this plugin:
  it scaffolds the `_local/_session-logs/` that `plab-wrap-session` writes and `plab-continue-session`
  reads.

### Changed

- References inside the three migrated skills now name what exists in this environment. The retired
  `jp-implementation-plan` becomes `/superpowers:writing-plans` in nine places, the retired
  `jp-skill-builder` becomes `/skill-creator`, and sibling references name their `plab-` twins.
  `plab-init-project`'s AGENTS.md and CLAUDE.md seed templates named session skills that a reader
  outside the maintainer's machine could not install; they now name `plab-wrap-session` and
  `plab-continue-session`.
- `docs/internal/release-plans/README.md` and `release-checklist.yaml` pointed at `/jp-release-plan`,
  a skill no reader of this public repository could install. Both now name `/plab-release-plan`.
- The plugin description in `library.json` enumerated four capability areas and now covers
  specification, release planning, and project scaffolding as well.

### Fixed

- `plab-guide` 2.2.2: `scripts/regression-test.sh` asserted a 2-page render and would have failed a
  legitimate 1-page baseline, contradicting the one-or-two-page contract `render-pdf.sh` has enforced
  since v2.0.0. It now accepts 1 or 2 pages and reports the actual count.
- `plab-guide` 2.2.2: `references/quick-ref-html-patterns.md` repeated "exactly 2 pages" in its G-8
  row and listed a 1-page result as a page-count failure. The per-page ink floor is the gate; page
  count alone is not.
- `plab-guide` 2.2.2: `SKILL.md`'s failure table said "Em-dash leaks past sweep". There is no sweep.
  G-11 is a written-discipline rule verified by grep, as the same file's gate list already stated.
- Usage docs for all five skills carried stale version lines, by as much as three minor versions
  (`plab-guide` read 1.6.0 against a shipped 2.2.1). The root README table was stale for the two
  skills v0.2.0 bumped.
- `plab-ai-review` usage docs documented two modes. `--close` shipped in 1.2.1 and was undocumented,
  along with its `--backlog` flag, its confirmation gate, and its refusal to overwrite an existing
  archive.
- `plab-guide` usage docs documented `scripts/em-dash-sweep.sh`, which does not exist in this
  repository and described an auto-rewrite that gate G-11 explicitly rejects. Replaced with the grep
  check the gate actually uses. Six further places claimed a fixed 2-page output.
- `plab-strategy-brief` usage docs did not mention output location anywhere, though
  `_output/plab-strategy-brief/` has been the default since v1.0.1.
- The root README's session-log section did not mention that `--organize` files closed months into
  `YYYY-MM/` subfolders, or that resume reads the flat store and those folders as one set.


## [0.2.0] - 2026-08-18

Session-log stores can now be archived by month without breaking resume.

**What changes for you.** `/plab-wrap-session --organize` files logs from closed months into
`YYYY-MM/` subfolders, so a store that has been running for a year is browsable again. The current
and previous month stay flat, nothing moves without your confirmation on that specific plan, and
nothing is ever deleted. You do not have to remember the command exists: deep and final wraps now
report unfiled logs and offer to file them, the same way they already offer to push a commit or fix
a stale version line. Resume keeps working throughout, because `/plab-continue-session` reads the
flat store and the month folders as one set ordered by filename.

**What does not change.** New logs are still written flat to
`_local/_session-logs/YYYY-MM-DD_HH-MM_<llm>_<title>.md`. No mode, section, template, or frontmatter
field moved, and nothing you have already written needs migrating. Archiving is opt-in and
reversible: the organizer only ever moves files.

**One ordering note.** The reader had to learn month folders before anything could be filed into
one, so both skills ship together in this release. A store organized by this version and opened by an
older install would read as empty; that case now reports the version skew and points at
`/plugin update` rather than offering to start fresh.

### Added

- `plab-wrap-session` 1.5.0: `--organize` mode, backed by
  `skills/plab-wrap-session/scripts/organize-logs.py`. Dry run by default, idempotent, move-only,
  never deleting. The month comes from the filename prefix rather than mtime, because mtime is wrong
  after any copy or restore and the filename is the log's identity. Collisions skip the file and exit
  non-zero instead of overwriting.
- `plab-wrap-session` 1.5.0: hygiene sweep Check 5 reports unfiled logs and proposes filing them
  under the existing per-action confirmation protocol. The check calls the organizer in dry run, so
  the sweep's read-only detection phase and the operation it proposes are one code path.
- `plab-wrap-session` 1.5.0: `skills/plab-wrap-session/scripts/test-organize-logs.py`, 34 fixture
  checks with a pinned date covering dry-run inertness, the hot window across a year boundary,
  idempotence, `_capture/` isolation, collision safety, a missing store, and the discovery contract
  itself.
- `plab-wrap-session` 1.5.0: a worked example with real captured output at
  `skills/plab-wrap-session/examples/organize-logs-walkthrough.md`.
- `plab-continue-session` 1.3.0: discovery reads `YYYY-MM/` month folders alongside the flat store as
  one pooled corpus. It is a date-shaped allowlist exactly one level deep, never a recursive walk, so
  `_capture/` and any future deliberately-hidden subdirectory stay outside the corpus.
- `plab-continue-session` 1.3.0: an empty top level with month folders present is now reported as
  version skew, naming `/plugin update`, instead of "no prior session log found".

### Fixed

- `plab-continue-session` 1.3.0: a stray Markdown file in the log store could be resumed from.
  Selection globbed `*.md` and took the lexically last name, so a `README.md` or `notes.md` outranked
  every dated log. Both shell pipelines now match the `YYYY-MM-DD_` prefix. Latent until now;
  `--organize` makes it reachable by establishing that the store may hold non-log Markdown.

### Changed

- `plab-wrap-session` 1.5.0: session logs are cited by filename, never by directory-qualified path,
  in `resumed-from:` and in prose alike. A path-qualified reference breaks when the log is archived;
  a filename does not, which is why archiving needs no link-rewriting step.

## [0.1.2] - 2026-08-18

Correctness and bookkeeping. No new capability, but two of these change day-to-day behaviour.

**What changes for you.** Asking "what did we do?" or "where were we?" no longer risks launching a
session-log write or a resume ritual. Both skills listed those status questions as triggers, so a request
for an answer could be answered with a procedure instead. You now get the answer. Separately, quick-mode
and blocked-mode wraps stop producing logs that the wrap skill's own self-check rejects, so the fast path
is usable rather than quietly emitting output that fails its own gate. The wrap skill's description is 34
characters shorter, which is context you stop paying for in every session.

**What does not change.** No mode, section, template structure, or output format moved. A log written by
1.4.0 reads identically to one written by 1.4.1, and `/plab-continue-session` parses both the same way.
Nothing you have already written needs migrating.

### Fixed

- `plab-continue-session` 1.2.1: the skill body listed "where were we" and "what were we doing" as
  triggers, contradicting its own description, which refuses to fire on status questions. A narrowed
  description stops the skill firing; a stale body told it to proceed once it had. Both now agree.
- `plab-wrap-session` 1.4.1: dropped "what did we do" from the trigger list. It is a request for an
  answer, not a request to write a session log, and it is the same over-trigger class already removed
  from `plab-continue-session`. The description is shorter as a result.
- `plab-wrap-session` 1.4.1: the Quick and Blocked session-log templates omitted `machine:`, and the
  SKILL.md frontmatter block omitted `type:`, both of which the frontmatter schema places in Tier 1 and
  the skill's own self-check requires in every mode. An agent following either light template produced a
  log the skill would reject.
- Usage documentation for `plab-continue-session` opened with a description two rewrites out of date and
  documented a field list that predated the 1.2.0 extraction changes.
- Removed ten dangling references to `/jp-init-project`, `jp-implementation-plan`, and `jp-skill-builder`
  across both skills' usage docs. None of the three ships in this plugin. The v0.1.1 sweep looked for
  private folder paths and did not look for private skill names.

### Notes

`plab-continue-session`'s description was rewritten on 2026-08-17 in commit `38a75f0` and shipped inside
v0.1.1 with no version bump, no history entry, and no changelog line. Its 1.2.1 history entry records that
retroactively. The hygiene check that would have caught it is one-directional and is scheduled for a
later release.

## [0.1.1] - 2026-08-17

### Fixed

- Removed four dangling references to a private development folder (`docs/internal/agent-skills-published/...`) that the migration's mechanical rename had rewritten rather than deleted. Affected `plab-guide`'s theme reference and regression script, and the `plab-guide` and `plab-ai-review` usage docs.
- `scripts/regression-test.sh` no longer points at a path that cannot exist in this repository. Baseline bundles are not shipped; the script now accepts your own via `PLAB_GUIDE_EXAMPLES_DIR` and exits 2 with a clear message when absent.
- `references/quick-ref-theme.md` described two source-of-truth templates kept in sync, when only one ships here.

## [0.1.0] - 2026-08-17

### Added

- Initial public release with five skills: `plab-wrap-session` 1.4.0, `plab-continue-session` 1.2.0, `plab-strategy-brief` 1.1.1, `plab-guide` 2.2.1, `plab-ai-review` 1.2.1.
- Shared plugin-root utilities: `lib/render-mermaid.py`, `references/diagrams.md`, `references/decisions-section.md`.
- Per-skill usage documentation under `docs/skills/`.
- `library.json` as the canonical manifest, with native Claude Code and Codex manifests generated from it.

### Notes

Skills were previously developed in a private library and carry their version numbers forward unchanged. Per-skill `HISTORY.md` files start at the migrated version and record what changed for public release; earlier history remains private.

The default output root for generated artifacts is `_output/<skill-name>/`, replacing a brand-named folder used privately.
