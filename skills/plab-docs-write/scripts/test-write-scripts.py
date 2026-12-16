#!/usr/bin/env python3
"""Tests for the docs-write scripts, against throwaway repositories.

  test-write-scripts.py

Exit 0 when every check passes, 1 when one fails, and 2 when the test itself could not run.
The last checks change one rule at a time in a copy of the plugin, and fail when the run
that the rule guards still looks right without it.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ENV = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid",
           GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="core.autocrlf", GIT_CONFIG_VALUE_0="false", PLAB_TEST_TOKEN="not-a-real-value")
W = "These words only fill the section so that it is long enough to count. " * 4
results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  (%s)" % (str(detail)[-700:],)))


def git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", env=ENV)
    if r.returncode:
        raise RuntimeError("git %s: %s" % (args[0], r.stderr))
    return r.stdout


def script(name, *args, plugin=ROOT):
    r = subprocess.run([sys.executable, str(plugin / "skills" / "plab-docs-write" / "scripts" / name), *map(str, args)], capture_output=True, text=True, encoding="utf-8", env=ENV)
    return r.returncode, r.stdout + r.stderr


def put(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text if isinstance(text, str) else json.dumps(text, indent=2), encoding="utf-8", newline="\n")
    return path


def state(repo):
    return git(repo, "rev-parse", "HEAD"), git(repo, "status", "--porcelain")


FILES = {
    "README.md": "# The demo\n\nA small tool that prints one word.\n\n## Quick start\n\n1. Open the folder that holds the tool.\n2. Run the tool with one flag.\n\n- [Settings](docs/settings.md)\n- [Notes](docs/notes.md)\n\n" + W + "\n",
    "AGENTS.md": "# Instructions\n\n## Commands\n\nRun `tool.py --go` to start the demo, and read the settings page before you change it.\n",
    "tool.py": "import os, sys\nif '--fail' in sys.argv:\n    sys.exit(3)\nif '--env' in sys.argv:\n    print(os.environ.get('PLAB_TEST_TOKEN', 'no token'))\nif '--where' in sys.argv:\n    print(os.getcwd())\nif '--make' in sys.argv:\n    open('made.txt', 'w').close()\nif '--go' in sys.argv:\n    print('ready to go')\nif '--long' in sys.argv:\n    print('\\n'.join('line %d' % n for n in range(100)))\n",
    "docs/settings.md": "# Settings\n\n## Options\n\n| Option | Meaning |\n|---|---|\n" + "| `--go` | starts the tool and prints one word |\n" * 4 + "\n" + W + "\n\n## Old name\n\n" + W + "\n",
    "docs/notes.md": "# Notes\n\nSee [the old name](settings.md#old-name) for one setting that people ask about.\n",
    ".gitignore": "_output/\n_local/\n",
}
HOWTO = """# How to %s

This page shows how to start the demo tool, for someone who has the folder.

## How to start it

1. Open the folder that holds the repository.
2. Run the tool:

   <!-- expect: ready -->
   ```bash
   python tool.py --go
   ```

3. Check that the word is there. Nothing else is printed, and no file in the folder changes.

## How to tell it worked

The tool prints one line, and the line holds the word. %s
"""


def make(tmp, name, files=None):
    repo = Path(tmp) / name
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    for path, text in {**FILES, **(files or {})}.items():
        put(repo / path, text)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "start")
    git(repo, "checkout", "-q", "-b", "docs/new")
    return repo


def page(path, kind="how-to", **more):
    return {"path": path, "kind": kind, "summary": "write %s" % path, "reader_sentence": "A reader can start the demo.", **more}


LINK = {"file": "README.md", "after": "- [Notes](docs/notes.md)", "line": "- [Start the demo](docs/start.md)"}


def started(tmp, repo, name, path="docs/start.md", kind="how-to", cell="human/use", plugin=ROOT):
    run = Path(tmp) / ("run-" + name)
    code, said = script("write-run.py", "start", "--repo", repo, "--run", run, "--cell", cell, "--kind", kind, "--path", path, plugin=plugin)
    if code:
        raise RuntimeError(said)
    return run


def whole(tmp, repo, name, pages, texts, plugin=ROOT, upto="commit"):
    """One run from start to commit. Returns the run folder and what each step said."""
    run = started(tmp, repo, name, pages[0]["path"], pages[0]["kind"], plugin=plugin)
    put(run / "pages.json", pages)
    said = {"pages": script("write-run.py", "pages", "--repo", repo, "--run", run, plugin=plugin)}
    for path, text in texts.items():
        put(repo / path, text)
    said["commands"] = script("run-commands.py", "--repo", repo, "--run", run, plugin=plugin)
    said["check"] = script("page-check.py", "--repo", repo, "--run", run, plugin=plugin)
    said["sweep"] = script("write-run.py", "sweep", "--repo", repo, "--run", run, plugin=plugin)
    if upto == "commit":
        said["commit"] = script("commit-pages.py", "--repo", repo, "--run", run, plugin=plugin)
    return run, said


def mutated(tmp, name, old, new):
    """A copy of the plugin's scripts with one line changed."""
    plugin = Path(tmp) / ("plugin-%d" % len(list(Path(tmp).glob("plugin-*"))))
    for folder in ("lib", "references", "skills/plab-docs-plan", "skills/plab-docs-write", "skills/plab-ship"):
        shutil.copytree(ROOT / folder, plugin / folder, ignore=shutil.ignore_patterns("__pycache__"))
    target = plugin / "skills" / "plab-docs-write" / "scripts" / name
    text = target.read_text(encoding="utf-8")
    if text.count(old) != 1:
        raise RuntimeError("the mutation no longer matches %s: %s" % (name, old))
    target.write_text(text.replace(old, new), encoding="utf-8", newline="\n")
    return plugin


def main(tmp):
    # ---- what a run may start on (AC-1, AC-9)
    repo = make(tmp, "start")
    before = state(repo)
    start = lambda *a, r=repo: script("write-run.py", "start", "--repo", r, "--run", Path(tmp) / "no-run", *a)
    explicit = ["--cell", "human/use", "--kind", "how-to", "--path", "docs/start.md"]
    for args, name in [([], "no-target"), (["--gap", "gap-01"], "gap-without-plan"), (["--plan", "x.md"], "plan-without-gap"), (["--cell", "human/use"], "partial-explicit-target"),
                       (["--plan", "x.md", "--gap", "gap-01", *explicit], "two-targets"), ([*explicit[:3], "essay", *explicit[4:]], "unknown-kind"), (["--cell", "human/now", *explicit[2:]], "unknown-cell"),
                       ([*explicit[:5], "../x.md"], "path-unsafe"), ([*explicit[:5], "CHANGELOG.md"], "path-unsafe"), ([*explicit[:5], "_local/x.md"], "path-unsafe"), ([*explicit[:5], "src/x.txt"], "path-unsafe"),
                       ([*explicit[:5], "docs/internal/release-plans/v1/spec.md"], "not-documentation"), ([*explicit[:5], "AGENTS.md"], "wrong-reader")]:
        code, said = start(*args)
        check("start refuses %s" % name, code == 1 and said.startswith("REFUSED %s:" % name), said)
    check("a refusal leaves nothing behind", state(repo) == before and not (Path(tmp) / "no-run").exists())
    git(repo, "checkout", "-q", "main")
    check("start refuses the default branch", "on-default-branch" in start(*explicit)[1])
    git(repo, "checkout", "-q", "--detach")
    check("start refuses a detached head", "detached-head" in start(*explicit)[1])
    git(repo, "checkout", "-q", "docs/new")

    # ---- a gap is read from its own plan, and checked against the repository (AC-1)
    def plan(name):
        facts = Path(tmp) / (name + ".json")
        for tool, args in (("derive-docs-facts.py", ["--repo", repo, "--out", facts]), ("build-plan.py", ["build", "--facts", facts, "--repo", repo, "--out", Path(tmp) / (name + ".md")])):
            r = subprocess.run([sys.executable, str(ROOT / "skills" / "plab-docs-plan" / "scripts" / tool), *map(str, args)], capture_output=True, text=True, encoding="utf-8", env=ENV)
            if r.returncode:
                raise RuntimeError(r.stdout + r.stderr)
        return Path(tmp) / (name + ".md")

    one = plan("one")
    rows = re.findall(r"^\| (gap-\d+) \| (\S+) \| (\S+) \| `([^`]+)` \|", one.read_text(encoding="utf-8"), re.M)
    gap = next(r for r in rows if r[3].startswith("docs/") and r[1].startswith("human"))
    two = put(Path(tmp) / "two.md", one.read_text(encoding="utf-8").replace("`%s`" % gap[3], "`docs/another.md`"))
    code, said = start("--plan", one, "--gap", gap[0])
    check("a gap gives its own plan's page", code == 0 and "`%s`" % gap[3] in said and gap[0] in said, said)
    code, said = start("--plan", two, "--gap", gap[0])
    check("the same id in another plan is another page, and one the repository does not need", code == 1 and "evidence-no-longer-holds" in said, said)
    check("an id that the plan does not hold is refused", "gap-not-in-plan" in start("--plan", one, "--gap", "gap-99")[1])
    asked = put(Path(tmp) / "asked.md", one.read_text(encoding="utf-8").replace("## Ranking Rule", "| gap-77 | human/understand | how-to | `docs/notes.md` | human | question rq-02 `Where?` failed: answered wrongly | 4 |\n\n## Ranking Rule", 1).replace("|\n\n| gap-77", "|\n| gap-77"))
    code, said = start("--plan", asked, "--gap", "gap-77")
    check("a question gap holds while the page it read is unchanged", code == 0 and "expand" in said, said)
    put(repo / "docs/notes.md", FILES["docs/notes.md"] + "\nOne more line.\n")
    check("and not after the page has changed", "evidence-no-longer-holds" in start("--plan", asked, "--gap", "gap-77")[1])
    git(repo, "checkout", "-q", "--", "docs/notes.md")
    other = put(Path(tmp) / "other.md", re.sub(r"^repo: .*$", "repo: elsewhere", one.read_text(encoding="utf-8"), flags=re.M))
    check("a plan of another repository is refused", "plan-of-another-repository" in start("--plan", other, "--gap", gap[0])[1])
    check("a plan that cannot be read is broken, not refused", start("--plan", Path(tmp) / "none.md", "--gap", "gap-01")[0] == 2)
    check("a run folder inside the repository is refused", "run-folder-inside" in script("write-run.py", "start", "--repo", repo, "--run", repo / "_output" / "x", *explicit)[1])
    shutil.rmtree(repo / "_output")

    # ---- the page list (AC-2, AC-3, AC-7)
    run = started(tmp, repo, "list")

    def pages(value):
        put(run / "pages.json", value)
        return script("write-run.py", "pages", "--repo", repo, "--run", run)

    good = page("docs/start.md", link=LINK)
    for value, name in [([good] + [page("docs/p%d.md" % n, split_from="docs/start.md") for n in range(5)], "too-many-pages"), ([good, good], "page-listed-twice"), ([page("docs/other.md", link=LINK)], "target-not-listed"),
                        ([dict(good, summary="")], "missing-field"), ([dict(good, reader_sentence="")], "missing-field"), ([dict(good, kind="reference")], "kind-changes"), ([page("docs/start.md")], "no-link"),
                        ([good, page("docs/settings.md", split_from="docs/start.md")], "kind-changes"), ([good, page("docs/b.md")], "split-from"), ([good, page("docs/b.md", split_from="docs/gone.md")], "split-from"),
                        ([dict(good, link=dict(LINK, after="- nothing"))], "link"), ([dict(good, link=dict(LINK, line="- no link here"))], "link"), ([dict(good, link=dict(LINK, file="docs/notes.md", after="# Notes"))], "link"),
                        ([good, page("docs/internal/b.md", split_from="docs/start.md")], "wrong-reader")]:
        code, said = pages(value)
        check("the list is refused: %s" % name, code == 1 and said.startswith("REFUSED %s:" % name), said)
    check("a list that is too long proposes a split by kind", "how-to (docs/start.md" in pages([good] + [page("docs/p%d.md" % n, "reference", split_from="docs/start.md") for n in range(5)])[1])
    check("five pages are accepted", pages([good] + [page("docs/p%d.md" % n, split_from="docs/start.md") for n in range(4)])[0] == 0)
    check("a page that has a link already needs none", "linked from `README.md`" in pages([good, page("docs/settings.md", "reference", split_from="docs/start.md")])[1])
    front = started(tmp, repo, "front", "README.md")
    put(front / "pages.json", [page("README.md")])
    code, said = script("write-run.py", "pages", "--repo", repo, "--run", front)
    check("the repository's own README is where a reader starts, so it needs no link", code == 0 and "where a reader starts" in said, said)
    check("a page in docs/internal/ needs no sentence for readers", "missing-field" not in pages([{"path": "docs/internal/a.md", "kind": "explanation", "summary": "x"}])[1])
    put(repo / "docs/notes.md", FILES["docs/notes.md"] + "\nMine.\n")
    check("a page with someone's uncommitted work is refused", "page-has-changes" in pages([good, page("docs/notes.md", split_from="docs/start.md")])[1])
    git(repo, "checkout", "-q", "--", "docs/notes.md")
    check("nothing was written by any of these", state(repo) == before)

    # ---- commands (AC-5)
    repo = make(tmp, "commands")
    run = started(tmp, repo, "commands")
    put(run / "pages.json", [page("docs/start.md", link=LINK)])
    script("write-run.py", "pages", "--repo", repo, "--run", run)

    def ran(body):
        put(repo / "docs/start.md", "# How to start\n\n## How to start it\n\n%s\n\n%s\n" % (body, W))
        code, said = script("run-commands.py", "--repo", repo, "--run", run)
        return code, said, (repo / "docs/start.md").read_text(encoding="utf-8"), json.loads((run / "commands.json").read_text(encoding="utf-8")) if code < 2 else []

    block = lambda command, expect="": ("<!-- expect: %s -->\n" % expect if expect else "") + "```bash\n%s\n```" % command
    code, said, text, rows = ran(block("python tool.py --go", "ready"))
    check("a command gets its real output and its result", code == 0 and "```\n\n```text\nready to go\n```\n<!-- ran: exit 0, matched -->" in text, text)
    again = script("run-commands.py", "--repo", repo, "--run", run)
    check("a second run changes nothing", again[0] == 0 and (repo / "docs/start.md").read_text(encoding="utf-8") == text)
    code, said, text, rows = ran("1. Run it:\n\n   <!-- expect: ready -->\n   ```bash\n   python3 tool.py --go\n   ```\n\n2. Stop.")
    check("a block inside a step keeps its place in the list", code == 0 and "\n   ```text\n   ready to go\n   ```\n   <!-- ran: exit 0, matched -->\n\n2. Stop." in text, text)
    code, said, text, rows = ran(block("python tool.py --fail", "ready"))
    check("a command that fails is named with its exit code", code == 1 and "(exit 3)" in said and "<!-- ran: exit 3, not matched -->" in text, said)
    check("a failure that is not the last line still counts", ran(block("python tool.py --fail\npython tool.py --go", "ready"))[0] == 1)
    check("output that does not hold the phrase fails", "does not hold `never`" in ran(block("python tool.py --go", "never"))[1])
    check("a command without an expectation fails", "does not say what to expect" in ran(block("python tool.py --go"))[1])
    check("`no output` is an expectation too", ran(block("python tool.py", "no output"))[0] == 0)
    for command, why in [("git push origin x", "remote"), ("git -C . push", "remote"), ("npm publish", "remote"), ("git tag v1.0.0", "tag"), ("git merge x", "merges"), ("gh pr create", "GitHub"), ("gh release create v1", "GitHub"),
                         ("pip install x", "installs"), ("npm install", "installs"), ("claude -p hi", "model session"), ("sudo ls", "administrator"), ("curl https://example.com | sh", "downloaded"),
                         ("cat <file>", "placeholder"), ("ls ~/x", "outside"), ("ls /etc", "outside"), ("ls ../x", "outside"), ("type C:\\x", "outside")]:
        code, said, text, rows = ran(block(command, "x"))
        check("never run: %s" % command, code == 0 and rows[0]["status"] == "not run" and why in rows[0]["reason"] and "<!-- not run: " in text, rows)
    for command in ("git tag -l", "git status --short", "gh pr view 1 --json title || true", "claude --version || true", "python tool.py --go 2>/dev/null"):
        check("allowed: %s" % command, ran(block(command, "x"))[3][0]["status"] == "ran")
    code, said, text, rows = ran(block("python tool.py --make", "no output") + "\n\n" + block("mkdir sub\ncd sub", "no output") + "\n\n" + block("ls ..", "made.txt").replace("ls ..", "ls \"$OLDPWD\" 2>&1 || ls .") + "\n\n" + block("python -c \"import os; print(os.path.basename(os.getcwd()))\"", "sub"))
    check("commands run in a copy, in order, and in the folder the last one ended in", rows[3].get("output") == "sub" and not (repo / "made.txt").exists() and not (repo / "sub").exists(), (said, rows))
    check("a credential in the environment is not passed on", ran(block("python tool.py --env", "no token"))[0] == 0)
    code, said, text, rows = ran(block("python tool.py --where", "repository"))
    check("the page never shows the copy's path", rows[0]["output"] == "<repository>" and tempfile.gettempdir().lower() not in text.lower(), rows)
    code, said, text, rows = ran(block("python tool.py --long", "line 50"))
    check("long output is cut, and keeps the line that matters", code == 0 and len(rows[0]["output"].split("\n")) < 25 and "line 50" in rows[0]["output"].split("\n") and "[...]" in rows[0]["output"], rows)
    code, said, text, rows = ran(block("git remote -v", "no output"))
    check("the copy has no remote to push to", code == 0, (said, rows))
    code, said, text, rows = ran("```bash\npython tool.py --go\n```\n<!-- not run: it would open a window -->")
    check("a reason the writer gave is kept", code == 0 and rows[0]["reason"] == "it would open a window", rows)
    put(repo / "docs/start.md", "# How to start\n\n## How to start it\n\n```console\n$ python tool.py\n```\n\n```\ngit status\n```\n\n" + W)
    script("run-commands.py", "--repo", repo, "--run", run)
    code, said = script("page-check.py", "--repo", repo, "--run", run)
    check("a command that nothing can run is a finding", code == 1 and said.count("belongs in a `bash` block") == 2, said)

    # ---- commits, links and the screen (AC-2, AC-7, AC-9)
    three = [page("docs/start.md", link=LINK), page("docs/second.md", split_from="docs/start.md", no_link="x"), page("docs/third.md", split_from="docs/start.md")]
    texts = {"docs/start.md": HOWTO % ("start it", "More is in [the second page](second.md) and [the third](third.md)."), "docs/second.md": HOWTO % ("do the second thing", ""), "docs/third.md": HOWTO % ("do the third thing", "")}
    mail = "Write to ann" + "@" + "gmail.com."
    repo = make(tmp, "clean")
    run, said = whole(tmp, repo, "clean", three, texts)
    check("a clean run passes every step", [said[s][0] for s in ("pages", "commands", "check", "sweep", "commit")] == [0] * 5, said)
    log = git(repo, "log", "--format=%s", "main..HEAD").splitlines()
    check("each page is one commit", log == ["docs(third): write docs/third.md", "docs(second): write docs/second.md", "docs(start): write docs/start.md"], log)
    check("the link goes in with its page, after the line that was named", git(repo, "show", "--name-only", "--format=", "HEAD~2").split() == ["README.md", "docs/start.md"] and LINK["after"] + "\n" + LINK["line"] + "\n" in (repo / "README.md").read_text(encoding="utf-8"))
    check("nothing is left over", git(repo, "status", "--porcelain") == "")

    repo = make(tmp, "held")
    alone = dict(texts, **{"docs/start.md": HOWTO % ("start it", "More is in [the third page](third.md)."), "docs/second.md": HOWTO % ("do the second thing", mail)})
    listed = [three[0], dict(page("docs/second.md", split_from="docs/start.md")), three[2]]
    run, said = whole(tmp, repo, "held", listed, alone)
    check("a page split off and not linked stops the commit", said["commit"][0] == 1 and "K3-split-linked" in said["commit"][1] and git(repo, "log", "--format=%s", "main..HEAD") == "", said["commit"])
    put(repo / "docs/third.md", HOWTO % ("do the third thing", mail))
    put(repo / "docs/second.md", HOWTO % ("do the second thing", ""))
    put(repo / "docs/start.md", HOWTO % ("start it", "More is in [the second page](second.md) and [the third](third.md)."))
    script("run-commands.py", "--repo", repo, "--run", run)
    code, said = script("commit-pages.py", "--repo", repo, "--run", run)
    check("a page with an address is held, and so is the page that links to it", code == 1 and "HELD       docs/third.md  email: docs/third.md:" in said and "HELD       docs/start.md  links to `docs/third.md`" in said and "COMMITTED  docs/second.md" in said, said)
    check("the address is never printed", "ann" not in said.replace("planted", ""), said)
    check("a held page's link is not in the folder", LINK["line"] not in (repo / "README.md").read_text(encoding="utf-8") and git(repo, "status", "--porcelain").split() == ["??", "docs/start.md", "??", "docs/third.md"], git(repo, "status", "--porcelain"))
    put(repo / "docs/start.md", HOWTO % ("start it", "More is in [the second page](second.md)."))
    script("run-commands.py", "--repo", repo, "--run", run)
    put(run / "pages.json", [p for p in json.loads((run / "pages.json").read_text(encoding="utf-8")) if p["path"] != "docs/third.md"])
    first = script("commit-pages.py", "--repo", repo, "--run", run)
    put(repo / "docs/start.md", (repo / "docs/start.md").read_text(encoding="utf-8").replace("More is in", "There is more in"))
    second = script("commit-pages.py", "--repo", repo, "--run", run)
    check("a page corrected after its commit is committed again, and its link stays single", first[0] == second[0] == 0 and (repo / "README.md").read_text(encoding="utf-8").count(LINK["line"]) == 1 and git(repo, "log", "--format=%s").count("docs(start)") == 2, (first, second, git(repo, "log", "--format=%s")))
    git(repo, "checkout", "-q", "-b", "other")
    check("a run never commits on another branch than its own", "REFUSED" in script("commit-pages.py", "--repo", repo, "--run", run)[1])
    source = "".join((HERE / n).read_text(encoding="utf-8") for n in ("commit-pages.py", "write-run.py", "pagelib.py"))
    calls = set(re.findall(r'git\((?:args\.)?\w+, (?:"-c", "[^"]*", )?"([a-z-]+)"', source)) | set(re.findall(r'\["git", (?:"-C", str\(\w+\), )?"([a-z-]+)"', source))
    check("the scripts call no git command that pushes, merges or tags", len(calls) > 8 and not calls & {"push", "merge", "tag", "rebase", "reset", "stash"} and not re.search(r'\["gh"', source), sorted(calls))

    # ---- the sweep (AC-11)
    repo = make(tmp, "sweep")
    expand = [page("docs/settings.md", "reference")]
    run, said = whole(tmp, repo, "sweep", expand, {"docs/settings.md": FILES["docs/settings.md"].replace("## Old name", "## New name")}, upto="sweep")
    check("a renamed heading names the page and line that still link to it", said["sweep"][0] == 0 and "REPORT   docs/notes.md:3  links to `docs/settings.md#old-name`" in said["sweep"][1], said)
    check("and that page is not touched", git(repo, "status", "--porcelain").split() == ["M", "docs/settings.md"])
    check("the kind of an expanded page is the kind it had", "kind-changes" in (put(run / "pages.json", [page("docs/settings.md", "how-to")]), script("write-run.py", "pages", "--repo", repo, "--run", run))[1][1])
    repo = make(tmp, "index", {"docs/stale.md": "# Stale\n\nRead [a page](never-there.md) that was never here.\n"})
    elsewhere = [page("docs/start.md", link=dict(LINK, file="AGENTS.md", after="## Commands", line="See [how to start](docs/start.md)."))]
    run, said = whole(tmp, repo, "index", elsewhere, {"docs/start.md": texts["docs/second.md"]}, upto="sweep")
    check("an index that lists the neighbours and not the new page is reported", "README.md:1  links to 2 pages beside `docs/start.md`" in said["sweep"][1], said["sweep"])
    check("a fault that was there before is not this run's", "stale.md" not in said["sweep"][1], said["sweep"])

    # ---- the cold reader and the report (AC-8, AC-12)
    repo = make(tmp, "report")
    run, said = whole(tmp, repo, "report", [three[0]], {"docs/start.md": texts["docs/second.md"]})
    code, words = script("write-run.py", "reader", "--repo", repo, "--run", run)
    prompt = (run / "cold-reader.txt").read_text(encoding="utf-8")
    check("the cold reader gets the five questions, one page and a throwaway folder", code == 0 and len(re.findall(r"^\d\. ", prompt, re.M)) == 5 and prompt.count("docs/start.md") == 1 and (run / "reader-1" / "docs" / "start.md").is_file() and "sonnet" in words, prompt)
    report = lambda *a: script("write-run.py", "report", "--repo", repo, "--run", run, "--out-dir", repo / "_output" / "w", "--byline", "The Demo", "--date", "2026-12-15", *a)
    check("no report without the cold reader or a reason", "cold-reader-missing" in report()[1])
    put(run / "cold-reader.json", [{"page": "start.md", "where": "question 5", "problem": "It does not say what to do on failure."}])
    check("a gap that nobody settled stops the report", "cold-reader-open" in report()[1])
    put(run / "cold-reader.json", [{"page": "start.md", "where": "question 5", "problem": "It does not say what to do on failure.", "reason": "The tool cannot fail yet."}])
    code, words = report()
    record = (repo / "_output" / "w" / "2026-12-15_the-demo.md").read_text(encoding="utf-8") if not code else ""
    check("the report names the commit, the command, the open gap and the draft line", all(x in record for x in ("1 of 1 page is committed on `docs/new`", "`python tool.py --go` | ran, exit 0", "stays: The tool cannot fail yet.", "### Added\n\n- **Write docs/start.md.** A reader can start the demo.")), (words, record))
    check("a second report gets a name of its own", "2026-12-15_the-demo-2.md" in report()[1])
    put(repo / "CHANGELOG.md", "# Changelog\n")
    check("a file that is not the run's to change stops the report", "stray-files" in report()[1] and "CHANGELOG.md" in report()[1])
    sys.path.insert(0, str(HERE))
    import importlib
    wr = importlib.import_module("write-run")
    cells = {c: wr.cold_read({"cell": c}) for c in wr.lib.CELLS}
    check("only pages for people who discover or use something get a cold reader", [c for c, yes in cells.items() if yes] == ["human/discover", "human/use"] and wr.cold_read({"cell": "human/trust", "cold_read": True}))
    lines = wr.changelog([dict(page("docs/a.md"), change="new"), dict(page("docs/b.md"), change="expand"), dict(page("docs/c.md", corrects=True), change="expand"), dict(page("docs/internal/e.md"), change="new")])
    check("the changelog lines are Added, Changed and Fixed, and nothing for maintainers", [x for x in lines if x.startswith(("###", "- "))] == ["### Added", "- **Write docs/a.md.** A reader can start the demo.", "### Changed", "- **Write docs/b.md.** A reader can start the demo.", "### Fixed", "- **Write docs/c.md.** A reader can start the demo."], lines)
    short = put(Path(tmp) / "standard.md", wr.lib.read(wr.STANDARD).replace("> 3. ", "> "))
    try:
        wr.reader_text(short)
        check("a standard without question 3 is broken", False)
    except wr.lib.Broken as exc:
        check("a standard without question 3 is broken", "1, 2, 4, 5" in str(exc), exc)

    # ---- each rule that guards a run, removed in turn
    def broken(name, old, new, pages, texts, good):
        plugin, repo = mutated(tmp, name, old, new), make(tmp, "mutation-%d" % len(results))
        run, said = whole(tmp, repo, "mutation-%d" % len(results), pages, texts, plugin=plugin)
        return good(repo, said)

    private = {"docs/start.md": HOWTO % ("start it", mail)}
    check("canary: without the screen, a page with an address is committed",
          broken("commit-pages.py", "    held = {path: why for path, t in with_link.items() for why in [screen(repo, t)] if why}", "    held = {}", [three[0]], private, lambda r, s: "docs(start)" in git(r, "log", "--format=%s")))
    check("canary: without the rule for links, a page with a broken link is committed",
          broken("commit-pages.py", "        if not more:\n            break", "        break", [three[0], page("docs/second.md", split_from="docs/start.md")],
                 {"docs/start.md": HOWTO % ("start it", "See [more](second.md)."), "docs/second.md": HOWTO % ("do more", mail)}, lambda r, s: "docs(start)" in git(r, "log", "--format=%s")))
    six = [three[0]] + [page("docs/p%d.md" % n, split_from="docs/start.md") for n in range(5)]
    check("canary: with a limit of six, six pages are accepted", broken("pagelib.py", "MAX_PAGES = 5", "MAX_PAGES = 6", six, {"docs/start.md": "# x\n"} | {p["path"]: "# x\n" for p in six}, lambda r, s: s["pages"][0] == 0))
    check("canary: without the list of commands that never run, git push runs",
          broken("pagelib.py", "    for reason, pattern in NEVER_RUN:", "    for reason, pattern in ():", [three[0]], {"docs/start.md": texts["docs/second.md"].replace("python tool.py --go", "git push origin docs/new")}, lambda r, s: "FAILED" in s["commands"][1]))

    failed = results.count(False)
    print("%d checks, %d failed" % (len(results), failed))
    return 1 if failed else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            sys.exit(main(folder))
    except (OSError, RuntimeError, KeyError, StopIteration, subprocess.SubprocessError) as exc:
        print("BROKEN: %s: %s" % (type(exc).__name__, exc))
        sys.exit(2)
