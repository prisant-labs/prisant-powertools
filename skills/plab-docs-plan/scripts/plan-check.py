#!/usr/bin/env python3
"""Check a documentation plan, after proving that every rule can fail.

USAGE
-----
  plan-check.py <plan.md> [--facts <facts.json>]
  plan-check.py --self-test

EXIT CODES
----------
  0  CLEAN     the self-test passed and the plan satisfies every rule
  1  FINDINGS  the self-test passed and at least one rule failed; each is named
  2  BROKEN    the self-test failed, or an input could not be read

Never read 2 as clean. Every run first checks the committed sample in
`examples/sample-plan/`, then breaks it once per rule and confirms that the rule
reports the break.

THE RULES (DS-01, docs plan)
----------------------------
  R1-frontmatter   every field is there, and the file is named YYYY-MM-DD_<repo>_docs-plan.md
  R2-sections      the sections are exactly SECTIONS, in order; the map only when it was detected
  R3-cells         twelve cells, each once, with a state, its evidence and what is missing
  R4-inventory     every page has one layer and one kind, and an unclassified page has a reason
  R5-gap-rows      every gap has all seven columns, with a known cell, kind and reader
  R6-ids-unique    no gap id appears twice
  R7-rank-order    the gaps are in the order that the ranking rule gives
  R8-ranking       the ranking rule is stated
  R9-mixed         each mixed page names two kinds and their headings, or the count of clean pages is right
  R10-surfaces     the surfaces without a page are all named
  R11-scope        what the plan leaves to other tools is named, and no gap is about a version number
  R12-cold-reader  every question has a result, and every failed one is named by a gap
  R13-facts        with --facts, the cells, inventory and surfaces match them
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SAMPLE = HERE.parent / "examples" / "sample-plan"
SAMPLE_NAME = "2026-12-15_sample-repo_docs-plan.md"
MAP = "Proposed Documentation Map"
SECTIONS = ["The Answer", "Gaps", "Ranking Rule", "The Twelve Cells", "Reader Needs", "Surfaces", "Agent Cold Reader", "Mixed-Kind Pages", "Inventory", MAP,
            "Out of Scope", "What I Don't Know"]
LAYERS = ["human", "technical", "agentic"]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


bp = load("build_plan", HERE / "build-plan.py")
ROOT = next(p for p in HERE.parents if (p / "lib" / "docs-kinds.py").is_file())
KINDS = json.loads((ROOT / "lib" / "docs-kinds-signals.json").read_text(encoding="utf-8"))["kinds"]
CELLS = ["%s/%s" % (layer, depth) for layer in LAYERS for depth in bp.DEPTHS]


class Plan:
    def __init__(self, text, name):
        self.name, self.text, self.front, self.sections = name, text, {}, {}
        parts = text.split("---\n", 2)
        if len(parts) == 3 and not parts[0]:
            self.front = dict(line.split(": ", 1) for line in parts[1].splitlines() if ": " in line)
        self.order, fence = [], False
        for line in text.splitlines():
            if line.startswith("```"):
                fence = not fence
            if line.startswith("## ") and not fence:
                self.order.append(line[3:])
                self.sections[line[3:]] = []
            elif self.order:
                self.sections[self.order[-1]].append(line)

    def body(self, name):
        return "\n".join(self.sections.get(name, []))

    def rows(self, name):
        lines = [x for x in self.sections.get(name, []) if x.startswith("|")][2:]
        return [[c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", x)[1:-1]] for x in lines]

    def number(self, key):
        return int(self.front[key]) if self.front.get(key, "").isdigit() else None


def r1(p, facts):
    for key in ("repo", "commit", "generated", "previous"):
        if not p.front.get(key):
            yield "the field `%s` is missing" % key
    for key, allowed in {"type": ["docs-plan"], "map-source": ["settings", "detected"], "ranking": ["depth-then-evidence"], "cell-count": ["12"]}.items():
        if p.front.get(key) not in allowed:
            yield "the field `%s` is not %s" % (key, " or ".join(allowed))
    for key in ("gap-count", "last-gap", "inventory-count"):
        if p.number(key) is None:
            yield "the field `%s` is not a number" % key
    if max([int(r[0][4:]) for r in p.rows("Gaps") if re.fullmatch(r"gap-\d+", r[0])] + [0]) > (p.number("last-gap") or 0):
        yield "a gap has a higher number than `last-gap`"
    if not re.fullmatch(r"\d{4}-\d\d-\d\d_[a-z0-9][a-z0-9-]*_docs-plan(-\d+)?\.md", p.name):
        yield "the file name `%s` is not YYYY-MM-DD_<repo>_docs-plan.md" % p.name


def r2(p, facts):
    want = [s for s in SECTIONS if s != MAP or p.front.get("map-source") == "detected"]
    if p.order != want:
        yield "the sections are %s, and should be %s" % (p.order, want)
    if not p.body("The Answer").strip():
        yield "the answer is empty"


def r3(p, facts):
    rows = p.rows("The Twelve Cells")
    if sorted(r[0] for r in rows) != sorted(CELLS):
        yield "the table does not hold each of the twelve cells once"
    for r in rows:
        if len(r) != 5 or r[2] not in ("present", "partial", "absent"):
            yield "%s has no valid state" % r[0]
        elif r[2] != "absent" and not re.search(r"`[^`]+` \([^)]+", r[3]):
            yield "%s is %s and names no file with its evidence" % (r[0], r[2])
        elif r[2] != "present" and r[4] == "-":
            yield "%s is %s and does not say what is missing" % (r[0], r[2])


def r4(p, facts):
    rows = p.rows("Inventory")
    if p.number("inventory-count") != len(rows):
        yield "the inventory has %d rows, and the frontmatter says %s" % (len(rows), p.front.get("inventory-count"))
    for r in rows:
        if len(r) != 5 or r[1] not in LAYERS or r[2] not in KINDS + ["unclassified"] or r[3] not in ("script", "sonnet"):
            yield "%s has no valid layer, kind or source" % r[0]
        elif r[2] == "unclassified" and len(r[4].split()) < 3:
            yield "%s is unclassified without a reason" % r[0]


def r5(p, facts):
    rows = p.rows("Gaps")
    if p.number("gap-count") != len(rows):
        yield "there are %d gaps, and the frontmatter says %s" % (len(rows), p.front.get("gap-count"))
    for r in rows:
        if len(r) != 7 or "-" in r or not (re.fullmatch(r"gap-\d{2,}", r[0]) and r[1] in CELLS and r[2] in KINDS and r[4] in LAYERS and r[6] in ("1", "2", "3", "4")):
            yield "the gap row %s is not complete" % r[:2]


def r6(p, facts):
    ids = [r[0] for r in p.rows("Gaps")]
    for i in sorted({i for i in ids if ids.count(i) > 1}):
        yield "the id %s appears more than once" % i


def r7(p, facts):
    rows = [r for r in p.rows("Gaps") if len(r) == 7 and r[1] in CELLS and r[6].isdigit()]
    if rows != sorted(rows, key=lambda r: bp.sort_key({"cell": r[1], "evidence_rank": int(r[6]), "proposed_path": r[3].strip("`")})):
        yield "the gaps are not in the order that the ranking rule gives"


def r8(p, facts):
    if bp.RANKING not in p.body("Ranking Rule"):
        yield "the ranking rule is not stated"


def r9(p, facts):
    body = p.body("Mixed-Kind Pages").strip()
    if body.startswith("- "):
        for line in body.splitlines():
            if len(set(re.findall(r'([a-z-]+)(?: in "|, as an entrance page)', line))) < 2:
                yield "a mixed page does not name two kinds with their headings: %s" % line
    elif not re.fullmatch(re.escape(bp.NO_MIXED).replace("%d", r"\d+"), body):
        yield "the section neither names a mixed page nor counts the clean ones"


def r10(p, facts):
    body = p.body("Surfaces")
    m = re.search(r"(\d+) surfaces?, (\d+) with a page", body)
    if not m:
        yield "the surfaces are not counted"
    elif int(m.group(1)) - int(m.group(2)) != len(re.findall(r"^- `", body, re.M)):
        yield "%s of %s surfaces have a page, and the others are not all named" % (m.group(2), m.group(1))


def r11(p, facts):
    if bp.OUT_OF_SCOPE not in p.body("Out of Scope"):
        yield "what the plan leaves to other tools is not stated"
    for r in p.rows("Gaps"):
        if "version" in r[-2] and "manifest" in r[-2]:
            yield "%s is about a version number, which another tool owns" % r[0]


def r12(p, facts):
    rows = p.rows("Agent Cold Reader")
    if not rows and "Not run." not in p.body("Agent Cold Reader"):
        yield "the section holds no results and does not say that it was not run"
    evidence = " ".join(r[5] for r in p.rows("Gaps") if len(r) == 7)
    for r in rows:
        if len(r) != 4 or r[2] not in ("pass", "fail"):
            yield "%s has no result" % r[0]
        elif r[2] == "fail" and not re.search(r"\b%s\b" % re.escape(r[0]), evidence):
            yield "%s failed, and no gap names it" % r[0]


def r13(p, facts):
    if facts is None:
        return
    if {r[0]: r[2] for r in p.rows("The Twelve Cells") if len(r) == 5} != {c["cell"]: c["state"] for c in facts["cells"]}:
        yield "the cell states differ from the facts"
    if [r[0].strip("`") for r in p.rows("Inventory")] != [r["path"] for r in facts["inventory"]]:
        yield "the inventory differs from the facts"
    if not re.search(r"^%d surfaces?, %d with a page" % (facts["surfaces"]["count"], facts["surfaces"]["pages"]), p.body("Surfaces"), re.M):
        yield "the surface counts differ from the facts"
    if not facts["mixed"]["pages"] and bp.NO_MIXED % facts["mixed"]["clean"] not in p.body("Mixed-Kind Pages"):
        yield "the count of clean pages differs from the facts"


RULES = {"R1-frontmatter": r1, "R2-sections": r2, "R3-cells": r3, "R4-inventory": r4, "R5-gap-rows": r5, "R6-ids-unique": r6, "R7-rank-order": r7, "R8-ranking": r8,
         "R9-mixed": r9, "R10-surfaces": r10, "R11-scope": r11, "R12-cold-reader": r12, "R13-facts": r13}


def check(text, name, facts=None):
    plan = Plan(text, name)
    return ["%s: %s" % (rule, message) for rule, test in RULES.items() for message in test(plan, facts)]


def swap_gaps(text):
    rows = re.findall(r"^\| gap-.*$", text, re.M)
    return text.replace(rows[0], "@@").replace(rows[-1], rows[0]).replace("@@", rows[-1])


def drop(pattern):
    return lambda t: re.sub(pattern, "", t, count=1, flags=re.M)


def put(old, new):
    def change(t):
        if old not in t:
            raise ValueError("the sample no longer holds %r" % old)
        return t.replace(old, new, 1)
    return change


BREAKS = {
    "R1-frontmatter": drop(r"^commit: .*\n"),
    "R2-sections": drop(r"^## Reader Needs\n"),
    "R3-cells": drop(r"^\| human/trust \|.*\n"),
    "R4-inventory": drop(r"^\| `README\.md` \| human \|.*\n"),
    "R5-gap-rows": lambda t: re.sub(r"^(\| gap-01 \| [^|]+ \|) [^|]+ \|", r"\1 - |", t, count=1, flags=re.M),
    "R6-ids-unique": put("| gap-02 |", "| gap-01 |"),
    "R7-rank-order": swap_gaps,
    "R8-ranking": put("Gaps are ordered by depth", "Gaps are listed"),
    "R9-mixed": lambda t: re.sub(r'; reference in "[^\n]*', "", t, count=1),
    "R10-surfaces": drop(r"^- `[^`]+` has no page\..*\n"),
    "R11-scope": put("/plab-docs-refresh", "another skill"),
    "R12-cold-reader": lambda t: t.replace("question rq-01 ", "a question "),
    "R13-facts": put("| human/use | Can a person use it correctly the first time? | partial |", "| human/use | Can a person use it correctly the first time? | present |"),
}


def self_test():
    text = (SAMPLE / SAMPLE_NAME).read_text(encoding="utf-8")
    facts = json.loads((SAMPLE / "facts.json").read_text(encoding="utf-8"))
    problems = ["the sample is not clean: " + f for f in check(text, SAMPLE_NAME, facts)]
    problems += ["%s has no break" % r for r in RULES if r not in BREAKS]
    for rule, change in BREAKS.items():
        broken = change(text)
        if broken == text:
            problems.append("the break for %s changes nothing" % rule)
        elif not any(f.startswith(rule + ":") for f in check(broken, SAMPLE_NAME, facts)):
            problems.append("%s does not report its own break" % rule)
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check a documentation plan.")
    ap.add_argument("plan", nargs="?")
    ap.add_argument("--facts")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    try:
        problems = self_test()
        if problems:
            print("BROKEN: the rules could not be proved:\n" + "\n".join("  - " + p for p in problems))
            return 2
        if args.self_test:
            print("OK: %d rules, %d canaries failed when their rule was broken" % (len(RULES), len(BREAKS)))
            return 0
        if not args.plan:
            print("BROKEN: give a plan to check, or --self-test")
            return 2
        facts = json.loads(Path(args.facts).read_text(encoding="utf-8")) if args.facts else None
        found = check(Path(args.plan).read_text(encoding="utf-8"), Path(args.plan).name, facts)
    except (OSError, ValueError, KeyError, IndexError) as exc:
        print("BROKEN: %s: %s" % (type(exc).__name__, exc))
        return 2
    if found:
        print("FINDINGS: %d\n%s" % (len(found), "\n".join("  " + f for f in found)))
        return 1
    print("CLEAN: canary proved, %s satisfies every rule" % args.plan)
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
