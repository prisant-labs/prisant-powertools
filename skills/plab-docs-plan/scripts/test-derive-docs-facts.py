#!/usr/bin/env python3
"""Tests for derive-docs-facts.py, against throwaway git repositories.

Exit 0 when every check passes, 1 when one fails, and 2 when the test itself could not run.

Each check under "a probe is not fooled" is a page that once passed a probe without doing
the cell's job, or could. Two mutations prove that real content is required: the script's
source is changed, and the check that covers the rule must then fail.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "derive-docs-facts.py"
ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0", LC_ALL="C")
ENV.pop("PLAB_DOCS_FACTS_LOG", None)
results = []

W = "These words only fill the section so that it is long enough to count. " * 4
SKILL = "---\nname: %s\ndescription: Does one clear thing for a person who asks for it by its own name.\n---\n\n# %s\n\n" + W


def check(name, ok, detail=""):
    results.append(bool(ok))
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  (%s)" % (str(detail)[:500],)))


def git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "core.autocrlf=false", *args],
                       capture_output=True, text=True, encoding="utf-8", env=ENV)
    if r.returncode:
        raise RuntimeError("git %s: %s" % (args[0], r.stderr))
    return r.stdout


def make(tmp, name, files):
    repo = Path(tmp) / name
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    for path, text in files.items():
        (repo / path).parent.mkdir(parents=True, exist_ok=True)
        (repo / path).write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "--allow-empty", "-m", "start")
    return repo


def run(repo, *args, env=None, script=SCRIPT):
    r = subprocess.run([sys.executable, str(script), "--repo", str(repo), *map(str, args)], capture_output=True, text=True, encoding="utf-8", env=env or ENV)
    return r.returncode, r.stdout + r.stderr


def facts(repo, *args, **kw):
    code, said = run(repo, "--json", *args, **kw)
    if code:
        raise RuntimeError(said)
    return json.loads(said)


def cell(f, name):
    return next(c for c in f["cells"] if c["cell"] == name)


def passed(f, name, probe):
    return probe not in [m["probe"] for m in cell(f, name)["missing"]]


def state_of(repo):
    files = sorted(p for p in repo.rglob("*") if p.is_file() and ".git" not in p.relative_to(repo).parts)
    return git(repo, "status", "--porcelain"), [(p.relative_to(repo).as_posix(), hashlib.sha256(p.read_bytes()).hexdigest()) for p in files]


def mutated(tmp, old, new):
    """The script with one rule changed, in a folder from which it still finds lib/."""
    text = SCRIPT.read_text(encoding="utf-8")
    if text.count(old) != 1:
        raise RuntimeError("the mutation no longer matches the script: %s" % old)
    root = next(p for p in HERE.parents if (p / "lib" / "docs-map.py").is_file())
    base = Path(tmp) / ("plugin-%s" % hashlib.sha256(new.encode()).hexdigest()[:8])
    for path in list((root / "lib").glob("docs-*.*")):
        (base / "lib").mkdir(parents=True, exist_ok=True)
        (base / "lib" / path.name).write_bytes(path.read_bytes())
    (base / "x" / "scripts").mkdir(parents=True)
    (base / "x" / "references").mkdir()
    for path in (HERE.parent / "references").glob("*.json"):
        (base / "x" / "references" / path.name).write_bytes(path.read_bytes())
    (base / "x" / "scripts" / SCRIPT.name).write_text(text.replace(old, new), encoding="utf-8")
    return base / "x" / "scripts" / SCRIPT.name


def main(tmp):
    # AC-2: a cell is graded by what a page says, never by the fact that it exists.
    empty = make(tmp, "empty", {"docs/guide.md": "", "notes.txt": "x"})
    f = facts(empty)
    check("an empty file leaves its cell absent", cell(f, "human/use")["state"] == "absent", cell(f, "human/use"))
    check("there are twelve cells", len({c["cell"] for c in f["cells"]}) == 12)
    check("an empty file is listed with its reason", any(r["path"] == "docs/guide.md" and r["unclassified_reason"] == "file has no text content" for r in f["inventory"]), f["inventory"])
    bare = make(tmp, "bare", {"docs/guide.md": "# Guide\n\n## Quick start\n\n```\n```\n"})
    check("headings with nothing under them leave the cell absent", cell(facts(bare), "human/use")["state"] == "absent")
    full = make(tmp, "full", {"docs/guide.md": "# Guide\n\n## Quick start\n\n" + W + "\n\n```bash\nrun it\n```\n"})
    got = cell(facts(full), "human/use")
    check("real content makes the cell present, and names its evidence", got["state"] == "present" and got["files"][0]["path"] == "docs/guide.md" and "Quick start" in got["files"][0]["evidence"], got)
    half = make(tmp, "half", {"docs/guide.md": "# Guide\n\n## Quick start\n\n" + W})
    got = cell(facts(half), "human/use")
    check("one of two needs makes the cell partial, and names the other", got["state"] == "partial" and [m["probe"] for m in got["missing"]] == ["example"], got)
    for n, (heading, fits) in enumerate([("What the checks do not prove", True), ("What is not covered", True), ("Known limits", True), ("What the checks prove", False), ("What the tests cover", False)]):
        repo = make(tmp, "limits%d" % n, {"AGENTS.md": "# A\n\n## %s\n\n%s" % (heading, W)})
        check("a section named `%s` %s what remains unproved" % (heading, "says" if fits else "does not say"), passed(facts(repo), "agentic/trust", "unverified") == fits)

    # AC-3: a folder is a page only when it holds one.
    names = ["s%02d" % n for n in range(15)]
    files = {"skills/%s/SKILL.md" % n: SKILL % (n, n) for n in names}
    files.update({"docs/skills/%s/README.md" % n: "# %s\n\n%s" % (n, W) for n in names[:13]})
    files["docs/skills/s13/README.md"] = ""
    many = make(tmp, "many", files)
    f = facts(many)
    check("15 surfaces, 13 pages, two named", (f["surfaces"]["count"], f["surfaces"]["pages"]) == (15, 13) and [m["name"] for m in f["surfaces"]["missing"]] == ["s13", "s14"], f["surfaces"])
    check("a surface with no page is a gap of the highest script rank", [g["evidence_rank"] for g in f["gap_candidates"] if g["proposed_path"].startswith("docs/skills/")] == [3, 3])

    # AC-4: a mixed page names its headings, and clean pages are counted.
    mixed = make(tmp, "mixed", {"docs/a.md": "# A\n\n## Quick start\n\n1. Open the page now.\n2. Run the tool.\n3. Save the file.\n4. Check the result.\n\n" + W + "\n\n## Flags\n\n| Flag | Use |\n|---|---|\n" + "| `--x` | one of the things it does |\n" * 4 + "\n" + W,
                                "docs/b.md": "# B\n\n## Options\n\n" + W})
    f = facts(mixed)
    check("a mixed page is named with the headings of each kind", [p["path"] for p in f["mixed"]["pages"]] == ["docs/a.md"]
          and {k["kind"]: k["headings"] for k in f["mixed"]["pages"][0]["kinds_found"]} == {"how-to": ["Quick start"], "reference": ["Flags"]}, f["mixed"])
    check("a clean page is counted", f["mixed"]["clean"] == 1, f["mixed"])

    # AC-7: no map means a proposed one, and nothing is written.
    check("without a map, one is proposed", f["map"]["source"] == "detected" and f["map"]["proposed_text"].startswith("---\nhuman: ") and "\nnot-docs: " in f["map"]["proposed_text"], f["map"])
    check("the proposed map is not written", not (mixed / ".claude").exists() and not (mixed / "docs" / "internal").exists())
    map_gap = [g for g in f["gap_candidates"] if g["cell"] == "technical/discover" and "documentation map" in g["evidence"]]
    check("the gap names the same place as the map reader", [g["proposed_path"] for g in map_gap] == ["docs/internal/docs-map.md"] == [f["map"]["file"]], map_gap)
    own = make(tmp, "own", {"docs/a.md": "# A\n\n" + W, "docs/internal/docs-map.md": f["map"]["proposed_text"]})
    f = facts(own)
    check("the cell names the map that was read", "docs/internal/docs-map.md" in json.dumps(cell(f, "technical/discover")["files"]), cell(f, "technical/discover"))
    check("the proposed text is a map that the tools can read", f["map"]["source"] == "settings" and f["map"]["proposed_text"] is None and len(f["inventory"]) == 1, f["map"])

    # A map that is there and cannot be used is a map to correct, never one to replace.
    broken = facts(make(tmp, "brokenmap", {"docs/a.md": "# A\n\n" + W, "docs/internal/docs-map.md": "---\nHuman: docs/*\n---\n"}))
    why = [g["evidence"] for g in broken["gap_candidates"] if g["proposed_path"] == "docs/internal/docs-map.md"]
    check("a map with a mistake is named with its problem", broken["map"]["exists"] and any("`Human`" in p["what"] for p in broken["map"]["problems"]), broken["map"])
    check("its gap says the file is there", len(why) == 1 and "is there" in why[0], why)
    code, said = run(Path(tmp) / "brokenmap")
    check("the summary prints the problem", "PROBLEM  docs/internal/docs-map.md:2" in said, said)

    # AC-8: version numbers and stale claims belong to other tools.
    base = {"README.md": "# A\n\n## Quick start\n\n" + W, "library.json": '{"version": "1.0.0"}'}
    clean = facts(make(tmp, "clean", base))
    drift = facts(make(tmp, "drift", dict(base, **{"library.json": '{"version": "2.0.0"}'})))
    check("a version that disagrees changes nothing", all(clean[k] == drift[k] for k in ("cells", "inventory", "gap_candidates")))

    # AC-10: the reader need.
    log = make(tmp, "log", {"CHANGELOG.md": "# Changelog\n\n## [1.2.0] - 2026-01-01\n\n" + W})
    check("a change record with a version meets the need", facts(log)["reader_needs"][0] | {} == facts(log)["reader_needs"][0] and facts(log)["reader_needs"][0]["state"] == "met")
    vague = facts(make(tmp, "vague", {"CHANGELOG.md": "# Changelog\n\n## Lately\n\n" + W}))
    check("a change record that names no version does not, and is a gap", vague["reader_needs"][0]["state"] == "unmet" and any(g["proposed_path"] == "CHANGELOG.md" for g in vague["gap_candidates"]), vague["reader_needs"])

    # A probe is not fooled. Each page here has the right word and does not do the job.
    fooled = {
        ("technical/discover", "overview"): ("docs/internal/decisions/README.md", "# Architecture Decision Records\n\n" + W, "docs/internal/architecture.md", "# Architecture overview\n\n" + W),
        ("technical/use", "commands"): ("docs/internal/plans.md", "# Release Plan Index\n\n" + W + "\n\n## Run it before a release\n\n" + W, "docs/internal/work.md", "# Work\n\n## Build and test\n\n" + W),
        ("technical/trust", "undo"): ("docs/internal/plan-template.md", "# Plan\n\n## Rollback\n\n" + W, "docs/internal/releasing.md", "# Releasing\n\n## Roll back a release\n\n" + W),
        ("human/trust", "expected"): ("docs/tool.md", "# Tool\n\n## Example 3: Upgrade Minimal to Public\n\n" + W, "docs/tool.md", "# Tool\n\n## Check that it worked\n\n" + W),
        ("agentic/use", "commands"): ("skills/a/references/x.md", "# X\n\n## What the flag runs\n\n" + W, "AGENTS.md", "# A\n\n## Build and validate\n\n" + W),
        ("agentic/use", "harnesses"): ("skills/a/references/x.md", "# X\n\nClaude Code and Codex. " + W, "AGENTS.md", "# A\n\nClaude Code and Codex. " + W),
        ("agentic/understand", "rules"): ("skills/a/references/x.md", "# X\n\n## Two rules about a ladder\n\n" + W, "AGENTS.md", "# A\n\n## Conventions\n\n" + W),
    }
    skill = {"skills/a/SKILL.md": SKILL % ("a", "a")}
    for n, ((name, probe), (bad_path, bad, good_path, good)) in enumerate(fooled.items()):
        check("%s: %s is not fooled by %s" % (name, probe, bad.splitlines()[2 if "## " in bad else 0][:50]), not passed(facts(make(tmp, "bad%d" % n, dict(skill, **{bad_path: bad}))), name, probe))
        check("%s: %s accepts the real page" % (name, probe), passed(facts(make(tmp, "good%d" % n, dict(skill, **{good_path: good}))), name, probe))

    none = facts(make(tmp, "noskills", {"AGENTS.md": "# A\n\n" + W}))
    check("a repository with no skills says the description probe does not apply", passed(none, "agentic/discover", "descriptions") and "not-applicable" in cell(none, "agentic/discover")["notes"][0]["note"], cell(none, "agentic/discover"))
    check("only a plugin is asked how it works in both harnesses", passed(none, "agentic/use", "harnesses") and not passed(facts(many), "agentic/use", "harnesses"), cell(none, "agentic/use"))
    plain = facts(make(tmp, "plain", {"README.md": "# A\n\n" + W}))
    check("a probe that does not apply earns nothing", [cell(plain, "agentic/" + d)["state"] for d in ("discover", "use")] == ["absent", "absent"], cell(plain, "agentic/discover"))
    check("every cell that is not absent names a file", all(c["files"] for f in (plain, none, facts(many)) for c in f["cells"] if c["state"] != "absent"))
    short = facts(make(tmp, "short", {"skills/a/SKILL.md": "---\nname: a\ndescription: Too short.\n---\n\n# A\n\n" + W}))
    check("a skill with a two-word description fails it", not passed(short, "agentic/discover", "descriptions"))

    # What is read, and what is left alone.
    (full / "docs" / "new.md").write_text("# New\n\n" + W, encoding="utf-8")
    before = state_of(full)
    log_file = Path(tmp) / "calls.log"
    f = facts(full, env=dict(ENV, PLAB_DOCS_FACTS_LOG=str(log_file)))
    check("an untracked page is not listed", [r["path"] for r in f["inventory"]] == ["docs/guide.md"], f["inventory"])
    check("a run leaves the repository as it was", state_of(full) == before)
    check("one run is one line in the call log", len(log_file.read_text(encoding="utf-8").splitlines()) == 1)
    odd = facts(make(tmp, "odd", {"docs/p.png": b"\x89PNG\r\n", "docs/bad.md": b"# A\n\n\xff\xfe\xfa words", "docs/big.md": "# Big\n\n" + "word " * 90_000}))
    reasons = {r["path"]: r["unclassified_reason"] for r in odd["inventory"]}
    check("a picture, a huge page and an unreadable page are listed with a reason", reasons == {"docs/p.png": "file is not a prose document", "docs/bad.md": "file could not be read", "docs/big.md": "file is larger than the read cap"}, reasons)
    check("an unreadable page is named", [u["source"] for u in odd["unreadable"]] == ["docs/bad.md"], odd["unreadable"])

    # Every file the map matches is listed, whatever its ending, and one missing file does not stop the run.
    kinds_of_file = facts(make(tmp, "endings", dict(skill, **{"a.schema.json": "{}\n", "agents/x.yaml": "a: 1\n", "docs/READ.MD": "# A\n\n" + W,
                                                            "skills/a/examples/x/SKILL.md": "# no description\n"})))
    listed = {r["path"]: r["unclassified_reason"] for r in kinds_of_file["inventory"]}
    check("a mapped file that is not prose is listed with a reason", listed.get("a.schema.json") == listed.get("agents/x.yaml") == "file is not a prose document" and "docs/READ.MD" in listed, listed)
    check("an example inside a skill is not a skill without a description", passed(kinds_of_file, "agentic/discover", "descriptions"), cell(kinds_of_file, "agentic/discover"))
    (Path(tmp) / "endings" / "skills" / "a" / "SKILL.md").unlink()
    code, said = run(Path(tmp) / "endings", "--json")
    check("a tracked skill file that is gone is named, and does not stop the run", code == 0 and "skills/a/SKILL.md" in [u["source"] for u in json.loads(said)["unreadable"]], said[-300:])
    nested = facts(make(tmp, "nested", {"README.md": "# A\n\n" + W, "skills/a/examples/x/SKILL.md": "# only an example\n"}))
    check("a repository whose only skill file is an example has no skills", "not-applicable" in cell(nested, "agentic/discover")["notes"][0]["note"], cell(nested, "agentic/discover"))
    private = make(tmp, "private", {"README.md": "# A\n\n" + W, ".gitignore": ".claude/\n"})
    (private / ".claude").mkdir()
    (private / ".claude" / "plab-ship.local.md").write_text("---\nhuman: README.md\n---\n", encoding="utf-8")
    f = facts(private)
    check("a map that git ignores is still a map", f["map"]["source"] == "settings" and passed(f, "technical/discover", "map"), cell(f, "technical/discover"))
    check("a map at the older location is named by its own path", ".claude/plab-ship.local.md" in json.dumps(cell(f, "technical/discover")["files"]), cell(f, "technical/discover"))
    code, said = run(private)
    check("the summary counts each page to write once", "%d gaps" % len({g["key"] for g in f["gap_candidates"]}) in said and len({g["key"] for g in f["gap_candidates"]}) < len(f["gap_candidates"]), said)
    git(private, "remote", "add", "origin", "https://example.invalid/o/\u65e5\u672c.git")
    check("a remote name with no plain letters gives way to the folder's", facts(private)["repo"] == "private", facts(private)["repo"])

    # Earlier ids, and the ways to stop.
    plan = full / "_output" / "plab-docs-plan" / "2026-01-02_full_docs-plan.md"
    plan.parent.mkdir(parents=True)
    plan.write_text("| ID | Cell | Kind needed | Proposed path | Reader | Evidence | Evidence rank |\n|---|---|---|---|---|---|---|\n| gap-07 | human/discover | changelog | `CHANGELOG.md` | human | none | 2 |\n", encoding="utf-8")
    for other in ("2026-01-01_full_docs-plan-3.md", "2026-01-09_other_docs-plan.md", "notes.md"):
        (plan.parent / other).write_text("| gap-99 |\n", encoding="utf-8")
    check("without a folder of plans there is no earlier one", facts(full)["previous"] is None)
    f = facts(full, "--plans", plan.parent)
    check("the newest earlier plan for this repository gives its gap ids", f["previous"] == plan.name and f["previous_gaps"] == {"human/discover|CHANGELOG.md": "gap-07"}, f["previous_gaps"])
    plan.write_text("| gap-08 | agentic/use | agent-instructions | `AGENTS.md` | agentic | question `a \\| b` failed | 4 |\n", encoding="utf-8")
    check("a gap whose evidence holds a bar keeps its id", facts(full, "--plans", plan.parent)["previous_gaps"] == {"agentic/use|AGENTS.md": "gap-08"})
    plan.write_text("| gap-01 | technical/discover | reference | `.claude/plab-ship.local.md` | technical | none | 2 |\n", encoding="utf-8")
    check("a map gap from a plan that proposed the older location keeps its id", facts(full, "--plans", plan.parent)["previous_gaps"] == {"technical/discover|docs/internal/docs-map.md": "gap-01"})
    row = "| gap-%s | technical/discover | reference | `%s` | technical | none | 2 |\n"
    plan.write_text(row % ("03", "docs/internal/docs-map.md") + row % ("17", ".claude/plab-ship.local.md"), encoding="utf-8")
    both = facts(full, "--plans", plan.parent)
    check("when a plan names both places, the first id stays and the highest number is remembered", (both["previous_gaps"], both["last_gap"]) == ({"technical/discover|docs/internal/docs-map.md": "gap-03"}, 17), both["previous_gaps"])
    plan.write_text("## Answer\n\n```text\n" + row % ("07", ".claude/plab-ship.local.md") + "```\n\n## Gaps\n\n" + row % ("02", "docs/internal/docs-map.md") + "\n## Inventory\n\n" + row % ("05", "docs/x.md"), encoding="utf-8")
    check("only the Gaps table gives ids, not a row quoted elsewhere", facts(full, "--plans", plan.parent)["previous_gaps"] == {"technical/discover|docs/internal/docs-map.md": "gap-02"})
    loose = Path(tmp) / "loose"
    loose.mkdir()
    code, said = run(loose, env=dict(ENV, GIT_CEILING_DIRECTORIES=str(tmp)))
    check("a folder that is not a repository exits 2", code == 2 and "BROKEN" in said, said)
    code, said = run(full / "docs")
    check("a folder inside a repository exits 2", code == 2 and "not its root" in said, said)
    out = Path(tmp) / "facts.json"
    code, said = run(full, "--out", out)
    check("--out writes the facts and prints one line", code == 0 and json.loads(out.read_text(encoding="utf-8"))["schema"] == 1 and len(said.strip().splitlines()) == 1, said)

    # The two rules that matter most, each removed in turn.
    script = mutated(tmp, '>= MIN_WORDS', '>= 0')
    check("canary: when a bare heading counts, the empty page is graded as present", cell(facts(bare, script=script), "human/use")["state"] != "absent")
    script = mutated(tmp, 'real = {x.path for x in pages if x.real and x.path.endswith(".md")}', 'real = {x.path for x in pages}')
    check("canary: when any file counts, the empty folder is counted as a page", facts(many, script=script)["surfaces"]["pages"] == 14)

    failed = results.count(False)
    print("%d checks, %d failed" % (len(results), failed))
    return 1 if failed else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            sys.exit(main(Path(folder).resolve()))
    except (OSError, ValueError, KeyError, RuntimeError, StopIteration) as exc:
        print("BROKEN: %s: %s" % (type(exc).__name__, exc))
        sys.exit(2)
