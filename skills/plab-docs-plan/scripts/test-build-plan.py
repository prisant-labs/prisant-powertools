#!/usr/bin/env python3
"""Tests for build-plan.py, and the generator of the committed sample plan.

  test-build-plan.py                  run the checks
  test-build-plan.py --write-sample   write examples/sample-plan/ again, after a deliberate change

Exit 0 when every check passes, 1 when one fails, and 2 when the test itself could not run.
The sample comes from a throwaway repository that the real scripts read, so it shows what
they write today, and a check fails when the committed files differ.
"""

from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXAMPLES = HERE.parent / "examples"
SAMPLE = EXAMPLES / "sample-plan"
COLD = EXAMPLES / "cold-reader"
QUESTIONS = HERE.parent / "references" / "routing-questions.json"
DAY = "2026-12-15"
results = []


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


facts_test = load("facts_test", HERE / "test-derive-docs-facts.py")
pc = load("plan_check", HERE / "plan-check.py")
W = "These words only fill the section so that it is long enough to count. " * 4


def check(name, ok, detail=""):
    results.append(bool(ok))
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  (%s)" % (str(detail)[:600],)))


def run(*args):
    r = subprocess.run([sys.executable, str(HERE / "build-plan.py"), *map(str, args)], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout + r.stderr


def write(path, value):
    Path(path).write_text(value if isinstance(value, str) else json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return path


def gaps(text):
    """The gap rows by cell and page, because one page can serve several cells."""
    return {"%s|%s" % (r[1], r[3].strip("`")): r for r in pc.Plan(text, "x").rows("Gaps")}


def reasons(text):
    return " ".join(r[5] for r in gaps(text).values())


def sample(tmp):
    """The sample repository's facts, and the plan built from them."""
    agents = (COLD / "AGENTS-without-spec-section.md").read_text(encoding="utf-8")
    repo = facts_test.make(tmp, "sample-repo", {
        "README.md": "# Sample\n\nA small tool.\n\n## Quick start\n\n1. Open the folder that holds the tool.\n2. Run the tool on one file.\n3. Check the result that it prints.\n\n" + W + "\n\n## Options\n\n" + W,
        "CHANGELOG.md": "# Changelog\n\n## [1.0.0] - 2026-12-01\n\n- The first version, which reads one file and prints one result.\n",
        "AGENTS.md": agents,
        "docs/notes.md": "# Notes\n\n- These are loose notes about the tool, which nobody has sorted into pages so far, and they help no reader yet.\n",
        "docs/logo.png": b"\x89PNG\r\n",
        "skills/one/SKILL.md": facts_test.SKILL % ("one", "one"),
        "skills/two/SKILL.md": facts_test.SKILL % ("two", "two"),
        "docs/skills/one/README.md": "# one\n\n## Quick start\n\n" + W,
        "tests/test-tool.py": "pass\n"})
    facts = facts_test.facts(repo)
    facts["commit"] = "0" * 40
    out = Path(tmp) / pc.SAMPLE_NAME
    out.unlink(missing_ok=True)
    code, said = run("build", "--facts", write(Path(tmp) / "sample-facts.json", facts), "--repo", repo, "--questions", QUESTIONS, "--answers", COLD / "answers-pass.json",
                     "--confirmations", write(Path(tmp) / "sample-confirm.json", {"docs/notes.md": {"kind": "unclassified", "reason": "Loose notes that do no page's job."}}),
                     "--date", DAY, "--out", out)
    if code:
        raise RuntimeError(said)
    return facts, out.read_text(encoding="utf-8")


def main(tmp):
    facts, text = sample(tmp)
    check("the committed sample is what the scripts write today", json.loads((SAMPLE / "facts.json").read_text(encoding="utf-8")) == facts
          and (SAMPLE / pc.SAMPLE_NAME).read_text(encoding="utf-8") == text, "run test-build-plan.py --write-sample")
    check("the sample passes the checker", not pc.check(text, pc.SAMPLE_NAME, facts), pc.check(text, pc.SAMPLE_NAME, facts))
    check("the answer names the first gap and its page", re.search(r"^This repository has \d+ gaps .* Start with gap-01, `[^`]+`, because ", text, re.M), text[:900])
    check("a confirmed kind names its source", "| `docs/notes.md` | human | unclassified | sonnet | Loose notes" in text)
    check("what the plan leaves to others is named", "version-parity-check.py" in text and "/plab-docs-refresh" in text)

    # Ids: rank order at first, then stable.
    repo = Path(tmp) / "sample-repo"
    base = Path(tmp) / "sample-facts.json"

    def build(name, changed=None, *more):
        out = Path(tmp) / ("%s_%s_docs-plan.md" % (DAY, name))
        code, said = run("build", "--facts", write(Path(tmp) / (name + ".json"), dict(facts, **(changed or {}))), "--repo", repo, "--date", DAY, "--out", out, *more)
        return code, said, out.read_text(encoding="utf-8") if out.exists() else ""

    code, said, first = build("first")
    ids = [r[0] for r in pc.Plan(first, "x").rows("Gaps")]
    check("a first plan numbers the gaps in rank order", code == 0 and ids == ["gap-%02d" % n for n in range(1, len(ids) + 1)] and len(ids) > 3, ids)
    earlier = {"%s|%s" % (r[1], r[3].strip("`")): r[0] for r in pc.Plan(first, "x").rows("Gaps")}
    keep = facts["gap_candidates"][:-1]
    new = dict(facts["gap_candidates"][0], cell="human/discover", proposed_path="docs/aaa.md", key="human/discover|docs/aaa.md", evidence_rank=3)
    code, said, second = build("second", {"gap_candidates": keep + [new], "previous_gaps": earlier, "last_gap": len(ids)})
    one, two = gaps(first), gaps(second)
    check("a gap that stays keeps its id", all(one[p][0] == two[p][0] for p in two if p in one), (one, two))
    check("a new gap takes a number that nothing has had", two["human/discover|docs/aaa.md"][0] == "gap-%02d" % (len(ids) + 1), two["human/discover|docs/aaa.md"])
    check("a new gap is still placed by its rank", not [f for f in pc.check(second, "x", None) if f.startswith("R7")] and pc.Plan(second, "x").rows("Gaps")[0][3] == "`docs/aaa.md`")
    twice = [dict(new, evidence="one need"), dict(new, evidence="another need", evidence_rank=1)]
    code, said, text2 = build("twice", {"gap_candidates": twice})
    check("two needs for one page are one gap that names both", len(gaps(text2)) == 1 and gaps(text2)["human/discover|docs/aaa.md"][5] == "one need; another need", gaps(text2))
    code, said, none = build("none", {"gap_candidates": []})
    check("no gaps is a stated answer", "No gap was found" in none and not [f for f in pc.check(none, "x", None) if f[:3] in ("R5-", "R6-", "R7-")], none[:700])
    # A closed gap's number is gone for good. The gap with the highest number closes in the second plan, and a new one opens in the third.
    three = Path(tmp) / "three"
    made = []
    for n in range(3):
        now = facts_test.facts(repo, "--plans", three)
        highest = max(made[0].values(), key=lambda r: r[0]) if made else None
        left = [g for g in now["gap_candidates"] if not highest or g["key"] != "%s|%s" % (highest[1], highest[3].strip("`"))]
        now["gap_candidates"] = left + ([new] if n == 2 else [])
        code, said = run("build", "--facts", write(Path(tmp) / "three.json", now), "--repo", repo, "--date", "2026-12-%02d" % (n + 1), "--out-dir", three)
        made.append(gaps((three / ("2026-12-%02d_sample-repo_docs-plan.md" % (n + 1))).read_text(encoding="utf-8")))
    closed = {r[0] for r in made[0].values()} - {r[0] for r in made[1].values()}
    fresh = made[2]["human/discover|docs/aaa.md"][0]
    check("a closed gap's number is never given again", closed == {highest[0]} and fresh not in {r[0] for r in made[0].values()}, (closed, fresh))

    odd = json.loads(json.dumps(facts["cells"]))
    for n, c in enumerate(odd):
        c["state"] = "present" if n == 0 else "absent"
    odd[0]["files"] = [{"path": "README.md", "probe": "readme", "evidence": "heading `[A tool](https://example.invalid/a)`"}]
    odd[1]["notes"] = [{"probe": "x", "note": "not-applicable: the repository has no skills"}]
    _, _, worded = build("worded", {"cells": odd})
    check("a heading that holds a link reads as its text", "`README.md` (heading A tool)" in worded, worded[1500:2600])
    check("one cell is complete, and not are", "1 of its 12 cells is complete" in worded, worded[:600])
    check("a need that does not apply is not read as the whole cell", "one need does not apply: the repository has no skills" in worded, worded[1500:2600])
    folder = Path(tmp) / "plans"
    said = [run("build", "--facts", base, "--repo", repo, "--date", DAY, "--out-dir", folder) for _ in range(3)]
    names = sorted(p.name for p in folder.glob("*")) if folder.is_dir() else []
    bad = dict(facts["map"], file="docs/internal/docs-map.md", exists=True, problems=[{"file": "docs/internal/docs-map.md", "line": 2, "what": "`Human` is not a name"}])
    bad_code, bad_out, bad_text = build("mapproblem", {"map": bad})
    check("a plan never offers to save over a map that is there", bad_code == 0 and "Do not save this over it" in bad_text and "To keep them, save this" not in bad_text, bad_out)
    check("a plan names each problem in the map", "`docs/internal/docs-map.md`, line 2: `Human` is not a name" in bad_text, bad_out)
    bad_found = pc.check(bad_text, pc.SAMPLE_NAME, dict(facts, map=bad))
    check("a plan about a map with a problem passes the checker", not bad_found, bad_found)
    check("a plan is named by the script, after the repository", names == ["2026-12-15_sample-repo_docs-plan%s.md" % n for n in ("-2", "-3", "")], (names, said[0]))
    newest = facts_test.facts(repo, "--plans", folder)["previous"] if names else None
    check("the next run finds that plan by its name", newest == "2026-12-15_sample-repo_docs-plan-3.md", newest)
    code, said = run("build", "--facts", base, "--repo", repo, "--out", Path(tmp) / ("%s_first_docs-plan.md" % DAY))
    check("an existing plan is never overwritten", code == 2 and "never overwritten" in said, said)
    code, said, _ = build("badkind", None, "--confirmations", write(Path(tmp) / "bad.json", {"docs/notes.md": {"kind": "essay", "reason": "It reads like one."}}))
    check("a confirmation of an unknown kind is refused", code == 2 and "docs/notes.md" in said, said)

    # AC-11: the agent cold reader.
    full, cut = (COLD / "AGENTS.md").read_text(encoding="utf-8"), (COLD / "AGENTS-without-spec-section.md").read_text(encoding="utf-8")
    good = json.loads((COLD / "answers-pass.json").read_text(encoding="utf-8"))
    check("the two fixtures differ by one section", full != cut and "## plab-spec" in full and len(full) - len(cut) == len(re.search(r"## plab-spec\n.*?(?=## )", full, re.S).group(0)))

    def ask(name, agents, answers):
        write(repo / "AGENTS.md", agents)
        code, said, text = build(name, None, "--questions", QUESTIONS, "--answers", write(Path(tmp) / (name + "-a.json"), answers))
        if code:
            raise RuntimeError(said)
        return text

    text = ask("whole", full, good)
    check("no rq-01 gap on the unmodified fixture", not re.search(r"^\| gap-.*rq-\d\d", text, re.M) and text.count("| pass |") == 8, text[:1500])
    text = ask("cut", cut, good)
    check("rq-01 gap with section removed", re.findall(r"rq-\d\d", reasons(text)) == ["rq-01"] and "the expected answer is not in AGENTS.md" in text)
    text = ask("wrong", full, dict(good, **{"rq-02": "In the docs folder."}))
    check("a wrong answer is a gap", "| rq-02 | Where do generated artifacts go? | fail | answered wrongly |" in text and "question rq-02" in reasons(text), reasons(text))
    text = ask("silent", full, dict(good, **{"rq-03": "NOT FOUND"}))
    check("no answer is a gap", "| fail | not answered |" in text)

    write(repo / "AGENTS.md", cut)
    code, said, text = build("nohelper", None, "--questions", QUESTIONS)
    check("a question that AGENTS.md cannot answer fails even when no agent was asked", re.findall(r"rq-\d\d", reasons(text)) == ["rq-01"] and "7 questions were not asked" in text
          and not pc.check(text, "%s_nohelper_docs-plan.md" % DAY, json.loads((Path(tmp) / "nohelper.json").read_text(encoding="utf-8"))), (said, text[-900:]))
    write(repo / "AGENTS.md", full)
    code, said, text = build("notasked", None, "--questions", QUESTIONS)
    check("when every question needs an agent and none ran, the plan says so", "Not run." in text and "rq-" not in text, text[-900:])

    # A reply or a question file of the wrong shape is named, and never a crash.
    one = {"id": "rq-01", "question": "What runs the tests?", "expect": [["make"]], "cell": "agentic/use"}
    for n, (option, value, word) in enumerate([
            ("--answers", ["a"], "answers"), ("--answers", {"rq-01": 5}, "rq-01"), ("--answers", {"rq-01": ["make"]}, "rq-01"),
            ("--confirmations", ["x"], "confirmations"),
            ("--questions", {"questions": [dict(one, cell="agentic")]}, "cell"), ("--questions", {"questions": [dict(one, expect=["make"])]}, "expect"),
            ("--questions", {"questions": [dict(one, expect=[])]}, "expect"), ("--questions", {"questions": [dict(one, expect=[[""]])]}, "expect"),
            ("--questions", {"questions": [{"id": "rq-01"}]}, "question"), ("--questions", {"questions": [one, one]}, "twice"), ("--questions", ["x"], "questions")]):
        more = ["--questions", QUESTIONS] if option == "--answers" else []
        code, said, text = build("shape%d" % n, None, *more, option, write(Path(tmp) / "shape.json", value))
        check("%s %s is refused by name" % (option, json.dumps(value)[:60]), code == 2 and said.startswith("BROKEN: ") and word in said and "Traceback" not in said and not text, said[-300:])

    drifted = facts_test.facts(facts_test.make(tmp, "drifted", {"README.md": "# A tool\n\n## Options\n\n" + W * 2}))
    code, said, text = build("drifted", {"mixed": drifted["mixed"]})
    check("a README that is only a reference is named with both kinds", [p["path"] for p in drifted["mixed"]["pages"]] == ["README.md"]
          and "how-to, as an entrance page; reference in \"Options\"" in text and not [f for f in pc.check(text, "x", None) if f.startswith("R9")], text[text.find("## Mixed"):][:300])

    (repo / "AGENTS.md").unlink()
    code, said, text = build("gone", None, "--questions", QUESTIONS)
    check("an AGENTS.md that is gone stops no plan", code == 0 and "Not run." in text, said)
    code, said = run("prompts", "--facts", base, "--repo", repo, "--questions", QUESTIONS, "--out-dir", Path(tmp) / "gone")
    check("and no cold reader is asked about it", code == 0 and "could not be read" in said, said)

    # The prompts.
    folder = Path(tmp) / "prompts"
    write(repo / "AGENTS.md", cut)
    code, said = run("prompts", "--facts", base, "--repo", repo, "--questions", QUESTIONS, "--out-dir", folder)
    cold = (folder / "cold-reader.txt").read_text(encoding="utf-8")
    check("the cold reader gets AGENTS.md and the questions it can answer", code == 0 and cut in cold and "- rq-02: " in cold and "rq-01:" not in cold and "rq-01" in said, said)
    check("no expected answer is given away", "expect" not in cold.split("## The text of AGENTS.md")[0] and "library.json" not in cold.split("## The text of AGENTS.md")[0])
    kinds = (folder / "confirm-kinds.txt").read_text(encoding="utf-8")
    check("the other helper gets the uncertain page and the guide", "- `docs/notes.md`" in kinds and "documentation-guide.md" in kinds and not re.search(r"\{(guide|kinds|repo|pages)\}", kinds), kinds)
    many = dict(facts, inventory=[dict(facts["inventory"][0], path="docs/p%02d.md" % n, confidence="uncertain", real_content=True) for n in range(45)])
    code, said = run("prompts", "--facts", write(Path(tmp) / "many.json", many), "--repo", repo, "--out-dir", folder)
    check("at most 40 pages are sent, and the rest are counted", "40 pages, and 5 over the limit" in said and (folder / "confirm-kinds.txt").read_text(encoding="utf-8").count("- `docs/p") == 40, said)
    check("another repository is not asked this one's questions", "for another repository" in said, said)
    write(repo / "library.json", '{"name": "prisant-powertools"}')
    code, said = run("prompts", "--facts", base, "--repo", repo, "--out-dir", folder)
    check("this repository is asked them", "cold-reader.txt: 7 questions" in said, said)
    own = next(p for p in HERE.parents if (p / "lib" / "docs-map.py").is_file()) / "AGENTS.md"
    if own.is_file():
        missing = [q["id"] for q in json.loads(QUESTIONS.read_text(encoding="utf-8"))["questions"] if not pc.bp.holds(own.read_text(encoding="utf-8"), q)]
        check("this repository's AGENTS.md holds every expected answer", not missing, missing)

    failed = results.count(False)
    print("%d checks, %d failed" % (len(results), failed))
    return 1 if failed else 0


def write_sample(tmp):
    facts, text = sample(tmp)
    SAMPLE.mkdir(parents=True, exist_ok=True)
    write(SAMPLE / "facts.json", facts)
    write(SAMPLE / pc.SAMPLE_NAME, text)
    print("Wrote %s" % SAMPLE)
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            sys.exit((write_sample if "--write-sample" in sys.argv else main)(Path(folder).resolve()))
    except (OSError, ValueError, KeyError, IndexError, RuntimeError, AttributeError, StopIteration) as exc:
        print("BROKEN: %s: %s" % (type(exc).__name__, exc))
        sys.exit(2)
