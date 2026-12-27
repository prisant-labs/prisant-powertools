#!/usr/bin/env python3
"""Fixture tests for reconcile.py. No test framework required.

Run: python skills/plab-continue-session/scripts/test-reconcile.py

Every case builds a throwaway git repository (and, where needed, a throwaway bare "origin")
in a temp directory, so these tests never touch a real checkout. Commit and tag dates are
pinned with GIT_AUTHOR_DATE / GIT_COMMITTER_DATE so the date-fallback and tag-date cases are
deterministic regardless of when the suite runs.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "reconcile.py"
SCRIPT_BYTES = SCRIPT.read_bytes()
SCRIPT_MTIME_NS = SCRIPT.stat().st_mtime_ns
RECONCILE_SOURCE = SCRIPT.read_text(encoding="utf-8")

results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))
    suffix = f"  |  {detail}" if detail and not ok else ""
    print(f"{'PASS' if ok else 'FAIL'}  {name}{suffix}")


def git(cwd, *args, env_extra=None):
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    if env_extra:
        env.update(env_extra)
    proc = subprocess.run(
        ["git", *args], cwd=str(cwd), capture_output=True, text=True,
        encoding="utf-8", errors="replace", env=env,
    )
    if proc.returncode != 0:
        raise RuntimeError("git %s failed in %s: %s" % (" ".join(args), cwd, proc.stderr))
    return proc.stdout


def commit(cwd, message, date, files=None):
    """Write/update files, stage, and commit with a pinned author/committer date."""
    for name, content in (files or {}).items():
        path = Path(cwd) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    git(cwd, "add", "-A")
    git(cwd, "-c", "user.name=Test", "-c", "user.email=test@example.com",
        "commit", "-m", message,
        env_extra={"GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date})
    return git(cwd, "rev-parse", "HEAD").strip()


def init_repo(root):
    repo = Path(root) / "repo"
    repo.mkdir(parents=True)
    git(repo, "init", "-b", "main")
    return repo


def init_bare_origin(root):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    origin = root / "origin.git"
    git(root, "init", "--bare", "-b", "main", str(origin))
    return origin


def run_reconcile(project_root, log_path, *extra_args, script=SCRIPT):
    proc = subprocess.run(
        [sys.executable, "-I", str(script), str(project_root), str(log_path), *extra_args],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    return proc


def log_text(date, branch, repo="prisant-labs/prisant-utilities", commit_sha=None, prompt_body="",
             commit_range=None):
    fm = ["---", "date: %s" % date, "repo: %s" % repo, "branch: %s" % branch,
          "summary: test log", "status: completed",
          "files-changed:", "  - some/file.md", "  - other/file.md"]
    if commit_sha:
        fm.append("commit-sha: %s" % commit_sha)
    if commit_range:
        fm.append("commit-range: %s" % commit_range)
    fm.append("---")
    body = "\n\n## Continuation Prompt\n\n" + prompt_body + "\n\n## Waiting on You\n\nNothing pending.\n"
    return "\n".join(fm) + body


def write_log(path, *args, **kwargs):
    Path(path).write_text(log_text(*args, **kwargs), encoding="utf-8")


def merged_branch_cases(root):
    """H-08 AC-6: GitHub deletes a branch once its pull request merges, so the log's branch
    is normally gone at the next resume. 18 of 22 broken commit checks had this cause."""
    origin = init_bare_origin(root)
    repo = init_repo(root)
    git(repo, "remote", "add", "origin", str(origin))
    commit(repo, "base", "2026-10-01T09:00:00-07:00", files={"a.md": "a\n"})
    git(repo, "push", "-u", "origin", "main")

    def branch_with_commit(name, stamp):
        git(repo, "switch", "-c", name, "main")
        sha = commit(repo, "work on " + name, stamp, files={"docs/%s.md" % name.split("/")[1]: "x\n"})
        git(repo, "push", "origin", name)
        return sha

    merged_sha = branch_with_commit("feat/merged", "2026-10-02T09:00:00-07:00")
    squashed_sha = branch_with_commit("feat/squashed", "2026-10-02T10:00:00-07:00")
    git(repo, "switch", "main")
    git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.com", "merge", "--no-ff", "-m", "Merge feat/merged", "feat/merged")
    commit(repo, "later work", "2026-10-03T09:00:00-07:00", files={"next/step.md": "x\n"})
    git(repo, "push", "origin", "main")

    # Deleted elsewhere, the way GitHub does it, so this checkout keeps a stale origin/<branch>.
    for name in ("feat/merged", "feat/squashed"):
        git(origin, "branch", "-D", name)

    def commits_since(name, checkout, **log_args):
        log = root / "log.md"
        write_log(log, "2026-10-02T12:00:00-07:00", name, prompt_body="Finish `next/step.md`.", **log_args)
        report = json.loads(run_reconcile(checkout, log, "--json").stdout)
        return report["checks"]["commits_since"], report["checks"]["next_action_overlap"]

    def judge_merged(label, checkout):
        got, overlap = commits_since("feat/merged", checkout, commit_sha=merged_sha)
        check("merged branch, %s: the commits on origin/main are a finding, not broken" % label,
              got["state"] == "finding" and got.get("remote_count") == 2, got)
        check("merged branch, %s: the detail says the branch was merged into origin/main" % label,
              "merged" in got["detail"] and "origin/main" in got["detail"], got["detail"])
        check("merged branch, %s: the next action's file is seen on origin/main" % label,
              overlap["state"] == "finding" and "next/step.md" in overlap.get("overlap", []), overlap)

    judge_merged("stale origin ref", repo)
    clone = root / "clone"
    git(root, "clone", str(origin), str(clone))
    judge_merged("no origin ref", clone)

    got, _ = commits_since("feat/squashed", repo, commit_sha=squashed_sha)
    check("squashed branch: the check stays broken and says it cannot tell",
          got["state"] == "broken" and "cannot tell" in got["detail"], got)
    got, _ = commits_since("feat/merged", clone)
    check("merged branch, a log with no commit: broken, because nothing proves the merge",
          got["state"] == "broken" and "cannot tell" in got["detail"], got)


def main() -> int:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        tmp = Path(tmp)

        # ---------------------------------------------------------------
        # Shared fixture: a repo with a bare origin, an initial commit at
        # a pinned date, a rename, two more commits, and a tag cut after
        # the log date.
        # ---------------------------------------------------------------
        origin = init_bare_origin(tmp / "shared")
        repo = init_repo(tmp / "shared")
        git(repo, "remote", "add", "origin", str(origin))

        log_date = "2026-10-01T09:00:00-07:00"
        c0 = commit(repo, "initial", "2026-10-01T09:00:00-07:00", files={
            "real/fileA.md": "a\n",
            "docs/old-name.md": "renamed later\n",
        })
        git(repo, "push", "-u", "origin", "main")

        # A rename, landing after the log date: docs/old-name.md -> docs/new-name.md.
        git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.com",
            "mv", "docs/old-name.md", "docs/new-name.md")
        git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.com",
            "commit", "-m", "rename",
            env_extra={"GIT_AUTHOR_DATE": "2026-10-02T09:00:00-07:00",
                       "GIT_COMMITTER_DATE": "2026-10-02T09:00:00-07:00"})

        # A commit touching src/touched.md, used by the overlap test.
        c2 = commit(repo, "touch overlap file", "2026-10-03T09:00:00-07:00",
                     files={"src/touched.md": "content\n"})
        git(repo, "push", "origin", "main")

        # A tag cut after the log date.
        git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.com",
            "tag", "-a", "v1.0.0", "-m", "release",
            env_extra={"GIT_COMMITTER_DATE": "2026-10-04T09:00:00-07:00"})
        git(repo, "push", "origin", "--tags")

        log_with_sha = tmp / "shared" / "log_with_sha.md"
        write_log(log_with_sha, log_date, "main", commit_sha=c0,
                  prompt_body="Finish the work. See `real/fileA.md` and `docs/old-name.md`. "
                              "Also touch `src/touched.md` and `docs/never-existed.md`.")

        log_date_only = tmp / "shared" / "log_date_only.md"
        write_log(log_date_only, log_date, "main",
                  prompt_body="Finish the work. See `real/fileA.md`.")

        # 1. Commit count via commit-sha.
        proc = run_reconcile(repo, log_with_sha, "--json")
        check("commit-sha path exits non-fatally", proc.returncode in (0, 1), proc.stderr)
        report = json.loads(proc.stdout)
        check("commit-sha: commits_since is a finding", report["checks"]["commits_since"]["state"] == "finding",
              report["checks"]["commits_since"])
        check("commit-sha: counts exactly 2 commits since c0",
              report["checks"]["commits_since"]["count"] == 2, report["checks"]["commits_since"])

        # 2. Commit count via date fallback (no commit-sha field).
        proc2 = run_reconcile(repo, log_date_only, "--json")
        report2 = json.loads(proc2.stdout)
        check("date-fallback: commits_since is a finding", report2["checks"]["commits_since"]["state"] == "finding",
              report2["checks"]["commits_since"])
        check("date-fallback agrees with commit-sha path on count",
              report2["checks"]["commits_since"]["count"] == report["checks"]["commits_since"]["count"],
              (report2["checks"]["commits_since"], report["checks"]["commits_since"]))

        # 3. Tag created after the log date.
        check("release_cut: v1.0.0 flagged as cut since the log",
              report["checks"]["release_cut"]["state"] == "finding"
              and "v1.0.0" in report["checks"]["release_cut"].get("new_tags", []),
              report["checks"]["release_cut"])

        # 4. Renamed file gets a rename hint; missing-with-no-hint stays a plain miss.
        missing = {m["cite"]: m["rename_hint"] for m in report["checks"]["path_existence"]["missing"]}
        check("path_existence: old-name.md flagged missing", "docs/old-name.md" in missing, missing)
        check("path_existence: rename hint points at new-name.md",
              missing.get("docs/old-name.md") == "docs/new-name.md", missing)
        check("path_existence: never-existed.md flagged missing with no hint",
              "docs/never-existed.md" in missing and missing["docs/never-existed.md"] is None, missing)
        check("path_existence: fileA.md (exists) not flagged", "real/fileA.md" not in missing, missing)

        # 5. File-overlap advisory.
        check("next_action_overlap: src/touched.md flagged",
              report["checks"]["next_action_overlap"]["state"] == "finding"
              and "src/touched.md" in report["checks"]["next_action_overlap"].get("overlap", []),
              report["checks"]["next_action_overlap"])

        # 6. No-mutation: HEAD, index and working tree are unchanged by either run above, and no
        # forbidden verb was ever invoked.
        head_after = git(repo, "rev-parse", "HEAD").strip()
        check("no-mutation: HEAD unchanged", head_after == c2, (head_after, c2))
        status_after = git(repo, "status", "--short")
        check("no-mutation: working tree clean", status_after.strip() == "", status_after)
        forbidden = {"pull", "merge", "checkout", "reset", "push"}
        bad_calls = [c for c in report["commands_run"] if len(c["argv"]) > 1 and c["argv"][1] in forbidden]
        check("no-mutation: no forbidden verb in commands_run", not bad_calls, bad_calls)
        check("no-mutation: fetch recorded as --no-prune",
              any(c["argv"][:2] == ["git", "fetch"] and "--no-prune" in c["argv"] for c in report["commands_run"]),
              report["commands_run"])

        # 6b. AC-2: every one of hygiene-sweep.md Check 1's six commands actually ran
        # (with the documented --no-prune deviation on the fetch), not just a subset.
        argvs = [c["argv"] for c in report["commands_run"]]
        check1_commands = [
            ["git", "fetch", "--no-prune", "origin", "--tags"],
            ["git", "status", "-sb"],
            ["git", "log", "--oneline", "HEAD..@{u}"],
            ["git", "log", "--oneline", "@{u}..HEAD"],
            ["git", "ls-remote", "--heads", "origin"],
            ["git", "tag", "-l", "--sort=v:refname"],
        ]
        missing_check1 = [cmd for cmd in check1_commands if cmd not in argvs]
        check("AC-2: all six hygiene-sweep Check 1 commands ran (--no-prune deviation aside)",
              not missing_check1, missing_check1)

        # 7. Markdown rendering is non-empty and names the broken/finding checks.
        proc_md = run_reconcile(repo, log_with_sha)
        check("markdown output exits matching json overall",
              proc_md.returncode == proc.returncode, (proc_md.returncode, proc.returncode))
        check("markdown mentions release cut", "v1.0.0" in proc_md.stdout, proc_md.stdout)

        # ---------------------------------------------------------------
        # 8. Branch deleted locally and on the remote.
        # ---------------------------------------------------------------
        git(repo, "branch", "feature/gone")
        git(repo, "push", "origin", "feature/gone")
        log_branch = tmp / "shared" / "log_branch.md"
        write_log(log_branch, log_date, "feature/gone", prompt_body="n/a")
        git(repo, "branch", "-D", "feature/gone")
        git(repo, "push", "origin", "--delete", "feature/gone")
        proc_branch = run_reconcile(repo, log_branch, "--json")
        report_branch = json.loads(proc_branch.stdout)
        check("branch_local: reports gone", report_branch["checks"]["branch_local"]["state"] == "finding",
              report_branch["checks"]["branch_local"])
        check("branch_remote: reports gone", report_branch["checks"]["branch_remote"]["state"] == "finding",
              report_branch["checks"]["branch_remote"])

        # ---------------------------------------------------------------
        # 8b. Regression: commits that landed on origin/<branch> must be visible even when
        # the LOCAL branch ref is stale, because this checkout never pulls or merges. This
        # is the exact shape the 2026-10-15 live run against the real checkout exposed:
        # local `main` sat behind origin/main (two PRs merged there), and the unfixed code
        # read only the local ref and reported a false-clean "no commits landed".
        # ---------------------------------------------------------------
        two_origin = init_bare_origin(tmp / "two-clone")
        seed = init_repo(tmp / "two-clone")
        git(seed, "remote", "add", "origin", str(two_origin))
        remote_ahead_date = "2026-10-01T09:00:00-07:00"
        commit(seed, "seed", remote_ahead_date, files={"seeded.md": "x\n"})
        git(seed, "push", "-u", "origin", "main")

        clone_stale = tmp / "two-clone" / "clone-stale"
        clone_fresh = tmp / "two-clone" / "clone-fresh"
        git(tmp / "two-clone", "clone", str(two_origin), str(clone_stale))
        git(tmp / "two-clone", "clone", str(two_origin), str(clone_fresh))

        # The second clone pushes a commit after the log date. The first clone's local
        # `main` never moves: no pull, no merge, exactly how a resume-time checkout works.
        # The touched file needs a path separator to be an in-scope citation under D-12's
        # rule (AC-6/AC-7 share one citation set; a bare backtick-wrapped filename with no
        # separator is branch (b), resolved silently, and never enters the overlap set).
        commit(clone_fresh, "pushed after the log", "2026-10-02T09:00:00-07:00",
               files={"remote/only.md": "pushed from elsewhere\n"})
        git(clone_fresh, "push", "origin", "main")

        log_remote_ahead = tmp / "two-clone" / "log.md"
        write_log(log_remote_ahead, remote_ahead_date, "main",
                  prompt_body="Finish the work. See `remote/only.md`.")

        proc_ra = run_reconcile(clone_stale, log_remote_ahead, "--json")
        report_ra = json.loads(proc_ra.stdout)
        check("remote-ahead: commits_since is a finding, not a false-clean 'ok'",
              report_ra["checks"]["commits_since"]["state"] == "finding",
              report_ra["checks"]["commits_since"])
        check("remote-ahead: next_action_overlap sees the remote-only touched file",
              report_ra["checks"]["next_action_overlap"]["state"] == "finding"
              and "remote/only.md" in report_ra["checks"]["next_action_overlap"].get("overlap", []),
              report_ra["checks"]["next_action_overlap"])
        check("remote-ahead: the stale clone is reported behind origin/main",
              "is 1 commit(s) behind origin/main" in report_ra["checks"]["commits_since"]["detail"],
              report_ra["checks"]["commits_since"]["detail"])

        # C-02 OQ7, the wording half: the clone that made the commit is not behind, so
        # its remote commits must not be called "not yet reflected" in the local branch.
        report_rf = json.loads(run_reconcile(clone_fresh, log_remote_ahead, "--json").stdout)
        rf_detail = report_rf["checks"]["commits_since"]["detail"]
        check("OQ7 wording: a clone level with origin is not told its commits are unreflected",
              "not yet" not in rf_detail and "all already in the local branch" in rf_detail, rf_detail)

        # ---------------------------------------------------------------
        # 8c. C-02 OQ7, the anchor half: the 2026-10-20 reproduction. A wrap's `date` is
        # taken when the wrap starts, so a pull request merged during the wrap lands after
        # that date. The wrap's `commit-range` already ends at that merge. Without the
        # anchor the date fallback counts the merge as new; with it, nothing is new.
        # ---------------------------------------------------------------
        wr_origin = init_bare_origin(tmp / "wrap-merge")
        wr_repo = init_repo(tmp / "wrap-merge")
        git(wr_repo, "remote", "add", "origin", str(wr_origin))
        wr_base = commit(wr_repo, "before the wrap", "2026-10-19T19:00:00-07:00", files={"a.md": "a\n"})
        wr_merge = commit(wr_repo, "merged during the wrap", "2026-10-19T20:22:00-07:00", files={"b.md": "b\n"})
        git(wr_repo, "push", "-u", "origin", "main")
        wrap_start = "2026-10-19T19:28:00-07:00"
        wr_range = "%s..%s" % (wr_base[:7], wr_merge[:7])

        log_wr_date = tmp / "wrap-merge" / "log_date.md"
        write_log(log_wr_date, wrap_start, "main", prompt_body="n/a")
        wr_without = json.loads(run_reconcile(wr_repo, log_wr_date, "--json").stdout)["checks"]["commits_since"]
        check("OQ7 canary: without commit-range, the merge during the wrap reads as new",
              wr_without["state"] == "finding" and wr_without["count"] == 1, wr_without)

        log_wr_range = tmp / "wrap-merge" / "log_range.md"
        write_log(log_wr_range, wrap_start, "main", prompt_body="n/a", commit_range=wr_range)
        wr_with = json.loads(run_reconcile(wr_repo, log_wr_range, "--json").stdout)["checks"]["commits_since"]
        check("OQ7: with commit-range, nothing landed since the log",
              wr_with["state"] == "ok" and wr_with["count"] == 0 and wr_with["remote_count"] == 0, wr_with)
        check("OQ7: the detail names the commit-range anchor",
              "commit-range end `%s`" % wr_merge[:7] in wr_with["detail"], wr_with["detail"])

        # A commit after the range's end still counts: the anchor hides only what the log saw.
        commit(wr_repo, "after the wrap", "2026-10-20T09:00:00-07:00", files={"c.md": "c\n"})
        wr_after = json.loads(run_reconcile(wr_repo, log_wr_range, "--json").stdout)["checks"]["commits_since"]
        check("OQ7: a commit after the range's end is still counted",
              wr_after["state"] == "finding" and wr_after["count"] == 1, wr_after)

        # commit-sha, when present, still wins over commit-range.
        log_wr_both = tmp / "wrap-merge" / "log_both.md"
        write_log(log_wr_both, wrap_start, "main", prompt_body="n/a",
                  commit_sha=wr_base, commit_range=wr_range)
        wr_both = json.loads(run_reconcile(wr_repo, log_wr_both, "--json").stdout)["checks"]["commits_since"]
        check("OQ7: commit-sha outranks commit-range",
              wr_both["count"] == 2 and "commit-sha `%s`" % wr_base in wr_both["detail"], wr_both)

        # ---------------------------------------------------------------
        # 9. Fetch failure: origin points at a path that does not exist. Must be BROKEN,
        # never silently clean.
        # ---------------------------------------------------------------
        broken_repo = init_repo(tmp / "broken-origin")
        commit(broken_repo, "initial", log_date, files={"a.md": "x\n"})
        git(broken_repo, "remote", "add", "origin", str(tmp / "does-not-exist.git"))
        log_broken = tmp / "broken-origin" / "log.md"
        write_log(log_broken, log_date, "main", prompt_body="n/a")
        proc_broken = run_reconcile(broken_repo, log_broken, "--json", "--fetch-timeout", "5")
        report_broken = json.loads(proc_broken.stdout)
        check("fetch failure: remote_fetch is broken",
              report_broken["checks"]["remote_fetch"]["state"] == "broken", report_broken["checks"]["remote_fetch"])
        check("fetch failure: overall exit is 2 (broken), never 0",
              proc_broken.returncode == 2, proc_broken.returncode)
        check("fetch failure: release_cut does not claim a clean result",
              report_broken["checks"]["release_cut"]["state"] == "broken", report_broken["checks"]["release_cut"])

        # ---------------------------------------------------------------
        # 9b. ahead_behind must not fail open on a dead remote once an upstream exists.
        # A repo with no upstream reports "no upstream configured" regardless of the
        # remote's reachability (fixture 9 above), which cannot exercise this branch; this
        # fixture pushes first so @{u} is real, then breaks the remote URL.
        # ---------------------------------------------------------------
        ab_origin = init_bare_origin(tmp / "ahead-behind")
        ab_repo = init_repo(tmp / "ahead-behind")
        git(ab_repo, "remote", "add", "origin", str(ab_origin))
        commit(ab_repo, "initial", log_date, files={"a.md": "x\n"})
        git(ab_repo, "push", "-u", "origin", "main")
        git(ab_repo, "remote", "set-url", "origin", str(tmp / "does-not-exist-2.git"))
        log_ab = tmp / "ahead-behind" / "log.md"
        write_log(log_ab, log_date, "main", prompt_body="n/a")
        proc_ab = run_reconcile(ab_repo, log_ab, "--json", "--fetch-timeout", "5")
        report_ab = json.loads(proc_ab.stdout)
        check("ahead_behind: broken on a dead remote with a real upstream (never fail-open)",
              report_ab["checks"]["ahead_behind"]["state"] == "broken", report_ab["checks"]["ahead_behind"])

        # ---------------------------------------------------------------
        # 10. Timeout path: an unreasonably small --fetch-timeout against a real origin.
        # ---------------------------------------------------------------
        proc_timeout = run_reconcile(repo, log_with_sha, "--json", "--fetch-timeout", "0.0001")
        report_timeout = json.loads(proc_timeout.stdout)
        check("timeout: remote_fetch is broken, not clean",
              report_timeout["checks"]["remote_fetch"]["state"] == "broken", report_timeout["checks"]["remote_fetch"])
        check("timeout: overall exit is 2, never 0",
              proc_timeout.returncode == 2, proc_timeout.returncode)

        # ---------------------------------------------------------------
        # 11. Canary: disable the rename-hint rule in a temporary copy of the script, and
        # prove the rename-hint test above fails against that copy. The real file is never
        # written: an interrupted run once left the disabled rule in the tracked file.
        # ---------------------------------------------------------------
        mutated = RECONCILE_SOURCE.replace(
            "def rename_hint(cwd, path, timeout, commands_run):",
            "def rename_hint(cwd, path, timeout, commands_run):\n"
            "    return None  # CANARY: rule disabled\n"
            "    # unreachable:",
            1,
        )
        if mutated == RECONCILE_SOURCE:
            check("canary: mutation target found in source", False, "rename_hint() signature not found")
        else:
            canary_script = tmp / "canary" / "reconcile.py"
            canary_script.parent.mkdir()
            canary_script.write_text(mutated, encoding="utf-8")
            proc_canary = run_reconcile(repo, log_with_sha, "--json", script=canary_script)
            report_canary = json.loads(proc_canary.stdout)
            canary_missing = {m["cite"]: m["rename_hint"]
                               for m in report_canary["checks"]["path_existence"]["missing"]}
            check("canary: with the rule disabled, the rename-hint assertion now fails",
                  canary_missing.get("docs/old-name.md") != "docs/new-name.md", canary_missing)

        # ---------------------------------------------------------------
        # 11. "Recent tags" orders by version, not by text. A plain `git tag -l`
        # sorts v0.10.0 before v0.7.0, so its last five lines dropped every
        # two-digit minor version (seen live on 2026-10-31 at tag v0.11.0).
        # ---------------------------------------------------------------
        tag_origin = init_bare_origin(tmp / "tagsort")
        tag_repo = init_repo(tmp / "tagsort")
        git(tag_repo, "remote", "add", "origin", str(tag_origin))
        commit(tag_repo, "initial", "2026-10-01T09:00:00-07:00", files={"a.md": "a\n"})
        git(tag_repo, "push", "-u", "origin", "main")
        for tag in ["v0.2.0", "v0.7.0", "v0.8.0", "v0.9.0", "v0.10.0", "v0.11.0"]:
            git(tag_repo, "tag", tag)
        tag_log = tmp / "tagsort" / "log.md"
        write_log(tag_log, "2026-10-01T09:00:00-07:00", "main", prompt_body="n/a")
        report_tags = json.loads(run_reconcile(tag_repo, tag_log, "--json").stdout)
        tag_detail = report_tags["checks"]["remote_branches"]["detail"]
        check("recent tags are the five highest versions, in version order",
              "Recent tags: v0.7.0, v0.8.0, v0.9.0, v0.10.0, v0.11.0." in tag_detail, tag_detail)

        merged_branch_cases(tmp / "merged")

        after = SCRIPT.stat()
        check("the real reconcile.py is never written by this test",
              SCRIPT.read_bytes() == SCRIPT_BYTES and after.st_mtime_ns == SCRIPT_MTIME_NS)

    failed =[name for name, ok, _ in results if not ok]
    print()
    print(f"{len(results) - len(failed)}/{len(results)} checks passed.")
    if failed:
        print("FAILED: " + ", ".join(failed))
        return 1
    print("ALL PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
