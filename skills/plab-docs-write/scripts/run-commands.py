#!/usr/bin/env python3
"""Run the commands that documentation pages show, in a throwaway copy, and write the real output on the page.

USAGE
-----
  run-commands.py --repo <root> --run <folder>        the pages of a run, and the record goes to <folder>/commands.json
  run-commands.py --repo <root> [--record <json>] <page> [<page> ...]

Each page gets its own copy of the repository, with the uncommitted changes in it and no
remote. Its commands run there in order, and a later command starts in the folder where the
one before it ended, as it would for a reader. Nothing runs in the repository itself.

The pages are then edited: each command block gets its output and a comment with the
result. `pagelib.py` describes both. A command is not run when `pagelib.NEVER_RUN` names
it, when it holds a placeholder or a path outside the repository, or when the page already
says why not.

A COPY IS NOT A SANDBOX
-----------------------
The list of commands that never run is a pattern list. A command can still reach the
network or the home folder. Variables that look like credentials are removed first.

EXIT CODES
----------
  0  every command that ran exited 0 and showed what its page expects
  1  at least one command failed or did not show it; each is named
  2  BROKEN: the copy could not be made, or an input could not be read
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pagelib as lib  # noqa: E402

TIMEOUT = 120
LONGEST = 30  # lines of output a page shows before the middle is left out
SECRET = re.compile(r"TOKEN|SECRET|PASSWORD|PASSWD|CREDENTIAL|API_?KEY|ACCESS_KEY|PRIVATE_KEY", re.I)


def bash():
    """Git's own bash on Windows, because the `bash` on its path can be a different system."""
    if os.name == "nt":
        found = Path(lib.git(".", "--exec-path").strip()).parents[2] / "bin" / "bash.exe"
        if found.is_file():
            return str(found)
    found = shutil.which("bash")
    if not found:
        raise lib.Broken("bash was not found, so no command can be run")
    return found


def environment(tools):
    """The caller's variables without credentials, and with this Python as `python` and `python3`."""
    for name in ("python", "python3"):
        shim = Path(tools) / name
        shim.write_text('#!/bin/sh\nexec "%s" "$@"\n' % Path(sys.executable).as_posix(), encoding="utf-8", newline="\n")
        shim.chmod(0o755)
    env = {k: v for k, v in os.environ.items() if not SECRET.search(k)}
    env.update(PATH=str(tools) + os.pathsep + env.get("PATH", ""), PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1", GIT_TERMINAL_PROMPT="0")
    return env


def execute(block, copy, cwd, env, tools):
    """(exit code, output, the folder it ended in)."""
    here = Path(tools) / "cwd"
    here.unlink(missing_ok=True)
    if block.info in ("powershell", "pwsh"):
        shell = shutil.which("pwsh") or shutil.which("powershell")
        args = [shell, "-NoProfile", "-NonInteractive", "-Command", block.command] if shell else None
    elif block.info == "cmd":
        args = ["cmd", "/d", "/c", block.command] if os.name == "nt" else None
    else:
        script = Path(tools) / "block.sh"
        script.write_text("trap '(pwd -W 2>/dev/null || pwd) > \"%s\"' EXIT\nset -e\n%s\n" % (here.as_posix(), block.command), encoding="utf-8", newline="\n")
        args = [bash(), script.as_posix()]
    if args is None:
        return None, "", cwd
    try:
        r = subprocess.run(args, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=TIMEOUT)
        code, output = r.returncode, r.stdout.decode("utf-8", "replace")
    except subprocess.TimeoutExpired:
        code, output = 124, "stopped after %d seconds" % TIMEOUT
    ended = here.read_text(encoding="utf-8").strip() if here.is_file() else ""
    inside = ended and Path(ended).is_dir() and Path(ended).resolve().is_relative_to(Path(copy).resolve())
    return code, output, Path(ended) if inside else cwd


def tidy(output, copy, expect):
    """The output as the page shows it: no path of the copy, no trailing space, and the middle left out when it is long."""
    for folder in {str(copy), str(Path(copy).resolve())}:
        drive = re.sub(r"^([A-Za-z]):", lambda m: "/" + m.group(1).lower(), folder.replace("\\", "/"))
        for form in (folder.replace("\\", "\\\\"), folder, folder.replace("\\", "/"), drive):
            output = output.replace(form, "<repository>")
    lines = [line.rstrip() for line in re.sub(r"\x1b\[[0-9;]*m", "", output).replace("\r\n", "\n").strip("\n").split("\n")]
    if len(lines) > LONGEST:
        hit = next((n for n, line in enumerate(lines) if expect and expect in line), 0)
        kept = sorted(set(range(12)) | {hit} | set(range(len(lines) - 5, len(lines))))
        out, last = [], -1
        for n in kept:
            if n != last + 1:
                out.append("[...]")
            out.append(lines[n])
            last = n
        lines = out
    return "\n".join(lines)


def annotate(text, results):
    """The page with each block's output and result after it. `results` pairs each block with its result."""
    lines = text.splitlines()
    for block, r in reversed(results):
        new = []
        if r["status"] == "ran":
            if r["output"]:
                fence = "`" * max(3, 1 + max([len(m) for m in re.findall(r"`{3,}", r["output"])] or [0]))
                new = ["", fence + "text", *r["output"].split("\n"), fence]
            new.append("<!-- ran: exit %d, %s -->" % (r["exit"], "matched" if r["matched"] else "not matched"))
        else:
            new.append("<!-- not run: %s -->" % r["reason"])
        lines[block.last + 1:block.end + 1] = [block.indent + line if line else "" for line in new]
    return "\n".join(lines) + "\n"


def run_page(repo, page):
    text = lib.read(Path(repo) / page)
    blocks = lib.command_blocks(text)
    if not blocks:
        return []
    results = []
    with tempfile.TemporaryDirectory(prefix="docs-write-", ignore_cleanup_errors=True) as folder:
        copy, tools = Path(folder) / "copy", Path(folder) / "tools"
        tools.mkdir()
        lib.throwaway_copy(repo, copy)
        env, cwd = environment(tools), copy
        for b in blocks:
            row = {"page": page, "line": b.line, "command": b.command, "expect": b.expect}
            reason = lib.refusal(b) or (b.note if b.status == "not run" else "")
            if not reason:
                code, output, cwd = execute(b, copy, cwd, env, tools)
                if code is None:
                    reason = "this computer has no %s" % b.info
                else:
                    matched = not output.strip() if b.expect == lib.NO_OUTPUT else bool(b.expect) and b.expect in output
                    row.update(status="ran", exit=code, output=tidy(output, copy, b.expect), matched=matched)
            if reason:
                row.update(status="not run", reason=reason)
            results.append((b, row))
    (Path(repo) / page).write_text(annotate(text, results), encoding="utf-8", newline="\n")
    return [r for _, r in results]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Run the commands that pages show, in a throwaway copy.")
    ap.add_argument("pages", nargs="*")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--run")
    ap.add_argument("--record")
    args = ap.parse_args(argv)
    try:
        pages = [p["path"] for p in lib.read_json(Path(args.run) / "pages.json", "page list")] if args.run else [Path(p).as_posix() for p in args.pages]
        if not pages:
            raise lib.Broken("give at least one page, or --run")
        rows = [r for page in pages for r in run_page(args.repo, page)]
        record = Path(args.run) / "commands.json" if args.run else args.record
        if record:
            lib.save(record, rows)
    except (lib.Broken, OSError, UnicodeDecodeError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
        print("BROKEN: %s%s" % ("" if isinstance(exc, lib.Broken) else type(exc).__name__ + ": ", exc))
        return 2
    bad = 0
    for r in rows:
        first = r["command"].strip().split("\n")[0]
        if r["status"] == "not run":
            print("NOT RUN  %s:%d  `%s`: %s" % (r["page"], r["line"], first, r["reason"]))
            continue
        ok = r["exit"] == 0 and r["matched"]
        bad += not ok
        why = "" if ok else " (%s)" % ("exit %d" % r["exit"] if r["exit"] else "the page does not say what to expect" if not r["expect"] else "the output does not hold `%s`" % r["expect"])
        print("%s  %s:%d  `%s`%s" % ("OK     " if ok else "FAILED ", r["page"], r["line"], first, why))
    print("%s: %d command(s) in %d page(s), %d run, %d failed." % ("FINDINGS" if bad else "CLEAN", len(rows), len(pages), sum(r["status"] == "ran" for r in rows), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
