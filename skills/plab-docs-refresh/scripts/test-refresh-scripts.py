#!/usr/bin/env python3
"""Tests for the plab-docs-refresh scripts and for the text of its skill.

Exit 0 when every check passes, 1 when one fails, and 2 when the test itself could not run.
The scripts run from the command line against throwaway repositories built from
`lib/examples/docs-check-sample/`, whose documents hold planted false statements.

  --write-sample   rebuild examples/sample-report/ from a real run, then test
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
SKILL = HERE.parent
ROOT = SKILL.parent.parent
CHECK = ROOT / "lib" / "docs-check.py"
SAMPLE = SKILL / "examples" / "sample-report"
results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  (%s)" % (detail,)))


def run(script, *args):
    r = subprocess.run([sys.executable, str(script), *map(str, args)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, r.stdout + r.stderr


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


dc = load(CHECK, "docs_check_for_refresh")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def new_repo(folder, branch="docs/refresh"):
    """The sample repository on a feature branch, with a commit identity of its own."""
    dc.build_fixture(folder)
    write(folder / "docs" / "log.md", "# Change log of decisions\n\nEvery change to this page is recorded at the end of it.\n\nThe first release shipped.\n")
    dc.fixture_git(folder, "add", "docs/log.md")
    dc.fixture_git(folder, "commit", "-q", "-m", "three")
    dc.fixture_git(folder, "branch", "-M", "main")
    for k, v in (("user.name", "self-test"), ("user.email", "self-test@example.invalid"), ("commit.gpgsign", "false"), ("core.autocrlf", "false")):
        dc.fixture_git(folder, "config", k, v)
    if branch:
        dc.fixture_git(folder, "checkout", "-q", "-b", branch)
    return folder


def gather(repo, work):
    code, out = run(CHECK, "--repo", repo, "--json")
    if code not in (0, 1):
        raise RuntimeError(out)
    facts = Path(work) / "facts.json"
    facts.write_text(out, encoding="utf-8")
    return facts


JUDGED = {"file": "docs/log.md", "line": 3, "kind": "self-promise", "quote": "Every change to this page is recorded at the end of it.",
          "why": "The page ends without any record of changes.", "confidence": "medium", "new": "Changes to this page are in the git history."}


def judge_file(work, read, *findings):
    path = Path(work) / "judged.json"
    write(path, json.dumps({"read": read, "findings": list(findings)}))
    return path


def answers(tmp, given):
    path = Path(tmp) / "answers.json"
    write(path, json.dumps(given))
    return path


def status(repo):
    return subprocess.run(["git", "-C", str(repo), "status", "--porcelain"], capture_output=True, text=True).stdout


def head(repo):
    return subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


def start(tmp, name, branch="docs/refresh", judged=(JUDGED,), read=("docs/log.md",)):
    repo, work = new_repo(tmp / name / "repo", branch), tmp / name
    out = work / "run.json"
    code, text = run(HERE / "apply-fixes.py", "combine", "--repo", repo, "--findings", gather(repo, work),
                     "--judged", judge_file(work, list(read), *judged), "--out", out)
    if code:
        raise RuntimeError(text)
    return repo, work, out


def words_for(br, run_file):
    data = read_json(run_file)
    return {"answer": "The skill count in the README was out of date and is corrected. One page promises a record of its changes and keeps none.",
            "changelog": {p: "a statement in `%s` that was no longer true" % p.rsplit(":", 1)[0] for p in br.changelog_places(data)}}


def test_chain(tmp, br, keep_sample):
    ghost = dict(JUDGED, quote="This sentence is not on the page.")
    repo, work, out = start(tmp, "chain", judged=(JUDGED, ghost))
    data = read_json(out)
    judged = [f for f in data["findings"] if f["status"] == "judged"]
    check("a judged finding whose quote is on its line is kept, with an id and the whole line as its old text",
          len(judged) == 1 and judged[0]["id"].startswith("judged-self-promise:docs/log.md:3:") and judged[0]["fix"]["old"] == JUDGED["quote"], judged)
    check("a judged finding whose quote is not on its line is dropped with a reason", [d["reason"] for d in data["run"]["dropped"]] == ["the quote is not on that line"], data["run"]["dropped"])
    check("a document in scope that nobody read is named", "docs/guide.md" in data["run"]["judged_missing"] and "docs/log.md" not in data["run"]["judged_missing"], data["run"])

    auto = [f for f in data["findings"] if (f["fix"] or {}).get("auto")]
    check("the sample has a fix the script computed", len(auto) >= 1, [f["id"] for f in data["findings"]])
    before, text_before = head(repo), (repo / auto[0]["file"]).read_text(encoding="utf-8")
    code, said = run(HERE / "apply-fixes.py", "apply", "--repo", repo, "--run", out, "--dry-run")
    check("a dry run says what it would do and changes nothing", code == 0 and auto[0]["id"] in said and head(repo) == before and not status(repo)
          and read_json(out) == data, said)
    code, said = run(HERE / "apply-fixes.py", "apply", "--repo", repo, "--run", out)
    data = read_json(out)
    changed = subprocess.run(["git", "-C", str(repo), "show", "--name-only", "--format=", "HEAD"], capture_output=True, text=True).stdout.split()
    check("only computed fixes are applied without asking, in one commit that touches only their files",
          code == 0 and set(data["run"]["applied"]) == {f["id"] for f in auto} and changed == sorted({f["file"] for f in auto}) and not status(repo), (said, changed))
    check("the corrected line is the one the script computed", auto[0]["fix"]["new"] in (repo / auto[0]["file"]).read_text(encoding="utf-8") and
          auto[0]["fix"]["old"] in text_before)

    # A changelog is never edited, even when the maintainer accepts the fix.
    data["findings"].append(dict(judged[0], id="judged-tense:CHANGELOG.md:1:00000000", file="CHANGELOG.md", line=1,
                                 fix={"old": "# Changelog", "new": "# Changes", "auto": False}))
    write(out, json.dumps(data))
    code, said = run(HERE / "apply-fixes.py", "apply", "--repo", repo, "--run", out, "--answers", answers(work, {"judged-tense:CHANGELOG.md:1:00000000": "y"}))
    check("a changelog is never edited", code == 0 and "edits a changelog" in said and not status(repo), said)
    data = read_json(out)
    data["findings"].pop()
    data["run"]["held"] = {}
    write(out, json.dumps(data))

    # A line that moved on since the report.
    page = repo / "docs" / "log.md"
    original = page.read_text(encoding="utf-8")
    write(page, original.replace("at the end of it", "at the bottom"))
    dc.fixture_git(repo, "commit", "-q", "-am", "someone edits the page")
    code, said = run(HERE / "apply-fixes.py", "apply", "--repo", repo, "--run", out, "--answers", answers(work, {judged[0]["id"]: "y"}))
    check("a fix whose line has changed since the report is held", code == 0 and "the line has changed" in said and "at the bottom" in page.read_text(encoding="utf-8"), said)

    # One round of answers: new words, a deleted line, a refusal to change, and two left open.
    by_place = {"%s:%d" % (f["file"], f["line"]): f["id"] for f in read_json(out)["findings"]}
    path, name, ignored, flag = (by_place[p] for p in ("README.md:3", "README.md:5", "README.md:7", "docs/notes.md:3"))
    code, said = run(HERE / "apply-fixes.py", "apply", "--repo", repo, "--run", out, "--answers", answers(work, {path: "y"}))
    check("a yes to a finding with no proposed line is refused, and says what is needed", code == 1 and "needs the text to use" in said and not status(repo), said)
    code, said = run(HERE / "apply-fixes.py", "apply", "--repo", repo, "--run", out, "--answers",
                     answers(work, {path: {"new": "The guide is `docs/guide.md`.\n\nIt holds the rules.\n\nRead it first."}, name: {"new": None}, flag: "n"}))
    data, readme = read_json(out), (repo / "README.md").read_text(encoding="utf-8")
    check("new words and a deleted line land in one commit, with no doubled blank line",
          code == 0 and data["run"]["applied"][path] == data["run"]["applied"][name] == head(repo) and not status(repo)
          and "The guide is `docs/guide.md`.\n\nIt holds the rules.\n\nRead it first.\n\nSee `private" in readme, (said, readme))
    check("a declined finding is recorded and left as it was", data["run"]["answers"][flag] == "declined" and flag not in data["run"]["applied"]
          and "--no-such-flag" in (repo / "docs/notes.md").read_text(encoding="utf-8"), data["run"])
    found = [f for f in data["findings"] if f["id"] == ignored][0]
    code, said = run(HERE / "apply-fixes.py", "apply", "--repo", repo, "--run", out, "--dry-run", "--answers", answers(work, {ignored: {"new": "Ask for the details."}}))
    check("a line that moved is followed to its new place", code == 0 and json.loads(said)["applied"] == [ignored]
          and readme.splitlines()[found["line"] - 1] != found["claim"], said)

    words = work / "words.json"
    report = work / "report.md"
    write(words, json.dumps({"answer": "", "changelog": {}}))
    code, said = run(HERE / "build-report.py", "--run", out, "--words", words, "--out", report)
    check("a report with missing words is not written, and each gap is named", code == 1 and not report.exists() and "`answer`" in said and "docs/log.md:3" in said, said)
    write(words, json.dumps(words_for(br, out), indent=2) + "\n")
    code, said = run(HERE / "build-report.py", "--run", out, "--words", words, "--out", report)
    check("the report is written from the run file and the words", code == 0 and report.exists(), said)
    if keep_sample:
        SAMPLE.mkdir(parents=True, exist_ok=True)
        data = read_json(out)
        data = dict(data, repo="sample")
        write(SAMPLE / "run.json", json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        write(SAMPLE / "words.json", words.read_text(encoding="utf-8"))
        write(SAMPLE / "report.md", br.build(data, read_json(words))[0])
    code, said = run(HERE / "report-check.py", report, "--run", out, "--repo", repo)
    text = report.read_text(encoding="utf-8")
    declined = text[text.index("## Declined"):text.index("## Unverified")]
    check("a declined finding is listed as declined, with no changelog line", flag in declined and "docs/notes.md:3" not in text[text.index("## Changelog draft"):], declined)
    check("the report of a real run passes its checker", code == 0 and "CLEAN" in said, said)

    write(report, report.read_text(encoding="utf-8").replace("- **Evidence:**", "- **Because:**", 1))
    code, said = run(HERE / "report-check.py", report, "--run", out)
    check("a finding with no evidence fails the checker", code == 1 and "has no Evidence" in said, said)


def test_batches(tmp):
    af = load(HERE / "apply-fixes.py", "apply_fixes_for_batches")
    sizes = [50_000] * 3 + [130_000] + [10] * 13
    docs = []
    for i, n in enumerate(sizes):
        write(tmp / "sizes" / ("%02d.md" % i), "x" * n)
        docs.append({"file": "%02d.md" % i})
    groups = af.batches(tmp / "sizes", {"judge_scope": {"documents": docs}})
    check("documents are grouped by size and by number, one too large for a group goes alone, and none is lost",
          [len(g) for g in groups] == [2, 1, 1, 12, 1] and [f for g in groups for f in g] == [d["file"] for d in docs], [len(g) for g in groups])


def test_guards(tmp):
    repo, _, out = start(tmp, "default", branch=None)
    before = head(repo)
    code, said = run(HERE / "apply-fixes.py", "apply", "--repo", repo, "--run", out)
    check("nothing is applied on the default branch", code == 1 and "default branch" in said and head(repo) == before and not status(repo), said)
    dc.fixture_git(repo, "checkout", "-q", "--detach")
    code, said = run(HERE / "apply-fixes.py", "apply", "--repo", repo, "--run", out)
    check("nothing is applied with no branch checked out", code == 1 and "no branch" in said and head(repo) == before, said)

    repo, _, out = start(tmp, "dirty")
    auto = [f for f in read_json(out)["findings"] if (f["fix"] or {}).get("auto")][0]
    target = repo / auto["file"]
    target.write_bytes(target.read_bytes() + b"\nAn edit in progress.\n")
    code, said = run(HERE / "apply-fixes.py", "apply", "--repo", repo, "--run", out)
    check("a file with uncommitted edits is held", code == 0 and "uncommitted edits" in said and b"An edit in progress." in target.read_bytes()
          and auto["id"] in read_json(out)["run"]["held"], said)

    # The same held fix, declined, must stay declined once the file is clean again.
    run(HERE / "apply-fixes.py", "apply", "--repo", repo, "--run", out, "--answers", answers(tmp, {auto["id"]: "n"}))
    dc.fixture_git(repo, "commit", "-q", "-am", "the edit in progress is finished")
    run(HERE / "apply-fixes.py", "apply", "--repo", repo, "--run", out)
    check("a retry never applies a computed fix that was declined", auto["id"] not in read_json(out)["run"]["applied"]
          and auto["fix"]["old"] in target.read_text(encoding="utf-8"), read_json(out)["run"])

    repo, _, out = start(tmp, "ids")
    fid = [f["id"] for f in read_json(out)["findings"] if f["status"] == "judged"][0]
    write(repo / "scratch.txt", "untracked\n")
    code, said = run(HERE / "apply-fixes.py", "apply", "--repo", repo, "--run", out, "--answers", answers(tmp, {fid: "y"}))
    check("an accepted finding is applied, alone, beside an untracked file that is left alone", code == 0 and list(read_json(out)["run"]["applied"]) == [fid]
          and JUDGED["new"] in (repo / "docs/log.md").read_text(encoding="utf-8") and status(repo) == "?? scratch.txt\n", said)
    code, said = run(HERE / "apply-fixes.py", "apply", "--repo", repo, "--run", out, "--answers", answers(tmp, {"no-such-id": "y"}))
    check("an unknown id is refused", code == 1 and "no finding has the id" in said, said)

    repo, _, out = start(tmp, "remapped")
    write(repo / "docs" / "internal" / "docs-map.md", "---\nnot-docs: docs/log.md\n---\n")
    dc.fixture_git(repo, "add", "-A")
    dc.fixture_git(repo, "commit", "-q", "-m", "the map now leaves the page out")
    code, said = run(HERE / "apply-fixes.py", "apply", "--repo", repo, "--run", out, "--answers", answers(tmp, {fid: "y"}))
    check("a page that the map leaves out by now is held", code == 0 and "documentation map" in read_json(out)["run"]["held"].get(fid, "")
          and JUDGED["quote"] in (repo / "docs/log.md").read_text(encoding="utf-8"), said)

    repo, _, out = start(tmp, "crlf")
    page = repo / "docs" / "log.md"
    page.write_bytes(page.read_bytes().replace(b"\n", b"\r\n"))
    dc.fixture_git(repo, "commit", "-q", "-am", "windows line endings")
    code, said = run(HERE / "apply-fixes.py", "apply", "--repo", repo, "--run", out, "--answers", answers(tmp, {fid: "y"}))
    data = page.read_bytes()
    check("a fix keeps the file's line endings", code == 0 and JUDGED["new"].encode() + b"\r\n" in data and data.count(b"\n") == data.count(b"\r\n"), said)

    repo, _, out = start(tmp, "hook")
    hook = repo / ".git" / "hooks" / "pre-commit"
    hook.parent.mkdir(exist_ok=True)
    hook.write_bytes(b"#!/bin/sh\nexit 1\n")
    hook.chmod(0o755)
    before = head(repo)
    code, said = run(HERE / "apply-fixes.py", "apply", "--repo", repo, "--run", out, "--answers", answers(tmp, {fid: "y"}))
    check("a commit that fails leaves the files as they were", code == 2 and head(repo) == before and JUDGED["quote"] in (repo / "docs/log.md").read_text(encoding="utf-8"), said)

    # The guard that matters most, removed.
    source = (HERE / "apply-fixes.py").read_text(encoding="utf-8")
    guard = "if n < len(bodies) and bodies[n] == old:"
    mutant = tmp / "mutant.py"
    here = 'Path(__file__).resolve().parents[3] / "lib" / "docs-map.py"'
    write(mutant, source.replace(guard, "if n < len(bodies):").replace(here, "Path(%r)" % str(HERE.parents[2] / "lib" / "docs-map.py")))
    repo, _, out = start(tmp, "mutant")
    write(repo / "docs" / "log.md", "# Log\n\nA different sentence that nobody reported.\n")
    dc.fixture_git(repo, "commit", "-q", "-am", "the page is rewritten")
    run(mutant, "apply", "--repo", repo, "--run", out, "--answers", answers(tmp, {fid: "y"}))
    check("without the line check the wrong sentence would be overwritten, so the check is what protects it",
          source.count(guard) == 1 and "A different sentence" not in (repo / "docs/log.md").read_text(encoding="utf-8"))


def test_long_lines(br):
    """On a long line, both the claim and the proposed line must show the words that differ."""
    data = read_json(SAMPLE / "run.json")
    item = [f for f in data["findings"] if f["status"] == "judged"][0]
    lead, tail = "Many words come first. " * 30, " Many words come last." * 30
    item.update(claim=lead + "The planned check reads it." + tail, span="planned check")
    item["fix"] = {"old": item["claim"], "new": lead + "The finished check reads it." + tail, "auto": False, "basis": "proposed by the judge"}
    text = br.build(data, read_json(SAMPLE / "words.json"))[0]
    block = text[text.index("`%s`" % item["id"]):]
    shown = re.search(r"^- \*\*Proposed fix:\*\*.*$", block, re.M).group(0)
    claim = re.search(r"^- \*\*Claim:\*\*.*$", block, re.M).group(0)
    check("on a long line, the claim and the proposed line show the words that change, cut between words",
          "The planned check reads it." in claim and "The finished check reads it." in shown and len(shown) < 400
          and not re.search(r"\[\.\.\.\] (?:any|ny|y|ords|rds|ds|s|ome|me|irst|rst|st|t)\b", shown + claim), (claim, shown))


def test_sample(br):
    data, words = read_json(SAMPLE / "run.json"), read_json(SAMPLE / "words.json")
    text, missing = br.build(data, words)
    check("the committed sample report is what the builder writes today", not missing and text == (SAMPLE / "report.md").read_text(encoding="utf-8"), missing)
    code, said = run(HERE / "report-check.py", "--self-test")
    check("every rule of the report checker can fail", code == 0 and "CLEAN" in said, said)


def skill_problems(text):
    """What is wrong with the skill's own text; empty when nothing is."""
    front, body = text.split("---", 2)[1:]
    bad = []
    if "disable-model-invocation: true" not in front:
        bad.append("the skill is not manual-only")
    description = re.search(r'^description: "(.*)"$', front, re.M)
    if not description or len(description.group(1)) > 600:
        bad.append("the description is missing or over 600 characters")
    if not re.search(r"`model: sonnet`", body):
        bad.append("the judge names no model")
    for needed in ("lib/docs-check.py", "apply-fixes.py combine", "apply-fixes.py apply", "build-report.py", "report-check.py", "--all", "references/judge-prompt.md"):
        if needed not in text:
            bad.append("the text does not name %s" % needed)
    if "Nothing is applied on the default branch" not in body:
        bad.append("the text does not say that nothing is applied on the default branch")
    if "never edits `CHANGELOG.md`" not in body:
        bad.append("the text does not say that the changelog is never edited")
    if "Silence approves nothing" not in body:
        bad.append("the text does not say that silence approves nothing")
    return bad


def test_skill_text():
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    check("the skill's text holds every promise the scripts rely on", skill_problems(text) == [], skill_problems(text))
    check("removing the judge's model from the text is caught", "the judge names no model" in skill_problems(text.replace("`model: sonnet`", "an agent")))
    every = text + "".join(p.read_text(encoding="utf-8") for p in sorted((SKILL / "references").glob("*.md")))
    check("the skill and its references hold no machine path", not re.search(r"\b[A-Za-z]:[/\\]|/Users/|/home/", every))


def main():
    br = load(HERE / "build-report.py", "build_report_under_test")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        tmp = Path(folder)
        test_chain(tmp, br, "--write-sample" in sys.argv)
        test_batches(tmp)
        test_guards(tmp)
    test_long_lines(br)
    test_sample(br)
    test_skill_text()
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
