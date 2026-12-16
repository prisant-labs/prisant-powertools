#!/usr/bin/env python3
"""Commit each documentation page on its own, when it is correct and holds nothing private.

USAGE
-----
  commit-pages.py --repo <root> --run <folder> [--trailer "<line>"]
  commit-pages.py --self-test

The pages come from `<folder>/pages.json`, and the result goes to `<folder>/commits.json`.
First every page must pass page-check.py; one finding stops the whole run. Then each page is
screened together with its link. A clean page is committed with its link, as
`docs(<page>): <summary>`. A held page stays uncommitted, its link is not added, and any
listed page that links to it is held too, so that no commit holds a broken link.

This script never pushes, merges or tags. A test reads its text to prove it.

THE SCREEN (DS-02 D1, whether the skill commits)
------------------------------------------------
  credential   a shape that plab-ship's screen-branch.py knows
  local-path   a path under _local/, which nobody else can open
  email        an address outside the example domains
  home-path    a home folder with a real name in it

Only added lines are screened. A finding names the rule and the line, and never the value.
This is a pattern screen, so a clean result does not prove that a page holds nothing private.

EXIT CODES
----------
  0  every page was committed
  1  a page was held, or page-check.py has findings and nothing was committed
  2  BROKEN: a screen rule could not be proved, or git refused
"""

from __future__ import annotations

import argparse
import importlib.util
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pagelib as lib  # noqa: E402

MAIL = re.compile(r"(?<![\w.%+-])[A-Za-z0-9._%+-]+@((?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,})")
SAFE_MAIL = re.compile(r"(?:^|\.)example\.(?:com|org|net|edu)$|\.(?:test|example|invalid|localhost)$", re.I)
IMAGE = re.compile(r"\.(?:png|jpe?g|gif|svg|webp|ico|css|js)$", re.I)  # `logo@2x.png` is a file
HOME = re.compile(r"(?:[A-Za-z]:[\\/]+[Uu]sers|(?<![\w.:-])(?:(?:/mnt)?/[a-z]/Users|/Users|/home))[\\/]+([^\\/\s`\"')\]|,;]+)")  # not the `/users/1` of a web address
NOBODY = {"user", "username", "you", "name", "yourname", "me", "runner", "example", "public", "default", "all"}


def local_path(line):
    return bool(re.search(r"(?:^|[\s(\[`\"'/\\=])_local[/\\]", line))


def email(line):
    return any(not SAFE_MAIL.search(m.group(1)) and not IMAGE.search(m.group(1)) and not (m.group(0).startswith("git@") and line[m.end():m.end() + 1] == ":") for m in MAIL.finditer(line))


def home_path(line):
    return any(m.group(1)[0] not in "<{$%~*" and m.group(1).lower().rstrip(".") not in NOBODY for m in HOME.finditer(line))


RULES = {"local-path": local_path, "email": email, "home-path": home_path}


def module(path):
    spec = importlib.util.spec_from_file_location(path.name.replace("-", "_")[:-3], path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def candidate(repo, texts):
    """A commit of these texts on top of HEAD that no branch holds, made with an index of its own."""
    with tempfile.TemporaryDirectory(prefix="docs-screen-") as folder:
        env = dict(lib.GIT_ENV, GIT_INDEX_FILE=str(Path(folder) / "index"), GIT_AUTHOR_NAME="screen", GIT_AUTHOR_EMAIL="screen@example.invalid",
                   GIT_COMMITTER_NAME="screen", GIT_COMMITTER_EMAIL="screen@example.invalid")
        lib.git(repo, "read-tree", "HEAD", env=env)
        for n, (path, text) in enumerate(texts.items()):
            blob = Path(folder) / str(n)
            blob.write_bytes(lib.styled(Path(repo) / path, text))
            sha = lib.git(repo, "hash-object", "-w", "--path=%s" % path, str(blob), env=env).strip()
            lib.git(repo, "update-index", "--add", "--cacheinfo", "100644,%s,%s" % (sha, path), env=env)
        tree = lib.git(repo, "write-tree", env=env).strip()
        return lib.git(repo, "commit-tree", tree, "-p", "HEAD", "-m", "screen", env=env).strip()


def screen(repo, texts, off=()):
    """Why these texts must not be committed: rule names with a file, and never a value."""
    ship = module(lib.ROOT / "skills" / "plab-ship" / "scripts" / "screen-branch.py")
    sha, found = candidate(repo, texts), []
    if "credential" not in off:
        try:
            found += ["credential: %s" % f.split(": ", 1)[1] for f in ship.screen(str(repo), "HEAD..%s" % sha) if not f.startswith("tracked-local")]
        except ship.Broken as exc:
            raise lib.Broken(str(exc))
    path, number, header = None, 0, True
    for line in lib.git(repo, "-c", "core.quotepath=false", "-c", "diff.noprefix=false", "-c", "diff.mnemonicPrefix=false", "diff", "--unified=0", "--no-color", "--ignore-cr-at-eol", "HEAD", sha, "--", *texts).split("\n"):
        if line.startswith("diff --git "):
            header = True
        elif header and line.startswith("+++ "):  # in the text of a page, such a line is an added `++ `
            path = line[6:].rstrip("\t\r")
        elif line.startswith("@@"):
            header, number = False, int(re.search(r"\+(\d+)", line).group(1)) - 1
        elif line.startswith("+"):
            number += 1
            found += ["%s: %s:%d" % (name, path, number) for name, rule in RULES.items() if name not in off and rule(line[1:])]
    return found


def scope(path):
    parts = path.split("/")
    stem = parts[-1][:-3]
    return re.sub(r"[\W_]+", "-", (parts[-2] if len(parts) > 1 and stem.lower() in ("readme", "index", "reference", "examples") else stem).lower()).strip("-")


def linked(text, link):
    lines = text.split("\n")
    if link["line"] in lines:  # the page was corrected and is being committed again
        return text
    at = [n for n, line in enumerate(lines) if line == link["after"]]
    if len(at) != 1:
        raise lib.Broken("`%s` must hold this line exactly once: %s" % (link["file"], link["after"]))
    return "\n".join(lines[:at[0] + 1] + [link["line"]] + lines[at[0] + 1:])


def commit(repo, pages, trailer, out):
    """Commit each page that passes, and add its result to `out` at once, so that a later failure loses none."""
    texts = {p["path"]: lib.read(Path(repo) / p["path"]) for p in pages}
    with_link = {p["path"]: {p["path"]: texts[p["path"]], **({p["link"]["file"]: linked(lib.read(Path(repo) / p["link"]["file"]), p["link"])} if p.get("link") else {})} for p in pages}
    held = {path: why for path, t in with_link.items() for why in [screen(repo, t)] if why}
    new = {p["path"] for p in pages if p["change"] == "new"}
    while True:
        more = {p: "links to `%s`, which is held" % t for p in texts if p not in held for _, t, _ in lib.links(p, texts[p]) if t in held and t in new}
        if not more:
            break
        held.update({p: [why] for p, why in more.items()})
    for p in pages:
        if p["path"] in held:
            out.append({"path": p["path"], "state": "held", "why": held[p["path"]]})
            continue
        paths, undo = [p["path"]], None
        if p.get("link"):
            where = Path(repo) / p["link"]["file"]  # read again, because an earlier page may have added its own link
            undo = where.read_bytes()
            where.write_bytes(lib.styled(where, linked(lib.read(where), p["link"])))
            paths.append(p["link"]["file"])
        message = "docs(%s): %s" % (scope(p["path"]), p["summary"].strip().rstrip(".")) + ("\n\n%s" % trailer if trailer else "")
        try:
            lib.git(repo, "add", "--", *paths)
            if lib.git(repo, "diff", "--cached", "--name-only", "--", *paths).strip():
                lib.git(repo, "commit", "-q", "-m", message, "--", *paths)
        except lib.Broken:  # a hook refused, for example
            lib.git(repo, "reset", "-q", "--", *paths, ok=(0, 1))
            if undo is not None:
                where.write_bytes(undo)
            raise
        out.append({"path": p["path"], "state": "committed", "commit": lib.git(repo, "log", "-1", "--format=%H", "--", p["path"]).strip()})


# ---------------------------------------------------------------- the self-test

CASES = {
    "credential": ("gh" + "p_" + "a" * 36, "gh" + "p_short"),
    "local-path": ("see `_local/notes.md`", "see my_local/file and _local alone"),
    "email": ("write to ann" + "@" + "gmail.com", "ann@example.com, git@github.com:o/r and x@y.test"),
    "home-path": ("C:" + "\\Users\\ann\\notes and /home" + "/ann/x", r"C:\Users\<name>\x, /home/runner/work and %USERPROFILE%\x"),
}


def self_test():
    if set(CASES) != {"credential", *RULES}:
        raise lib.Broken("the screen's rules and their cases differ")
    with tempfile.TemporaryDirectory(prefix="docs-screen-test-", ignore_cleanup_errors=True) as repo:
        lib.git(repo, "init", "-q", "-b", "main")
        lib.git(repo, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "--allow-empty", "-m", "start")
        state = lib.git(repo, "rev-parse", "HEAD"), lib.git(repo, "status", "--porcelain")
        for name, (bad, good) in CASES.items():
            found = screen(repo, {"a page.md": "# A\n\n%s\n" % bad})
            if [f.split(":")[0] for f in found] != [name]:
                raise lib.Broken("the rule %s does not hold its example: %s" % (name, [f.split(":")[0] for f in found]))
            if any(bad[:12] in f for f in found):
                raise lib.Broken("the rule %s prints what it found" % name)
            if screen(repo, {"a page.md": "# A\n\n%s\n" % bad}, off={name}):
                raise lib.Broken("the example of %s is held even without the rule" % name)
            if screen(repo, {"a page.md": "# A\n\n%s\n" % good}):
                raise lib.Broken("the rule %s holds a line it should not" % name)
        if state != (lib.git(repo, "rev-parse", "HEAD"), lib.git(repo, "status", "--porcelain")):
            raise lib.Broken("the screen changed the repository")
    return "%d screen rules, each proved" % len(CASES)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Commit each documentation page on its own, behind a screen.")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--run")
    ap.add_argument("--trailer", help="a last line for each commit message, such as Co-Authored-By")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    try:
        proved = self_test()
        if args.self_test:
            print("OK: %s" % proved)
            return 0
        if not args.run:
            raise lib.Broken("give --run or --self-test")
        folder = Path(args.run)
        pages, run = lib.load_pages(folder), lib.load_run(args.repo, folder)
        branch, default = lib.branch_state(args.repo)
        if not branch or not default or branch == default or branch != run["branch"]:
            print("REFUSED: the run started on `%s`, and `%s` is checked out. Nothing was committed." % (run["branch"], branch or "no branch"))
            return 1
        checker = module(lib.HERE / "page-check.py")
        checker.self_test()
        found = checker.check(args.repo, pages, run["base"], lib.load_record(folder / "commands.json"))
        if found:
            print("\n".join(found) + "\nFINDINGS: %d. Nothing was committed." % len(found))
            return 1
        done = []
        try:
            commit(args.repo, pages, args.trailer, done)
        finally:
            lib.save(folder / "commits.json", done)
    except (lib.Broken, lib.kinds.Broken, OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.TimeoutExpired) as exc:
        print("BROKEN: %s%s" % ("" if type(exc).__name__ == "Broken" else type(exc).__name__ + ": ", exc))
        return 2
    for c in done:
        print("COMMITTED  %s  %s" % (c["path"], c["commit"][:10]) if c["state"] == "committed" else "HELD       %s  %s" % (c["path"], "; ".join(c["why"])))
    held = sum(c["state"] == "held" for c in done)
    print("%s: %d committed, %d held. Nothing was pushed." % ("FINDINGS" if held else "CLEAN", len(done) - held, held))
    return 1 if held else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
