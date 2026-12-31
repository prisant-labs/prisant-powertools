#!/usr/bin/env python3
"""Tests for lib/docs-map.py, against a throwaway repository.

Exit 0 when every check passes, 1 when one fails, and 2 when the test itself could not run.
Mutations prove that the order rule, the planning-files rule, the older location and the rule that
the map is not a page are guarded: each changes the module's source, and the check that covers the
rule must then fail.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODULE = HERE / "docs-map.py"
ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0", LC_ALL="C")
results = []

SPEC = "docs/internal/release-plans/_unassigned/X-01_x/spec.md"
INDEX = "docs/internal/release-plans/INDEX.md"
IDEA = "docs/internal/ideas/note.md"
MAP = "docs/internal/docs-map.md"
OLD_MAP = ".claude/plab-ship.local.md"
EXPECTED = {
    "README.md": "human",
    "docs/guide.md": "human",
    "docs/café.md": "human",
    "docs/internal/design.md": "technical",
    INDEX: "technical",
    "AGENTS.md": "agentic",
    "skills/plab-a/SKILL.md": "agentic",
}
UNMAPPED = [SPEC, IDEA, "evals/x/prompt.md", "lib/examples/s/README.md", "notes.md"]


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  (%s)" % (detail,)))


def git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                        "-c", "commit.gpgsign=false", *args],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", env=ENV)
    if r.returncode != 0:
        raise RuntimeError("git %s: %s" % (args[0], r.stderr))


def write(repo, rel, content):
    p = Path(repo) / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def load(source):
    module = types.ModuleType("docs_map_under_test")
    module.__file__ = str(MODULE)
    exec(compile(source, str(MODULE), "exec"), module.__dict__)
    return module


def cli(repo, *extra):
    r = subprocess.run([sys.executable, "-B", str(MODULE), "--repo", str(repo), *extra],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", env=ENV)
    return r.returncode, r.stdout


def order_holds(module):
    layer = module.layer_of("docs/internal/design.md", module.DEFAULT_MAP)
    return layer == "technical", layer


def planning_holds(module):
    layers = [module.layer_of(p, module.DEFAULT_MAP) for p in (SPEC, IDEA)]
    return layers == ["not-docs", "not-docs"], layers


def old_location_holds(module, repo):
    """Reads the older location. The caller has written a map there and none at the new one."""
    data = module.doc_map(repo)
    return (data["source"], data["settings_file"], data["globs"]["human"]) == ("settings", OLD_MAP, ["README.md"]), data


def map_is_no_page_holds(module):
    globs = dict(module.DEFAULT_MAP, **{"not-docs": []})
    return module.layer_of(MAP, globs) == "not-docs", module.layer_of(MAP, globs)


def mutate(source, old, new):
    if source.count(old) != 1:
        raise RuntimeError("the mutation anchor %r is in the module %d times, expected 1" % (old, source.count(old)))
    return load(source.replace(old, new))


def main():
    try:
        source = MODULE.read_text(encoding="utf-8")
        module = load(source)
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            git(repo, "init", "-q")
            for rel in [*EXPECTED, *UNMAPPED]:
                write(repo, rel, "# x\n")
            write(repo, "docs/internal/shape.schema.json", "{}\n")
            git(repo, "add", "-A")
            git(repo, "commit", "-q", "-m", "one")

            rows = {r["path"]: r["layer"] for r in module.mapped_files(repo)}
            check("each document has its expected layer", rows == EXPECTED, rows)
            check("an internal doc is technical, not human", *order_holds(module))
            check("a spec and an idea note are not documentation", *planning_holds(module))
            check("the release index stays technical", rows.get(INDEX) == "technical", rows.get(INDEX))
            check("only .md files are listed", all(p.endswith(".md") for p in rows), sorted(rows))
            check("a schema is listed when its suffix is asked for",
                  "docs/internal/shape.schema.json" in [r["path"] for r in module.mapped_files(repo, (".json",))])

            data = module.doc_map(repo)
            check("with no settings file the map is detected", data["source"] == "detected", data["source"])
            check("with no settings file, the place to save one is named", data["settings_file"] == MAP, data["settings_file"])
            check("the counts include the schema and leave planning files out",
                  data["tracked_counts"] == {"technical": 3, "agentic": 2, "human": 3}, data["tracked_counts"])

            rc, out = cli(repo, "--json")
            check("the command prints the same map", rc == 0 and json.loads(out)["doc_map"] == data, out[:200])
            rc, out = cli(repo)
            check("the plain form names each document", rc == 0 and INDEX in out and SPEC not in out, out[:200])

            write(repo, OLD_MAP, "---\nhuman: README.md\n---\n")
            check("a map at the older location is still read", *old_location_holds(module, repo))
            forgetful = mutate(source, 'SETTINGS_FILES = ("%s", "%s")' % (MAP, OLD_MAP), 'SETTINGS_FILES = ("%s",)' % MAP)
            check("canary: without the older location, that check fails", not old_location_holds(forgetful, repo)[0])

            write(repo, MAP, "# A page with no settings lines\n")
            check("a page there with no settings lines does not hide the older map", *old_location_holds(module, repo))

            write(repo, MAP, "---\nhuman: README.md, docs/guide.md\nnot-docs: evals/*\n---\n\n# Documentation map\n")
            git(repo, "add", "-A")
            data = module.doc_map(repo)
            check("when both exist the new location wins", data["settings_file"] == MAP
                  and data["globs"]["human"] == ["README.md", "docs/guide.md"], data)
            check("the map is a setting and never one of the pages it lists",
                  MAP not in [r["path"] for r in module.mapped_files(repo)] and map_is_no_page_holds(module)[0])
            counted = mutate(source, "    if path == SETTINGS_FILES[0]:\n        return \"not-docs\"\n", "")
            check("a map at the older location goes where its own globs put it",
                  module.layer_of(OLD_MAP, dict(module.DEFAULT_MAP, agentic=[OLD_MAP])) == "agentic")
            check("canary: without that rule, the map counts as a page", not map_is_no_page_holds(counted)[0])

            write(repo, MAP, "---\nhuman: README.md\n---\n")
            data = module.doc_map(repo)
            check("a settings file changes the source", data["source"] == "settings", data["source"])
            check("a settings line replaces its layer", data["globs"]["human"] == ["README.md"]
                  and data["tracked_counts"]["human"] == 1, data)
            check("a layer the settings file omits keeps its default",
                  data["globs"]["not-docs"] == module.DEFAULT_MAP["not-docs"], data["globs"]["not-docs"])

        with tempfile.TemporaryDirectory() as tmp:
            rc, out = cli(tmp, "--json")
            check("a folder that is not a repository exits 2", rc == 2 and "BROKEN" in out, out[:200])

        swapped = mutate(source, '("technical", "agentic", "human")', '("human", "agentic", "technical")')
        check("canary: with the order swapped, the order check fails", not order_holds(swapped)[0], order_holds(swapped)[1])
        widened = mutate(source, '"docs/internal/release-plans/*/*", "docs/internal/ideas/*"', "")
        check("canary: without the planning globs, the planning check fails", not planning_holds(widened)[0],
              planning_holds(widened)[1])
    except Exception as exc:  # a test that could not run must never read as a pass
        print("BROKEN: %s: %s" % (type(exc).__name__, exc))
        return 2
    failed = [name for name, ok in results if not ok]
    print("%d checks, %d failed" % (len(results), len(failed)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
