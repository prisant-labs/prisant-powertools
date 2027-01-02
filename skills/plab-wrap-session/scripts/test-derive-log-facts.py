#!/usr/bin/env python3
"""Fixture tests for derive-log-facts.py. No test framework required.

Run: python skills/plab-wrap-session/scripts/test-derive-log-facts.py

Every case builds a throwaway git fixture in a temp directory, so these tests never
touch a real git checkout or a real session-log store, matching the precedent set by
test-organize-logs.py in this same directory.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "derive-log-facts.py"

# Never the literal glyph in a committed file: U+274C, the cross mark, built
# from chr() so this file does not itself become a canary for anything.
CROSS = chr(0x274C)

results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))
    suffix = f"  |  {detail}" if detail and not ok else ""
    print(f"{'PASS' if ok else 'FAIL'}  {name}{suffix}")


def run_script(
    *args: str,
    timeout: float = 20,
    no_session_env: bool = False,
    python_args: list[str] | None = None,
    extra_env: dict | None = None,
) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    if no_session_env:
        env.pop("CLAUDE_CODE_SESSION_ID", None)
    if extra_env:
        env.update(extra_env)
    return subprocess.run(
        [sys.executable, *(python_args or []), str(SCRIPT), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        env=env,
    )


def git(repo: Path, *args: str, check_rc: bool = True, extra_env: dict | None = None) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    env.update(
        {
            "GIT_AUTHOR_NAME": "Test",
            "GIT_AUTHOR_EMAIL": "test@example.invalid",
            "GIT_COMMITTER_NAME": "Test",
            "GIT_COMMITTER_EMAIL": "test@example.invalid",
            "GIT_OPTIONAL_LOCKS": "0",
            "GIT_TERMINAL_PROMPT": "0",
        }
    )
    if extra_env:
        env.update(extra_env)
    proc = subprocess.run(
        ["git", *args], cwd=str(repo), capture_output=True, text=True,
        encoding="utf-8", errors="replace", env=env,
    )
    if check_rc and proc.returncode != 0:
        raise RuntimeError(f"git {args} failed in {repo}: {proc.stderr}")
    return proc


def init_repo(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    git(path, "init", "-b", "main")
    (path / "README.md").write_text("hello\n", encoding="utf-8")
    git(path, "add", "README.md")
    git(path, "commit", "-m", "initial commit")
    return path


def hash_tree(root: Path) -> dict[str, str]:
    """sha256 of every file under root, keyed by relative path."""
    out = {}
    for p in sorted(root.rglob("*")):
        if p.is_file():
            out[str(p.relative_to(root))] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def make_log(store: Path, name: str, body: str) -> Path:
    store.mkdir(parents=True, exist_ok=True)
    path = store / name
    path.write_text(body, encoding="utf-8")
    return path


BASIC_LOG_BODY = """---
date: 2026-08-18T09:09:00-07:00
type: session-log
---

# Session log

## Decisions Made

1. **Decision one.** Reasoning for the first decision.
2. **Decision two.** Reasoning for the second decision.
3. **Decision three.** Reasoning for the third decision.

## Waiting on You

Intro sentence, not a bullet, should be excluded.

- **Item one** (blocked since 2026-08-01). Some detail about item one.
- **Item two** (blocked since 2026-09-15). Some detail about item two.

## What's Next

1. Do the next thing.
"""


def w07_log(store: Path, name: str, *, session_id: str | None = None, waiting: int = 0,
            branch: str = "main") -> Path:
    """A W-07 fixture log whose `date:` is the file name's time in UTC."""
    date = f"{name[0:10]}T{name[11:13]}:{name[14:16]}:00+00:00"
    head = ["---", f"date: {date}", "type: session-log", f"branch: {branch}"]
    if session_id:
        head.append(f"session-id: {session_id}")
    body = head + ["---", "", "# Log", "", "## Waiting on You", ""]
    body += [f"- **{name[:10]} item {i}** (blocked since 2026-11-01). Detail." for i in range(waiting)]
    return make_log(store, name, "\n".join(body) + "\n")


def run_in_process(module, argv: list[str]) -> dict:
    """Run derive-log-facts.py's main() inside this process and parse its JSON,
    so a canary can swap one of the module's functions first."""
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        module.main(argv)
    return json.loads(buf.getvalue())


def w07_cases(root: Path) -> None:
    """W-07 (session-aware wrap and continue), phase 2."""
    # AC-2: session-id and session-start. Line 1 of the transcript has no
    # timestamp, as real transcripts' metadata lines do not.
    repo = init_repo(root / "w07-session")
    tdir = root / "w07-transcripts" / "proj"
    tdir.mkdir(parents=True)
    (tdir / "w07-sess.jsonl").write_text(
        json.dumps({"type": "custom-title"}) + "\n"
        + json.dumps({"type": "attachment", "timestamp": "2026-11-01T09:00:00.000Z"}) + "\n",
        encoding="utf-8",
    )
    targs = ["--session-id", "w07-sess", "--transcript-dir", str(tdir.parent)]
    proc = run_script(str(repo), "--json", *targs)
    data = json.loads(proc.stdout)
    check("W-07 AC-2: session-id is reported",
          data.get("session-id") == "w07-sess", str(data.get("session-id")))
    check("W-07 AC-2: session-start is the first timestamp, past a line without one",
          data.get("session-start") == "2026-11-01T09:00:00.000Z", str(data.get("session-start")))

    proc = run_script(str(repo), "--json", no_session_env=True)
    data = json.loads(proc.stdout)
    check("W-07 AC-2: with no session id, both fields are null",
          data.get("session-id") is None and data.get("session-start") is None,
          f"{data.get('session-id')}, {data.get('session-start')}")
    proc = run_script(str(repo), no_session_env=True)
    check("W-07 AC-2: the digest names no-session-id on the session-start line",
          "session-start: null (no-session-id)" in proc.stdout, proc.stdout[:400])

    # AC-2's canary, in process: a session-start reader that looks at line 1 only.
    import importlib.util
    spec = importlib.util.spec_from_file_location("dlf_under_test", SCRIPT)
    dlf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dlf)

    def first_line_only(path):
        if path is None:
            return None
        with path.open(encoding="utf-8") as fh:
            return json.loads(fh.readline()).get("timestamp")

    original = dlf.get_session_start_ts
    dlf.get_session_start_ts = first_line_only
    try:
        mutated = run_in_process(dlf, [str(repo), "--json", *targs])
    finally:
        dlf.get_session_start_ts = original
    check("W-07 AC-2 canary: a line-1-only session-start reader is caught",
          mutated.get("session-start") != "2026-11-01T09:00:00.000Z", str(mutated.get("session-start")))

    # AC-4 and AC-5, end to end: C was written before this session started
    # (2026-11-09 09:00 UTC) and D by another session after it.
    repo = init_repo(root / "w07-carry")
    store = repo / "_local" / "_session-logs"
    c_name, d_name = "2026-11-09_07-00_claude_c.md", "2026-11-09_17-00_claude_d.md"
    w07_log(store, c_name, session_id="sc", waiting=1)
    w07_log(store, d_name, session_id="sd", waiting=2)
    ctdir = root / "w07-carry-transcripts" / "proj"
    ctdir.mkdir(parents=True)
    (ctdir / "me.jsonl").write_text(
        json.dumps({"type": "attachment", "timestamp": "2026-11-09T09:00:00.000Z"}) + "\n", encoding="utf-8")
    cargs = ["--session-id", "me", "--transcript-dir", str(ctdir.parent)]

    data = json.loads(run_script(str(repo), "--json", *cargs).stdout)
    eg = data["evidence-gathering"]
    check("W-07 AC-4: with no resumed-from, the newest log carries, concurrent or not (D7)",
          eg["carry-forward"]["log"] == d_name and eg["carry-forward"]["rule"] == "newest-overall",
          str(eg["carry-forward"]))
    check("W-07 AC-5: a log another session wrote after this session started is listed",
          eg["concurrent-logs"] == [d_name] and eg["concurrent-logs-reason"] is None, str(eg["concurrent-logs"]))
    check("W-07: Waiting on You comes from the carry-forward log",
          len(eg["waiting-on-you"]) == 2, str(eg["waiting-on-you"]))

    data = json.loads(run_script(str(repo), "--json", *cargs, "--resumed-from", c_name).stdout)
    eg = data["evidence-gathering"]
    check("W-07 AC-4: --resumed-from wins over a newer log",
          eg["carry-forward"]["log"] == c_name and eg["carry-forward"]["rule"] == "resumed-from",
          str(eg["carry-forward"]))
    check("W-07: with --resumed-from, Waiting on You comes from that older log",
          len(eg["waiting-on-you"]) == 1 and eg["newest-log"] == d_name,
          f"{eg['waiting-on-you']}, newest {eg['newest-log']}")

    data = json.loads(run_script(str(repo), "--json", *cargs, "--resumed-from", "2026-01-01_00-00_claude_gone.md").stdout)
    cf = data["evidence-gathering"]["carry-forward"]
    check("W-07: a --resumed-from the store lacks falls through and is reported",
          cf["log"] == d_name and cf["note"] == "resumed-from-not-found", str(cf))

    digest = run_script(str(repo), *cargs).stdout
    check("W-07 AC-5: the digest prints the carry-forward line and the concurrent log",
          f"carry-forward: {d_name} (rule newest-overall)" in digest and "concurrent logs (1)" in digest
          and d_name in digest, digest[:600])

    # AC-9: a linked worktree reads the main checkout's store.
    main = init_repo(root / "w07-main")
    w07_log(main / "_local" / "_session-logs", "2026-11-08_10-00_claude_main.md", waiting=1)
    wt = root / "w07-wt"
    git(main, "worktree", "add", str(wt), "-b", "feat/w07")
    data = json.loads(run_script(str(wt), "--json", no_session_env=True).stdout)
    check("W-07 AC-9: a worktree's store is the main checkout's",
          data["store"]["how"] == "main-checkout"
          and Path(data["store"]["path"]).resolve() == (main / "_local" / "_session-logs").resolve(),
          str(data["store"]))
    check("W-07 AC-9: a worktree carries from the main checkout's newest log",
          data["evidence-gathering"]["carry-forward"]["log"] == "2026-11-08_10-00_claude_main.md",
          str(data["evidence-gathering"]["carry-forward"]))

    # The install guard: a copy of the script without lib/ exits 2 and names the path.
    lone = root / "w07-lone" / "a" / "b" / "c"
    lone.mkdir(parents=True)
    shutil_copy = __import__("shutil").copy2
    shutil_copy(SCRIPT, lone / "derive-log-facts.py")
    proc = subprocess.run([sys.executable, str(lone / "derive-log-facts.py"), str(repo)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
    check("W-07: a missing lib/session-logs.py exits 2 and names the path",
          proc.returncode == 2 and "session-logs.py" in proc.stderr, f"rc {proc.returncode}: {proc.stderr[:200]}")


def load_module(name: str):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def section_after(digest: str, label: str) -> str:
    """The line starting with `label` and the line after it, stripped. Skips the
    summary of broken facts at the top, which names the same facts."""
    lines = digest[digest.index("Frontmatter fields"):].splitlines()
    for i, line in enumerate(lines):
        if line.strip().startswith(label):
            return " / ".join(part.strip() for part in lines[i:i + 2])
    return f"<no line starts with {label!r}>"


def broken_git_cases(root: Path) -> None:
    """A git command that fails or times out is reported as broken, never as an
    empty list (2027-01-02). Reproduced on this repository: with git slow, the
    digest said dirty=0 and files-changed (0), and check 4 reported every skill
    as changed since the last tag."""
    repo = init_repo(root / "broken-git")
    for skill in ("alpha", "beta"):
        d = repo / "skills" / skill
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text(f'---\nname: {skill}\nmetadata:\n  version: "1.0.0"\n---\n', encoding="utf-8")
        (d / "HISTORY.md").write_text("| Version |\n|---|\n| 1.0.0 |\n", encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-m", "two skills")
    git(repo, "tag", "v1.0.0")
    (repo / "after.txt").write_text("after\n", encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-m", "after the release")
    (repo / "dirty.txt").write_text("dirty\n", encoding="utf-8")
    argv = [str(repo), "--base", "v1.0.0", "--session-id", "none", "--transcript-dir", str(root / "no-transcripts")]

    healthy: dict[tuple, tuple] = {}

    def with_failure(matches, result=(124, "", "timed out")):
        """One run with matching git calls failing: its JSON, and the digest
        rendered from it. The wrap reads the digest, so a fact that is broken
        only in the JSON is still a silent failure."""
        module = load_module("dlf_broken_git")
        original = module.run_git

        def fake(args, cwd, timeout=10):
            if matches(args):
                return result
            # The fixture does not change between cases, so each healthy answer
            # is asked for once. Without this the cases took over two minutes.
            if tuple(args) not in healthy:
                healthy[tuple(args)] = original(args, cwd, timeout)
            return healthy[tuple(args)]

        module.run_git = fake
        data = run_in_process(module, [*argv, "--json"])
        return data, module.render(data)

    def broken_facts(data: dict) -> list[str]:
        return [b["fact"] for b in data.get("broken", [])]

    # Healthy: nothing is broken, and the digest does not mention it.
    data, digest = with_failure(lambda a: False)
    check("broken git: a healthy run reports no broken fact",
          data.get("broken") == [] and "BROKEN" not in digest, str(data.get("broken")))
    check("broken git: the fixture is really dirty and changed when git works",
          data["files-changed"] == ["after.txt"] and len(data["hygiene-sweep"]["check2-worktree"]["dirty"]) == 1,
          str(data["files-changed"]))

    # One command at a time: the fact is named, and its line in the digest says
    # BROKEN and an unknown count, where it used to say 0 and (none).
    singles = [
        ("files-changed", lambda a: a[:2] == ["diff", "--name-only"], "files-changed ("),
        ("dirty", lambda a: a[0] == "status", "dirty:"),
        ("stashes", lambda a: a[0] == "stash", "stashes:"),
        ("worktrees", lambda a: a[0] == "worktree", "worktrees:"),
        ("unpushed-commits", lambda a: a[0] == "log" and a[-1] == "@{u}..HEAD", "unpushed-commits ("),
        ("commits-behind", lambda a: a[0] == "log" and a[-1] == "HEAD..@{u}", "commits-behind ("),
        ("remote-branches", lambda a: a[0] == "for-each-ref", "remote-branches ("),
        ("gitignored-modified", lambda a: a[0] == "ls-files", "gitignored-modified ("),
    ]
    for fact, matches, label in singles:
        data, digest = with_failure(matches)
        shown = section_after(digest, label)
        check(f"broken git: a timed-out command is reported as broken for {fact}",
              broken_facts(data) == [fact], str(data.get("broken")))
        check(f"broken git: the digest shows {fact} as BROKEN, never as none",
              "BROKEN" in shown and "(none)" not in shown and "(0" not in shown, shown)

    data, digest = with_failure(lambda a: a[0] == "status")
    check("broken git: check 2's count line says unknown, not dirty=0",
          "dirty=unknown" in digest and "dirty=0" not in digest, section_after(digest, "Check 2"))
    data, digest = with_failure(lambda a: a[:2] == ["tag", "-l"])
    check("broken git: a timed-out tag list is BROKEN",
          broken_facts(data) == ["tags-tail"] and "BROKEN" in section_after(digest, "tags-tail"),
          section_after(digest, "tags-tail"))
    data, digest = with_failure(lambda a: a[0] == "rev-list" and "--count" in a)
    check("broken git: a timed-out ahead/behind count is BROKEN",
          broken_facts(data) == ["ahead-behind"] and "BROKEN" in section_after(digest, "Check 1"),
          section_after(digest, "Check 1"))

    # Check 4 failed in the other direction: a timeout read as "this skill changed".
    data, digest = with_failure(lambda a: a[:2] == ["diff", "--quiet"])
    c4 = data["hygiene-sweep"]["check4-doc-drift"]
    check("broken git: a timed-out diff invents no check 4 finding",
          not c4.get("findings") and c4["available"] is False, str(c4))
    check("broken git: check 4 is named as broken", broken_facts(data) == ["check4-doc-drift"], str(data.get("broken")))
    check("broken git: the digest says check 4 is BROKEN",
          "BROKEN" in section_after(digest, "Check 4"), section_after(digest, "Check 4"))
    data, _ = with_failure(lambda a: a[0] == "cat-file")
    check("broken git: a timed-out cat-file is not read as a new skill",
          broken_facts(data) == ["check4-doc-drift"], str(data.get("broken")))

    # A tag lookup that failed is not a repository without tags.
    data, digest = with_failure(lambda a: a[0] == "describe")
    c4 = data["hygiene-sweep"]["check4-doc-drift"]
    check("broken git: a timed-out describe is not reported as no-tags",
          "latest-tag" in broken_facts(data) and "check4-doc-drift" not in broken_facts(data) and c4.get("reason") != "no-tags", f"{data.get('broken')} {c4}")
    check("broken git: version-vs-tag is unknown, not inconsistent, when the tag is unknown",
          data["hygiene-sweep"]["check3-release"]["version-vs-tag"]["consistent"] is None,
          str(data["hygiene-sweep"]["check3-release"]))

    # Any failure of a command that should always work, not only a timeout.
    data, digest = with_failure(lambda a: a[0] == "status", (128, "", "fatal: index file corrupt"))
    check("broken git: a fatal error is broken too, and its reason is kept",
          broken_facts(data) == ["dirty"] and "index file corrupt" in digest, str(data.get("broken")))

    # A fact worked out from a broken one is broken too. With no trustworthy
    # base, files-changed (0) is the original bug by another road.
    def line_of(digest: str, label: str) -> str:
        return section_after(digest, label).split(" / ")[0]

    data, digest = with_failure(lambda a: a[:2] == ["rev-parse", "--verify"])
    check("broken git: a broken base breaks files-changed and commit-range",
          broken_facts(data) == ["base", "files-changed", "commit-range"], str(data.get("broken")))
    check("broken git: a broken base is never files-changed (0)",
          "files-changed (unknown)" in digest and "BROKEN" in line_of(digest, "base:"), line_of(digest, "files-changed"))
    healthy.clear()
    default_base = [argv[0], *argv[3:]]
    data = None
    module = load_module("dlf_broken_git_base")
    real = module.run_git
    module.run_git = lambda args, cwd, timeout=10: (
        (124, "", "timed out") if args[0] == "describe" else real(args, cwd, timeout))
    data = run_in_process(module, [*default_base, "--json"])
    check("broken git: a tag lookup that failed is not base resolution none",
          data["base"]["resolution"] == "broken" and "files-changed" in broken_facts(data), str(data["base"]))

    # One-line facts must not show a plausible wrong value.
    data, digest = with_failure(lambda a: a == ["branch", "--show-current"])
    check("broken git: a timed-out branch lookup is not a detached HEAD",
          data["branch"] is None and "BROKEN" in line_of(digest, "branch:"), line_of(digest, "branch:"))
    data, digest = with_failure(lambda a: a == ["remote", "get-url", "origin"])
    check("broken git: a timed-out remote lookup is not the folder name",
          data["repo"] is None and "BROKEN" in line_of(digest, "repo:"), line_of(digest, "repo:"))

    # A fatal error that no list of ordinary answers names is broken everywhere.
    dubious = (128, "", "fatal: detected dubious ownership in repository at 'x'")
    data, digest = with_failure(lambda a: True, dubious)
    want = {"repo", "branch", "base", "files-changed", "commit-range", "latest-tag", "ahead-behind", "dirty",
            "unpushed-commits", "commits-behind", "remote-branches", "tags-tail", "stashes", "worktrees",
            "gitignored-modified"}
    check("broken git: a repository git refuses to read has every fact broken",
          want <= set(broken_facts(data)), str(sorted(want - set(broken_facts(data)))))
    check("broken git: and its digest shows no zero count",
          "(0)" not in digest.split("Verification")[0].replace("(0 item(s)", ""), digest[:400])

    # The store: a timeout must not pass for a folder outside git.
    module = load_module("dlf_broken_git_store")
    module.SL.run_git = lambda args, cwd, timeout=10: (124, "")
    data = run_in_process(module, [*argv, "--json"])
    check("broken git: a store that could not be located is broken",
          "store" in broken_facts(data) and "store is BROKEN" in module.render(data), str(data.get("store")))

    # Ordinary states that git reports with a non-zero code stay quiet: no
    # upstream, no origin, no tag, a skill newer than the tag.
    plain = init_repo(root / "broken-git-plain")
    data = json.loads(run_script(str(plain), "--json", "--fetch", no_session_env=True).stdout)
    check("broken git: no upstream, no origin and no tag are not broken",
          data.get("broken") == [], str(data.get("broken")))

    # A fetch that failed leaves old remote state, which must not be labelled
    # as this run's.
    gone = init_repo(root / "broken-git-gone")
    git(gone, "remote", "add", "origin", str(root / "no-such-remote.git"))
    data = json.loads(run_script(str(gone), "--json", "--fetch", no_session_env=True).stdout)
    check("broken git: a failed fetch is broken, and the state is labelled last-fetch",
          "fetch" in broken_facts(data) and data["hygiene-sweep"]["check1-remote"]["as-of"] == "last-fetch",
          f"{data.get('broken')} {data['hygiene-sweep']['check1-remote'].get('as-of')}")

    # Detached HEAD, an upstream deleted on the remote, no commit yet.
    remote = root / "broken-git-remote.git"
    git(root, "init", "--bare", str(remote))
    moved = init_repo(root / "broken-git-moved")
    git(moved, "remote", "add", "origin", str(remote))
    git(moved, "tag", "v1")
    git(moved, "push", "-u", "origin", "main", "v1")
    git(moved, "checkout", "-b", "short-lived")
    git(moved, "push", "-u", "origin", "short-lived")
    git(moved, "push", "origin", "--delete", "short-lived")
    data = json.loads(run_script(str(moved), "--json", no_session_env=True).stdout)
    check("broken git: a deleted upstream is not broken", data.get("broken") == [], str(data.get("broken")))
    # Someone moves v1 on the remote. Every later fetch --tags exits 1.
    (moved / "n.txt").write_text("n\n", encoding="utf-8")
    git(moved, "add", "-A")
    git(moved, "commit", "-m", "next")
    git(moved, "push", "origin", "+HEAD:refs/tags/v1")
    git(moved, "checkout", "--detach")
    data = json.loads(run_script(str(moved), "--json", "--fetch", no_session_env=True).stdout)
    check("broken git: a moved tag on the remote, and a detached HEAD, are not broken",
          data.get("broken") == [] and data["fetch"]["ok"] is False
          and data["hygiene-sweep"]["check1-remote"]["as-of"] == "this-run-fetch",
          f"{data.get('broken')} {data['fetch']}")
    unborn = root / "broken-git-unborn"
    unborn.mkdir()
    git(unborn, "init", "-b", "main")
    data = json.loads(run_script(str(unborn), "--json", no_session_env=True).stdout)
    check("broken git: a repository with no commit yet is not broken", data.get("broken") == [], str(data.get("broken")))

    # main() can run more than once in a process, so one run's failures must
    # not leak into the next.
    module = load_module("dlf_broken_git_reset")
    original = module.run_git
    module.run_git = lambda args, cwd, timeout=10: (124, "", "timed out") if args[0] == "status" else original(args, cwd, timeout)
    run_in_process(module, [*argv, "--json"])
    module.run_git = original
    check("broken git: a later healthy run starts clean",
          run_in_process(module, [*argv, "--json"]).get("broken") == [])


def main() -> int:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        root = Path(tmp)

        # ------------------------------------------------------------------
        # 1. Basic derivation: machine/repo/branch/files-changed/commit-range/tag
        # ------------------------------------------------------------------
        repo = init_repo(root / "basic")
        git(repo, "tag", "v1.0.0")
        (repo / "a.txt").write_text("changed\n", encoding="utf-8")
        git(repo, "add", "a.txt")
        git(repo, "commit", "-m", "add a.txt")

        proc = run_script(str(repo), "--base", "v1.0.0", "--json")
        check("basic run exits 0", proc.returncode == 0, proc.stderr)
        data = json.loads(proc.stdout)
        check("machine is a non-empty string", bool(data.get("machine")))
        check("branch is main", data.get("branch") == "main", str(data.get("branch")))
        check("files-changed matches git diff --name-only",
              data.get("files-changed") == ["a.txt"], str(data.get("files-changed")))
        check("latest-tag is v1.0.0", data.get("latest-tag") == "v1.0.0", str(data.get("latest-tag")))
        rc, head_short, _ = (0, None, None)
        head_proc = git(repo, "rev-parse", "--short", "HEAD")
        base_proc = git(repo, "rev-parse", "--short", "v1.0.0")
        expected_range = f"{base_proc.stdout.strip()}..{head_proc.stdout.strip()}"
        check("commit-range matches manual rev-parse",
              data.get("commit-range") == expected_range,
              f"{data.get('commit-range')} != {expected_range}")

        # ------------------------------------------------------------------
        # 2. Base resolution order: explicit > upstream > latest-tag > none
        # ------------------------------------------------------------------
        no_remote = init_repo(root / "no-remote-no-tag")
        proc = run_script(str(no_remote), "--json")
        data = json.loads(proc.stdout)
        check("no remote, no tag: base resolution is none",
              data["base"]["resolution"] == "none", str(data["base"]))
        check("no base: files-changed is empty", data["files-changed"] == [])
        check("no base: commit-range is null", data["commit-range"] is None)

        tagged_only = init_repo(root / "tagged-only")
        git(tagged_only, "tag", "v0.1.0")
        (tagged_only / "b.txt").write_text("x\n", encoding="utf-8")
        git(tagged_only, "add", "b.txt")
        git(tagged_only, "commit", "-m", "add b.txt")
        proc = run_script(str(tagged_only), "--json")
        data = json.loads(proc.stdout)
        check("tag but no upstream: base resolution is latest-tag",
              data["base"]["resolution"] == "latest-tag", str(data["base"]))

        # Session-start resolution (spec D7, revised 2026-10-15): when a transcript
        # gives a start timestamp, the default base is the commit on HEAD just
        # before it, even when an upstream tracking ref exists and points at HEAD
        # itself (the exact case that made files-changed empty for a pushed session).
        session_start_repo = init_repo(root / "session-start")
        d0 = "2026-10-12T09:00:00+00:00"
        git(session_start_repo, "commit", "--amend", "--no-edit", "--date", d0,
            extra_env={"GIT_AUTHOR_DATE": d0, "GIT_COMMITTER_DATE": d0})
        # Push to a bare remote so an upstream tracking ref exists and, after the
        # second commit below, points at HEAD itself - the exact shape that made
        # Option B (upstream-only) resolve to an empty files-changed.
        bare = root / "session-start-bare.git"
        git(root, "init", "--bare", str(bare))
        git(session_start_repo, "remote", "add", "origin", str(bare))
        git(session_start_repo, "push", "-u", "origin", "main")

        # The session's own work: a second commit, after the transcript's start
        # timestamp, also pushed - so the upstream tracking ref points at it too.
        (session_start_repo / "work.txt").write_text("session work\n", encoding="utf-8")
        git(session_start_repo, "add", "work.txt")
        d1 = "2026-10-12T20:00:00+00:00"
        git(session_start_repo, "commit", "-m", "session work",
            extra_env={"GIT_AUTHOR_DATE": d1, "GIT_COMMITTER_DATE": d1})
        git(session_start_repo, "push", "origin", "main")

        ss_transcripts = root / "ss-transcripts" / "proj"
        ss_transcripts.mkdir(parents=True)
        ss_transcript_path = ss_transcripts / "ss-session.jsonl"
        ss_transcript_path.write_text(
            json.dumps({"type": "attachment", "timestamp": "2026-10-12T17:00:00.000Z"}) + "\n",
            encoding="utf-8",
        )

        proc = run_script(str(session_start_repo), "--json", "--session-id", "ss-session",
                           "--transcript-dir", str(ss_transcripts.parent))
        data = json.loads(proc.stdout)
        check("session-start: base resolution is session-start, not upstream",
              data["base"]["resolution"] == "session-start", str(data["base"]))
        check("session-start: files-changed shows the session's own pushed work",
              data["files-changed"] == ["work.txt"], str(data["files-changed"]))

        # ------------------------------------------------------------------
        # 3. decisions-count: mechanical count of '## Decisions Made' entries
        # ------------------------------------------------------------------
        log_dir = root / "logs-1"
        log_path = make_log(log_dir, "x.md", BASIC_LOG_BODY)
        proc = run_script("--count-decisions", str(log_path), "--json")
        check("decisions-count exits 0", proc.returncode == 0, proc.stderr)
        parsed = json.loads(proc.stdout)
        check("decisions-count is 3", parsed.get("decisions-count") == 3, proc.stdout)

        proc = run_script("--count-decisions", str(root / "does-not-exist.md"))
        check("decisions-count on missing file exits non-zero", proc.returncode != 0)

        bullet_log = make_log(log_dir, "bullets.md", (
            "## Decisions Made\n\n"
            "- **Decision one.** Reasoning.\n"
            "- **Decision two.** Reasoning.\n\n"
            "## Files Changed\n"
        ))
        proc = run_script("--count-decisions", str(bullet_log), "--json")
        parsed = json.loads(proc.stdout)
        check("decisions-count counts '-' bullets: 2",
              parsed.get("decisions-count") == 2, proc.stdout)

        star_log = make_log(log_dir, "stars.md", (
            "## Decisions Made\n\n"
            "* Decision one.\n"
            "* Decision two.\n"
            "* Decision three.\n\n"
            "## Files Changed\n"
        ))
        proc = run_script("--count-decisions", str(star_log), "--json")
        parsed = json.loads(proc.stdout)
        check("decisions-count counts '*' bullets: 3",
              parsed.get("decisions-count") == 3, proc.stdout)

        nested_log = make_log(log_dir, "nested.md", (
            "## Decisions Made\n\n"
            "1. **Decision one.** Top-level reasoning.\n"
            "   - A nested sub-bullet elaborating, not a decision of its own.\n"
            "   - Another nested sub-bullet.\n"
            "2. **Decision two.**\n\n"
            "## Files Changed\n"
        ))
        proc = run_script("--count-decisions", str(nested_log), "--json")
        parsed = json.loads(proc.stdout)
        check("decisions-count excludes indented nested sub-bullets: 2, not 4",
              parsed.get("decisions-count") == 2, proc.stdout)

        h3_log = make_log(log_dir, "h3.md", (
            "## Decisions Made\n\n"
            "### Chose option B over option A\n\n"
            "Full alternatives-considered analysis for an architectural decision.\n\n"
            "### Kept the existing retry policy\n\n"
            "More analysis.\n\n"
            "## Files Changed\n"
        ))
        proc = run_script("--count-decisions", str(h3_log), "--json")
        parsed = json.loads(proc.stdout)
        check("decisions-count falls back to '### ' subheadings when no list items: 2",
              parsed.get("decisions-count") == 2, proc.stdout)

        # ------------------------------------------------------------------
        # 4. Waiting on You extraction preserves blocked-since dates verbatim
        # ------------------------------------------------------------------
        woy_project = root / "woy-project"
        woy_project.mkdir()
        make_log(woy_project / "_local" / "_session-logs", "2026-10-01_09-00_claude_x.md", BASIC_LOG_BODY)
        init_repo(woy_project)
        proc = run_script(str(woy_project), "--json")
        data = json.loads(proc.stdout)
        woy = data["evidence-gathering"]["waiting-on-you"]
        check("waiting-on-you has exactly 2 bullets", woy is not None and len(woy) == 2, str(woy))
        check("waiting-on-you excludes the intro paragraph",
              woy is not None and all(line.lstrip().startswith("- ") for line in woy), str(woy))
        check("waiting-on-you preserves (blocked since ...) verbatim",
              woy is not None
              and "(blocked since 2026-08-01)" in woy[0]
              and "(blocked since 2026-09-15)" in woy[1],
              str(woy))

        # 4b. An indented sub-bullet under a top-level item is not its own item
        # (found on the real 2026-10-07 log: "Approve starting the layout
        # effort" carried 6 indented sub-bullets explaining what it would do,
        # and all 6 were being counted as separate, undated Waiting on You
        # items). Top-level only, no leading indentation, matching
        # count_decisions()'s own rule, '-' or '*'.
        subbullet_log = (
            "---\ndate: 2026-10-07T15:56:00-07:00\ntype: session-log\n---\n\n"
            "# Session log\n\n"
            "## Waiting on You\n\n"
            "- **Approve starting the layout effort** (blocked since 2026-10-07). It would:\n"
            "  - unify the ADR criteria in one place;\n"
            "  - write ADR-0001 for decision 21.\n"
            "- **Removed since the 18:04 log** (no date marker, top-level, still flagged).\n"
        )
        subbullet_project = root / "subbullet-project"
        subbullet_project.mkdir()
        make_log(subbullet_project / "_local" / "_session-logs", "2026-10-07_15-56_claude_x.md", subbullet_log)
        init_repo(subbullet_project)
        proc = run_script(str(subbullet_project), "--json")
        data = json.loads(proc.stdout)
        woy2 = data["evidence-gathering"]["waiting-on-you"]
        check(
            "waiting-on-you excludes indented sub-bullets: 2 top-level items, not 4",
            woy2 is not None and len(woy2) == 2,
            str(woy2),
        )

        # 4c. Parked items are carried forward too (W-05, wrap hygiene order).
        # Nothing read a Parked section before 1.9.0, which is how the autonomy
        # brief dropped out of the logs after 2026-10-09. Same top-level rule
        # as Waiting on You; a log with no Parked section yields an empty
        # list, because the section is optional, and no log yields null.
        parked_log = (
            "---\ndate: 2026-10-09T15:56:00-07:00\ntype: session-log\n---\n\n"
            "# Session log\n\n"
            "## Waiting on You\n\nNothing pending.\n\n"
            "## Parked\n\n"
            "- **The autonomy brief** (parked 2026-10-07). A skill that writes /goal prompts.\n"
            "  - an indented note, not its own item\n"
            "* **A smoke test never run.**\n\n"
            "## What's Next\n\n1. Do the next thing.\n"
        )
        parked_project = root / "parked-project"
        parked_project.mkdir()
        make_log(parked_project / "_local" / "_session-logs", "2026-10-09_15-56_claude_x.md", parked_log)
        init_repo(parked_project)
        proc = run_script(str(parked_project), "--json")
        parked = json.loads(proc.stdout)["evidence-gathering"].get("parked")
        check("parked carries 2 top-level items verbatim, not the sub-bullet",
              parked is not None and len(parked) == 2 and "(parked 2026-10-07)" in parked[0], str(parked))
        digest = run_script(str(parked_project)).stdout
        check("the digest prints the parked items for carry-forward",
              "parked (2 item(s)" in digest and "The autonomy brief" in digest, digest[-600:])
        proc = run_script(str(woy_project), "--json")
        check("a log with no Parked section yields an empty parked list",
              json.loads(proc.stdout)["evidence-gathering"].get("parked") == [],
              str(json.loads(proc.stdout)["evidence-gathering"].get("parked")))

        # ------------------------------------------------------------------
        # 5. Log-store discovery: flat, YYYY-MM, legacy; newest wins by filename
        # ------------------------------------------------------------------
        disc_project = root / "discovery-project"
        disc_project.mkdir()
        init_repo(disc_project)
        store = disc_project / "_local" / "_session-logs"
        make_log(store, "2026-07-01_08-00_claude_flat-old.md", "---\ntype: session-log\n---\n# x\n")
        make_log(store / "2026-09", "2026-09-30_23-00_claude_archived-newer.md", "---\ntype: session-log\n---\n# x\n")
        make_log(disc_project / "_agent-context" / "session-log", "2026-05-01_08-00_claude_legacy.md",
                  "---\ntype: session-log\n---\n# x\n")
        proc = run_script(str(disc_project), "--json")
        data = json.loads(proc.stdout)
        check("newest-wins: archived log outranks older flat and legacy logs",
              data["evidence-gathering"]["newest-log"] == "2026-09-30_23-00_claude_archived-newer.md",
              str(data["evidence-gathering"]["newest-log"]))

        no_log_project = root / "no-log-project"
        no_log_project.mkdir()
        init_repo(no_log_project)
        proc = run_script(str(no_log_project), "--json")
        data = json.loads(proc.stdout)
        check("no logs anywhere: newest-log is null and waiting-on-you is null",
              data["evidence-gathering"]["newest-log"] is None
              and data["evidence-gathering"]["waiting-on-you"] is None)
        check("no logs anywhere: parked is null", data["evidence-gathering"].get("parked", "missing") is None,
              str(data["evidence-gathering"].get("parked", "missing")))

        # ------------------------------------------------------------------
        # 6. Capture-record cutoff, with the timezone-conversion canary
        # ------------------------------------------------------------------
        cap_project = root / "capture-project"
        cap_project.mkdir()
        init_repo(cap_project)
        make_log(cap_project / "_local" / "_session-logs", "2026-08-18_09-09_claude_x.md", BASIC_LOG_BODY)
        capture_dir = cap_project / "_local" / "_session-logs" / "_capture"
        capture_dir.mkdir(parents=True)
        # Log's frontmatter date is 2026-08-18T09:09:00-07:00 == 16:09:00Z.
        # Record X (09:15Z) is well BEFORE the true UTC cutoff: a naive comparison
        # that treated the filename's bare "09-09" as if it were already UTC would
        # wrongly call 09:15 > 09:09 and include it. Record Y (16:15Z) is genuinely
        # after the cutoff and must be included.
        records = [
            {"ts": "2026-08-18T09:15:00+00:00", "session_id": "s1", "head": "aaaaaaa"},
            {"ts": "2026-08-18T16:15:00+00:00", "session_id": "s2", "head": "bbbbbbb"},
            {"ts": "2026-08-18T16:20:00+00:00", "session_id": None, "head": "ccccccc"},
        ]
        (capture_dir / "2026-08.jsonl").write_text(
            "\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8"
        )
        proc = run_script(str(cap_project), "--json")
        data = json.loads(proc.stdout)
        cap = data["evidence-gathering"]["capture-records"]
        check("tz-correct cutoff: exactly 1 qualifying record",
              cap.get("available") is True and cap.get("count") == 1, str(cap))
        check("tz-correct cutoff: the qualifying record is the one after the true UTC cutoff",
              cap.get("latest-head") == "bbbbbbb", str(cap))
        check("null session_id record never counted",
              cap.get("count") != 3, str(cap))

        # Filename-fallback path: no frontmatter date line at all. Compute the
        # expected cutoff the same way the script does, on this same machine, so
        # the assertion is timezone-independent.
        fallback_project = root / "capture-fallback-project"
        fallback_project.mkdir()
        init_repo(fallback_project)
        make_log(fallback_project / "_local" / "_session-logs", "2026-08-18_09-09_claude_x.md",
                  "# Session log with no frontmatter date\n")
        fb_capture = fallback_project / "_local" / "_session-logs" / "_capture"
        fb_capture.mkdir(parents=True)
        expected_cutoff = dt.datetime.strptime("2026-08-18 09:09", "%Y-%m-%d %H:%M").astimezone(dt.timezone.utc)
        before = (expected_cutoff - dt.timedelta(minutes=1)).isoformat()
        after = (expected_cutoff + dt.timedelta(minutes=1)).isoformat()
        (fb_capture / "x.jsonl").write_text(
            "\n".join(
                json.dumps(r)
                for r in [
                    {"ts": before, "session_id": "s1", "head": "before"},
                    {"ts": after, "session_id": "s2", "head": "after"},
                ]
            )
            + "\n",
            encoding="utf-8",
        )
        proc = run_script(str(fallback_project), "--json")
        data = json.loads(proc.stdout)
        cap = data["evidence-gathering"]["capture-records"]
        check("filename-fallback cutoff: exactly 1 qualifying record",
              cap.get("available") is True and cap.get("count") == 1, str(cap))
        check("filename-fallback cutoff: the qualifying record is the later one",
              cap.get("latest-head") == "after", str(cap))

        # No capture dir at all.
        no_cap_project = root / "no-capture-project"
        no_cap_project.mkdir()
        init_repo(no_cap_project)
        proc = run_script(str(no_cap_project), "--json")
        data = json.loads(proc.stdout)
        check("no capture dir: available is false",
              data["evidence-gathering"]["capture-records"] == {"available": False, "reason": "no-capture-dir"})

        # ------------------------------------------------------------------
        # 7. Verification derivation: no session id / no transcript / real transcript
        # ------------------------------------------------------------------
        ver_project = root / "ver-project"
        ver_project.mkdir()
        init_repo(ver_project)

        proc = run_script(str(ver_project), "--json", no_session_env=True)
        data = json.loads(proc.stdout)
        check("no session id: verification unavailable, reason no-session-id",
              data["verification"] == {"available": False, "reason": "no-session-id"},
              str(data["verification"]))

        empty_transcripts = root / "empty-transcripts"
        empty_transcripts.mkdir()
        proc = run_script(str(ver_project), "--json", "--session-id", "nope",
                           "--transcript-dir", str(empty_transcripts))
        data = json.loads(proc.stdout)
        check("no matching transcript file: reason no-transcript-file",
              data["verification"] == {"available": False, "reason": "no-transcript-file"},
              str(data["verification"]))

        transcripts = root / "transcripts" / "proj"
        transcripts.mkdir(parents=True)
        transcript_lines = [
            {"message": {"content": [
                {"type": "tool_use", "id": "t1", "name": "Bash",
                 "input": {"command": "python scripts/check-dashes.py"}}
            ]}},
            {"message": {"content": [
                {"type": "tool_result", "tool_use_id": "t1", "is_error": False}
            ]}},
            {"message": {"content": [
                {"type": "tool_use", "id": "t2", "name": "Bash",
                 "input": {"command": "python scripts/gate-that-fails.py"}}
            ]}},
            {"message": {"content": [
                {"type": "tool_result", "tool_use_id": "t2", "is_error": True}
            ]}},
            {"message": {"content": [
                {"type": "tool_use", "id": "t3", "name": "Bash",
                 "input": {"command": "ls -la"}}
            ]}},
            {"message": {"content": [
                {"type": "tool_result", "tool_use_id": "t3", "is_error": False}
            ]}},
            "not even valid json {{{",
        ]
        transcript_path = transcripts / "sess-1.jsonl"
        with transcript_path.open("w", encoding="utf-8") as fh:
            for entry in transcript_lines:
                fh.write(entry if isinstance(entry, str) else json.dumps(entry))
                fh.write("\n")

        proc = run_script(str(ver_project), "--json", "--session-id", "sess-1",
                           "--transcript-dir", str(transcripts.parent))
        data = json.loads(proc.stdout)
        ver = data["verification"]
        check("real transcript: available is true", ver.get("available") is True, str(ver))
        facts = ver.get("facts", [])
        check("real transcript: 2 verification-relevant facts captured (check-dashes, gate-that-fails)",
              len(facts) == 2, str(facts))
        check("real transcript: non-matching 'ls -la' excluded", all("ls -la" not in f["command"] for f in facts))
        check("real transcript: the failing gate is captured with is_error true",
              any(f["is_error"] for f in facts), str(facts))
        check("real transcript: malformed line counted, not fatal", ver.get("malformed-lines") == 1, str(ver))

        # Overflow keeps the most recent facts, not the first ones (the orchestrator's
        # review finding): build 60 matching Bash calls, numbered in order, and assert
        # the kept 50 are calls 11 through 60, the latest, not 1 through 50.
        overflow_transcripts = root / "overflow-transcripts" / "proj"
        overflow_transcripts.mkdir(parents=True)
        overflow_lines = []
        for i in range(60):
            overflow_lines.append({"message": {"content": [
                {"type": "tool_use", "id": f"o{i}", "name": "Bash",
                 "input": {"command": f"python scripts/check-dashes.py --call {i}"}}
            ]}})
            overflow_lines.append({"message": {"content": [
                {"type": "tool_result", "tool_use_id": f"o{i}", "is_error": False}
            ]}})
        overflow_path = overflow_transcripts / "overflow-session.jsonl"
        with overflow_path.open("w", encoding="utf-8") as fh:
            for entry in overflow_lines:
                fh.write(json.dumps(entry))
                fh.write("\n")
        proc = run_script(str(ver_project), "--json", "--session-id", "overflow-session",
                           "--transcript-dir", str(overflow_transcripts.parent))
        data = json.loads(proc.stdout)
        ver = data["verification"]
        overflow_facts = ver.get("facts", [])
        check("overflow: exactly 50 facts kept", len(overflow_facts) == 50, str(len(overflow_facts)))
        check("overflow: fact-overflow counts the 10 dropped earlier calls",
              ver.get("fact-overflow") == 10, str(ver.get("fact-overflow")))
        check("overflow: the kept facts are the most recent (calls 10 through 59), not the earliest",
              overflow_facts[0]["command"].endswith("--call 10")
              and overflow_facts[-1]["command"].endswith("--call 59"),
              str(overflow_facts[0]) + " / " + str(overflow_facts[-1]))

        # Capture-lite present, but no transcript at all: must still be unavailable.
        # D3 (spec Open Questions / Decisions): capture-lite never grounds the
        # CURRENT session's verification, because it describes prior closed sessions.
        capture_only_project = root / "capture-only-project"
        capture_only_project.mkdir()
        init_repo(capture_only_project)
        cl_capture = capture_only_project / "_local" / "_session-logs" / "_capture"
        cl_capture.mkdir(parents=True)
        (cl_capture / "x.jsonl").write_text(
            json.dumps({"ts": "2026-08-18T16:15:00+00:00", "session_id": "s1", "head": "x"}) + "\n",
            encoding="utf-8",
        )
        proc = run_script(str(capture_only_project), "--json", "--session-id", "no-such-session",
                           "--transcript-dir", str(empty_transcripts))
        data = json.loads(proc.stdout)
        check("capture-lite present, no transcript: verification stays unavailable",
              data["verification"]["available"] is False, str(data["verification"]))

        # ------------------------------------------------------------------
        # 8. No-write guarantee: without --fetch, nothing under the fixture changes
        # ------------------------------------------------------------------
        write_project = init_repo(root / "no-write-project")
        before_hash = hash_tree(write_project)
        proc = run_script(str(write_project), "--json")
        check("no-write run exits 0", proc.returncode == 0, proc.stderr)
        after_hash = hash_tree(write_project)
        check("no --fetch: the fixture tree is byte-for-byte unchanged",
              before_hash == after_hash,
              f"added/removed/changed: {set(before_hash) ^ set(after_hash)}")

        # ------------------------------------------------------------------
        # 9. No-prune guarantee: a stale remote-tracking ref survives --fetch
        #    even when fetch.prune is set, because the script passes --no-prune.
        #    Canary: temporarily strip --no-prune from the script and confirm
        #    this exact case fails. Performed as a separate, manual verification
        #    step outside this automated run (see the implementation report).
        # ------------------------------------------------------------------
        upstream = init_repo(root / "upstream")
        git(upstream, "branch", "feature-to-prune")
        clone = root / "clone"
        git(root, "clone", str(upstream), str(clone))
        git(clone, "config", "fetch.prune", "true")
        git(upstream, "branch", "-D", "feature-to-prune")

        before_refs = git(clone, "for-each-ref", "--format=%(refname)", "refs/remotes/origin").stdout
        check("clone initially has the stale-to-be ref",
              "refs/remotes/origin/feature-to-prune" in before_refs, before_refs)

        proc = run_script(str(clone), "--fetch", "--json")
        check("--fetch run exits 0", proc.returncode == 0, proc.stderr)
        after_refs = git(clone, "for-each-ref", "--format=%(refname)", "refs/remotes/origin").stdout
        check("no-prune: the stale remote-tracking ref survives --fetch with fetch.prune=true",
              "refs/remotes/origin/feature-to-prune" in after_refs, after_refs)

        # ------------------------------------------------------------------
        # 10. Encoding robustness: a non-UTF-8-safe byte in git's own output
        #     must not crash run_git()'s reader thread. A real wrap crashed
        #     on this exact shape: an unpushed commit's message containing a
        #     non-ASCII character, read by check1_remote()'s
        #     `git log --oneline @{u}..HEAD`, decoded with no explicit
        #     encoding, which on this machine (and under a forced non-UTF-8
        #     mode, which is what makes this reproducible on any machine)
        #     is not UTF-8 and cannot represent some of the bytes the UTF-8
        #     commit message actually contains.
        #     -X utf8=0, PYTHONUTF8=0 and LC_ALL=C force Python out of UTF-8
        #     mode (PEP 540) so the test does not depend on ambient locale
        #     state; without the explicit -X flag, PEP 538's locale
        #     coercion can turn UTF-8 mode back on under a C locale and hide
        #     the bug.
        # ------------------------------------------------------------------
        enc_bare = root / "encoding-upstream.git"
        git(root, "init", "--bare", str(enc_bare))
        enc_repo = init_repo(root / "encoding-repo")
        git(enc_repo, "remote", "add", "origin", str(enc_bare))
        git(enc_repo, "push", "-u", "origin", "main")
        (enc_repo / "b.txt").write_text("world\n", encoding="utf-8")
        git(enc_repo, "add", "b.txt")
        git(enc_repo, "commit", "-m", f"fix: broke things {CROSS} badly")

        proc = run_script(
            str(enc_repo), "--json",
            python_args=["-X", "utf8=0"],
            extra_env={"PYTHONUTF8": "0", "LC_ALL": "C"},
        )
        check(
            "a non-ASCII byte in an unpushed commit message does not crash the reader thread",
            proc.returncode == 0,
            (proc.stdout[-300:] + "\n" + proc.stderr[-1200:]),
        )
        if proc.returncode == 0:
            data = json.loads(proc.stdout)
            unpushed = data["hygiene-sweep"]["check1-remote"].get("unpushed-commits", [])
            check(
                "the unpushed commit's message, cross mark included, is captured intact",
                any(CROSS in line for line in unpushed),
                str(unpushed),
            )

        # ------------------------------------------------------------------
        # 11. check4_doc_drift: a change to only HISTORY.md is not drift.
        #     Found on this repository's own main branch: plab-resolve-open-
        #     items changed only its HISTORY.md since v0.8.0 (verified with
        #     `git diff --name-only v0.8.0..HEAD -- skills/`), and the old
        #     `git diff --quiet <tag> HEAD -- <skill>` call, with no pathspec
        #     exclusion, counted that alone as "this skill changed" and then
        #     flagged a stale metadata.version that was never actually stale.
        #     An anti-canary alongside it proves the fix does not blind the
        #     check entirely: a real SKILL.md change with a genuinely unbumped
        #     version must still be flagged.
        # ------------------------------------------------------------------
        drift_project = root / "drift-project"
        drift_repo = init_repo(drift_project)

        def write_skill(name: str, version: str, history_rows: str) -> Path:
            skill_dir = drift_repo / "skills" / name
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text(
                f'---\nmetadata:\n  version: "{version}"\n---\n# {name}\n', encoding="utf-8"
            )
            (skill_dir / "HISTORY.md").write_text(
                f"| Version |\n|---|\n{history_rows}", encoding="utf-8"
            )
            return skill_dir

        history_only_dir = write_skill("plab-history-only", "1.0.0", "| 1.0.0 |\n")
        real_drift_dir = write_skill("plab-real-drift", "1.0.0", "| 1.0.0 |\n")
        git(drift_repo, "add", "skills")
        git(drift_repo, "commit", "-m", "add two skills")
        git(drift_repo, "tag", "v1.0.0")

        # plab-history-only: HISTORY.md gets an annotation, SKILL.md untouched.
        (history_only_dir / "HISTORY.md").write_text(
            "| Version |\n|---|\n| 1.0.0 |\n| (clarifying note added later) |\n", encoding="utf-8"
        )
        # plab-real-drift: SKILL.md itself changes, version left unbumped on purpose.
        (real_drift_dir / "SKILL.md").write_text(
            '---\nmetadata:\n  version: "1.0.0"\n---\n# plab-real-drift\n\nNew content.\n',
            encoding="utf-8",
        )
        git(drift_repo, "add", "skills")
        git(drift_repo, "commit", "-m", "annotate history; also change real-drift content")

        proc = run_script(str(drift_repo), "--json")
        data = json.loads(proc.stdout)
        findings = data["hygiene-sweep"]["check4-doc-drift"]["findings"]
        check(
            "a HISTORY.md-only change is not reported as drift",
            not any("plab-history-only" in f for f in findings),
            str(findings),
        )
        check(
            "a genuine SKILL.md change with an unbumped version is still flagged",
            any("plab-real-drift" in f and "metadata.version" in f for f in findings),
            str(findings),
        )

        # ------------------------------------------------------------------
        # 12. The text digest (no --json) stays under the 20,000-character
        #     budget on a REALISTIC large fixture, and every field the
        #     Frontmatter block and the five sweep checks need is still
        #     present. The first version of this test used short fixture
        #     paths (~20 chars) and passed at 14,566 chars, but a live run
        #     against real repositories on 2026-10-16 blew the budget:
        #     prisant-utilities itself hit 20,304, and pm-skills hit 43,782,
        #     because real paths run closer to 100 characters, a real
        #     Waiting on You item carries a full sentence of context (closer
        #     to 400 characters than this test's first, much shorter
        #     filler), and a verification fact can embed a multi-line Bash
        #     command (one alone printed 19 lines and 3,782 characters on
        #     pm-skills). This fixture now matches those real sizes rather
        #     than under-counting them: ~100-character paths, ~400-character
        #     Waiting on You items, and a transcript fact built from a
        #     multi-line heredoc-style command. The four lists capable of
        #     growing without bound (unpushed commits, remote branches,
        #     dirty files, gitignored-modified paths) are pushed past the
        #     render cap of 10 (not 40 - narrowed in this same revision,
        #     because 40 real-sized lines is not the same budget as 40 of
        #     this fixture's old short ones), to prove the cap engages with
        #     an explicit "N more, see --json" line. files-changed and
        #     waiting-on-you are pushed past that same count too, to prove
        #     they are never capped regardless. Ground truth for every
        #     assertion comes from this fixture's own --json run, never a
        #     hand-derived count, so a change to how any one list is built
        #     cannot desync the test from what the script actually produced.
        # ------------------------------------------------------------------
        def long_name(prefix: str, i: int) -> str:
            """~100 characters: the real path length that under-counted
            fixture paths (~20 chars) missed, and which drove pm-skills'
            dirty and gitignored-modified lists well past this test's old
            assumptions."""
            padding = "section_" * 10  # 80 chars
            return f"{prefix}_{padding}{i:03d}.txt"

        def long_waiting_item(i: int) -> str:
            """~450 characters: a real Waiting on You item carries a full
            sentence of context, not just a title, and this fixture's
            first version (~110 chars/item) did not stress that."""
            filler = (
                "This blocks the next deploy until a maintainer decides between the two "
                "migration paths described in the design note, weighing the rollback cost "
                "against the data backfill risk and the on-call rotation's current load "
                "before approving either one. No safe default exists here, so silence is "
                "not consent, and the item carries forward unchanged until it gets an "
                "explicit answer."
            )
            return (
                f"- **Decide on stress item {i:03d}.** Blocked since 2026-0{1 + i % 9}-1{i % 9}. "
                f"{filler} (fixture scenario {i:03d})\n"
            )

        stress_repo = init_repo(root / "stress-project")
        stress_bare = root / "stress-upstream.git"
        git(root, "init", "--bare", str(stress_bare))
        git(stress_repo, "remote", "add", "origin", str(stress_bare))
        git(stress_repo, "push", "-u", "origin", "main")
        git(stress_repo, "tag", "v1.0.0")

        (stress_repo / ".gitignore").write_text("ignored_dir/\n", encoding="utf-8")
        WAITING_COUNT = 10
        log_body = "---\ndate: 2020-01-01T08:00:00-07:00\ntype: session-log\n---\n\n# Session log\n\n## Waiting on You\n\n"
        for i in range(WAITING_COUNT):
            log_body += long_waiting_item(i)
        log_dir = stress_repo / "_local" / "_session-logs"
        log_dir.mkdir(parents=True)
        (log_dir / "2020-01-01_08-00_claude_stress-fixture.md").write_text(log_body, encoding="utf-8")
        # -f: this machine's global excludesfile also ignores _local/ (the
        # convention this repo's own AGENTS.md documents), so a plain `git
        # add` on the fixture's own _local path is refused as already
        # ignored; the fixture needs this file tracked, not ignored.
        git(stress_repo, "add", "-f", ".gitignore", "_local")

        STRESS_FILES = 50
        stress_names = [long_name("stress_file", i) for i in range(STRESS_FILES)]
        for name in stress_names:
            (stress_repo / name).write_text("stress file\n", encoding="utf-8")
        git(stress_repo, "add", *stress_names)
        git(stress_repo, "commit", "-m", "add gitignore, the fixture log, and 50 long-path stress files")
        git(stress_repo, "push", "origin", "main")

        UNPUSHED = 20  # local-only commits ahead of the pushed upstream, never pushed by this fixture
        for i in range(UNPUSHED):
            (stress_repo / "counter.txt").write_text(f"{i}\n", encoding="utf-8")
            git(stress_repo, "add", "counter.txt")
            git(stress_repo, "commit", "-m", f"chore: bump counter to {i:03d}")

        FAKE_BRANCHES = 19  # + the real refs/remotes/origin/main the push above created = 20 total
        for i in range(FAKE_BRANCHES):
            git(stress_repo, "update-ref", f"refs/remotes/origin/branch-{i:03d}", "HEAD")

        UNTRACKED = 20
        untracked_names = [long_name("untracked", i) for i in range(UNTRACKED)]
        for name in untracked_names:
            (stress_repo / name).write_text("untracked\n", encoding="utf-8")

        IGNORED = 20
        ignored_dir = stress_repo / "ignored_dir"
        ignored_dir.mkdir()
        ignored_names = [long_name("ignored", i) for i in range(IGNORED)]
        for name in ignored_names:
            (ignored_dir / name).write_text("ignored\n", encoding="utf-8")

        # A verification fact whose command embeds many newlines (a
        # heredoc-style multi-line Bash call), exactly the shape that cost
        # pm-skills 3,782 characters for one fact. 24 short, realistic
        # calls plus this one long one, so the fixture exercises both the
        # 20-newest window and the per-fact collapse-and-cap.
        TOTAL_FACTS = 25
        long_fact_body = "\n".join(
            f"test step {n:02d}: verifying long multi-line fixture output for scenario {n:02d} "
            "of this stress test"
            for n in range(19)
        )
        long_command = "bash -c 'run-full-test-suite\n" + long_fact_body + "\n'"
        transcripts_dir = root / "stress-transcripts" / "proj"
        transcripts_dir.mkdir(parents=True)
        transcript_entries = []
        for i in range(TOTAL_FACTS):
            is_last = i == TOTAL_FACTS - 1
            command = long_command if is_last else f"python scripts/check-dashes.py --shard {i:02d}"
            transcript_entries.append({"message": {"content": [
                {"type": "tool_use", "id": f"s{i}", "name": "Bash", "input": {"command": command}}
            ]}})
            transcript_entries.append({"message": {"content": [
                {"type": "tool_result", "tool_use_id": f"s{i}", "is_error": is_last}
            ]}})
        transcript_path = transcripts_dir / "stress-session.jsonl"
        with transcript_path.open("w", encoding="utf-8") as fh:
            for entry in transcript_entries:
                fh.write(json.dumps(entry))
                fh.write("\n")
        session_args = ("--session-id", "stress-session", "--transcript-dir", str(transcripts_dir.parent))

        proc_json = run_script(str(stress_repo), "--base", "v1.0.0", "--json", *session_args, timeout=30)
        check("stress fixture: --json run exits 0", proc_json.returncode == 0, proc_json.stderr)
        data = json.loads(proc_json.stdout)

        proc_text = run_script(str(stress_repo), "--base", "v1.0.0", *session_args, timeout=30)
        check("stress fixture: text run exits 0", proc_text.returncode == 0, proc_text.stderr)
        text = proc_text.stdout

        check(
            f"text digest stays well under the 20,000-character budget on a realistic-size fixture ({len(text)} chars)",
            len(text) < 20000,
            f"{len(text)} chars",
        )

        files = data["files-changed"]
        check(f"fixture exceeds the old render cap on files-changed ({len(files)} > 40)", len(files) > 40)
        missing_files = [f for f in files if f not in text]
        check(
            "every files-changed entry appears verbatim in the text digest, never capped",
            not missing_files,
            f"missing {len(missing_files)}: {missing_files[:5]}",
        )
        check(
            "files-changed count header matches the --json count",
            f"files-changed ({len(files)})" in text,
            f"files-changed ({len(files)}) not found",
        )

        woy = data["evidence-gathering"]["waiting-on-you"]
        check(f"fixture has {len(woy)} waiting-on-you items, each ~450 chars", len(woy) == WAITING_COUNT, str(len(woy)))
        missing_woy = [w for w in woy if w not in text]
        check(
            "every waiting-on-you item appears verbatim with its date, never capped, however long",
            not missing_woy,
            f"missing {len(missing_woy)}: {missing_woy[:1]}",
        )

        unpushed = data["hygiene-sweep"]["check1-remote"]["unpushed-commits"]
        remote_branches = data["hygiene-sweep"]["check1-remote"]["remote-branches"]
        dirty = data["hygiene-sweep"]["check2-worktree"]["dirty"]
        gitignored = data["evidence-gathering"]["gitignored-modified"]["files"]
        # TEXT_LIST_CAP is 10 as of this revision (narrowed from 40, see the
        # comment above). Every one of these four lists carries 20 items,
        # so each is capped at 10 with an overflow of exactly 10.
        for label, items in (
            ("unpushed-commits", unpushed),
            ("remote-branches", remote_branches),
            ("dirty", dirty),
            ("gitignored-modified", gitignored),
        ):
            check(f"fixture exceeds the render cap on {label} ({len(items)} > 10)", len(items) > 10)
        check(
            "unpushed-commits, remote-branches, dirty and gitignored-modified each show "
            "exactly one '10 more, see --json' overflow line",
            text.count("... 10 more, see --json") == 4,
            text,
        )

        # Verification: full text kept in --json, including the embedded
        # newlines; collapsed, capped at 200 chars and windowed to the 20
        # newest in the text digest.
        facts = data["verification"]["facts"]
        check("the --json facts carry all 25, not just the rendered window", len(facts) == TOTAL_FACTS, str(len(facts)))
        long_fact = next(f for f in facts if f["command"] == long_command)
        check(
            "the long multi-line command is kept full and untruncated in --json, embedded newlines included",
            "\n" in long_fact["command"] and len(long_fact["command"]) > 200,
            f"len={len(long_fact['command'])!r}",
        )
        check(
            "the raw multi-line command never appears as-is in the text digest",
            long_command not in text,
            text,
        )
        check(
            "the long fact is collapsed to one line and marked truncated in the text digest",
            "...(truncated)" in text,
            text,
        )
        check(
            "verification facts show exactly one '5 more, see --json' overflow line (25 total, 20 shown)",
            text.count("... 5 more, see --json") == 1,
            text,
        )

        for needed in (
            "Frontmatter fields", "Evidence Gathering", "Hygiene Sweep", "Verification",
            "Check 1, remote reconciliation", "Check 2, working tree", "Check 3, release and repo hygiene",
            "Check 4, documentation drift", "Check 5, session-log store",
            "commit-range:", "latest-tag:", "fetch:",
        ):
            check(f"text digest includes the {needed!r} section", needed in text, text[:2000])

        check(
            "check3's version-vs-tag renders as readable prose, not a Python dict repr",
            "version-vs-tag: latest-tag=" in text,
            text,
        )
        check(
            "no raw Python dict repr leaks into the text digest",
            "{'" not in text,
            text,
        )

        # ------------------------------------------------------------------
        # 13. run_git must not strip a leading space from the first line of
        #     multi-line git output. `git status --short` (porcelain v1)
        #     uses a fixed two-column status code where a literal leading
        #     space is meaningful (" M" is an unstaged modify, as opposed to
        #     "M " staged); `proc.stdout.strip()` trimmed leading whitespace
        #     from the START of the whole string, which silently ate that
        #     first line's leading space and turned " M path" into "M path".
        #     Found live in a real wrap's digest on pm-skills on 2026-10-16,
        #     where the first dirty entry rendered misaligned.
        # ------------------------------------------------------------------
        porcelain_repo = init_repo(root / "porcelain-project")
        (porcelain_repo / "tracked.txt").write_text("original\n", encoding="utf-8")
        git(porcelain_repo, "add", "tracked.txt")
        git(porcelain_repo, "commit", "-m", "add tracked.txt")
        # An unstaged modification to an already-tracked file: git reports
        # this as " M tracked.txt", with a literal leading space, as the
        # very first (and only) line of `git status --short`'s output.
        (porcelain_repo / "tracked.txt").write_text("changed\n", encoding="utf-8")

        proc = run_script(str(porcelain_repo), "--json")
        check("porcelain fixture: --json run exits 0", proc.returncode == 0, proc.stderr)
        data = json.loads(proc.stdout)
        dirty = data["hygiene-sweep"]["check2-worktree"]["dirty"]
        check(
            "an unstaged modification's leading status-code space survives run_git intact",
            dirty == [" M tracked.txt"],
            str(dirty),
        )

        # ------------------------------------------------------------------
        # check1's tags-tail orders by version, not by text. A plain
        # `git tag -l` sorts v0.10.0 before v0.7.0, so its last five lines
        # dropped every two-digit minor version (seen live at tag v0.11.0).
        # ------------------------------------------------------------------
        tag_repo = init_repo(root / "tag-sort")
        for tag in ["v0.2.0", "v0.7.0", "v0.8.0", "v0.9.0", "v0.10.0", "v0.11.0"]:
            git(tag_repo, "tag", tag)
        proc = run_script(str(tag_repo), "--json")
        check("tag-sort fixture: --json run exits 0", proc.returncode == 0, proc.stderr)
        tags_tail = json.loads(proc.stdout)["hygiene-sweep"]["check1-remote"]["tags-tail"]
        check(
            "check1 tags-tail is the five highest versions, in version order",
            tags_tail == ["v0.7.0", "v0.8.0", "v0.9.0", "v0.10.0", "v0.11.0"],
            str(tags_tail),
        )

        # ------------------------------------------------------------------
        # 14. Only release tags count as the latest tag. The merge check tags
        #     main as pre-merge/<date>-<branch> before every merge, and an
        #     action repository may move a floating major tag such as v1. Both
        #     sit nearer HEAD than the last release, and a bare
        #     `git describe --tags` returned the backup: on 603df77 it gave
        #     pre-merge/2026-11-08-fix-drift-check-release-tag, not v0.13.0,
        #     so check 4 diffed against a recent backup and missed unbumped
        #     skills. The same glob as scripts/skill-drift-check.py (PR #85).
        # ------------------------------------------------------------------
        backup_repo = init_repo(root / "backup-tag")
        bt_skill = backup_repo / "skills" / "plab-demo"
        bt_skill.mkdir(parents=True)
        (bt_skill / "SKILL.md").write_text(
            '---\nmetadata:\n  version: "1.0.0"\n---\n# plab-demo\n', encoding="utf-8"
        )
        (bt_skill / "HISTORY.md").write_text("| Version |\n|---|\n| 1.0.0 |\n", encoding="utf-8")
        git(backup_repo, "add", "skills")
        git(backup_repo, "commit", "-m", "add plab-demo")
        git(backup_repo, "tag", "v1.0.0")
        (bt_skill / "SKILL.md").write_text(
            '---\nmetadata:\n  version: "1.0.0"\n---\n# plab-demo\n\nChanged without a bump.\n',
            encoding="utf-8",
        )
        git(backup_repo, "add", "skills")
        git(backup_repo, "commit", "-m", "change plab-demo without a bump")
        git(backup_repo, "tag", "pre-merge/2026-11-09-demo")
        git(backup_repo, "tag", "v1")

        proc = run_script(str(backup_repo), "--json", no_session_env=True)
        check("backup-tag fixture: --json run exits 0", proc.returncode == 0, proc.stderr)
        data = json.loads(proc.stdout)
        check("latest-tag skips a pre-merge/* backup tag and a floating v1 tag",
              data.get("latest-tag") == "v1.0.0", str(data.get("latest-tag")))
        check("base resolution's latest-tag fallback reaches the release tag",
              data["base"] == {"ref": "v1.0.0", "resolution": "latest-tag"}, str(data["base"]))
        check("files-changed is measured from the release tag",
              data["files-changed"] == ["skills/plab-demo/SKILL.md"], str(data["files-changed"]))
        check3_tag = data["hygiene-sweep"]["check3-release"]["version-vs-tag"]["latest-tag"]
        check("check 3 compares the version against the release tag",
              check3_tag == "v1.0.0", str(check3_tag))
        drift = data["hygiene-sweep"]["check4-doc-drift"]
        check("check 4 diffs against the release tag",
              drift.get("last-tag") == "v1.0.0", str(drift))
        check("check 4 still sees the unbumped skill behind a backup tag (canary)",
              any("plab-demo" in f and "metadata.version" in f for f in drift.get("findings", [])),
              str(drift))

        # H-08 AC-3: a project may tag 0.5.0 with no "v" (O-38, wrap facts miss bare
        # version tags). A nearer backup tag and nearer floating tags still lose.
        bare = init_repo(root / "bare-tag")
        git(bare, "tag", "0.5.0")
        (bare / "after.md").write_text("after\n", encoding="utf-8")
        git(bare, "add", "-A")
        git(bare, "commit", "-m", "after the release")
        for nearer in ("pre-merge/2026-12-01-x", "v1", "1"):
            git(bare, "tag", nearer)
        bare_data = json.loads(run_script(str(bare), "--json", no_session_env=True).stdout)
        check("a version tag without a v is the latest-tag",
              bare_data.get("latest-tag") == "0.5.0", str(bare_data.get("latest-tag")))

        only_backup = init_repo(root / "only-backup-tag")
        git(only_backup, "tag", "pre-merge/2026-11-09-demo")
        proc = run_script(str(only_backup), "--json", no_session_env=True)
        data = json.loads(proc.stdout)
        check("a repository whose only tag is a backup has no latest-tag",
              data.get("latest-tag") is None, str(data.get("latest-tag")))
        check("a backup tag is never the base resolution's latest-tag fallback",
              data["base"]["resolution"] == "none", str(data["base"]))
        # The reason must be no-tags, not no-skills-dir: this fixture has no
        # skills/ folder, so an "available is False" check alone passed on the
        # unfixed code for the wrong reason.
        check("check 4 reports no release tag rather than diffing against a backup",
              data["hygiene-sweep"]["check4-doc-drift"] == {"available": False, "reason": "no-tags"},
              str(data["hygiene-sweep"]["check4-doc-drift"]))

        w07_cases(root)
        broken_git_cases(root)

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
