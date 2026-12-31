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

In these globs `*` also matches `/`, because Python's `fnmatch` is used.

WHAT THE DEFAULT LEAVES OUT
---------------------------
Specs, implementation plans, release plans and idea notes record what was intended
when they were written, so they are not documentation here (DS-01 D8, whether
planning files are documentation). Files directly in `docs/internal/release-plans/`,
such as its index, stay in.

EXIT-CODE CONTRACT
------------------
  0  the map was read and printed
  2  BROKEN: the folder is not a git repository, or git could not list its files

There is no exit 1, because the map describes and never judges. Stdlib only.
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


def read_settings(path):
    """The layers one settings file sets, or None when it is missing or sets none."""
    if not path.is_file():
        return None
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    found = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        m = re.match(r"^(human|technical|agentic|not-docs):\s*(.*)$", line)
        if m:
            found[m.group(1)] = [g.strip() for g in m.group(2).split(",") if g.strip()]
    return found or None


def settings_map(repo):
    """The first settings file that sets a layer, and what it sets. (None, None) when there is none."""
    for name in SETTINGS_FILES:
        found = read_settings(Path(repo) / name)
        if found:
            return name, found
    return None, None


def matches(path, globs):
    return any(fnmatch.fnmatch(path, g) for g in globs)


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
    name, configured = settings_map(repo)
    globs = dict(DEFAULT_MAP, **(configured or {}))
    counts = {layer: 0 for layer in LAYER_ORDER}
    for path in tracked_files(repo) or []:
        layer = layer_of(path, globs)
        if layer in counts:
            counts[layer] += 1
    return {"source": "settings" if configured else "detected", "settings_file": name or SETTINGS_FILES[0],
            "globs": globs, "tracked_counts": counts}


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


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Print a repository's documentation map.")
    parser.add_argument("--repo", default=".", help="the repository's root")
    parser.add_argument("--json", action="store_true", help="print JSON instead of one line per document")
    args = parser.parse_args(argv)
    try:
        files = mapped_files(args.repo)
        result = {"doc_map": doc_map(args.repo), "mapped_files": files}
    except (Broken, OSError) as exc:
        print("BROKEN: %s" % exc)
        return 2
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print("source: %s" % result["doc_map"]["source"])
        for row in files:
            print("%-9s  %s" % (row["layer"], row["path"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
