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
import re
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


# What a person writes by mistake, and words the problem must contain. None means the map is fine.
WRITTEN = {
    "a plain map": ("---\nhuman: README.md\n---\n", None),
    "comments, blank lines and an empty line for a reader": ("---\n# who reads what\n\nhuman: README.md\nagentic:\n---\n", None),
    "a name with an apostrophe that exists": ("---\nhuman: docs/what's new.md\n---\n", None),
    "a hidden byte-order mark, as Notepad can write": ("\ufeff---\nhuman: README.md\n---\n", None),
    "a pattern that matches nothing yet": ("---\nhuman: README.md, FAQ*\n---\n", None),
    "character classes for a page not written yet": ("---\nhuman: README.md, [Ff][Aa][Qq].[Mm][Dd]\n---\n", None),
    "a double slash": ("---\nhuman: README.md\nnot-docs: docs/internal//release-plans/*/*\n---\n", "an empty"),
    "a dot folder in the middle": ("---\nhuman: docs/./guide.md\n---\n", "an empty"),
    "a comment in place of a pattern": ("---\nhuman: README.md\nnot-docs: # keep plans untouched\n---\n", "comment"),
    "a capital letter in a name": ("---\nHuman: README.md\n---\n", "`Human`"),
    "a misspelled name": ("---\nhumans: README.md\ntechnical: docs/internal/*\n---\n", "`humans`"),
    "an underscore in not-docs": ("---\nnot_docs: a/*\nhuman: README.md\n---\n", "`not_docs`"),
    "an indented name": ("---\n  human: README.md\n---\n", "start of the line"),
    "a YAML list under a name": ("---\nhuman:\n  - README.md\n---\n", "one line"),
    "a YAML list in brackets": ("---\nhuman: [README.md, docs/*]\n---\n", "`[README.md`"),
    "quotes around a pattern": ("---\nhuman: \"README.md\"\n---\n", "quotes"),
    "a comment after a pattern": ("---\nhuman: README.md  # people\n---\n", "comment"),
    "a backslash": ("---\nhuman: docs\\*\n---\n", "`/`"),
    "a leading ./": ("---\nhuman: ./docs/*\n---\n", "repository's root"),
    "a folder with no star": ("---\nhuman: docs/\n---\n", "`docs/*`"),
    "a bare folder name": ("---\nhuman: docs\n---\n", "`docs/*`"),
    "one name twice": ("---\nhuman: README.md\nhuman: docs/*\n---\n", "twice"),
    "no closing line": ("---\nhuman: README.md\n\n# Map\n\nSome words.\n", "closing"),
    "no opening line": ("# Map\n\nhuman: README.md\n", "first line"),
    "the map inside a code block": ("```markdown\n---\nhuman: README.md\n---\n```\n", "first line"),
}


def problems_hold(module, repo):
    """The names of the written maps whose problems are not the expected ones."""
    wrong = []
    for name, (text, words) in WRITTEN.items():
        write(repo, MAP, text)
        said = [p["what"] for p in module.doc_map(repo)["problems"]]
        if (words is None and said) or (words is not None and not any(words in s for s in said)):
            wrong.append((name, said))
    return wrong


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

            # A mistake in the map must be said, because the skills would otherwise trust the wrong list.
            write(repo, "docs/what's new.md", "# x\n")
            git(repo, "add", "-A")
            (repo / OLD_MAP).unlink()
            wrong = problems_hold(module, repo)
            check("each mistake in a map is named, and a good map is not accused", not wrong, wrong)
            silent = mutate(source, '        problems.append({"file": name, "line": line, "what": what})', "        pass")
            check("canary: a reader that says nothing fails that check", len(problems_hold(silent, repo)) == sum(1 for _, w in WRITTEN.values() if w))

            write(repo, MAP, "---\nHuman: README.md\n---\n")
            data = module.doc_map(repo)
            check("a map that sets nothing is detected, and the file is still named",
                  data["source"] == "detected" and data["settings_file"] == MAP and data["exists"] is True, data)
            rc, out = cli(repo, "--check")
            check("--check exits 1 and prints the line and the problem", rc == 1 and "%s:2" % MAP in out and "`Human`" in out, out)
            write(repo, OLD_MAP, "---\nhuman: docs/guide.md\n---\n")
            said = [p["what"] for p in module.doc_map(repo)["problems"]]
            check("falling back past a broken map to an older one is said", any(OLD_MAP in s and "in its place" in s for s in said), said)
            write(repo, MAP, "---\nhuman: README.md\n---\n")
            said = [(p["file"], p["what"]) for p in module.doc_map(repo)["problems"]]
            check("an older map that is ignored is said, with no order to delete it", len(said) == 1 and said[0][0] == OLD_MAP and "not read" in said[0][1]
                  and "elete" not in said[0][1], said)
            read = module.read_settings
            module.read_settings = lambda root, name, tracked: read(root, name, tracked) if name == MAP else 1 / 0
            check("an older map that is not used is never opened", len(module.doc_map(repo)["problems"]) == 1)
            module.read_settings = read
            (repo / OLD_MAP).unlink()
            rc, out = cli(repo, "--check")
            check("--check exits 0 on a good map", rc == 0 and out.startswith("CLEAN"), out)
            check("a folder inside the repository gives the same answer", cli(repo / "docs", "--check") == (rc, out), cli(repo / "docs", "--check"))
            (repo / MAP).unlink()
            write(repo, "docs/internal/Docs-Map.md", "---\nhuman: README.md\n---\n")
            data = module.doc_map(repo)
            found_here = (repo / MAP).is_file()  # true on Windows and on most Macs, false on Linux
            check("a map named with other capitals is said where the computer finds it", bool(data["problems"]) == found_here
                  and all("capitals" in p["what"] for p in data["problems"]), data["problems"])
            (repo / "docs/internal/Docs-Map.md").unlink()
            rc, out = cli(repo, "--check")
            check("--check exits 1 when there is no map, and says where to save one", rc == 1 and MAP in out, out)
            check("a pattern means the same on Windows and on Linux", not module.matches("Docs/a.md", ["docs/*"]) and not module.matches("docs/a.md", ["docs\\*"]))

        with tempfile.TemporaryDirectory() as tmp:
            rc, out = cli(tmp, "--json")
            check("a folder that is not a repository exits 2", rc == 2 and "BROKEN" in out, out[:200])

        # The example maps, which the examples page shows: each one does what its committed output says.
        page = (HERE.parent / "docs" / "documentation-map" / "examples.md").read_text(encoding="utf-8")
        shapes = sorted(p for p in (HERE / "examples" / "docs-maps").iterdir() if p.is_dir())
        check("there are example maps to run", len(shapes) >= 6, len(shapes))
        for shape in shapes:
            text = {n: (shape / n).read_text(encoding="utf-8") for n in ("docs-map.md", "tree.txt", "output.txt")}
            with tempfile.TemporaryDirectory() as tmp:
                git(tmp, "init", "-q")
                for rel in text["tree.txt"].split():
                    write(tmp, rel, text["docs-map.md"] if rel == MAP else "# x\n")
                git(tmp, "add", "-A")
                runs = cli(tmp), cli(tmp, "--check")
                said = runs[0][1] + runs[1][1]
            check("the %s example exits as a script expects" % shape.name, [r[0] for r in runs] == [0, 1 if shape.name == "with-mistakes" else 0], runs)
            check("the %s example prints what its output.txt says" % shape.name, said == text["output.txt"], said)
            settings = text["docs-map.md"].split("\n---\n")[0]
            check("the examples page shows the %s map and its output" % shape.name, settings in page and all(line in page for line in text["output.txt"].splitlines()))

        # The reference page is the one description of the format, so its tables are run against the code.
        reference = (HERE.parent / "docs" / "documentation-map" / "reference.md").read_text(encoding="utf-8")
        rows = [[c.strip() for c in line.strip("|").split("|")] for line in reference.splitlines() if line.startswith("| `")]
        ticked = lambda cell: re.findall(r"`([^`]+)`", cell)
        section = lambda title: reference.split("\n## %s\n" % title)[1].split("\n## ")[0]
        patterns = [r for r in rows if len(r) == 3 and "| %s |" % " | ".join(r) in section("Patterns")]
        wrong = [r for r in patterns for pat in ticked(r[0])
                 if not all(module.matches(p, [pat]) for p in ticked(r[1])) or any(module.matches(p, [pat]) for p in ticked(r[2]))]
        check("each pattern on the reference page matches what the page says", len(patterns) >= 7 and not wrong, wrong)
        built_in = {ticked(r[0])[0].rstrip(":"): ticked(r[1])[0].split(", ") for r in rows if len(r) == 2 and "| %s |" % " | ".join(r) in section("The built-in patterns")}
        check("the reference page lists the built-in patterns", built_in == module.DEFAULT_MAP, built_in)
        messages = [line.split(" | ")[0].strip("| ").strip("`").strip() for line in section("Problems").splitlines() if line.startswith("| `")]
        unknown = [m for m in messages if m not in source]
        check("each problem on the reference page is one the reader can report", len(messages) >= 15 and not unknown, unknown)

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
