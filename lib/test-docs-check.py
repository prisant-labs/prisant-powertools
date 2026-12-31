#!/usr/bin/env python3
"""Tests for lib/docs-check.py.

Exit 0 when every check passes, 1 when one fails, and 2 when the test itself could not run.
Each rule is deleted and each guard is switched off in a scratch copy of the script, and that
copy's own self-test must then exit 2 and name what went blind. The rest runs the command line
against throwaway repositories.
"""

from __future__ import annotations

import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "docs-check.py"
results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  (%s)" % (detail,)))


def run(*args, script=SCRIPT):
    r = subprocess.run([sys.executable, str(script), *map(str, args)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, r.stdout + r.stderr


def load():
    spec = importlib.util.spec_from_file_location("docs_check_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def mutations(tmp):
    """Every rule and every guard, removed one at a time."""
    lib = Path(tmp) / "mutant" / "lib"
    lib.mkdir(parents=True)
    shutil.copy(HERE / "docs-map.py", lib)
    shutil.copytree(HERE / "examples", lib / "examples")
    source = SCRIPT.read_text(encoding="utf-8")
    mutant = lib / "docs-check.py"

    def blind(old, new):
        if source.count(old) != 1:
            return None, "the line to change is in the script %d times" % source.count(old)
        mutant.write_text(source.replace(old, new), encoding="utf-8")
        return run("--self-test", script=mutant)

    rules = re.findall(r'^    \("([a-z-]+)", rule_[a-z_]+\),$', source, re.M)
    check("the script has eight rules", len(rules) == 8, rules)
    for rule in rules:
        code, out = blind('    ("%s", rule_%s),\n' % (rule, rule.replace("-", "_")), "")
        check("without %s the self-test is broken and names it" % rule, code == 2 and "BROKEN" in out and rule in out, (code, out))
    guards = re.findall(r'^    "([a-z-]+)": lambda line, sentence: (.*),$', source, re.M)
    check("the script has four guards", len(guards) == 4, guards)
    for name, body in guards:
        code, out = blind('    "%s": lambda line, sentence: %s,\n' % (name, body), '    "%s": lambda line, sentence: False,\n' % name)
        check("without the %s guard the self-test names a lookalike" % name, code == 2 and "the lookalike" in out, (code, out))


def main():
    dc = load()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        tmp = Path(tmp)
        code, out = run("--self-test")
        check("the self-test proves every rule", code == 0 and out.startswith("CLEAN: canary proved, 8 rules"), (code, out))
        mutations(tmp)

        repo = tmp / "repo"
        dc.build_fixture(repo)
        before = dc.tree_hash(repo)
        size = dc.document_size((repo / "AGENTS.md").read_text(encoding="utf-8"))
        over, at = dc.write_budgets(tmp, "over.json", size - 1), dc.write_budgets(tmp, "at.json", size)

        # The size limit (AC-12), and the report-only form that the Gate runs (AC-11).
        code, out = run("--repo", repo, "--budgets", over, "--report-only")
        check("one byte over the limit fails the report-only run, with the size and the limit",
              code == 1 and "AGENTS.md is %d bytes and its limit is %d" % (size, size - 1) in out, (code, out))
        code, out = run("--repo", repo, "--budgets", at, "--report-only")
        check("at the limit the report-only run passes, with other findings listed", code == 0 and "budget-over" not in out and "count-stale" in out, (code, out))
        check("the same findings without --report-only exit 1", run("--repo", repo)[0] == 1)
        crlf = tmp / "crlf.md"
        crlf.write_bytes((repo / "AGENTS.md").read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
        check("a Windows checkout measures the same size", dc.document_size(dc.read(crlf)) == size == crlf.stat().st_size)
        write(tmp / "bad.json", "not json")
        code, out = run("--repo", repo, "--budgets", tmp / "bad.json", "--report-only")
        check("a budgets file that is not JSON is broken, not clean", code == 2 and "BROKEN" in out, (code, out))

        # What the judge reads (AC-8).
        full = dc.analyse(repo)
        scope = {d["file"]: d["why"] for d in full["judge_scope"]["documents"]}
        check("the judge reads what changed since the tag and what cites it",
              scope.get("docs/guide.md") == "changed since the tag" and scope.get("README.md") == "cites docs/guide.md" and "AGENTS.md" not in scope, scope)
        check("the stale count in an unchanged document is still reported",
              any(f["file"] == "AGENTS.md" and f["rule"] == "count-stale" for f in full["findings"]))
        everything = {d["file"] for d in dc.analyse(repo, everything=True)["judge_scope"]["documents"]}
        check("--all puts every document in the judge's scope", {"AGENTS.md", "README.md", "docs/guide.md"} <= everything, everything)
        dc.fixture_git(repo, "tag", "pre-merge/2026-12-14-x")
        dc.fixture_git(repo, "tag", "v1")
        dc.fixture_git(repo, "tag", "v0.9.0")
        check("a backup tag, a floating tag and a lower version are not the latest version", dc.analyse(repo)["latest_version_tag"] == "v1.0.0")

        # The baseline.
        code, out = run("--repo", repo, "--json")
        write(tmp / "base.json", out)
        code, out = run("--repo", repo, "--baseline", tmp / "base.json")
        check("a run against its own output reports nothing", code == 0 and "SUMMARY: 0 false, 0 unverified" in out, (code, out))
        data = json.loads((tmp / "base.json").read_text(encoding="utf-8"))
        gone = next(f for f in data["findings"] if f["rule"] == "name-missing")
        data["findings"].remove(gone)
        write(tmp / "less.json", json.dumps(data))
        code, out = run("--repo", repo, "--baseline", tmp / "less.json", "--json")
        check("a baseline that lacks one finding reports exactly that one", [f["id"] for f in json.loads(out)["findings"]] == [gone["id"]], out)
        code, out = run("--repo", repo, "--baseline", tmp / "bad.json")
        check("a baseline that is not JSON is broken", code == 2, (code, out))

        # --files narrows the report and not the facts.
        code, out = run("--repo", repo, "--json", "--files", "AGENTS.md")
        found = json.loads(out)["findings"]
        check("--files reports only the named file", {f["file"] for f in found} == {"AGENTS.md"} and "3 skills" in found[0]["evidence"], found)
        (Path(repo) / "docs" / "brand-new.md").write_text("# New\n\nThe rules are in [the list](no-such-page.md).\n", encoding="utf-8")
        code, out = run("--repo", repo, "--json", "--files", "docs/brand-new.md")
        check("--files reads a new page that git does not track yet", [f["rule"] for f in json.loads(out)["findings"]] == ["path-missing"], out[-600:])
        (Path(repo) / "docs" / "brand-new.md").unlink()
        check("--files refuses a file that does not exist", run("--repo", repo, "--files", "nope.md")[0] == 2)
        check("no run changed the repository", dc.tree_hash(repo) == before)

        # What the history of the repository adds, and fixes that share a line.
        write(repo / "docs/extra.md", "# Extra\n\nOne of the two: `docs/old.md` and `docs/gone.md`.\n\n"
                                      "| **Skills** | 9: eight auto-discoverable, seven manual-only |\n\nThe git pattern `:!docs/guide.md` leaves it out.\n")
        write(repo / "docs/old.md", "# Old\n\nA page long enough for git to see that it was renamed.\n")
        write(repo / "docs/gone.md", "# Gone\n")
        write(repo / "docs/skills/plab-a/README.md", "# A\n\nPass `--gone` to skip a step, and `--known` to keep it.\n\nThen run `git log --oneline`; `--oneline` keeps it short.\n\nThe colour is `--accent`.\n")
        write(repo / "page.css", ":root { --accent: #123; }\n")
        dc.fixture_git(repo, "add", "-A")
        dc.fixture_git(repo, "commit", "-q", "-m", "three")
        flags = [(f["span"], f["status"]) for f in dc.analyse(repo, only=["docs/skills/plab-a/README.md"])["findings"]]
        check("on a skill's page an unknown flag is unverified, and another command's flag and a CSS variable are clean", flags == [("--gone", "unverified")], flags)
        check("a path that exists is clean", not [f for f in dc.analyse(repo, only=["docs/extra.md"])["findings"] if f["rule"] == "path-missing"])
        dc.fixture_git(repo, "mv", "docs/old.md", "docs/new.md")
        dc.fixture_git(repo, "mv", "skills/plab-a/references/rules.md", "skills/plab-a/limits.md")
        dc.fixture_git(repo, "rm", "-q", "docs/gone.md")
        dc.fixture_git(repo, "commit", "-q", "-m", "four")
        found = {f["span"]: f for f in dc.analyse(repo, only=["docs/extra.md"])["findings"]}
        check("a renamed file carries a computed fix", found["docs/old.md"]["fix"] and "`docs/new.md`" in found["docs/old.md"]["fix"]["new"], found.get("docs/old.md"))
        check("a deleted file is false and carries no fix", found["docs/gone.md"]["status"] == "false" and not found["docs/gone.md"]["fix"], found.get("docs/gone.md"))
        own = [f for f in dc.analyse(repo, only=["skills/plab-a/SKILL.md"])["findings"] if f["span"] == "references/rules.md"]
        check("a skill's own file, gone with its folder, is false and names where it went",
              len(own) == 1 and own[0]["status"] == "false" and "the file was renamed to `skills/plab-a/limits.md`" in own[0]["proposal"].lower()
              and "The rules are in `limits.md`." in own[0]["fix"]["new"], own)
        write(repo / "docs/version.md", "# Version\n\nUse `plab-a` v1.0.0 for every run.\n\nIn v0.9 the skill `plab-a` v1.0.0 did not exist.\n")
        write(repo / "docs/reader.md", "# Reader\n\nSee [the guide](guide.md).\n")
        dc.fixture_git(repo, "add", "-A")
        dc.fixture_git(repo, "commit", "-q", "-m", "five")
        claims = [(f["line"], f["status"]) for f in dc.analyse(repo, only=["docs/version.md"])["findings"]]
        check("a stale version written with a v is false, and one tied to a release is clean", claims == [(3, "false")], claims)
        dc.fixture_git(repo, "tag", "v2.0.0")
        dc.fixture_git(repo, "mv", "docs/guide.md", "docs/handbook.md")
        dc.fixture_git(repo, "commit", "-q", "-m", "six")
        why = {d["file"]: d["why"] for d in dc.analyse(repo)["judge_scope"]["documents"]}
        check("the judge reads a document that cites a file renamed or deleted since the tag", why.get("docs/reader.md") == "cites docs/guide.md", why)
        want = "| **Skills** | 3: three auto-discoverable, 0 manual-only |"
        check("three wrong counts on one line share one corrected line", {found[s]["fix"]["new"] for s in ("9", "eight", "seven")} == {want},
              [found[s]["fix"] for s in found if found[s]["fix"]])

        # A file name without a folder.
        for name, text in {"words.txt": "one two three four five six seven eight\n", "gone.txt": "nine ten eleven twelve thirteen\n", "data/list.txt": "red green blue yellow orange\n"}.items():
            write(repo / name, text)
        write(repo / "docs/bare.md", "# Bare\n\nThe words are in `words.txt`.\n\nThe rest is in `gone.txt`.\n\nThe colours are in `list.txt`.\n\nEdit `words.txt`, and then read `words.txt` again.\n")
        write(repo / "skills/plab-a/references/bare.md", "# Bare\n\nThe words are in `words.txt`.\n")
        dc.fixture_git(repo, "add", "-A")
        dc.fixture_git(repo, "commit", "-q", "-m", "seven")
        dc.fixture_git(repo, "mv", "words.txt", "skip.txt")
        dc.fixture_git(repo, "mv", "data/list.txt", "data/colours.txt")
        dc.fixture_git(repo, "rm", "-q", "gone.txt")
        dc.fixture_git(repo, "commit", "-q", "-m", "eight")
        bare = {f["span"]: f for f in dc.analyse(repo, only=["docs/bare.md"])["findings"]}
        check("a file in the top folder that git records as renamed is false, with a computed fix",
              bare["words.txt"]["status"] == "false" and bare["words.txt"]["fix"] and "`skip.txt`" in bare["words.txt"]["fix"]["new"], bare.get("words.txt"))
        same = [f for f in dc.analyse(repo, only=["docs/bare.md"])["findings"] if f["line"] == 9]
        check("two mentions on one line are one finding, whose fix corrects both", len(same) == 1 and same[0]["fix"]["new"] == "Edit `skip.txt`, and then read `skip.txt` again.", same)
        check("a name without a folder stays unverified when the file was deleted, or was in a folder",
              {bare[n]["status"] for n in ("gone.txt", "list.txt")} == {"unverified"} and not bare["list.txt"]["fix"], bare)
        check("and on a skill's page, which may mean another project",
              [(f["span"], f["status"]) for f in dc.analyse(repo, only=["skills/plab-a/references/bare.md"])["findings"]] == [("words.txt", "unverified")])

        # Counts that stand for the present although a guard would pass them over.
        write(repo / "docs/counts.md", "# Counts\n\nA hand marks the nine skills that run only when you type their name, for example `/plab-a`.\n\n"
              "**Plugin:** 1.0 **Skills:** 9 (seven auto-discoverable, 8 explicit-invocation only) **As of:** 2026-01-01\n\n"
              "```\nskills/   # the nine skills, one folder each\n```\n\n"
              "For example, a page might say the nine skills that run only by name.\n\nAs of 2026-01-01 there were nine agent skills.\n")
        dc.fixture_git(repo, "add", "-A")
        dc.fixture_git(repo, "commit", "-q", "-m", "seven")
        stale = [(f["line"], f["span"]) for f in dc.analyse(repo, only=["docs/counts.md"])["findings"] if f["status"] == "false"]
        check("a count before an example, in a label or in a folder tree is still checked, and an example or a dated one is not",
              sorted(stale) == [(3, "nine"), (5, "8"), (5, "9"), (5, "seven"), (8, "nine")], stale)

        # Code blocks that never close. The first page has the shape of the real fault: every marker pairs up, so
        # counting markers finds nothing, and the section between the two blocks is hidden.
        hidden = "# Page\n\n```text\nsome output\n\n## A hidden section\n\n```bash\necho hi\n```\n\nText.\n\n```text\nhi\n```\n"
        pages = {
            "docs/hidden.md": hidden,
            "docs/open.md": "# Page\n\n```bash\necho hi\n```\n\n~~~text\nnever closed\n",
            "docs/longer.md": "# Page\n\n````markdown\n```bash\necho hi\n```\n````\n",
            "docs/tilde.md": "# Page\n\n~~~markdown\n```bash\necho hi\n```\n~~~\n",
            "docs/list.md": "# Page\n\n- ```bash\n  echo hi\n  ```\n\n1. Step.\n\n   ```text\n   hi\n   ```\n",
            "docs/diff.md": "# Page\n\n```diff\n+ ```bash\n- ```text\n```\n",
            "docs/inline.md": "# Page\n\n```one line```\n\n```text\n```not a marker``` here\n```\n",
            "docs/bare.md": "# Page\n\n```\n# a comment, not a heading\n```\n\n```\nmore\n`````\n",
            "docs/indented.md": "# Page\n\nText.\n\n    ```bash\n    shown as code\n\nMore text.\n",
            "docs/item-ends.md": "# Page\n\n- ```bash\n  echo hi\n\nText after the list.\n\n```text\nhi\n```\n",
            "docs/deep.md": "# Page\n\n10. Step.\n\n    ```bash\n    echo hi\n    ```\n\n    - More.\n\n      ```text\n      hi\n      ```\n",
            "docs/false-close.md": "# Page\n\n```text\nhi\n    ```\n\n## Hidden\n",
            "docs/in-item.md": "# Page\n\n1. ```text\n   hi\n\n   ```bash\n   echo hi\n   ```\n",
            "docs/draft.md": "---\nstatus: draft\n---\n\n" + hidden,
            "skills/plab-a/references/template.md": hidden,
        }
        for name, text in pages.items():
            write(repo / name, text)
        found = [f for f in dc.analyse(repo, only=list(pages))["findings"] if f["rule"] == "fence-unclosed"]
        blocks = {name: [(f["line"], f["status"], f["span"]) for f in found if f["file"] == name] for name in pages}
        check("a block that another block's opening marker lands in is false, at the line that opened it",
              blocks["docs/hidden.md"] == [(3, "false", "```text")], blocks["docs/hidden.md"])
        check("a block still open at the end of the page is false", blocks["docs/open.md"] == [(7, "false", "~~~text")], blocks["docs/open.md"])
        for name in ("docs/longer.md", "docs/tilde.md", "docs/list.md", "docs/diff.md", "docs/inline.md", "docs/bare.md", "docs/indented.md", "docs/item-ends.md", "docs/deep.md"):
            check("%s closes every block and is clean" % name, blocks[name] == [], blocks[name])
        check("a marker indented four spaces does not close a block", blocks["docs/false-close.md"] == [(3, "false", "```text")], blocks["docs/false-close.md"])
        check("a block that never closes inside one list item is false", blocks["docs/in-item.md"] == [(3, "false", "```text")], blocks["docs/in-item.md"])
        check("in a draft, and in a skill's own files, which agents read as raw text, it is unverified",
              [s for n in ("docs/draft.md", "skills/plab-a/references/template.md") for _, s, _ in blocks[n]] == ["unverified"] * 2, blocks)
        code, out = run("--repo", repo, "--json", "--files", "docs/hidden.md")
        write(tmp / "block.json", out)
        write(repo / "docs/hidden.md", "# Page\n\nA new line above.\n\n" + hidden)
        code, out = run("--repo", repo, "--baseline", tmp / "block.json", "--files", "docs/hidden.md", "--json")
        check("a known open block that moved down is not new", [f for f in json.loads(out)["findings"] if f["rule"] == "fence-unclosed"] == [], out[-600:])

        # The three skills that run the script, so that removing a call fails here.
        for caller in ("skills/plab-ship/SKILL.md", "skills/plab-wrap-session/SKILL.md", "skills/plab-audit/references/lenses/docs.md"):
            check("%s runs the documentation check" % caller, "lib/docs-check.py" in (HERE.parent / caller).read_text(encoding="utf-8"))

        # A mistake in the map is shown, because every finding rests on the map.
        (repo / "docs" / "internal").mkdir(parents=True, exist_ok=True)
        (repo / "docs" / "internal" / "docs-map.md").write_text("---\nhuman:\n  - docs/*\n---\n", encoding="utf-8")
        code, out = run("--repo", repo, "--report-only")
        check("a mistake in the documentation map is shown", "MAP PROBLEM  docs/internal/docs-map.md:3" in out, out[:300])
        code, out = run("--repo", repo, "--json")
        check("the facts carry it too", json.loads(out)["map"]["problems"][0]["line"] == 3, out[:300])
        (repo / "docs" / "internal" / "docs-map.md").unlink()

        # Broken inputs, and this repository.
        (tmp / "plain").mkdir()
        check("a folder that is not a repository is broken", run("--repo", tmp / "plain")[0] == 2)
        alone = tmp / "alone" / "docs-check.py"
        shutil.copytree(HERE / "examples", alone.parent / "examples")
        shutil.copy(SCRIPT, alone)
        code, out = run("--repo", repo, script=alone)
        check("a missing documentation map is broken and named", code == 2 and "docs-map.py" in out, (code, out))
        code, out = run("--repo", HERE.parent, "--report-only")
        check("this repository's run is not broken", code in (0, 1) and "SUMMARY:" in out, (code, out[-400:]))
    print("%d checks, %d failed" % (len(results), results.count(False)))
    return 1 if False in results else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        sys.exit(main())
    except Exception as exc:
        print("BROKEN: the test could not run: %s: %s" % (type(exc).__name__, exc))
        sys.exit(2)
