#!/usr/bin/env python3
"""Say which of the eight kinds of documentation page a file is, without a model.

USAGE
-----
  docs-kinds.py classify <file>... [--root <dir>] [--json] [--signals-file <json>]
  docs-kinds.py --signals [--signals-file <json>]      print the rule names
  docs-kinds.py --self-test [--signals-file <json>]

Every signal is data, in `lib/docs-kinds-signals.json`. The kinds themselves are
defined for people in `references/documentation-guide.md`.

HOW A PAGE GETS ITS KIND
------------------------
  1. A path rule decides: a file named CHANGELOG.md is a changelog. A README is an
     entrance page, so it is a how-to whatever it holds, but its sections are still
     read, so that one that has drifted is reported as mixed. It may say when to use
     something else, which the rule's `allow` list holds.
  2. Otherwise each section gets a kind from its heading, or, when the heading
     says nothing, from its body: numbered steps, a table of options, "we will".
     Long plain prose counts as explanation, and only as weak evidence.
  3. The page is the kind that holds the most words. The answer is `high` only when
     strong evidence for that kind holds most of the recognised words, and at least
     half of the page was recognised. Anything else is `uncertain`.
  4. A page is `mixed` when a second kind holds a real part of it: at least
     `mixed_min_words` words and `mixed_min_share` of the whole page.

This is a first guess from shape. A reader settles an uncertain page. Fenced code
and frontmatter are never read as prose.

EXIT CODES
----------
  0  every file was classified and none mixes kinds
  1  at least one page mixes kinds
  2  BROKEN: a rule could not be proved, or an input could not be read

Never read 2 as clean. Every run first proves that each rule matters.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import sys
from pathlib import Path

SIGNALS = Path(__file__).resolve().parent / "docs-kinds-signals.json"
FENCE = re.compile(r"^\s*(```+|~~~+)")
HEADING = re.compile(r"^(#{1,3})\s+(.+?)\s*#*$")


class Broken(Exception):
    pass


def prepare(data):
    """Compile the heading rules of a loaded signals file, and insist on every part of it."""
    for rule in data["heading_rules"]:
        rule["re"] = re.compile(("^" if rule["at"] == "start" else r"\b") + "(?:%s)" % "|".join(rule["words"]) + r"\b", re.I)
    for key in ("kinds", "diataxis", "path_rules", "body_rules", "prose_rule", "imperative_verbs", "thresholds"):
        data[key]
    return data


def load_signals(path=None):
    path = Path(path or SIGNALS)
    try:
        return prepare(json.loads(path.read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError, re.error) as exc:
        raise Broken("cannot read the signals in %s: %s: %s" % (path, type(exc).__name__, exc))


def rule_names(sig):
    return [r["rule"] for k in ("path_rules", "heading_rules", "body_rules") for r in sig[k]] + [sig["prose_rule"]["rule"], "mixed", "empty"]


def sections(text):
    """The page split at its headings, as dicts; text inside a fence is left out."""
    lines = text.splitlines()
    start = 0
    if lines and lines[0].strip() == "---":
        for i, line in enumerate(lines[1:], 1):
            if line.strip() == "---":
                start = i + 1
                break
    out, fence = [{"heading": "", "line": 1, "body": []}], None
    for number, line in enumerate(lines[start:], start + 1):
        m = FENCE.match(line)
        if fence:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence):
                fence = None
            continue
        if m:
            fence = m.group(1)
            continue
        h = HEADING.match(line)
        if h:
            out.append({"heading": h.group(2), "line": number, "body": []})
        else:
            out[-1]["body"].append(line)
    return out


def steps(body, verbs):
    """The longest run of numbered items that each begin with a verb. Indented lines belong to their item."""
    best = run = 0
    for line in body:
        m = re.match(r"^\d+[.)]\s+[*_`\"]*([A-Za-z]+)", line)
        if m:
            run = run + 1 if m.group(1).lower() in verbs else 0
            best = max(best, run)
        elif line.strip() and not line.startswith((" ", "\t")):
            run = 0
    return best


def has_table(body, rule):
    rows = [line for line in body if line.lstrip().startswith("|")]
    head = [c.strip(" *`").lower() for c in rows[0].split("|")] if rows else []
    return len(rows) - 2 >= rule["min_rows"] and any(re.search(r"\b%s\b" % c, cell) for c in rule["columns"] for cell in head)


def section_kind(sec, sig, disabled):
    heading = re.sub(r"^\W+", "", sec["heading"])  # an emoji or a backtick before the words says nothing
    for r in sig["heading_rules"]:
        if r["rule"] not in disabled and r["re"].search(heading):
            return r["kind"], r["rule"]
    text = "\n".join(sec["body"])
    for r in sig["body_rules"]:
        if r["rule"] in disabled:
            continue
        hit = (steps(sec["body"], set(sig["imperative_verbs"])) >= r["min_items"] if r["rule"] == "b-steps"
               else has_table(sec["body"], r) if r["rule"] == "b-table"
               else sum(len(re.findall(r"\b%s\b" % re.escape(p), text, re.I)) for p in r["phrases"]) >= r["min_hits"])
        if hit:
            return r["kind"], r["rule"]
    prose = sig["prose_rule"]
    if prose["rule"] not in disabled and len(text.split()) >= prose["min_words"] and not re.search(r"^\s*(?:[-*|]|\d+[.)])\s", text, re.M):
        return prose["kind"], prose["rule"]
    return None, None


def path_rule(path, sig, disabled):
    for r in sig["path_rules"]:
        if r["rule"] not in disabled and any(fnmatch.fnmatchcase(path, g) for g in r["globs"]) and path.rsplit("/", 1)[-1] not in r.get("except", []):
            return r
    return None


def classify(path, text, disabled=frozenset(), signals=None):
    sig = signals or load_signals()
    limit, weak = sig["thresholds"], sig["prose_rule"]["rule"]
    out = {"path": path, "kind": "unclassified", "confidence": "uncertain", "unclassified_reason": "", "sections": [], "kinds_found": [], "mixed": False}
    if "empty" not in disabled and not text.strip():
        out["unclassified_reason"] = "file has no text content"
        return out
    role = path_rule(path, sig, disabled)
    if role:
        out.update(kind=role["kind"], confidence="high")
        if not role.get("read_sections"):
            return out
    strong, total, page = {}, {}, 0
    for sec in sections(text):
        words = len(" ".join(sec["body"]).split())
        if words < limit["ignore_under_words"]:
            continue
        page += words
        kind, rule = section_kind(sec, sig, disabled)
        if role and sec["heading"].lower() in role.get("allow", []):
            kind, rule = role["kind"], role["rule"]
        out["sections"].append({"heading": sec["heading"], "line": sec["line"], "kind": kind, "rule": rule, "words": words})
        if kind:
            total[kind] = total.get(kind, 0) + words
            if rule != weak:
                strong[kind] = strong.get(kind, 0) + words
    words = sum(total.values())
    real = {k for k in sig["diataxis"] if strong.get(k, 0) >= limit["mixed_min_words"] and strong[k] / page >= limit["mixed_min_share"]}
    out["kinds_found"] = [{"kind": k, "headings": [s["heading"] for s in out["sections"] if s["kind"] == k and s["rule"] != weak]} for k in sig["diataxis"] if k in strong or role and k == role["kind"]]
    out["mixed"] = "mixed" not in disabled and len(real | ({role["kind"]} if role else set())) > 1
    if role:
        return out
    if not total:
        out["unclassified_reason"] = "no heading or body signal matched"
        return out
    out["kind"] = top = max(sorted(total), key=lambda k: total[k])
    if strong.get(top, 0) / words >= limit["page_high_share"] and words / page >= limit["recognised_share"]:
        out["confidence"] = "high"
    return out


# ---------------------------------------------------------------- the self-test

W = "These words only fill the section so that it is long enough to count. " * 4
TABLE = "| Field | Meaning |\n|---|---|\n" + "| `a` | the first of several things that this page lists |\n" * 4
STEPS = "1. Open the page that lists every one of your projects.\n2. Select the project that you want to change today.\n3. Save the project, and then close the page again.\n"
PROSE = "The store keeps one file for each day, because a day is what people look for. " * 7

# rule: (path, text that needs the rule, expected, path, lookalike text, what the lookalike must not be)
CANARIES = {
    "p-changelog": ("CHANGELOG.md", "# Log\n\n" + W, "changelog", "docs/CHANGELOG-policy.md", "# Policy\n\n" + W, "changelog"),
    "p-agent": ("AGENTS.md", "# A\n\n" + W, "agent-instructions", "docs/AGENTS.md", "# A\n\n" + W, "agent-instructions"),
    "p-skill": ("skills/x/references/a.md", "# A\n\n" + W, "skill-reference", "docs/skills/x/notes.md", "# A\n\n" + W, "skill-reference"),
    "p-decision": ("docs/decisions/0001-a.md", "# A\n\n" + W, "decision-record", "docs/internal/decisions/README.md", "# A\n\n" + W, "decision-record"),
    "p-tutorial": ("docs/tutorials/a.md", "# A\n\n" + W, "tutorial", "docs/tutorials/examples/x/README.md", "# A\n\n" + W, "tutorial"),
    "p-reference": ("docs/skills/x/reference.md", "# A\n\n" + W, "reference", "docs/skills/x/notes.md", "# A\n\n" + W, "reference"),
    "p-entrance": ("README.md", "# A\n\n## Why it exists\n\n" + W, "how-to", "lib/README.md", "# A\n\n## Why it exists\n\n" + W, "how-to"),
    "h-tutorial": ("a.md", "# A\n\n## Build your first page\n\n" + W, "tutorial", "a.md", "# A\n\n## Learn more\n\n" + W, "tutorial"),
    "h-howto": ("a.md", "# A\n\n## How to move a file\n\n" + W, "how-to", "a.md", "# A\n\n## Knowing how to wait\n\n" + W, "how-to"),
    "h-reference": ("a.md", "# A\n\n## Options\n\n" + W, "reference", "a.md", "# A\n\n## Our options in March\n\n" + W, "reference"),
    "h-explanation": ("a.md", "# A\n\n## Why files are kept\n\n" + W, "explanation", "a.md", "# A\n\n## The whys and wherefores\n\n" + W, "explanation"),
    "b-steps": ("a.md", "# A\n\n" + STEPS, "how-to", "a.md", "# A\n\n" + re.sub(r"Open|Select|Save", "Apples", STEPS), "how-to"),
    "b-table": ("a.md", "# A\n\n" + TABLE, "reference", "a.md", "# A\n\n" + "\n".join(TABLE.splitlines()[:4]) + "\n\n" + W[:80], "reference"),
    "b-you-will": ("a.md", "# A\n\nFirst we will open it. Then you will see the page. " + W, "tutorial", "a.md", "# A\n\nThen you will see the page. " + W, "tutorial"),
    "b-prose": ("a.md", "# A\n\n" + PROSE, "explanation", "a.md", "# A\n\n" + PROSE[:300], "explanation"),
    "empty": ("a.md", " \n", "file has no text content", "a.md", "# A\n", "file has no text content"),
    "mixed": ("a.md", "# A\n\n## How to move a file\n\n" + W + "\n\n## Options\n\n" + W, "mixed",
              "a.md", "# A\n\n## How to move a file\n\n" + W * 4 + "\n\n## Options\n\n" + " ".join(W.split()[:30]), "mixed"),
}


def outcome(result, want):
    if want == "mixed":
        return "mixed" if result["mixed"] else "single"
    return result["unclassified_reason"] if " " in want else result["kind"]


def self_test(sig):
    problems, names = [], set(rule_names(sig))
    problems += ["%s has no test of its own" % n for n in sorted(names - set(CANARIES))]
    problems += ["%s is missing from the signals file" % n for n in sorted(set(CANARIES) - names)]
    for rule in sorted(names & set(CANARIES)):
        path, text, want, path2, lookalike, never = CANARIES[rule]
        if outcome(classify(path, text, signals=sig), want) != want:
            problems.append("%s does not recognise its own example" % rule)
        elif outcome(classify(path, text, {rule}, sig), want) == want:
            problems.append("%s changes nothing: its example passes without it" % rule)
        if outcome(classify(path2, lookalike, signals=sig), never) == never:
            problems.append("%s also matches a page it should not" % rule)
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description="Say which kind of documentation page each file is.")
    ap.add_argument("step", nargs="?", choices=["classify"])
    ap.add_argument("files", nargs="*")
    ap.add_argument("--root", default=".", help="the folder that the paths are relative to")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--signals", action="store_true", help="print the rule names")
    ap.add_argument("--signals-file")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    try:
        sig = load_signals(args.signals_file)
        problems = self_test(sig)
        if problems:
            raise Broken("the rules could not be proved:\n" + "\n".join("  - " + p for p in problems))
        if args.self_test:
            print("OK: %d rules, %d canaries failed when their rule was removed" % (len(CANARIES), len(CANARIES)))
            return 0
        if args.signals:
            print("\n".join(rule_names(sig)))
            return 0
        if not args.step or not args.files:
            raise Broken("give `classify` and at least one file, --signals or --self-test")
        found = []
        for name in args.files:
            rel = Path(name).as_posix()
            found.append(classify(rel, (Path(args.root) / name).read_text(encoding="utf-8"), signals=sig))
    except (Broken, OSError, UnicodeDecodeError) as exc:
        print("BROKEN: %s" % exc)
        return 2
    if args.json:
        print(json.dumps(found, indent=2, ensure_ascii=False))
    else:
        for f in found:
            print("%-18s %-9s %s%s" % (f["kind"], f["confidence"], f["path"], " (%s)" % f["unclassified_reason"] if f["unclassified_reason"] else ""))
            if f["mixed"]:
                for k in f["kinds_found"]:
                    print("    %s: %s" % (k["kind"], ", ".join(k["headings"]) or "because of its file name"))
    return 1 if any(f["mixed"] for f in found) else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
