#!/usr/bin/env python3
"""The documentation map: which tracked files are documentation, and for which reader.

Shared by `plab-ship`'s facts script and by the documentation check,
`lib/docs-check.py`, so the two cannot disagree about what a document is.

THE SETTINGS FILE
-----------------
`docs/internal/docs-map.md` may carry `human:`, `technical:`, `agentic:` and
`not-docs:` frontmatter lines, each a comma-separated list of globs. A line
replaces that layer's default whole. The older location,
`.claude/plab-ship.local.md`, is read when the new one has no such line, so a map
saved before the move keeps working. Without either, DEFAULT_MAP applies and the
map reports `source: detected`. `settings_file` names the file that was read, or
the place to save one. The map is a setting, so at `docs/internal/docs-map.md` it
is never one of the pages it sorts, although `docs/internal/*` matches it. A map
at the older location goes where its own globs put it, as it always did.

In these globs `*` also matches `/`, because Python's `fnmatchcase` is used, and
capitals count. The whole format is in `docs/documentation-map/reference.md`.

WHAT THE DEFAULT LEAVES OUT
---------------------------
Specs, implementation plans, release plans and idea notes record what was intended
when they were written, so they are not documentation here (DS-01 D8, whether
planning files are documentation). Files directly in `docs/internal/release-plans/`,
such as its index, stay in.

EXIT-CODE CONTRACT
------------------
  0  the map was read and printed, or `--check` found nothing wrong
  1  only with `--check`: the repository has no map, or its map has a problem
  2  BROKEN: the folder is not a git repository, or git could not list its files

A mistake in the map never stops a reader, because the rest of the map still
helps. It is listed in `problems`, and each caller shows it. Stdlib only.
Reads, never writes. Loaded by file path through importlib, because a hyphenated
file name cannot be imported by name.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import subprocess
import sys
from pathlib import Path

GIT_ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0", LC_ALL="C")
# Where a repository keeps its map: the first is the place to save one, the second is the older location.
SETTINGS_FILES = ("docs/internal/docs-map.md", ".claude/plab-ship.local.md")

# Order matters: docs/internal/* also matches the human docs/* glob.
LAYER_ORDER = ("technical", "agentic", "human")

DEFAULT_MAP = {
    "human": ["README*", "CHANGELOG*", "FAQ*", "GUIDE*", "CONTRIBUTING*", "docs/*"],
    "technical": ["docs/internal/*", "docs/adr/*", "docs/decisions/*", "ARCHITECTURE*", "DESIGN*", "*.schema.json"],
    "agentic": ["AGENTS.md", "CLAUDE.md", "GEMINI.md", "skills/*/SKILL.md", "skills/*/references/*",
                ".claude/rules/*", ".claude/agents/*", "agents/*"],
    "not-docs": ["evals/*", "tests/*", "test/*", "fixtures/*", "*/examples/*", "*/fixtures/*",
                 "docs/internal/release-plans/*/*", "docs/internal/ideas/*"],
}


class Broken(Exception):
    pass


def tracked_files(repo):
    """Every tracked path, or None when git cannot list them."""
    try:
        r = subprocess.run(["git", "-C", str(repo), "-c", "core.quotepath=off", "ls-files"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace",
                           env=GIT_ENV, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0:
        return None
    return [line for line in r.stdout.splitlines() if line.strip()]


def never_matches(glob, tracked):
    """Why a pattern that matches nothing now can never match, or None. A pattern for a page not yet written is fine."""
    if matches_any(glob, tracked):
        return None
    if re.search(r"(?:^|\s)#", glob):
        return "`%s` holds a comment. Put a comment on a line of its own that starts with `#`" % glob
    if glob[0] in "\"'" or glob[-1] in "\"'":
        return "`%s` has quotes, which are read as part of the name. Remove them" % glob
    # A YAML list leaves one lone bracket on its first and last pattern, or one pair around a single one. `[Rr]eadme.md` is a pattern.
    if (glob[0] == "[" and "]" not in glob) or (glob[-1] == "]" and "[" not in glob) or re.fullmatch(r"\[[^\[\]]*\]", glob):
        return "`%s` has a bracket from a YAML list. Write the patterns with commas between them and no brackets" % glob
    if "\\" in glob:
        return "`%s` has a backslash. Write `/` between folders" % glob
    if glob.startswith(("./", "/", "../")):
        return "`%s` must be written from the repository's root, with nothing before the first name" % glob
    if "//" in glob or {".", ".."} & set(glob.split("/")):
        return "`%s` has an empty, `.` or `..` folder in it, and no file's path has one" % glob
    folder = glob.rstrip("/")
    if matches_any(folder + "/*", tracked):
        return "`%s` is a folder, and a pattern names files. Write `%s/*`" % (glob, folder)
    return None


def matches_any(glob, paths):
    return any(fnmatch.fnmatchcase(p, glob) for p in paths)


def read_settings(root, name, tracked):
    """(the layers one settings file sets or None, its problems, whether the file is there)."""
    path, problems = Path(root) / name, []
    if not path.is_file():
        return None, problems, False

    def say(line, what):
        problems.append({"file": name, "line": line, "what": what})

    if path.name not in os.listdir(path.parent):
        say(1, "the file's name has other capitals than `%s`, so a computer that tells them apart does not find it" % name)
    # utf-8-sig, because Notepad and older PowerShell versions put a hidden mark before the first line.
    lines = path.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    if not lines or lines[0].strip() != "---":
        say(1, "the first line must be `---`, so nothing in this file was read")
        return None, problems, True
    end = next((n for n, line in enumerate(lines[1:], 2) if line.strip() == "---"), None)
    if end is None:
        say(1, "the opening `---` has no closing `---`, so text below the settings may be read as settings")
    found = {}
    for n, line in enumerate(lines[1:end - 1 if end else None], 2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = re.match(r"^(human|technical|agentic|not-docs):\s*(.*)$", line)
        if m:
            if m.group(1) in found:
                say(n, "`%s` is set twice, and only the last line counts" % m.group(1))
            found[m.group(1)] = [g.strip() for g in m.group(2).split(",") if g.strip()]
            for reason in filter(None, (never_matches(g, tracked) for g in found[m.group(1)])):
                say(n, reason)
        elif end is None:
            continue
        elif line.lstrip().startswith("- "):
            say(n, "a list with one item on each line is not read. Put every pattern on one line after the name, with commas between them")
        elif re.match(r"^\s+(human|technical|agentic|not-docs):", line):
            say(n, "a name must be at the start of the line, with no spaces before it")
        else:
            say(n, "`%s` is not one of `human`, `technical`, `agentic` and `not-docs`, so this line was not read" % line.split(":")[0].strip())
    if not found:
        say(1, "no line sets a reader, so this file has no effect")
    return found or None, problems, True


def settings_map(repo, tracked):
    """What the first file that sets a reader says: (name, layers, problems, whether any file is there)."""
    chosen, layers, problems, there = None, None, [], []
    for name in SETTINGS_FILES:
        if chosen:  # one map is enough, so an older one is noticed and never opened
            if (Path(repo) / name).is_file():
                problems.append({"file": name, "line": 1, "what": "this older map is not read, because `%s` is. Copy over anything you still need, so that one map is left" % chosen})
            continue
        found, said, exists = read_settings(repo, name, tracked)
        problems += said
        if found:
            chosen, layers = name, found
            if there:
                problems.append({"file": there[0], "line": 1, "what": "`%s` was read in its place" % name})
        if exists:
            there.append(name)
    return chosen or (there[0] if there else None), layers, problems, bool(there)


def matches(path, globs):
    # fnmatchcase, because plain fnmatch ignores case and turns `/` round on Windows, and does neither on Linux.
    return any(fnmatch.fnmatchcase(path, g) for g in globs)


def layer_of(path, globs):
    """`not-docs`, the one layer the path belongs to, or None when nothing matches."""
    if path == SETTINGS_FILES[0]:
        return "not-docs"
    if matches(path, globs["not-docs"]):
        return "not-docs"
    for layer in LAYER_ORDER:
        if matches(path, globs[layer]):
            return layer
    return None


def doc_map(repo):
    tracked = tracked_files(repo) or []
    name, configured, problems, exists = settings_map(repo, tracked)
    globs = dict(DEFAULT_MAP, **(configured or {}))
    counts = {layer: 0 for layer in LAYER_ORDER}
    for path in tracked:
        layer = layer_of(path, globs)
        if layer in counts:
            counts[layer] += 1
    return {"source": "settings" if configured else "detected", "settings_file": name or SETTINGS_FILES[0],
            "exists": exists, "problems": problems, "globs": globs, "tracked_counts": counts}


def mapped_files(repo, suffixes=(".md",)):
    """The tracked documents, sorted by path, each with its layer. Raises Broken when git cannot
    list the files, so a caller never mistakes an unreadable repository for one with no documents."""
    tracked = tracked_files(repo)
    if tracked is None:
        raise Broken("git could not list the tracked files of %s" % repo)
    globs = doc_map(repo)["globs"]
    rows = []
    for path in sorted(tracked):
        layer = layer_of(path, globs)
        if layer in LAYER_ORDER and path.endswith(tuple(suffixes)):
            rows.append({"path": path, "layer": layer})
    return rows


def print_problems(found):
    for p in found["problems"]:
        print("PROBLEM  %s:%d  %s" % (p["file"], p["line"], p["what"]))


def root_of(folder):
    """The top of the repository that holds this folder, because a repository has one map. The folder itself when git cannot say."""
    try:
        r = subprocess.run(["git", "-C", str(folder), "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", env=GIT_ENV, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return folder
    return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else folder


def report_check(found, files):
    print_problems(found)
    if not found["exists"]:
        print("NO MAP: save one as `%s`" % SETTINGS_FILES[0])
        return 1
    if found["problems"]:
        return 1
    n = {layer: sum(1 for r in files if r["layer"] == layer) for layer in LAYER_ORDER}
    print("CLEAN: `%s` sorts %d documents: %d human, %d technical, %d agentic" % (found["settings_file"], len(files), n["human"], n["technical"], n["agentic"]))
    return 0


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Print a repository's documentation map.")
    parser.add_argument("--repo", default=".", help="the repository, or a folder inside it")
    parser.add_argument("--json", action="store_true", help="print JSON instead of one line per document")
    parser.add_argument("--check", action="store_true", help="say whether the repository's own map is there and free of mistakes")
    args = parser.parse_args(argv)
    try:
        root = root_of(args.repo)
        files = mapped_files(root)
        result = {"doc_map": doc_map(root), "mapped_files": files}
    except (Broken, OSError) as exc:
        print("BROKEN: %s" % exc)
        return 2
    found = result["doc_map"]
    if args.check:
        return report_check(found, files)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print("source: settings, from `%s`" % found["settings_file"] if found["source"] == "settings" else "source: detected, because no map of the repository's own was read")
        for row in files:
            print("%-9s  %s" % (row["layer"], row["path"]))
        print_problems(found)
    return 0


if __name__ == "__main__":
    sys.exit(main())
