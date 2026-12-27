# History - plab-current-status

| Version | Date | Release | Type | Summary |
|---|---|---|---|---|
| 1.1.2 | 2026-12-27 | Unreleased | fixed | The facts read a release tag with no `v`, such as `0.5.0`. |
| 1.1.1 | 2026-11-11 | v0.14.0 | fixed | `derive-status-facts.py` takes the nearest release tag, so a `pre-merge/*` backup tag or a floating `v1` is never the `latest_tag`, the base for `commits_since_tag`, or the start of the accomplishments window. |
| 1.1.0 | 2026-11-02 | v0.12.0 | added | Each open pull request in the facts carries its check state, reduced from `gh pr list --json statusCheckRollup` in the same call, so the snapshot can name a failing pull request. Decided as CS-01 D6 (CI status for open pull requests) in the 2026-11-01 walk. |
| 1.0.1 | 2026-10-30 | v0.11.0 | fixed | Codex now honors manual-only too: `agents/openai.yaml` sets `policy.allow_implicit_invocation: false`, which Codex reads in place of `disable-model-invocation`. |
| 1.0.0 | 2026-10-28 | v0.10.0 | added | First version, specified by CS-01 (current status skill). Writes a dated, ranked status snapshot of any git repository to `_local/_status/YYYY-MM-DD_<model>_<byline>.md`, from one facts-script call, and checks it with a self-testing checker. Manual invocation only. Built on four working-default decisions, D1 to D4 in the CS-01 spec, all still `Open` pending the maintainer's ratification. |

## 1.1.1 - 2026-11-11

**Fixed: the latest tag is the last release, not the merge check's backup tag.** The merge check tags main as `pre-merge/<date>-<branch>` before every merge, and `derive-status-facts.py` took the nearest tag with a bare `git describe --tags --abbrev=0`, so on main at 20e012a its `latest_tag` was `pre-merge/2026-11-10-fix-wrap-session-release-tag` where the last release is v0.13.0. `commits_since_tag` then counted 2 commits where the release is 40 behind, and a snapshot with no previous snapshot started its accomplishments window at the backup's date. The call now passes `--match 'v[0-9]*.[0-9]*'`, the glob `scripts/skill-drift-check.py` adopted in PR #85 and `plab-wrap-session` 1.9.1 adopted in PR #87, which also skips a floating major tag such as `v1`. A repository whose only tags are backups has no `latest_tag`, and the `tags` gap now says that no release tag is reachable. `SKILL.md` and `references/status-format.md` name the field as the nearest release tag. `test-derive-status-facts.py` gains nine checks across two fixtures: a release tag with a backup tag and a `v1` on HEAD, and a repository whose only tag is a backup. Seven fail on the old code, which is the same as removing `--match`; the other two only prove the fixture tags exist. Loosening the glob to `v[0-9]*` fails the four that reach the `v1` tag.

## 1.1.0 - 2026-11-02

**Added: check state for open pull requests.** `derive-status-facts.py` now requests `statusCheckRollup` in its existing `gh pr list` call and reduces it, per pull request, to `checks`: a `state` of `passing`, `failing`, `pending` or `none`, the names of the failing checks, and pending and total counts. The raw rollup carries a URL and two timestamps per check, so it never enters the facts. The split follows `gh pr checks`: a check run passes on `SUCCESS`, `NEUTRAL` or `SKIPPED` and fails on any other conclusion, a commit status fails on `FAILURE` or `ERROR`, and one failure outranks any pending check. `references/status-format.md` now asks the "As of" paragraph for each open pull request's check state, and ranks a failing one as work. `test-derive-status-facts.py` gains eleven checks against both rollup shapes. Decided by the maintainer on 2026-11-01 as CS-01 D6. The same walk decided D5 (decisions on unmerged branches): the sweep still reads only the checked-out tree, and the CS-01 spec now records that as a limitation.

## 1.0.1 - 2026-10-30

**Fixed: manual-only in Codex.** Codex ignored the skill's manual-only flag. `disable-model-invocation: true` is a Claude Code field, so in Codex the skill sat in the model's skill list and could fire on its own. The 2026-08-29 audit found this for every manual-only skill here. The new `agents/openai.yaml` sets `policy.allow_implicit_invocation: false`, which Codex reads instead: it hides the skill from the model and keeps it callable by name. `scripts/codex-invocation-check.py` fails CI when a skill carries either flag without the other.

## 1.0.0 - 2026-10-28

**Added: the skill.** The maintainer had written this document by hand at least twice, on 2026-10-05 and 2026-10-25, and asked on 2026-10-28 for a skill that writes it, standalone and usable in any repository.

- **`scripts/derive-status-facts.py`** gathers branch, head, tree, upstream after `git fetch --no-prune origin --tags`, tag, commits, pull requests through `gh`, session logs, the previous snapshot and the decisions sweep in one call. It reports a level (`git-only`, `logs`, `decisions`) and names every missing source as a gap. Tests: `test-derive-status-facts.py`, 31 checks over eight fixture repositories. Canary: with the level forced to `git-only`, the two level checks fail by name.
- **`scripts/status-check.py`** enforces eight rules on a written snapshot. Every run first proves each rule fails on a mutation of the committed sample, so it exits 2 rather than reporting clean when a rule has gone blind. Canary: disabling R1, R4, R6 or R8 makes the self-test exit 2 and name that rule.
- **The decisions sweep is `plab-resolve-open-items`'s `gather-backlog.py`,** called by its plugin path with the new `--answered-since` argument from that skill's 1.2.0, rather than a second parser (CS-01's D1, where the decisions sweep lives).
- **Manual-only** (`disable-model-invocation: true`), because `plab-continue-session` and `plab-resolve-open-items` both answer status questions directly, and a status skill that fired on "where are we" would break that contract.
