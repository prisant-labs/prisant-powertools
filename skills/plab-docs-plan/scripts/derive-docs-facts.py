#!/usr/bin/env python3
"""Read a repository's documentation once, and report what is there and what is missing.

USAGE
-----
  derive-docs-facts.py --repo <root> [--json] [--out <facts.json>] [--plans <folder> | --previous <plan.md>]

Reads tracked files only, and writes nothing in the repository unless `--out` points
there. The facts are: every mapped page with one reader and one kind, a grade for each
of the twelve cells with its evidence, the public surfaces against their pages, the
pages that mix kinds, whether a reader can find what each version changed, and one gap
candidate for everything missing.

A page counts only when it has real content: a heading with at least eight words under
it. A file that merely exists proves nothing.

What counts as present is data, in `references/cell-probes.json` and
`references/surface-sources.json`. The kinds come from `lib/docs-kinds.py`, and the
readers from the documentation map in `lib/docs-map.py`.

`--plans` names the folder that holds earlier plans, and the newest one for this repository
gives its gap ids, so that a gap keeps its id from one plan to the next. `--previous` names
one plan directly.

This script never says that a statement is out of date, or that a version number
disagrees with a manifest. `lib/docs-check.py` and the repository's own gates do.

When the environment variable PLAB_DOCS_FACTS_LOG names a file, each run appends one
line to it, which is how a test proves that a workflow called this script once.

EXIT CODES
----------
  0  the facts were gathered; a page that could not be read is named in `unreadable`
  2  BROKEN: not a git repository, or a file this script needs is missing
"""

from __future__ import annotations

import argparse
import fnmatch
import importlib.util
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "references"
TEXT = (".md", ".markdown", ".txt", ".rst")
MIN_WORDS = 8
SIZE_CAP = 400_000
SHOWN = 3  # files named as evidence for one probe
HISTORY = ["CHANGELOG*", "RELEASES*", "docs/releases/*"]


class Broken(Exception):
    pass


def library(name):
    """A module from the plugin's lib folder, wherever this script's own folder sits."""
    root = next((p for p in HERE.parents if (p / "lib" / "docs-map.py").is_file()), None)
    if root is None or not (root / "lib" / name).is_file():
        raise Broken("lib/%s was not found above %s" % (name if root else "docs-map.py", HERE))
    spec = importlib.util.spec_from_file_location(name.replace("-", "_")[:-3], root / "lib" / name)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, timeout=60)
    if r.returncode:
        raise Broken("git %s failed: %s" % (args[0], r.stderr.decode("utf-8", "replace").strip()))
    return r.stdout.decode("utf-8", "replace")


def repo_name(repo):
    """The name on the remote, because a worktree's folder can be called anything."""
    r = subprocess.run(["git", "-C", str(repo), "config", "--get", "remote.origin.url"], capture_output=True, text=True, encoding="utf-8", timeout=60)
    remote = re.split(r"[/\\:]", r.stdout.strip().rstrip("/"))[-1].removesuffix(".git")
    plain = [re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") for name in (remote, repo.name)]
    return plain[0] or plain[1] or "repository"


def match(path, globs):
    return any(fnmatch.fnmatchcase(path, g) for g in globs)


class Page:
    """One tracked document: its text, its headings, and whether it says anything."""

    def __init__(self, repo, path, layer, kinds, signals, unreadable):
        self.path, self.layer, self.text, self.bytes = path, layer, "", 0
        self.headings, self.fenced, self.real = [], False, False
        reason = ""
        try:
            self.bytes = (Path(repo) / path).stat().st_size
            if not path.lower().endswith(TEXT):
                reason = "file is not a prose document"
            elif self.bytes > SIZE_CAP:
                reason = "file is larger than the read cap"
            else:
                self.text = (Path(repo) / path).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            reason = "file could not be read"
            unreadable.append({"source": path, "reason": type(exc).__name__})
        if reason:
            self.kind = {"kind": "unclassified", "confidence": "high", "unclassified_reason": reason, "mixed": False, "kinds_found": []}
            return
        self.kind = kinds.classify(path, self.text, signals=signals)
        for s in kinds.sections(self.text):
            if s["heading"]:
                self.headings.append(s["heading"])
                self.real = self.real or len(" ".join(s["body"]).split()) >= MIN_WORDS
        self.fenced = bool(re.search(r"^\s*(```|~~~)", self.text, re.M))

    def row(self):
        k = self.kind
        return {"path": self.path, "layer": self.layer, "kind": k["kind"], "confidence": k["confidence"], "unclassified_reason": k["unclassified_reason"],
                "bytes": self.bytes, "real_content": self.real, "headings": self.headings, "mixed": k["mixed"], "kinds_found": k["kinds_found"]}


def description_words(text):
    front = text.split("\n---", 1)[0] if text.startswith("---") else ""
    m = re.search(r"^description:[ ]*(.+(?:\n[ ]+.+)*)", front, re.M)
    return len(m.group(1).split()) if m else 0


def glob_files(tracked, glob):
    """The tracked files a glob means when `*` stays inside one folder, so a skill's own example is not a skill."""
    return [t for t in tracked if fnmatch.fnmatchcase(t, glob) and t.count("/") == glob.count("/")]


def run_probe(p, pages, tracked, map_file):
    """(passed, the files it relied on, a note when the probe does not apply)."""
    if "only_with" in p and not any(glob_files(tracked, g) for g in p["only_with"]):
        return False, [], "not-applicable: %s" % p["otherwise"]
    test = p["test"]
    if test == "tracked_glob":
        hit = [(t, "tracked file") for t in tracked if match(t, p["globs"])]
    elif test == "map_found":  # the map is a setting, and a repository may keep it out of git
        hit = [(map_file, "documentation map")] if map_file else []
    elif test == "skills_described":
        skills = glob_files(tracked, "skills/*/SKILL.md")
        text = {x.path: x.text for x in pages}
        words = {t: description_words(text.get(t, "")) for t in skills}
        if min(words.values()) < p["min_words"]:
            return False, [], ""
        hit = [(t, "description of %d words" % words[t]) for t in skills]
    else:
        inside = [x for x in pages if x.real and p.get("layer", x.layer) == x.layer and p.get("kind", x.kind["kind"]) == x.kind["kind"]
                  and not match(x.path, p.get("except", []))]
        if test == "real_file_glob":
            hit = [(x.path, "heading `%s`" % x.headings[0]) for x in inside if match(x.path, p["globs"])]
        elif test == "fenced_code_in_layer":
            hit = [(x.path, "a fenced example") for x in inside if x.fenced]
        elif test == "text_in_layer":
            hit = [(x.path, "names " + " and ".join(p["all"])) for x in inside if all(word in x.text for word in p["all"])]
        elif test == "heading_in_layer":
            hit = [(x.path, "heading `%s`" % next(h for h in x.headings if re.search(p["regex"], h, re.I))) for x in inside
                   if any(re.search(p["regex"], h, re.I) for h in x.headings)]
        elif test == "name_or_title":
            hit = [(x.path, "title `%s`" % x.headings[0]) for x in inside if re.search(p["regex"], "%s\n%s" % (x.path.rsplit("/", 1)[-1], x.headings[0]), re.I)]
        else:
            raise Broken("cell-probes.json names the unknown test `%s`" % test)
    return bool(hit), [{"path": path, "probe": p["id"], "evidence": why} for path, why in hit[:SHOWN]], ""


def gap(cell, kind, path, reader, evidence, rank):
    return {"cell": cell, "kind_needed": kind, "proposed_path": path, "reader": reader, "evidence": evidence, "evidence_rank": rank, "key": "%s|%s" % (cell, path)}


def grade(cells, pages, tracked, map_file):
    rows, gaps = [], []
    for name, cell in cells.items():
        files, missing, notes, passed, needed = [], [], [], 0, 0
        for p in cell["probes"]:
            ok, found, note = run_probe(p, pages, tracked, map_file)
            files += found
            if note:
                notes.append({"probe": p["id"], "note": note})
                continue
            if p["required"]:
                needed += 1
                passed += ok
                if not ok:
                    missing.append(p)
        if not needed:
            raise Broken("cell-probes.json leaves the cell %s with no need that applies" % name)
        state = "present" if passed == needed else "partial" if passed else "absent"
        rows.append({"cell": name, "question": cell["question"], "state": state, "files": files, "notes": notes,
                     "missing": [{"probe": p["id"], "needs": p["needs"], "reason": "no tracked file with real content matched `%s`" % p["test"]} for p in missing]})
        gaps += [gap(name, p["kind_needed"], p["proposed_path"], p["reader"], "no page gives %s" % p["needs"] if p["test"] not in ("tracked_glob", "map_found") else "the repository does not have %s" % p["needs"], 2 if state == "absent" else 1) for p in missing]
    return rows, gaps


def surfaces(sources, pages, tracked):
    real = {x.path for x in pages if x.real and x.path.endswith(".md")}
    count, documented, missing, gaps = 0, 0, [], []
    for s in sources:
        for t in glob_files(tracked, s["glob"]):
            name = t.split("/")[1] if s["glob"].endswith("/SKILL.md") else Path(t).stem
            count += 1
            folder = s["folder"].format(name=name) + "/" if s["folder"] else None
            if s["file"].format(name=name) in real or (folder and any(r.startswith(folder) for r in real)):
                documented += 1
                continue
            path = s["proposed_path"].format(name=name)
            missing.append({"name": name, "proposed_path": path})
            gaps.append(gap("human/use", "how-to", path, "human", "the %s `%s` has no page with real content" % (s["name"], name), 3))
    return {"count": count, "pages": documented, "missing": missing}, gaps


def previous_gaps(path, moved):
    """The ids of an earlier plan's gap table, by cell and proposed path, and the highest number it knows was ever given.
    `moved` maps a path an earlier version proposed to the one proposed now, so the gap keeps its id."""
    out, numbers, text = {}, [0], Path(path).read_text(encoding="utf-8")
    # Only the Gaps table gives an id. A row quoted in another section does not.
    table = re.split(r"^## Gaps[ ]*$", text, maxsplit=1, flags=re.M)[-1].split("\n## ")[0]
    for line in table.splitlines():
        cells = [c.strip().replace("\\|", "|").strip("`") for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
        if len(cells) == 7 and re.fullmatch(r"gap-\d{2,}", cells[0]):
            numbers.append(int(cells[0][4:]))
            out.setdefault("%s|%s" % (cells[1], moved.get(cells[3], cells[3])), cells[0])
    last = re.search(r"^last-gap: (\d+)$", text, re.M)
    return out, max(numbers + [int(last.group(1)) if last else 0])


def newest_plan(folder, name):
    """The latest plan for this repository: by date, and then by the number of a second plan on one day."""
    found = [(m.group(1), int(m.group(2) or 1), p) for p in Path(folder).glob("*.md")
             for m in [re.fullmatch(r"(\d{4}-\d\d-\d\d)_%s_docs-plan(?:-(\d+))?\.md" % re.escape(name), p.name)] if m]
    return max(found)[2] if found else None


def derive(repo, previous=None, plans=None):
    docs_map, kinds = library("docs-map.py"), library("docs-kinds.py")
    repo = Path(repo).resolve()
    commit = git(repo, "rev-parse", "HEAD").strip()
    if Path(git(repo, "rev-parse", "--show-toplevel").strip()).resolve() != repo:
        raise Broken("%s is inside a git repository, not its root" % repo)
    tracked = sorted(t for t in git(repo, "ls-files", "-z").split("\0") if t)
    try:
        signals = kinds.load_signals()
        found_map = docs_map.doc_map(repo)
        mapped = docs_map.mapped_files(repo, suffixes=("",))
        cells = json.loads((DATA / "cell-probes.json").read_text(encoding="utf-8"))["cells"]
        sources = json.loads((DATA / "surface-sources.json").read_text(encoding="utf-8"))["sources"]
    except (kinds.Broken, docs_map.Broken, OSError, ValueError, KeyError) as exc:
        raise Broken("%s: %s" % (type(exc).__name__, exc))
    unreadable = []
    pages = [Page(repo, m["path"], m["layer"], kinds, signals, unreadable) for m in mapped]
    rows, gaps = grade(cells, pages, tracked, found_map["settings_file"] if found_map["source"] == "settings" else None)
    for g in gaps:
        if g["proposed_path"] == docs_map.SETTINGS_FILES[0] and found_map["exists"]:
            g["evidence"] = "`%s` is there, but no line in it could be used" % found_map["settings_file"]
    surface, more = surfaces(sources, pages, tracked)
    gaps += more

    history = next((x for x in pages if x.real and match(x.path, HISTORY) and any(re.match(r"\[?v?\d+\.\d+", h) for h in x.headings)), None)
    need = {"id": "release-history", "need": "a reader can find what each version changed without leaving the repository", "state": "met" if history else "unmet",
            "evidence": history.path if history else "no change record names a version"}
    if not history:
        gaps.append(gap("human/discover", "changelog", "CHANGELOG.md", "human", need["evidence"], 2))

    globs = found_map["globs"]
    proposed = None
    if found_map["source"] == "detected":
        proposed = "---\n" + "".join("%s: %s\n" % (k, ", ".join(globs[k])) for k in ("human", "technical", "agentic", "not-docs")) + "---\n"
    if previous is None and plans:
        previous = newest_plan(plans, repo_name(repo))
    moved = {old: docs_map.SETTINGS_FILES[0] for old in docs_map.SETTINGS_FILES[1:]}
    earlier, last = previous_gaps(previous, moved) if previous else ({}, 0)
    agents = next((x for x in pages if x.path == "AGENTS.md"), None)
    return {
        "schema": 1, "repo": repo_name(repo), "commit": commit, "branch": git(repo, "branch", "--show-current").strip() or None,
        "dirty": bool(git(repo, "status", "--porcelain").strip()),
        "map": {"source": found_map["source"], "file": found_map["settings_file"], "exists": found_map["exists"], "problems": found_map["problems"], "globs": globs, "proposed_text": proposed},
        "inventory": [x.row() for x in pages], "cells": rows, "surfaces": surface,
        "mixed": {"pages": [{"path": x.path, "kinds_found": x.kind["kinds_found"]} for x in pages if x.kind["mixed"]],
                  "clean": sum(1 for x in pages if x.kind["kind"] != "unclassified" and not x.kind["mixed"])},
        "reader_needs": [need],
        "agent_doc": {"tracked": "AGENTS.md" in tracked, "path": "AGENTS.md", "real_content": bool(agents and agents.real), "bytes": agents.bytes if agents else 0},
        "previous": Path(previous).name if previous else None, "previous_gaps": earlier, "last_gap": last,
        "gap_candidates": gaps, "unreadable": unreadable}


def summary(f):
    states = [c["state"] for c in f["cells"]]
    return ("%d pages. Cells: %d present, %d partial, %d absent. %d surfaces, %d with a page. %d pages mix kinds. %d gaps. %d pages for a reader to classify. Map: %s."
            % (len(f["inventory"]), states.count("present"), states.count("partial"), states.count("absent"), f["surfaces"]["count"], f["surfaces"]["pages"],
               len(f["mixed"]["pages"]), len({g["key"] for g in f["gap_candidates"]}), sum(1 for r in f["inventory"] if r["confidence"] == "uncertain"), f["map"]["source"]))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Report what documentation a repository has, and what is missing.")
    ap.add_argument("--repo", required=True)
    ap.add_argument("--json", action="store_true", help="print the facts")
    ap.add_argument("--out", help="write the facts to this file")
    ap.add_argument("--plans", help="the folder of earlier plans, so that a gap keeps its id")
    ap.add_argument("--previous", help="one earlier plan, in place of --plans")
    args = ap.parse_args(argv)
    try:
        if os.environ.get("PLAB_DOCS_FACTS_LOG"):
            with open(os.environ["PLAB_DOCS_FACTS_LOG"], "a", encoding="utf-8") as log:
                log.write("%s %s\n" % (datetime.now(timezone.utc).isoformat(), args.repo))
        facts = derive(args.repo, args.previous, args.plans)
        text = json.dumps(facts, indent=2, ensure_ascii=False) + "\n"
        if args.out:
            Path(args.out).write_text(text, encoding="utf-8", newline="\n")
    except (Broken, OSError, UnicodeDecodeError, subprocess.TimeoutExpired) as exc:
        print("BROKEN: %s" % exc)
        return 2
    print(text if args.json else "\n".join([summary(facts)] + ["PROBLEM  %s:%d  %s" % (p["file"], p["line"], p["what"]) for p in facts["map"]["problems"]]))
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
