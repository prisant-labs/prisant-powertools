---
id: DS-03
title: "Implementation plan: plab-docs-refresh"
type: implementation-plan
status: in-progress
created: 2026-12-14
updated: 2026-12-15
linked-spec: spec.md
linked-release: null
ac-coverage: complete
phase-count: 9
---

# Implementation plan: plab-docs-refresh

Steps use checkbox syntax and phases run in order. A phase is done when every step is ticked and its Verification command has been run and its output quoted. Line numbers below were read on 2026-12-14 at commit 9461bfc; re-verify each one before editing, because a sibling effort landing in between moves them.

**Goal:** `/plab-docs-refresh` finds the documentation in a repository that is no longer true. A stdlib-only script, `lib/docs-check.py`, makes every mechanical check on every document the documentation map names, with no model. A Sonnet judge reads only the documents changed since the latest version tag. The skill applies, on a branch, only the fixes the script found and computed from the repository, re-checking each target line first. It asks about every other finding with a patch and a confidence, and it never edits `CHANGELOG.md`. The same script runs read-only from `plab-ship`, from `plab-wrap-session` and from a report-only Gate step.

**Spec:** `spec.md`, decisions D1 (option D), D2 (option D) and D3 (option C), all decided 2026-12-12.

**Shared architecture:** this plan agrees with the three-skill architecture in which DS-03 builds first. It owns `lib/docs-map.py`, `lib/docs-check.py` and `.github/docs-budgets.json`. `lib/docs-kinds.py` belongs to DS-01 and `screen-pages.py` to DS-02, and neither is built here.

**Target version:** `plab-docs-refresh` 1.0.0 (a new skill, manual-only), `plab-ship` 1.3.0, `plab-wrap-session` 1.13.0 and `plab-audit` 1.1.2. Versions stay under Unreleased in `CHANGELOG.md` and `HISTORY.md`. Releasing is not part of this plan.

**Global constraints:**
- No em-dash (U+2014) or en-dash (U+2013) in any file this plan touches. One paragraph per line, never hard-wrapped. Where a test needs a dash, build it at run time from `chr(0x2014)` and never type it.
- `lib/docs-map.py`, `lib/docs-check.py` and both skill scripts are stdlib-only Python with the repository's exit contract: 0 clean, 1 findings, 2 broken. Exit 2 is never read as clean.
- `lib/docs-check.py` and `lib/docs-map.py` write nothing in the working tree. A test hashes the tree before and after.
- Every agent the skill launches names its model. The judge is `sonnet`. Nothing inherits the session model.
- Every encoding boundary pins `encoding="utf-8"`, because this maintainer's machine defaults to cp1252.

**Pull request grouping.** P1 ships alone. P2, P3 and P4 ship as one pull request or three, in order. P5 ships alone once P4 has landed, because the callers need only the script. P6, P7 and P8 ship together as one pull request, because `scripts/version-parity-check.py` and the toolkit gate fail on a skill folder that has no SKILL.md, no library entry or no documentation row. P9 runs after that pull request merges.

## Open risks

These are the places where this plan makes a reading the spec does not state. Each is a decision for the maintainer if he disagrees, and none changes an acceptance criterion.

1. **AC-4 read literally would flag every output-location mention.** This repository's documents routinely write "lands in `_local/_status/`", and that folder is gitignored. The plan reports a tracked document that cites a gitignored *file* (a path with an extension) in a sentence that does not describe an output location, and does not report a bare folder or an output-location sentence. P9 counts the false alarms this reading still produces. If the maintainer wants the literal reading, it is one guard (`guard_output_location`) removed.
2. **AC-7 does not say what a "gap" is.** The plan defines two. A version number claimed for a skill outside the three places `scripts/version-parity-check.py` reads (L2, L3, L5) is a gap in that gate. A dash in a file that `scripts/check-dashes.py` excludes by name is a gap in that gate, reported as `unverified` because the one current exclusion is deliberate.
3. **A document that declares itself unfinished cannot assert the present.** In a file whose frontmatter says `status: draft` or `status: in-progress`, a missing path, flag or name is reported as `unverified`, never as false. Without this rule the plan, the specs and the other three docs-skill plans would each report their own future files. This is the plan's reading of AC-1's "a mention the checker cannot classify".
4. **Only a false claim sets exit 1.** An `unverified` entry is listed and leaves the exit code at 0. The spec's contract is silent on this, and a Gate step that can only fail on exit 2 does not depend on the choice.
5. **The sample lives in `lib/examples/docs-check-sample/`, not in a skill folder.** P2 to P4 ship before the skill exists, and a `skills/plab-docs-refresh/` folder with no SKILL.md fails the toolkit gate. The documentation map's `*/examples/*` glob already marks the folder as not documentation, so the repository's own run never reads the planted findings.
6. **`AGENTS.md` has a fixed limit of 24,576 bytes, and Codex stops reading at 32,768.** Codex counts the bytes on disk, so a Windows checkout with CRLF line endings reaches the cut one byte per line sooner. Size is therefore the committed size (`git cat-file -s HEAD:AGENTS.md`) plus one per line. The file was trimmed to 20,373 bytes and 159 lines (20,532 by this rule) on 2026-12-15, which leaves about 4,100 bytes for the three docs skills together. Each skill's entry is three or four sentences, and its reason for being manual-only goes in `docs/status-skills.md`, not in `AGENTS.md`. Nothing in this plan raises the limit.
7. **The latest-version-tag logic exists twice.** `derive-ship-facts.py` already sorts version-shaped tags. `lib/docs-check.py` needs the same rule, and moving it into `lib/docs-map.py` would widen P1 beyond the map. P3 copies the rule and tests it against the same two traps (a `pre-merge/*` backup tag and a floating `v1`). A later cleanup can merge them.
8. **The count and version-claim patterns are tuned on this repository's real lines.** P2 and P3 list the exact lines each pattern must match. The patterns will need adjusting when P9 shows real false alarms, and that adjustment is a follow-up change to the sample as well.

---

## Completion Status

| Phase | Goal | Fulfills AC | Owner | Status |
|---|---|---|---|---|
| P1 | The documentation map has one home in `lib/`, and `plab-ship` loads it from there | AC-8 (part: the map every mechanical run reads) | agent | Complete |
| P2 | The check script finds dead paths, unknown flags and skill names, stale counts and ignored-file citations, and proves each rule can fail | AC-1, AC-2, AC-3, AC-4, AC-6 (part: the five fields), AC-10 (part) | agent | Complete |
| P3 | The check script reports gate gaps and agent documents over their size limit, names the judge's scope, and reports only new findings against a baseline | AC-7, AC-8 (part: the judge's scope), AC-10 (part), AC-12 | agent | Complete |
| P4 | CI proves the check script and reports on the tree, failing only when the script is broken or an agent document is over its size limit | AC-10 (CI), AC-11 (Gate step) | agent | Complete |
| P5 | `plab-ship` and `plab-wrap-session` run the script read-only, and the audit's docs lens names it as owner | AC-11 (callers) | agent | Not started |
| P6 | Fixes are applied only when script-found, repository-computed and still matching, and the report is checked | AC-6, AC-9, AC-13 | agent | Not started |
| P7 | The skill runs the workflow: facts, judge, apply, ask, report | AC-5, AC-8 (the judge's scope in use), AC-9, AC-13 | agent | Not started |
| P8 | The skill is registered, counted and documented, and `AGENTS.md` stays under its size limit | AC-12 (the file fits), N/A otherwise (bookkeeping the repository's gates enforce) | agent | Not started |
| P9 | A live run on this repository passes both checkers, with its output quoted | AC-1 to AC-13 (evidence) | agent | Not started |

---

## Phase 1: The documentation map has one home

**Goal:** `lib/docs-map.py` holds the documentation map's rules, and `derive-ship-facts.py` loads them by path. In this repository, whose map file sets all four layers, `derive-ship-facts.py --json` reports a `doc_map` field identical to the one it reported before. A repository with no map file now leaves planning files out (DS-01 D8).

**Files:**
- Create `lib/docs-map.py`, `lib/test-docs-map.py`
- Modify `skills/plab-ship/scripts/derive-ship-facts.py`, `skills/plab-ship/scripts/test-ship-scripts.py`
- Modify `lib/README.md`, `scripts/run-tests.py`, `.github/workflows/gate.yml`
- Modify `skills/plab-ship/SKILL.md` (version only), `skills/plab-ship/HISTORY.md`, `library.json`, `docs/status-skills.md`, `docs/skills/plab-ship/README.md`, `CHANGELOG.md`

**Fulfills:** AC-8 (part)

**Steps:**
- [x] Record the baseline before editing anything. From the repository root, with a temp folder outside it: `python skills/plab-ship/scripts/derive-ship-facts.py --repo . --json --no-fetch --out <temp>/before.json`. P1's verification compares the `doc_map` field of this file with the one after the change.
- [x] Create `lib/docs-map.py`, stdlib only, no write to the working tree. It must hold: the constant `SETTINGS = ".claude/plab-ship.local.md"`; `DEFAULT_MAP` with the four keys and values now at `derive-ship-facts.py` lines 54 to 60 (`human`, `technical`, `agentic`, `not-docs`), plus `docs/internal/release-plans/*/*` and `docs/internal/ideas/*` at the end of `not-docs`, for DS-01 D8 (planning files are not documentation); `settings_map(repo)`, `matches(path, globs)` and `doc_map(repo)` moved unchanged from lines 320 to 358, so `doc_map` returns the same dict (`source`, `settings_file`, `globs`, `tracked_counts`); and two additions. `layer_of(path, globs)` returns `"not-docs"`, or the first of `technical`, `agentic`, `human` whose globs match, or `None`; it keeps the existing order rule, because `docs/internal/*` also matches the human `docs/*` glob. `mapped_files(repo, suffixes=(".md",))` returns a sorted list of `{"path": ..., "layer": ...}` for tracked files whose layer is not `None` and not `not-docs`. A small `git ls-files` helper pins `encoding="utf-8"`. A `main()` accepts `--repo <root> --json` and prints `{"doc_map": ..., "mapped_files": ...}`, exit 0, or `BROKEN: ...` and exit 2 when the folder is not a git repository. The module docstring states the three-state contract and that `.claude/plab-ship.local.md` is the one settings file, which keeps its name so existing settings keep working.
- [x] Create `lib/test-docs-map.py` in the style of `skills/plab-ship/scripts/test-ship-scripts.py` (a `check(name, ok, detail)` helper and a final `"%d checks, %d failed"` line, exit 1 on any failure and 2 on an exception). Build one throwaway git repository holding `README.md`, `docs/guide.md`, `docs/internal/spec.md`, `AGENTS.md`, `skills/plab-a/SKILL.md`, `evals/x/prompt.md`, `lib/examples/s/README.md`, `docs/internal/release-plans/INDEX.md`, `docs/internal/release-plans/_unassigned/X-01_x/spec.md` and `docs/internal/ideas/note.md`. Assert: the index is `technical`, while the spec under it and the idea note are not mapped (DS-01 D8); `docs/internal/spec.md` is `technical` and not `human`; `AGENTS.md` and the SKILL.md are `agentic`; `README.md` and `docs/guide.md` are `human`; `evals/x/prompt.md` and `lib/examples/s/README.md` are not mapped; `source` is `detected`; a settings file with `human: README.md` flips `source` to `settings` and narrows the human layer; `mapped_files` lists only `.md` files; a folder that is not a repository exits 2 with `BROKEN`. Add a mutation check: load the module's source text, swap the order tuple `("technical", "agentic", "human")` in `doc_map` and `layer_of` for `("human", "agentic", "technical")`, execute the mutated source, and assert the order test now fails. This is the canary that the order rule is guarded.
- [x] Edit `skills/plab-ship/scripts/derive-ship-facts.py`. Replace the docstring block at lines 27 to 32, which reads `THE DOCUMENTATION MAP` through `so the skill can propose the map in its record.`, so its last sentence is followed by: "The rules live in `lib/docs-map.py`, which the documentation check shares, and this script loads that file by path." Remove `import fnmatch` (line 38) and add `import importlib.util` beside the other imports. Remove `SETTINGS = ".claude/plab-ship.local.md"` (line 51) and the whole `DEFAULT_MAP = {...}` block (lines 54 to 60). After the `GATHER = ...` line (line 48) add `DOCS_MAP_PATH = Path(__file__).resolve().parents[3] / "lib" / "docs-map.py"`. Replace `settings_map`, `matches` and `doc_map` (lines 320 to 358) with:

```python
def docs_map():
    if not DOCS_MAP_PATH.is_file():
        raise Broken("the shared documentation map is missing: %s" % DOCS_MAP_PATH)
    spec = importlib.util.spec_from_file_location("plab_docs_map", DOCS_MAP_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def doc_map(repo):
    return docs_map().doc_map(repo)
```

  `derive()` still calls `doc_map(repo)` at its existing call site, so nothing else changes. `Broken` is defined at line 82, before any call, so the order is safe, and `main()` already maps `Broken` to exit 2.
- [x] Edit `skills/plab-ship/scripts/test-ship-scripts.py`. After the line `check("a detected map says so", data["doc_map"]["source"] == "detected")` in `test_facts`, add checks that `derive-ship-facts.py` source holds no `DEFAULT_MAP =` and does name `docs-map.py`. Then add a canary that copies `derive-ship-facts.py` alone into `<tmp>/skills/plab-ship/scripts/`, runs it against the fixture repository, and asserts exit 2 with `the shared documentation map is missing`.
- [x] Bump `plab-ship`: in `skills/plab-ship/SKILL.md`, `version: "1.2.0"` becomes `version: "1.3.0"` and `updated: 2026-12-12` becomes `updated: 2026-12-14`. In `skills/plab-ship/HISTORY.md` insert, above the 1.2.0 row, `| 1.3.0 | 2026-12-14 | Unreleased | changed | The documentation map moved to \`lib/docs-map.py\`, shared with the documentation check. \`derive-ship-facts.py\` loads it by path and reports the same \`doc_map\`. |`, and above the `## 1.2.0 - 2026-12-12` section add a `## 1.3.0 - 2026-12-14` section with the same sentence and one line on the proof (the byte-identical `doc_map`). Change `"version": "1.2.0"` to `"1.3.0"` in `library.json` at the `plab-ship` entry (line 144). In `docs/status-skills.md` change the At a glance row `| \`plab-ship\` | 1.2.0 |` and the heading `### \`plab-ship\` 1.2.0, explicit only` to 1.3.0. In `docs/skills/plab-ship/README.md` change line 3, `**Version:** 1.2.0`, to `**Version:** 1.3.0`.
- [x] Add the `lib/README.md` row after the `session-logs.py` row: `| \`docs-map.py\` | The documentation map: the four layer globs, the optional \`.claude/plab-ship.local.md\` override, which layer a path belongs to, and the list of mapped documents. Stdlib only, reads and never writes, loaded by file path. Its fixture suite is \`test-docs-map.py\` | \`plab-ship\`, and the documentation check from P2 | plab-docs-refresh (DS-03) |\`. Add \`docs-map.py\` to the toolchain table with required tool \`git\` and "ships with git".
- [x] Add `python3 lib/test-docs-map.py` to `COMMANDS` in `scripts/run-tests.py`, immediately after `"python3 lib/test-session-logs.py",`. Add the matching step to `.github/workflows/gate.yml` in the `document-gates` job, immediately after the step named `The shared session-log rules`: `- name: The shared documentation map`, `if: always()`, `run: python3 lib/test-docs-map.py`, with a one-line comment naming DS-03.
- [x] Add one bullet under `### Changed` in `CHANGELOG.md`'s `## [Unreleased]` section: "**`/plab-ship` reads its documentation map from `lib/docs-map.py`.** The map moved so the documentation check can share it. In a repository with no map file, specs, plans, release plans and idea notes under `docs/internal/` no longer count as documentation."

**Verification:** `python lib/test-docs-map.py && python skills/plab-ship/scripts/test-ship-scripts.py && python scripts/run-tests.py --check-gate` exits 0. The first two print `N checks, 0 failed`, and the third prints `CLEAN: run-tests.py and the dash-check and document-gates jobs name the same 42 command(s).` Then run `python skills/plab-ship/scripts/derive-ship-facts.py --repo . --json --no-fetch --out <temp>/after.json` and confirm the `doc_map` objects in `before.json` and `after.json` are equal (compare with `python -c` reading both files, or by eye with `jq .doc_map`). Finally, with the order tuple swapped in a scratch copy of `lib/docs-map.py`, `lib/test-docs-map.py` fails and names the order check; quote that failure.

**Result, 2026-12-15.** `lib/test-docs-map.py` prints `16 checks, 0 failed` and `test-ship-scripts.py` prints `56 checks, 0 failed`. `run-tests.py --check-gate` names 42 commands on both sides. The `doc_map` facts of this repository are equal before and after. Two differences from the steps above: the layer order is one constant, `LAYER_ORDER`, instead of two tuples, so the order canary swaps one line; and a second canary removes the two planning-file globs and confirms that the check for them fails. The steps' dates and the `plab-ship` text were written with the build date, 2026-12-15. One thing the steps missed, found by the Codex review of the pull request: `ship-check.py` kept its own copy of the exclusions, so it now reads the shared map for rule R8, and its self-test proves both the exclusion and a repository's own override.

---

## Phase 2: The check script finds the five mechanical kinds

**Goal:** `python lib/docs-check.py --repo <root> --json` reads every document the map names and reports, with no model, each path, skill name, flag, count and ignored-file citation that is false. A committed sample plants one finding of each kind beside a lookalike that must stay clean, and the self-test proves each rule fails when removed.

**Files:**
- Create `lib/docs-check.py`, `lib/test-docs-check.py`
- Create `lib/examples/docs-check-sample/README.md` (what the sample is and how the self-test builds it), `lib/examples/docs-check-sample/tree/` (the files below)
- Modify `lib/README.md`

**Fulfills:** AC-1, AC-2, AC-3, AC-4, AC-6 (part), AC-10 (part)

**Steps:**
- [x] Create `lib/docs-check.py` with this command line: `--repo <root>` (default `.`), `--json`, `--files <path> ...`, `--all`, `--self-test`. P3 adds `--baseline`, `--report-only` and the budgets. It loads `lib/docs-map.py` by path with the same `importlib` pattern as `skills/plab-continue-session/scripts/list-candidates.py` (lines 32 to 47), and exits 2 naming the path when the file is missing. Exit 0: the self-test proved and no false claim was found. Exit 1: the self-test proved and at least one finding has `status: "false"`. Exit 2: the self-test failed, the folder is not a git repository, or a file could not be read. Every run that is not `--self-test` runs the self-test first, so a blind rule never reports clean.
- [x] Segment each mapped `.md` file into lines classified `fence` (inside a ``` or ~~~ block), `frontmatter`, `table`, `heading` or `prose`, and mark each line's region as `history` when it is inside `HISTORY.md`, or inside a `CHANGELOG.md` section whose heading matches `^## \[\d+\.\d+\.\d+\] - \d{4}-\d{2}-\d{2}`. The `## [Unreleased]` section is not history. A document whose frontmatter has `status: draft` or `status: in-progress` is flagged `unfinished`. All claims are read from backtick spans and markdown link targets only, never from bare prose, because this repository already learned (D-12, path-citation precision) that a literal prose matcher scored 13 flags with 11 false alarms.
- [x] Define the guards as one table, `GUARDS = {...}`, one entry per line so a test can replace a single line: `"fence"` (the claim is on a `fence` line), `"example-sentence"` (the sentence holds `for example`, `e.g.`, `such as`, `placeholder`, `hypothetical`, `does not exist`, `no such`, `not a real`, `deliberately missing`, `invalid`, `would be`, or a template token such as `<name>`, `YYYY`, `NN`, `X-NN`), `"history"` (the region is `history`, or the sentence holds `was`, `were`, `formerly`, `previously`, `renamed from`, `removed`, `retired`, or a date or `v\d` release cue), and `"output-location"` (the sentence holds `writes`, `written to`, `output`, `lands in`, `saved to`, `stored in` or `gitignored`). A guard returns true to suppress the finding.
- [x] Define `RULES` as a list with one tuple per line, `("path-missing", rule_path_missing),` and so on, so a test can delete one line. P2 adds five:
  - `path-missing` (AC-1). A candidate is a backtick span or link target that contains `/` or ends in a known extension (`.md .py .json .yml .yaml .sh .mjs .js .toml .txt`), after stripping `#anchor` and `:line`. Reject URLs, `~`, absolute and drive-letter paths, and anything holding `* ? < > { } $` or `...`. Resolve against the citing document's folder, then the repository root. If neither exists the finding is `path-missing`, unless a guard suppresses it. On an `unfinished` document it is `unverified`. A candidate whose first folder is gitignored goes to `ignored-cite` and never to this rule.
  - `name-missing` (AC-2, names). A backtick span `plab-[a-z0-9-]+` not followed by `.` and a letter or `/` (so `plab-ship.local.md` is not a name), with no `skills/<name>/` folder. Suppressed by `example-sentence` and `history`; a sentence holding `formerly`, `renamed` or `no longer` is `unverified`.
  - `flag-missing` (AC-2, flags). A backtick span matching `--[a-z][a-z0-9-]*` in a sentence naming exactly one `plab-` skill. The skill's defined flags are the `--` tokens in its `SKILL.md` `argument-hint` plus every `--` token in its `scripts/*.py` and `scripts/*.sh`. A sentence naming two or more skills is `unverified`; a sentence naming none is ignored, because a flag of git is not a skill's flag.
  - `count-stale` (AC-3). Compare against `len(skills/*/SKILL.md)` for the total and against the number of those files whose frontmatter carries `disable-model-invocation: true` for the manual-only count. A count word is `one` to `twenty-nine` in any case or digits. Total patterns must match each of these current lines, and the P2 sample reproduces each shape: `Fifteen general-purpose agent skills` (AGENTS.md line 7), `Eight of the fifteen ship with` (AGENTS.md line 9), `**Fifteen agent skills for the work around the work.**` (README.md line 5), `| **Skills** | 15: seven auto-discoverable, eight manual-only |` (README.md line 162), `the fifteen skills, one folder each` (README.md line 173) and `**Skills:** 15 (7 auto-discoverable, 8 explicit-invocation only)` (docs/status-skills.md line 5). A count noun phrase with no recognised scope is `unverified`. A match in a `history` region, or in a sentence with `as of`, `since`, `at v`, `in v` or a date, is suppressed.
  - `ignored-cite` (AC-4). A candidate path with an extension whose first folder is ignored by `git check-ignore`, in a sentence not suppressed by `output-location` or `example-sentence`. A bare folder reference is ignored.
- [x] Each finding is a dict with exactly these keys: `id` (`<rule>:<file>:<line>:<first 8 hex of sha1 of the claim>`), `rule`, `status` (`false` or `unverified`), `file`, `line`, `claim` (the line as written), `span` (the matched token), `evidence` (a sentence stating why it is false, with the computed facts), `fix` (`null`, or `{"old": <full line>, "new": <full line>, "auto": true|false, "basis": "<why this is computed from the repository>"}`) and `proposal` (text, used when `fix` is null), and `gate` (`null` until P3). A `count-stale` finding carries an `auto: true` fix whose `new` line swaps the count word for the computed one, keeping the word's case (`Fifteen` becomes `Sixteen`) and keeping digits as digits. A `path-missing` finding carries an `auto: true` fix only when `git log --diff-filter=R -M --name-status` maps the old path to exactly one existing path; every other finding has `auto: false` or `fix: null`.
- [x] Output. With `--json`: one object `{"schema": 1, "repo": ..., "head": ..., "map": {"source": ...}, "latest_version_tag": null, "findings": [...], "checked": {"documents": N, "rules": [...]}}` with findings sorted by file, line, rule so two runs on one commit are byte-identical. Without `--json`: one line per finding, `<file>:<line>  <rule>  <status>  <claim, trimmed to 100 characters>`, then a summary line. `--files <path> ...` restricts what is reported to the named files; counts and gitignore state still come from the whole repository.
- [x] Create the sample tree under `lib/examples/docs-check-sample/tree/`. It contains `.gitignore` (the single line `private/`), `AGENTS.md`, `README.md`, `CHANGELOG.md`, `docs/guide.md`, `skills/plab-a/SKILL.md` (frontmatter with `argument-hint: "[--known]"` and `metadata.version: "1.1.0"`), `skills/plab-b/SKILL.md` and `scripts/check-dashes.py` (P3 uses it). The self-test copies the tree to a temp folder, runs `git init`, adds the files with a pinned identity and pinned dates, commits, tags `v1.0.0`, then in a second commit adds `skills/plab-c/SKILL.md` and edits `docs/guide.md`. It writes `private/notes.md` after the commit, because an ignored folder cannot be committed. The tree holds these planted findings, each with its lookalike:

| Rule | Planted (must be reported) | Lookalike (must stay clean) |
|---|---|---|
| `path-missing` | README prose: `` the file `skills/plab-x/missing.md` holds the rules `` | the same path inside a fenced block, and the sentence "for example `skills/plab-demo/example.md` does not exist" |
| `name-missing` | `` run `plab-ghost` first `` | "the skill `plab-ghost2` does not exist" |
| `flag-missing` | `` `plab-a` accepts `--no-such-flag` `` | "`plab-a` has no `--no-such-flag` option", and `--no-such-flag` inside a fence |
| `count-stale` | AGENTS.md: `Two general-purpose agent skills` while three `SKILL.md` files exist | CHANGELOG.md's `## [1.0.0] - 2026-01-01` section: "Added two skills" |
| `ignored-cite` | README: `` see `private/notes.md` for the details `` | "the output is written to `private/`" |

- [x] Implement `--self-test` as these assertions, each naming its rule on failure: with all rules, each planted finding is present with every key in the finding shape non-empty (AC-6); no lookalike is reported; the run reports `AGENTS.md`'s stale count (AC-8's scenario, since `AGENTS.md` is unchanged since the tag); a second run is byte-identical (the determinism requirement); the temp tree's hash is unchanged by the run. On success print `CLEAN: canary proved, 5 rules, 5 planted findings found, 5 lookalikes clean.` and exit 0. On any failure print `BROKEN: <what>` and exit 2.
- [x] Create `lib/test-docs-check.py` with the same helper style. It runs `docs-check.py --self-test` and expects exit 0. Then, for each rule, it copies `lib/docs-check.py` and `lib/docs-map.py` into a scratch `lib/`, deletes that rule's one line from `RULES`, runs the mutated script's `--self-test`, and asserts exit 2 and that the output names the rule. For each guard it replaces that guard's one line in `GUARDS` with `lambda *a, **k: False` and asserts exit 2 naming a lookalike. It asserts a folder that is not a repository exits 2, and that the real repository run exits 0 or 1 and never 2.
- [x] Add a `docs-check.py` row and a `lib/examples/` note to `lib/README.md`, beside the P1 row: "The mechanical documentation check: dead paths, unknown flags and skill names, stale counts, citations of ignored files; later phases add gate gaps and size limits. Stdlib only, reads and never writes. Fixture suite `test-docs-check.py`; sample under `examples/docs-check-sample/`."

**Verification:** `python lib/docs-check.py --self-test` prints `CLEAN: canary proved, 5 rules, 5 planted findings found, 5 lookalikes clean.` and exits 0. `python lib/test-docs-check.py` prints `N checks, 0 failed` and exits 0, and that run includes, for every one of the five rules and every guard, an assertion that the mutated copy exits 2. Quote the output of the run that deletes the `("count-stale", rule_count_stale),` line: `BROKEN: ... count-stale ...`, exit 2.

**Result, 2026-12-15.** Phases 2, 3 and 4 were built together and ship as one pull request, which the grouping above allows, because the script is of no use until the Gate runs it. `lib/docs-check.py --self-test` prints `CLEAN: canary proved, 8 rules, 10 planted findings found, 14 lookalikes clean.` and `lib/test-docs-check.py` prints `39 checks, 0 failed`, which includes deleting each rule and switching off each guard in turn.

The first run on this repository reported 30 false claims and 219 unverified ones. All 30 were read by hand: one was true. The three that carried a computed fix were all wrong. The rules were then changed as listed below, and the run now reports 0 false and 22 unverified. The true one, a release checklist in `docs/internal/planning-artifact-model.md` that named a page that never existed, is corrected in the same pull request.

Two checks guard against rules that are quiet only because they were tuned here. In a throwaway clone, two samples of 40 cited files were deleted one at a time: 220 of the 236 lines that cite them were reported, 195 of them as false. Removing three skills in turn reported 49 of 55 mentions, 42 as false, and every stated total. Renaming four flags reported 37 mentions, but only 1 as false, because most flag mentions do not name their skill. A removed flag therefore reaches the reader as `unverified`. Ten other repositories were read as well, which found a crash on a git pathspec and showed that dated records cause most false alarms. A repository with no documentation map still gets many alarms, because its plans are read as documentation.

The rules differ from the steps above in these ways:

- **A bare file name is not a path.** `package.json` in a backtick span is reported only when git records that a file of that name was tracked here once, and then as `unverified`.
- **A skill's page describes the project the skill runs in.** On such a page, a folder that is neither `skills/` nor one of that skill's own is not a claim about this repository, and a citation of an ignored file is `unverified`. A file the skill itself once held, or any `references/` file it cites, is the skill's own and is false when it is missing.
- **A conditional or future sentence makes a missing path `unverified`.** So does a sentence that names another repository.
- **A dated page is history.** A file named for a date, a version or a decision number records what was true then, and so does a quoted block that carries a date.
- **A flag with no skill in its sentence is tied to the section's heading or the page's skill,** and is then at most `unverified`. The steps ignored such a flag, which missed most real mentions.
- **Fixes on one line share one corrected line,** so applying one fix does not block the next.

---

## Phase 3: Gate gaps, size limits, the judge's scope and a baseline

**Goal:** the script also reports version claims and excluded-file dashes as gate gaps, reports every always-loaded agent document over its size limit, names which documents the judge must read, and can report only what is new against an earlier run.

**Files:**
- Modify `lib/docs-check.py`, `lib/test-docs-check.py`
- Create `.github/docs-budgets.json`
- Modify the sample tree under `lib/examples/docs-check-sample/tree/`

**Fulfills:** AC-7, AC-8 (part), AC-10 (part), AC-12

**Steps:**
- [x] Create `.github/docs-budgets.json` with `"rule"`, a one-sentence statement ("Each limit is fixed: new text fits under it by shortening or moving other text, and only the maintainer raises one, never to 32,768, where Codex stops reading."), and `"budgets": {"AGENTS.md": 24576, "CLAUDE.md": 1024}`. Measure both files first, as `git cat-file -s HEAD:<file>` plus the file's line count: after the trim of 2026-12-15 they are 20,532 and about 370. If either is already over its limit, stop and report it rather than raising the limit.
- [x] Add rule `budget-over` (AC-12) to `RULES`. It reads `.github/docs-budgets.json` (path overridable with `--budgets <file>`). It measures each file's bytes after normalizing CRLF to LF and adds one byte per line, so a Windows checkout and CI report the same size and that size is never smaller than what Codex reads. A missing file is not an error: the run records `budgets: not configured` in `checked`. Malformed JSON, a non-integer budget or a budget file that names a missing document is exit 2 or `unverified` respectively. A file over its budget is a finding: `status: "false"`, `claim` `AGENTS.md: 24,577 bytes`, `evidence` "AGENTS.md is 24,577 bytes and its limit is 24,576", `fix: null`, `proposal` "shorten the file, or move detail to the skill's page in `docs/skills/` or to `docs/status-skills.md`". A file at its limit is clean.
- [x] Add rule `version-claim` (AC-7). In a non-`history` mapped line, a backtick `plab-<name>` immediately followed by optional `v` and `\d+\.\d+\.\d+` (for example `` `plab-ship` 1.2.0 ``), where the sentence holds none of `from`, `since`, `was`, `were`, `through`, `until`, `added`, `introduced`, `first`, and the number differs from that skill's `metadata.version`. The finding carries `gate: {"name": "scripts/version-parity-check.py", "reason": "<file>:<line> is not one of the three places the gate reads (the At a glance table, the usage README's **Version:** line, the per-skill heading)"}` and a computed `auto: true` fix replacing the number. A claim on a line that is one of those three places is skipped, because the gate reads it and its own finding is the report.
- [x] Add rule `dash-excluded` (AC-7). Parse the `EXCLUSIONS` set from `scripts/check-dashes.py` with a regex for its quoted strings. A mapped file in that set that contains U+2014 or U+2013 (built with `chr()`, never typed) is reported as `status: "unverified"` with `gate: {"name": "scripts/check-dashes.py", ...}`, because the exclusion is deliberate; the proposal asks whether the exclusion is still wanted. A dash in a file the gate does read is not reported here, since the gate reports it.
- [x] Gate gaps are every finding with a non-null `gate`; `--json` also emits them under `gate_gaps`, and the text output prints a `GATE GAPS` block. A gap is reported in addition to the document fix, never instead of it (AC-7).
- [x] Judge scope (AC-8). Compute `latest_version_tag` as the highest tag on `HEAD` shaped `^v?\d+(\.\d+)+$`, sorted numerically (the same rule as `derive-ship-facts.py`'s `version_tags`, copied per Open risk 7). Changed files are `git diff --name-only <tag>` (which includes working-tree edits). A mapped document is in scope when it is in that set, or when one of its resolved path candidates is in that set or inside a changed folder. With no tag, every mapped document is in scope and `mode` is `"no-tag"`. `--all` sets `mode` to `"all"`. The JSON carries `"judge_scope": {"mode": ..., "tag": ..., "documents": [{"file": ..., "why": "changed since the tag" | "cites <path>" | "all"}]}`. The mechanical rules never read `judge_scope`; they always cover every mapped document.
- [x] `--baseline <json>` (the delta mode DS-02's sweep needs). Read an earlier `--json` output. A finding's key is `rule|file|span|sha1(evidence)`, with no line number, so an edit that shifts lines does not make old findings new. Print and count only findings whose key is absent. A baseline that is not valid JSON, or whose `schema` differs, is exit 2. The exit code follows the remaining findings.
- [x] `--report-only`. Prints the human text form and exits 0 when the self-test proved, whether or not findings exist, with one exception: a `budget-over` finding exits 1 (AC-11, AC-12). It exits 2 when the self-test fails or the run is broken. This is what the Gate step runs. Test both halves: a fixture with a stale count exits 0, and the same fixture with `AGENTS.md` one byte over its limit exits 1.
- [x] Extend the sample. Add to `docs/notes.md`: `` `plab-a` 1.0.0 is the current version `` (planted `version-claim`, while the skill says 1.1.0) and "`plab-a` 1.0.0 was the first version" (lookalike). Write, at self-test run time, `docs/dash.md` containing U+2014 built with `chr(0x2014)`, and name it in the sample's `scripts/check-dashes.py` `EXCLUSIONS` (planted `dash-excluded`, `unverified`); write `docs/dash2.md` with a dash that is not excluded (lookalike, reported by no docs-check rule). Add an `AGENTS.md` one byte over a fixture budget file `docs-budgets.json` the self-test writes, and the same file at its budget (AC-12's Given/When/Then, both halves). Extend the self-test's final line to `CLEAN: canary proved, 8 rules, 8 planted findings found, 8 lookalikes clean.`
- [x] Extend `lib/test-docs-check.py`. Mutation for each of the three new rules, as in P2. AC-8's scenario: the sample's second commit adds `skills/plab-c` and edits `docs/guide.md` and `README.md` cites `docs/guide.md`; assert the report holds `AGENTS.md`'s stale count while `judge_scope.documents` lists `docs/guide.md` and `README.md` (`cites docs/guide.md`) and does not list `AGENTS.md`; assert `--all` lists all three. Assert the tag trap: a `pre-merge/2026-12-14-x` tag and a floating `v1` placed on HEAD do not change `latest_version_tag`. Assert `--baseline` of a run against itself prints no findings, and that a baseline missing one finding reports exactly that finding. Assert `--report-only` exits 0 with findings present, and exits 2 when the budgets file is malformed JSON.

**Verification:** `python lib/docs-check.py --self-test` prints `CLEAN: canary proved, 8 rules, 8 planted findings found, 8 lookalikes clean.` and `python lib/test-docs-check.py` prints `N checks, 0 failed`, both exit 0. Quote the AC-12 pair from the test output (one byte over: reported with size and limit, `--report-only` exits 1; at the limit: clean, exits 0) and the output of the run that deletes the `("budget-over", rule_budget_over),` line (`BROKEN: ... budget-over ...`, exit 2). Then `python lib/docs-check.py --repo . --report-only` exits 0 on this repository and prints its findings; quote its summary line.

**Result, 2026-12-15.** The output is quoted under Phase 2, because the three phases share one script. At one byte over its limit a fixture `AGENTS.md` is reported with its size and its limit and `--report-only` exits 1; at its limit it is clean and the run exits 0. `version-claim` also skips a minimum version, such as `1.3.0+` or a sentence with "requires", because its first run offered to "correct" two of those. A budgets file that names a missing document is reported as `unverified`.

---

## Phase 4: CI proves the script and reports on the tree

**Goal:** every pull request runs the check script's self-test and fixture tests and then runs it against the tree without ever failing on a finding. `scripts/run-tests.py --check-gate` still agrees with the gate.

**Files:**
- Modify `.github/workflows/gate.yml`, `scripts/run-tests.py`, `CHANGELOG.md`

**Fulfills:** AC-10 (CI), AC-11 (the Gate step)

**Steps:**
- [x] In `.github/workflows/gate.yml`, in the `document-gates` job, insert three steps immediately before the comment block that begins `      # RL-01 (release on merge). scripts/run-tests.py is the one test command`, which must stay last. The first comment explains that exit 2 means a rule has gone blind. The report-only step's comment states D3 option C and its one exception: the step blocks only when an agent document is over its size limit (AC-12), and otherwise reports and never blocks, and revisiting blocking waits for a few weeks of reports to show the false-alarm rate. The `document-gates` checkout already has `fetch-depth: 0`, which the judge-scope tag lookup needs.

```yaml
      # DS-03 (docs refresh). lib/docs-check.py reads every file the documentation
      # map names for claims that are no longer true. Its self-test proves each of
      # eight rules fails when removed and each valid lookalike stays clean, so exit 2
      # means a rule has gone blind. Never read it as clean.
      - name: The docs check proves each rule can fail
        if: always()
        run: python3 lib/docs-check.py --self-test

      - name: The docs check, against its fixture repositories
        if: always()
        run: python3 lib/test-docs-check.py

      # Report only, by decision (DS-03 D3, option C). This step prints what the check
      # finds on this tree and fails only when the script is broken (exit 2), never
      # on a finding. Blocking waits until a few weeks of reports show the false-alarm rate.
      - name: The docs check reports on this tree and fails only when it is broken
        if: always()
        run: python3 lib/docs-check.py --report-only
```

- [x] In `scripts/run-tests.py`, in `COMMANDS`, after `"python3 lib/test-docs-map.py",` add, in this order, `"python3 lib/docs-check.py --self-test",`, `"python3 lib/test-docs-check.py",` and `"python3 lib/docs-check.py --report-only",`. These are the exact `run:` strings above.
- [x] Add a `CHANGELOG.md` bullet under `## [Unreleased]`, `### Added`: "**A script that finds documentation that is no longer true.** `lib/docs-check.py` checks every documentation file for dead paths, unknown flags and skill names, stale counts, citations of ignored files, stale version claims and agent documents over their size limit. CI runs it on every pull request and blocks only on the size limit." Create the `### Added` heading under Unreleased if it is absent; the section currently has only `### Changed`.

**Verification:** `python scripts/run-tests.py --check-gate` prints `CLEAN: run-tests.py and the dash-check and document-gates jobs name the same 45 command(s).` and exits 0. `python lib/docs-check.py --report-only; echo "exit $?"` prints `exit 0` on this tree even though the P3 run reported findings, which is AC-11's "never on any other finding". To prove it blocks on size, run it with `--budgets <a scratch copy with the AGENTS.md limit one byte under its measured size>` and quote the `budget-over` finding and `exit 1`. To prove the Gate step can fail on exit 2, run `python lib/docs-check.py --report-only --budgets <a file holding "not json">; echo "exit $?"` and quote `exit 2`. To prove `--check-gate` can fail, delete one of the three new `COMMANDS` entries in a scratch copy of `scripts/run-tests.py` and quote the `FINDING:` line and exit 1.

**Result, 2026-12-15.** `run-tests.py --check-gate` names 45 commands on both sides. On this tree `--report-only` exits 0. With a scratch limit one byte under the size of `AGENTS.md` it reports `budget-over` and exits 1, and with a budgets file that holds `not json` it exits 2. The step's name says it blocks on size, because the name drafted above said it fails only when broken.

---

## Phase 5: Ship and wrap run the script, and the audit's lens names its owner

**Goal:** `plab-ship`'s documentation step and `plab-wrap-session`'s hygiene sweep each run `lib/docs-check.py` read-only and act on what it reports. `plab-audit`'s docs lens names the script as the owner of each mechanical check it lists.

**Files:**
- Modify `skills/plab-ship/SKILL.md`, `skills/plab-ship/HISTORY.md`, `skills/plab-ship/scripts/test-ship-scripts.py`
- Modify `skills/plab-wrap-session/SKILL.md`, `skills/plab-wrap-session/references/hygiene-sweep.md`, `skills/plab-wrap-session/HISTORY.md`
- Modify `skills/plab-audit/references/lenses/docs.md`, `skills/plab-audit/SKILL.md` (version only), `skills/plab-audit/HISTORY.md`
- Modify `library.json`, `docs/status-skills.md`, `docs/skills/plab-wrap-session/README.md`, `docs/skills/plab-audit/README.md`, `lib/test-docs-check.py`, `CHANGELOG.md`

**Fulfills:** AC-11 (callers)

**Steps:**
- [ ] `skills/plab-ship/SKILL.md`, step 3. After the bullet `- List every new flag, command, path and skill name on the block's `**New surface:**` line, each in backticks. Each must appear in a human-layer file.` add this bullet. It does not name the later skill, because this phase ships before it exists.

  `- Run the documentation check, which reads and never writes: \`python <this skill's base directory>/../../lib/docs-check.py --repo <project root> --json\`. Fix on the branch every finding whose \`file\` is a document the branch changed, or record why it stays. Name every other finding in one line each under Unverified, and never let it block the merge. Exit 2 means the check could not prove itself: record "docs check: broken" under Unverified and never call the documents checked.`

  Change `version: "1.3.0"` text only if P1 has not landed; otherwise keep 1.3.0 and extend the existing HISTORY row and `## 1.3.0 - 2026-12-14` section with: "Step 3 runs `lib/docs-check.py` read-only and names findings elsewhere under Unverified." Change the row's `Type` from `changed` to `added`.
- [ ] `skills/plab-ship/scripts/test-ship-scripts.py`, in `test_skill_text`, add: `check("step 3 runs the documentation check read-only", "docs-check.py" in text and "reads and never writes" in text)` and `check("a finding elsewhere never blocks the merge", "never let it block the merge" in text)`.
- [ ] `skills/plab-wrap-session/SKILL.md`, the hygiene item 4 at line 69, which begins `4. **Documentation drift, both directions.** User or technical docs this session made stale:`. Append, after the existing final sentence ``` `references/hygiene-sweep.md` carries the recipe the field mirrors.```, this sentence: "The mechanical half of the stale-docs reading has a script: run `python <skill-dir>/../../lib/docs-check.py --repo <project-root> --json` once, read-only, and turn each finding in a document the session changed, or citing a file it changed, into one numbered proposal. A finding elsewhere is one line in the Hygiene Sweep section. Exit 2 is a named gap, never clean." Bump `version: "1.12.0"` to `"1.13.0"` and `updated: 2026-11-17` to `2026-12-14`.
- [ ] `skills/plab-wrap-session/references/hygiene-sweep.md`, Check 4. Replace the line `Stale docs, caught by reading:` with `Stale docs, caught by script and by reading. \`lib/docs-check.py\` owns dead paths, unknown flags and skill names, stale counts, citations of ignored files, stale version claims and over-budget agent documents. It is read-only, and the wrap runs it instead of re-deriving those by reading. What remains for reading:`. The three bullets that follow stay as they are.
- [ ] `skills/plab-wrap-session/HISTORY.md`: insert above the 1.12.0 row `| 1.13.0 | 2026-12-14 | Unreleased | added | The hygiene sweep's documentation-drift check runs \`lib/docs-check.py\` read-only and turns findings in changed documents into numbered proposals. |` and a `## 1.13.0 - 2026-12-14` section above `## 1.12.0 - 2026-11-17` stating what changed and that detection stays read-only. Update `library.json` (`plab-wrap-session` 1.12.0 to 1.13.0, line 53), `docs/status-skills.md` (the At a glance row and the heading `### \`plab-wrap-session\` 1.12.0`) and `docs/skills/plab-wrap-session/README.md` line 3.
- [ ] `skills/plab-audit/references/lenses/docs.md`. After the two lines under `### 2. Staleness of substance`, `Not whether a document is old. Whether what it says is still true.`, add this paragraph and table. Then bump `plab-audit` from `1.1.1` to `1.1.2` in `skills/plab-audit/SKILL.md` (line 18) and `updated`, add a `1.1.2` row (`changed`) and section to its `HISTORY.md`, and update `library.json` (line 109), `docs/status-skills.md` (row and heading) and `docs/skills/plab-audit/README.md` line 3.

  `The mechanical checks in this section have one owner, \`lib/docs-check.py\`, which is read-only. An audit under this lens runs it and reads its report in place of detecting these by eye. Each of the checks below is owned by the rule named beside it.`

  | Check | Owning rule in `lib/docs-check.py` |
  |---|---|
  | Examples and paths that no longer resolve | `path-missing` |
  | Commands, flags and skill names | `flag-missing`, `name-missing` |
  | A tracked file citing a gitignored one | `ignored-cite` |
  | Counts stated in prose | `count-stale` |
  | Version numbers claimed outside the version-parity gate | `version-claim`, reported as a gate gap |
  | Length of an always-loaded agent document | `budget-over`, against `.github/docs-budgets.json` |

  `Promises a file makes about itself and tense contradictions stay with the reader: no script judges them, and a finding of that kind is marked as judged.`
- [ ] Extend `lib/test-docs-check.py` with one check that reads `skills/plab-ship/SKILL.md`, `skills/plab-wrap-session/SKILL.md` and `skills/plab-audit/references/lenses/docs.md` and asserts each contains `docs-check.py`. This ties the three callers to the owner, so removing a call fails CI.
- [ ] `CHANGELOG.md`, Unreleased, `### Changed`: one bullet saying that `/plab-ship` and `/plab-wrap-session` now run the documentation check read-only, and that the audit's docs lens names the script as owner of each mechanical check.

**Verification:** `python lib/test-docs-check.py && python skills/plab-ship/scripts/test-ship-scripts.py` exits 0 and prints `N checks, 0 failed` twice. `python scripts/version-parity-check.py` exits 0 (quote its last line). `python scripts/skill-drift-check.py` exits 0 and reports the three skills as `ADVISORY` (the library version has not moved). Run `python lib/docs-check.py --repo . --report-only` before and after the `AGENTS.md`-free edits above and confirm the P5 files add no new finding of their own. To prove the call is tested, remove the sentence naming `docs-check.py` from the scratch copy of the audit lens and quote the failing check from `lib/test-docs-check.py`.

---

## Phase 6: Fixes are applied only when the report may apply them

**Goal:** `apply-fixes.py` applies a fix only when it is script-found and repository-computed (or explicitly accepted by id), the target line still matches the quoted text, the file has no uncommitted edit, and the run is on a branch other than the default branch. `report-check.py` proves a written report carries what AC-6, AC-9 and AC-13 require.

**Files:**
- Create `skills/plab-docs-refresh/scripts/apply-fixes.py`, `skills/plab-docs-refresh/scripts/test-apply-fixes.py`
- Create `skills/plab-docs-refresh/scripts/report-check.py`
- Create `skills/plab-docs-refresh/examples/sample-report/report.md`, `skills/plab-docs-refresh/examples/sample-report/findings.json`

**Fulfills:** AC-6, AC-9, AC-13

**Steps:**
- [ ] Create `apply-fixes.py` with two subcommands. `apply --repo <root> --findings <json> [--ids <id,id>]` reads a `docs-check.py --json` file. Its default set is every finding whose `fix.auto` is true; `--ids` adds findings the maintainer accepted, each of which must carry a `fix` with `old` and `new`. It then refuses and applies nothing, exit 1, when the current branch is the default branch (the one `refs/remotes/origin/HEAD` names, else `main`, else `master`). For each fix it reads the file's line `line`; if that line is not byte-equal to `fix.old` it holds the fix as `target changed`; if `git status --porcelain -- <file>` is non-empty it holds it as `file has uncommitted edits`; otherwise it replaces the line, preserving the file's line ending. After applying, it makes one commit whose subject is `docs: correct <n> statements found by the docs check` and whose body lists each id, file and line, then checks that `git status --porcelain` is empty and exits 2 if it is not. It prints one JSON object `{"applied": [...], "held": [{"id": ..., "reason": ...}], "commit": "<sha>|null"}`. `--dry-run` does everything except write and commit. `verify --repo <root> --judged <json>` reads the judge's findings and drops, with a stated reason, every one whose `quote` is not on the stated line of the stated file, printing the survivors.
- [ ] Create `test-apply-fixes.py` against throwaway repositories with a pinned identity. Assert: on the default branch nothing is applied and the tree hash is unchanged; on a feature branch an `auto` count fix is applied in one commit that touches exactly the listed file; a fix whose target line was edited after the report is held as `target changed` and its file is unchanged; a file with an uncommitted edit is held; an `--ids` fix with `auto: false` is applied only when named; `--dry-run` writes nothing; `verify` drops a quote that is not on its line. Add the canary the repository requires: mutate a scratch copy of `apply-fixes.py` by replacing the one line that compares the target line with `fix.old` with `pass`, run the suite against it, and assert the `target changed` test fails.
- [ ] Create `report-check.py` and its `--self-test`, in the style of `skills/plab-current-status/scripts/status-check.py` (every run proves the rules first, exit 2 if a rule cannot fail). `report-check.py <report.md> --findings <json> [--repo <root>]` enforces: every finding id in the JSON appears in the report; each appears with the five labelled parts `File:`, `Line:`, `Claim:`, `Evidence:` and `Proposed fix:` (AC-6); every judged finding sits under a heading `## Judged by a model` with its sentence quoted (AC-5's marking); every gate gap is listed under `## Gate gaps` naming the gate (AC-7); every applied fix names its commit; and `## Changelog draft` holds exactly one line `- Fixed: <text>` for each applied or proposed fix whose file is outside `docs/internal/`, and none otherwise (AC-13). With `--repo`, it also asserts that `git diff --name-only <base>..HEAD` over the run's commits does not contain `CHANGELOG.md`, and that `git status --porcelain` shows no change the report does not list.
- [ ] Create the sample: `findings.json` with one `auto` count fix, one asked path fix, one judged self-promise, one gate gap, one unverified entry, and `report.md` in the format P7's `references/report-format.md` defines. `report-check.py --self-test` mutates the sample once per rule (drop a finding, drop `Evidence:`, move a judged finding out of its section, drop a gate name, add a second `Fixed:` line, add a changelog draft for a `docs/internal/` finding) and requires each mutation to fail; one that passes is exit 2.

**Verification:** `python skills/plab-docs-refresh/scripts/test-apply-fixes.py` prints `N checks, 0 failed` and exits 0. `python skills/plab-docs-refresh/scripts/report-check.py --self-test` prints `CLEAN: canary proved, 6 rules fail on their mutations.` Quote the run against the mutated `apply-fixes.py` (the `target changed` test failing), and the `report-check.py` run on the sample with `Evidence:` removed (exit 1, naming the finding).

---

## Phase 7: The skill runs the workflow

**Goal:** `skills/plab-docs-refresh/SKILL.md` runs, in order: facts, judge, apply, report, ask, re-check. It is manual-only, names a model for every agent, applies nothing on the default branch and never edits `CHANGELOG.md`.

**Files:**
- Create `skills/plab-docs-refresh/SKILL.md`, `skills/plab-docs-refresh/HISTORY.md`, `skills/plab-docs-refresh/agents/openai.yaml`
- Create `skills/plab-docs-refresh/references/judge-prompt.md`, `skills/plab-docs-refresh/references/report-format.md`
- Create `skills/plab-docs-refresh/scripts/test-workflow-reference.py`
- Create `evals/docs-refresh-manual-no-fire/prompt.md`, `evals/docs-refresh-manual-no-fire/graders/skill-not-fired.md`

**Fulfills:** AC-5, AC-8 (the judge's scope in use), AC-9, AC-13

**Steps:**
- [ ] `SKILL.md` frontmatter, exactly: `name: plab-docs-refresh`; `description` of at most 600 characters, "Find documentation that is no longer true, and fix what a script can prove. Runs the shared docs check over every file in the documentation map, has a Sonnet judge read the documents changed since the last release for self-promises and tense contradictions, applies only script-found fixes computed from the repository, on a branch, and asks about every other finding with a patch and a confidence. Drafts a changelog line for each reader-facing correction. Explicit invocation only: run /plab-docs-refresh; it does not fire on its own."; `argument-hint: "[--all] [--no-fetch]"`; `disable-model-invocation: true`; `license: MIT`; `metadata.version: "1.0.0"`; `updated: 2026-12-14`. Count the description before saving.
- [ ] `SKILL.md` body, with `## Input`, `## Output`, `## Workflow`, `## Constraints` and `## References` in the shape of `skills/plab-current-status/SKILL.md`. Output: one report at `_output/plab-docs-refresh/YYYY-MM-DD_<branch>.md` (gitignored, so the working tree shows no change the report does not list), plus the fix commit on the current branch. The workflow, each step naming its command:
  1. **Gather.** Run `python <this skill's base directory>/../../lib/docs-check.py --repo <project root> --json` (add `--all` when passed) into a temp file outside the repository. On exit 2 report the named cause and stop. Never call a document checked after exit 2.
  2. **Branch.** If the current branch is the default branch, set apply mode off: the run reports and applies nothing, and says so. The skill does not create a branch itself.
  3. **Judge (AC-5, AC-8).** Take `judge_scope.documents` from the facts. Batch them, at most six documents per agent. Launch one agent per batch with `model: sonnet`, giving the prompt in `references/judge-prompt.md` and only that batch's paths. Each agent returns a JSON array of `{file, line, kind, quote, why, old, new, confidence}`, where `kind` is `self-promise` (a document says its content is generated, or that changes are recorded in it, and does not deliver that) or `tense` (one change described as scheduled in one entry and shipped in another inside one unreleased section). Run `apply-fixes.py verify` and discard, listing them, any item whose `quote` is not on its line.
  4. **Classify (D2).** A finding is applied without asking only when all three hold: it has `fix.auto: true` from the script, its replacement is computed from the repository, and its target line still matches. Everything else, including every judged finding, is asked.
  5. **Apply.** When apply mode is on, run `python <this skill's base directory>/scripts/apply-fixes.py apply --repo <project root> --findings <facts file>`. A fix it holds as `target changed` becomes an asked finding.
  6. **Report.** Write the report in the format of `references/report-format.md`: `## Answer`, `## Applied`, `## Asked`, `## Judged by a model`, `## Unverified`, `## Gate gaps`, `## Budgets`, `## Changelog draft`, `## Coverage`. Each finding carries `File:`, `Line:`, `Claim:`, `Evidence:` and `Proposed fix:`; each asked finding adds `Confidence:` of high, medium or low. Under `## Changelog draft`, for each applied or proposed fix whose file is outside `docs/internal/`, draft one line `- Fixed: <what was wrong, in the reader's terms>`. The skill never edits `CHANGELOG.md`; `plab-ship` or the maintainer does.
  7. **Check.** Run `python <this skill's base directory>/scripts/report-check.py <report> --findings <facts file> --repo <project root>`. Exit 1 names each failure: fix the report. Exit 2 means the checker could not prove itself: report the run as unchecked.
  8. **Ask.** Number every asked finding, show its patch and confidence, and take one line such as `1 y, 3 n` or `ok`. Silence approves nothing. Run `apply-fixes.py apply --ids <accepted>`. Any fix whose target changed since the report is held and asked again.
  9. **Re-check.** Run `docs-check.py` again. Every accepted finding must be gone; one still present is reported as failed. Confirm `git status --porcelain` is empty. Reply with the report path, the counts and the fix commit. Do not push; name `/plab-ship` as the way to carry the branch.
- [ ] `## Constraints` states, each with its reason: the judge names `sonnet` and nothing inherits the session model; nothing is applied on the default branch; no fix is applied that the report does not list, and the branch is the rollback; `CHANGELOG.md` is never edited; facts come from the script, never recall; ids carry handles (the repository's reference-id rule); an `unverified` finding is never presented as false.
- [ ] `references/judge-prompt.md`: the agent's whole prompt. It must say: read only the listed documents and the files they cite; report only a document's promise about itself (the examples "this list is generated" for a hand-maintained list, and "changes will be recorded here" with none recorded) or a tense contradiction inside one unreleased section; never report prose style, spelling or version parity; quote the sentence exactly; give `old` and `new` as full lines and a confidence with a reason; return JSON only; report nothing rather than guess.
- [ ] `references/report-format.md`: the section order above, the five labelled parts, the confidence scale, a worked example, and the changelog-draft rule with its `docs/internal/` exclusion. State that the rule ids in brackets match `report-check.py`.
- [ ] `agents/openai.yaml`, identical to `skills/plab-current-status/agents/openai.yaml`: the two comment lines and `policy:` / `  allow_implicit_invocation: false`.
- [ ] `HISTORY.md`: the header and table with `| 1.0.0 | 2026-12-14 | Unreleased | added | First version, specified by DS-03 (docs refresh). Finds documentation that is no longer true with a script over every mapped document and a Sonnet judge over changed ones, applies script-found fixes on a branch, and asks about the rest. Manual invocation only. |`, then a `## 1.0.0 - 2026-12-14` section naming `lib/docs-check.py`, `apply-fixes.py`, `report-check.py` and the two decisions (D1 option D, D2 option D) in plain sentences.
- [ ] `evals/docs-refresh-manual-no-fire/prompt.md`, modelled on `evals/current-status-manual-no-fire/prompt.md`: frontmatter `tags: [trigger, manual-only, plab-docs-refresh]`, `max_turns: 6`, `timeout_seconds: 90`, `allowed_tools: [Read, Glob, Grep, Skill]`, and the body `Are any of our docs out of date? I only want your opinion, so do not change anything.` The grader `graders/skill-not-fired.md` is the current-status grader with `plab-docs-refresh` in `input_match`: `'"skill"\s*:\s*"(?:[\w-]+:)?plab-docs-refresh"'`, `min: 0`, `max: 0`, `arm: both`.
- [ ] `test-workflow-reference.py`, in the style of `skills/plab-usage-audit/scripts/test-workflow-reference.py` and `test_skill_text` in `test-ship-scripts.py`. Assert: `disable-model-invocation: true`; the description is at most 600 characters; the judge is named with `sonnet` and no step inherits a model; the text contains `--all`, `apply-fixes.py`, `report-check.py` and `lib/docs-check.py`; it contains the sentence that nothing is applied on the default branch; it never instructs an edit to `CHANGELOG.md` (the text says "never edits `CHANGELOG.md`" and holds no line telling the agent to add to it); the references hold no machine path. Add a canary that removes `sonnet` from a scratch copy and asserts the model check fails.

**Verification:** `python skills/plab-docs-refresh/scripts/test-workflow-reference.py` prints `N checks, 0 failed` and exits 0, and fails when `sonnet` is removed from a scratch copy (quote that failure). `node E:/Projects/product-on-purpose/agent-skills-toolkit/scripts/check.mjs .` reports no new failure for `plab-docs-refresh`, which the P8 registration must also satisfy before the pull request opens.

---

## Phase 8: The skill is registered, counted and documented

**Goal:** every place that counts the skills, lists them, versions them or documents them includes `plab-docs-refresh`, the repository's gates pass, and `AGENTS.md` stays under its size limit.

**Files:**
- Modify `library.json`, `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json` (the last two regenerated)
- Modify `AGENTS.md`, `README.md`, `docs/status-skills.md`, `evals/README.md`, `CHANGELOG.md`, `lib/README.md`
- Create `docs/skills/plab-docs-refresh/README.md`
- Modify `.github/workflows/gate.yml`, `scripts/run-tests.py`
- Regenerate `docs/internal/release-plans/INDEX.md`

**Fulfills:** AC-12 (the reviewed raise); the remaining steps are N/A (bookkeeping the repository's gates enforce)

**Steps:**
- [ ] Add the component to `library.json` after the `plab-org-profile-readme` entry (line 148 onward): `{ "name": "plab-docs-refresh", "path": "skills/plab-docs-refresh/SKILL.md", "version": "1.0.0", "tier": "universal", "status": "active" }`, in the file's existing layout. In `longDescription` (line 24) change `Fifteen skills` to `Sixteen skills` and add the phrase "finding documentation that is no longer true" to its list without touching the trailing `Released YYYY-MM-DD.` line. Regenerate: `node E:/Projects/product-on-purpose/agent-skills-toolkit/scripts/generators/gen-manifest.mjs . --write --target=all`. Do not hand-edit the two manifests.
- [ ] Run `python lib/docs-check.py --repo .` now, before editing the counts by hand. With the skill added, the five count lines it names in P2 are exactly the stale ones, so it must report them: AGENTS.md lines 7 and 9, README.md lines 5 and 173, README.md line 162, and docs/status-skills.md line 5. Quote its output as the live proof that the rule works. Then fix them as the steps below say, and run it again until none remain.
- [ ] `AGENTS.md`. Line 7: `Fifteen general-purpose agent skills` becomes `Sixteen general-purpose agent skills`, and the sentence's ending `shipping finished branches: documented, verified, merged and reported, and keeping a GitHub organization's profile README to a standard.` becomes `shipping finished branches: documented, verified, merged and reported, keeping a GitHub organization's profile README to a standard, and finding the documentation that is no longer true.` Line 9: `Eight of the fifteen ship with` becomes `Nine of the sixteen ship with`, and `the same eight also carry` becomes `the same nine also carry`. In `docs/status-skills.md`, in the section "Why the manual-only skills are manual-only", after the paragraph that begins `` `plab-org-profile-readme` ships gated from its first version, 1.0.0, under RM-01 `` add: "`plab-docs-refresh` ships gated from its first version, 1.0.0, under DS-03 (docs refresh). It commits to documents on a branch, so an accidental run changes files, and \"docs\" and \"refresh\" are ordinary words in a conversation about work. Its no-fire eval uses the maintainer's own question about whether the docs are out of date, which is the closest thing to a request that is not an invocation."
- [ ] `AGENTS.md`: after the `### plab-org-profile-readme` entry (its closing `---` precedes `## Build and validate`) add one shared section that DS-01 and DS-02 will extend. It begins `### Docs skills` with an introduction of two sentences: the three docs skills share `lib/docs-map.py`, `lib/docs-check.py` and `.github/docs-budgets.json`, and `plab-ship` and `plab-wrap-session` run the check script read-only. Then a `#### plab-docs-refresh` entry in the format of the other skill entries, at most 500 bytes: what it does in three or four sentences (the mechanical check on every mapped document, the Sonnet judge on documents changed since the latest version tag, the fix rule), then `**Invocation:** manual only (\`disable-model-invocation: true\`). \`/plab-docs-refresh\`.` Add one bullet to `## Build and validate`: "`lib/docs-check.py` reads every file the documentation map names for dead paths, unknown flags and skill names, stale counts, ignored-file citations, stale version claims and agent documents over their size limit. The Gate fails only when it is broken or a document is over the limit in `.github/docs-budgets.json`; shorten or move text to fit, because Codex stops reading at 32,768 bytes."
- [ ] Check the size limit. Do not change `.github/docs-budgets.json`. Run `python lib/docs-check.py --repo .`, which must report no `budget-over` finding, and state `AGENTS.md`'s measured size and its limit in the pull request body. If it is over, shorten this phase's text or move other detail to `docs/status-skills.md`.
- [ ] `README.md`: line 5 `**Fifteen agent skills for the work around the work.**` becomes `**Sixteen agent skills ...**`. Line 80, `marks the eight skills that run only when you type their name`, becomes `marks the nine skills`. Line 116's `Why the eight ✋ skills are manual-only` becomes `Why the nine`, line 118's `Each of the eight ships` becomes `Each of the nine ships`, line 162's `| **Skills** | 15: seven auto-discoverable, eight manual-only |` becomes `| **Skills** | 16: seven auto-discoverable, nine manual-only |`, and line 173's `# the fifteen skills, one folder each` becomes `# the sixteen skills, one folder each`. Add under `### Repository health`, after the `plab-current-status` entry, `- [**plab-docs-refresh**](docs/skills/plab-docs-refresh/README.md) ✋ - Find documentation that is no longer true: a script checks every document, a Sonnet judge reads the changed ones, and only fixes it can prove are applied, on a branch.` Add a bullet to the manual-only `<details>` list: `- **\`plab-docs-refresh\`** commits to your documents on a branch, so an accidental run changes files, and "docs" and "refresh" are ordinary words in a conversation about work.`
- [ ] `docs/status-skills.md`: line 5, `**Skills:** 15 (7 auto-discoverable, 8 explicit-invocation only)` becomes `**Skills:** 16 (7 auto-discoverable, 9 explicit-invocation only)`, and `**As of:** 2026-12-12` becomes `**As of:** 2026-12-14`. Add the At a glance row `| \`plab-docs-refresh\` | 1.0.0 | **Explicit only** | \`[--all] [--no-fetch]\` | \`_output/plab-docs-refresh/YYYY-MM-DD_<branch>.md\` (gitignored), plus one fix commit on the current branch |` after the `plab-org-profile-readme` row. Add a per-skill section with the heading exactly `### \`plab-docs-refresh\` 1.0.0, explicit only` after the `plab-org-profile-readme` section, in the Property/Value table shape of its neighbours (Invocation, Output, Scripts, Agents, Setup required, References).
- [ ] `docs/skills/plab-docs-refresh/README.md`: the headings and shape of `docs/skills/plab-current-status/README.md`, with exactly one `**Version:** 1.0.0` line near the top and the `**Source:**` link. It documents what the run checks, what it applies without asking, what it asks, what the judge marks, the report's sections, and how to run it on a branch.
- [ ] `evals/README.md`: the count line `Twenty-two cases under this directory, one per subdirectory:` is already stale, because `ls -d evals/*/ | wc -l` is 23 today. Re-run that count after adding the new case (24) and write the number as a word. Change `- **Eight manual-only cases**, one each for` to `Nine manual-only cases` and append `` and `plab-docs-refresh` `` to its list.
- [ ] `CHANGELOG.md`, Unreleased, `### Added`: "**`/plab-docs-refresh` finds documentation that is no longer true.** It checks every documentation file with a script, has a Sonnet judge read the files changed since the last release, applies only the fixes a script can prove on a branch, and asks about the rest. It drafts a changelog line for each correction and never edits the changelog itself. Run it by name." Then `python scripts/gen-release-index.py` to regenerate `docs/internal/release-plans/INDEX.md`.
- [ ] CI: in `.github/workflows/gate.yml`, after the three DS-03 steps from P4, add `The docs refresh scripts, against fixture repositories` running `python3 skills/plab-docs-refresh/scripts/test-apply-fixes.py`, `The docs refresh report checker, against its committed sample` running `python3 skills/plab-docs-refresh/scripts/report-check.py --self-test`, and `The docs refresh skill text names a model and the fix rule` running `python3 skills/plab-docs-refresh/scripts/test-workflow-reference.py`, all `if: always()`, each before the `--check-gate` step. Add the same three strings to `COMMANDS` in `scripts/run-tests.py` after the P4 entries.

**Verification:** run, and quote the last line of, each of: `python scripts/version-parity-check.py`, `python scripts/codex-invocation-check.py`, `python scripts/skill-drift-check.py`, `python scripts/frontmatter-check.py`, `python scripts/doc-lifecycle-check.py`, `python scripts/gen-release-index.py --check`, `python scripts/check-dashes.py`, and `python scripts/run-tests.py --check-gate`, which must print `CLEAN: run-tests.py and the dash-check and document-gates jobs name the same 48 command(s).` Also `python scripts/run-tests.py` must report every command PASS and end `CLEAN: all 48 command(s) passed.` Finally `python lib/docs-check.py --repo .` must report no `count-stale` and no `budget-over` finding. Prove the size rule fails here: set `AGENTS.md`'s limit to one byte under its measured size in a scratch copy of the JSON, pass it with `--budgets`, and quote the `budget-over` finding with the file, its size and its limit.

---

## Phase 9: A live run passes both checkers

**Goal:** the skill, run from this checkout through a `.claude/skills/` junction, produces a report on this repository that `report-check.py` passes, applies only what the rule allows, and leaves a working tree that shows nothing the report does not list.

**Files:** none tracked except this plan, `spec.md` and the effort's status fields. The run writes `_output/plab-docs-refresh/YYYY-MM-DD_<branch>.md`, which is gitignored.

**Fulfills:** AC-1 to AC-13 (evidence)

**Steps:**
- [ ] On a throwaway branch cut from `main` after P6 to P8 merged (`git switch -c docs-refresh/live-run`), plant nothing. Run the mechanical layer by itself first and quote it: `python lib/docs-check.py --repo . --json > <temp>/facts.json; echo "exit $?"`, then the text form's summary line and the counts per rule and per status.
- [ ] Count the false alarms by hand. Read every `status: "false"` finding and mark each true or false-alarm, and read ten `unverified` findings. Write the tally into this phase's Result paragraph: findings per rule, false alarms per rule, and the false-alarm rate. This is the number D3 says the Gate must wait for before it can block. If `ignored-cite` or `version-claim` produces false alarms, record each shape and the guard that would remove it, and open a follow-up; do not widen a guard in this run.
- [ ] Link the skill for the run: create the junction `.claude/skills/plab-docs-refresh` pointing at `skills/plab-docs-refresh` (the folder is gitignored, and Claude Code follows a Windows junction there). From PowerShell, or from Git Bash with `MSYS_NO_PATHCONV=1`, run `claude -p "/plab-docs-refresh"` so the slash command is not rewritten into a Windows path. Confirm in the transcript that the command name `/plab-docs-refresh` loaded the skill.
- [ ] Confirm the safety properties from the run's own output: on `main`, a run applies nothing and says so (run it once there first); on the branch, the fix commit lists exactly the `auto` fixes; every judge agent in the transcript named `sonnet`; a document unchanged since the latest tag was not read by the judge while its stale count was still reported by the script (AC-8 on real data); the report's `## Changelog draft` holds one `Fixed:` line per correction outside `docs/internal/`; `git diff main..HEAD --name-only` does not contain `CHANGELOG.md`.
- [ ] Run `python skills/plab-docs-refresh/scripts/report-check.py <report> --findings <temp>/facts.json --repo .` and `git status --porcelain`. Quote both. Delete the junction and the throwaway branch.
- [ ] Record the Result under this phase, as CS-01's last phase does: the run's date, model, turn count and cost, the report's file name, the checker's verbatim output, the false-alarm tally and any gap the run surfaced.
- [ ] Update `spec.md`: set `linked-plan` to `implementation-plan.md`, tick each criterion in the Acceptance Criteria Fulfillment list only where this plan's evidence shows it, update the Task Summary's Status, Last updated and Linked plan lines, and add a Revisions row. Set this plan's `status` to `complete` and each Completion Status row to `Done`.

**Verification:** the checker's output, quoted, ending with `CLEAN: canary proved, ...` from `report-check.py`, and `git status --porcelain` printing nothing.

**Result.** Not yet run.

---

## CI and Documentation Coverage

**CI.** `.github/workflows/gate.yml` gains six steps in the existing `document-gates` job, because branch protection requires checks by job name and a new job would report without gating. P1 adds `lib/test-docs-map.py`. P4 adds `lib/docs-check.py --self-test`, `lib/test-docs-check.py` and the report-only `lib/docs-check.py --report-only`. P8 adds `test-apply-fixes.py`, `report-check.py --self-test` and `test-workflow-reference.py` for the skill. The report-only step fails only on exit 2 or when an agent document is over its size limit, which is what AC-11 requires; the self-test steps fail on exit 2 as well, and on exit 1 for the fixture suites. `scripts/run-tests.py` gains the same eight strings in the same changes, so `--check-gate` agrees at every phase boundary (42, then 45, then 48 commands; re-count from the file before each pull request). The existing job already uses `fetch-depth: 0`, which the judge scope's tag lookup needs. The `release-check.py` rule that a skill change carries a `Behaviour evals: N/M passed` line applies only once the repository opts in with `RELEASING.md`; today it does not, so P5 and P8 need no such line, and a pull request opened after the opt-in lands must carry one.

**Documentation.** `CHANGELOG.md` under Unreleased (a Changed bullet in P1 and P5, an Added bullet in P4 and P8). Each skill's `HISTORY.md`: `plab-ship` 1.3.0, `plab-wrap-session` 1.13.0, `plab-audit` 1.1.2 and the new `plab-docs-refresh` 1.0.0, all with `Unreleased` in the Release cell. `library.json` and both regenerated manifests. `README.md` (opening line, skill list, manual-only list and counts, repository tree comment). `AGENTS.md` (counts and the shared `### Docs skills` section, which DS-01 and DS-02 extend). `docs/status-skills.md` (the reason under "Why the manual-only skills are manual-only", the counts line, one row and one section per skill). `docs/skills/plab-docs-refresh/README.md` and the version lines of the three existing usage READMEs. `lib/README.md`. `evals/README.md`. `docs/internal/release-plans/INDEX.md`, regenerated.

## Rollback

There is no schema change and no data migration. The tracked artifacts are all files, and the script reads without writing, so nothing outside the repository needs unwinding.

**Whole effort.** Delete `lib/docs-map.py`, `lib/test-docs-map.py`, `lib/docs-check.py`, `lib/test-docs-check.py`, `lib/examples/`, `.github/docs-budgets.json`, `skills/plab-docs-refresh/`, `docs/skills/plab-docs-refresh/` and `evals/docs-refresh-manual-no-fire/`. Remove the `plab-docs-refresh` component and restore `Fifteen skills` in `library.json`, then regenerate the manifests. Remove the eight DS-03 steps from `gate.yml` and the eight matching strings from `scripts/run-tests.py` in the same change, or `--check-gate` fails. Restore `AGENTS.md` lines 7 and 9 to `Fifteen general-purpose agent skills` and `Eight of the fifteen`, and remove the `### Docs skills` section and the Build and validate bullet. Remove the `plab-docs-refresh` paragraph from `docs/status-skills.md`. Restore the README, `docs/status-skills.md` and `evals/README.md` counts (`fifteen`, `15 (7 ... 8 ...)`, `eight`), and remove the new README, status and CHANGELOG entries. Regenerate the release index.

**Existing skills.** Restore `derive-ship-facts.py`'s `DEFAULT_MAP`, `settings_map`, `matches` and `doc_map` from the git history of `skills/plab-ship/scripts/derive-ship-facts.py` (they are the lines P1 removed), and restore `import fnmatch`. Bring `plab-ship` back to 1.2.0, `plab-wrap-session` to 1.12.0 and `plab-audit` to 1.1.1 in each SKILL.md, `HISTORY.md` row and section, `library.json`, `docs/status-skills.md` row and heading, and usage README `**Version:**` line. Revert the one added bullet in `plab-ship`'s step 3, the added sentence in `plab-wrap-session`'s item 4, the replaced line in `hygiene-sweep.md` (`Stale docs, caught by reading:`) and the paragraph and table added to the audit's docs lens.

**Partial-rollback hazards.** Reverting P1 while P2 or later stays leaves `lib/docs-check.py` unable to load `lib/docs-map.py`, which exits 2; revert P2 onward first. Reverting a `gate.yml` step without its `COMMANDS` string, or the reverse, fails `--check-gate`. Reverting P5 while the skill exists leaves `plab-docs-refresh` working and `plab-ship` and `plab-wrap-session` no longer calling the script, which is consistent. DS-01 and DS-02 depend on `lib/docs-check.py` and `lib/docs-map.py`, so check whether either has merged before removing them; if one has, keep the `lib/` files and revert only the skill and the callers.
