#!/usr/bin/env python3
"""Tests for lib/docs-kinds.py and its signals file.

Exit 0 when every check passes, 1 when one fails, and 2 when the test itself could not run.

The classifier's own self-test proves that each rule matters. This file proves the parts
inside a rule: every heading word, verb, column, phrase and path pattern in the signals
file has an example here, and removing that entry must change the answer for its example.
"""

from __future__ import annotations

import copy
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GUIDE = HERE.parent / "references" / "documentation-guide.md"
EXAMPLES = HERE.parent / "docs" / "documentation-examples.md"
results = []

W = "These words only fill the section so that it is long enough to count. " * 4

# One example for each entry of the signals file, written by hand and in the same order.
HEADINGS = {
    "h-tutorial": ["Tutorial: the first hour", "A walkthrough of one run", "Build your first page", "What you built"],
    "h-howto": ["How to move a file", "⚡ Quick start", "Getting started", "Installing on Windows", "Set up the folder", "Usage", "Steps",
                "Before you start", "When to Use", "Troubleshooting", "When it does not work"],
    "h-reference": ["Synopsis", "Flags", "Options", "Arguments", "Parameters", "Commands", "Configuration", "Settings", "Reference files", "API", "Fields", "Schema", "Exit codes"],
    "h-explanation": ["Why files are kept", "Background", "Design", "Rationale", "How It Works", "How the skills fit together", "When NOT to Use", "Concepts", "Overview"],
}
PATHS = {
    "p-changelog": ["CHANGELOG.md", "RELEASES.md", "docs/releases/v1.md", "skills/x/HISTORY.md"],
    "p-agent": ["AGENTS.md", "CLAUDE.md", "GEMINI.md", ".claude/rules/a.md"],
    "p-skill": ["skills/x/SKILL.md", "skills/x/references/a.md"],
    "p-decision": ["docs/adr/1.md", "docs/decisions/1.md", "docs/internal/decisions/1.md"],
    "p-tutorial": ["docs/tutorials/a.md"],
    "p-reference": ["docs/skills/x/reference.md", "docs/commands/x/reference.md"],
    "p-entrance": ["README.md", "docs/skills/x/README.md", "docs/commands/x/README.md"],
}
VERBS = ("run open create add install copy save click set type select choose start stop edit check press enter use "
         "switch review answer wait write read delete commit merge").split()
COLUMNS = ["Flag", "Option", "Field", "Argument", "Default", "Name", "Type", "Value", "Exit code"]
PHRASES = ["you will", "we will", "let's", "by the end"]


def check(name, ok, detail=""):
    results.append(bool(ok))
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  (%s)" % (detail,)))


def load():
    spec = importlib.util.spec_from_file_location("docs_kinds", HERE / "docs-kinds.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def each_entry_matters(dk, raw, name, entries, examples, locate):
    """Every example is recognised, and stops being recognised when its own entry is removed."""
    check("%s: one example for each entry" % name, len(entries) == len(examples), "%d entries, %d examples" % (len(entries), len(examples)))
    full, bad = dk.prepare(copy.deepcopy(raw)), []
    for i, (path, text, rule) in enumerate(examples):
        def found(sig):
            if rule.startswith("p-"):
                hit = dk.path_rule(path, sig, frozenset())
                return bool(hit) and hit["rule"] == rule
            return any(s["rule"] == rule for s in dk.classify(path, text, signals=sig)["sections"])
        if not found(full):
            bad.append("entry %d is not recognised" % (i + 1))
            continue
        less = copy.deepcopy(raw)
        del locate(less)[i]
        if found(dk.prepare(less)):
            bad.append("entry %d can be removed without a change" % (i + 1))
    check("%s: removing any entry changes the answer for its example" % name, not bad, bad)


def guide_kinds(text):
    part = re.search(r"^## The eight types$(.*?)^## ", text, re.M | re.S)
    return {h.strip().lower().replace(" ", "-") for h in re.findall(r"^### (.+)$", part.group(1), re.M)} if part else set()


def examples_wrong(dk, sig, text):
    """Each type in the guide names this repository's best page of that type; say which do not hold."""
    part = re.search(r"^## The eight types$(.*?)^## ", text, re.M | re.S)
    bad = []
    for name, body in re.findall(r"^### (.+?)$(.*?)(?=^### |\Z)", part.group(1), re.M | re.S):
        links = re.findall(r"^- \*\*Best example here:\*\* \[[^\]]+\]\(\.\./([^)#]+)\)", body, re.M)
        want = name.strip().lower().replace(" ", "-")
        page = GUIDE.parent.parent / links[0] if len(links) == 1 else None
        if not page or not page.is_file():
            bad.append("%s names %d page(s), or a missing one" % (want, len(links)))
            continue
        got = dk.classify(links[0], page.read_text(encoding="utf-8"), signals=sig)
        if got["kind"] != want or got["mixed"]:
            bad.append("%s: %s is %s%s" % (want, links[0], got["kind"], ", mixed" if got["mixed"] else ""))
    return bad


def guide_picks(text):
    """The page the guide names as the best example of each type, from the repository's root."""
    part = re.search(r"^## The eight types$(.*?)^## ", text, re.M | re.S)
    return {name.strip().lower(): (re.findall(r"^- \*\*Best example here:\*\* \[[^\]]+\]\(\.\./([^)#]+)\)", body, re.M) or [None])[0]
            for name, body in re.findall(r"^### (.+?)$(.*?)(?=^### |\Z)", part.group(1), re.M | re.S)}


def shown_wrong(guide, shown):
    """The examples page repeats the guide's picks and quotes each one. Say which pick or quotation no longer holds."""
    root = GUIDE.parent.parent
    part = {h.strip().lower(): b for h, b in re.findall(r"^## (.+?)$(.*?)(?=^## |\Z)", shown, re.M | re.S)}
    bad = []
    for name, pick in guide_picks(guide).items():
        body = part.get(name, "")
        link = re.search(r"^\*\*Page:\*\* \[[^\]]+\]\(([^)#]+)\)$", body, re.M)
        page = (EXAMPLES.parent / link.group(1)).resolve() if link else None
        if not page or not pick or page != (root / pick).resolve():
            bad.append("%s: the examples page does not name the guide's example, %s" % (name, pick))
            continue
        quotes = re.findall(r"^```text\n(.*?)\n```$", body, re.M | re.S)
        if not quotes:
            bad.append("%s: nothing is quoted from %s" % (name, pick))
        real = page.read_text(encoding="utf-8")
        bad += ["%s: %s no longer holds the quoted text: %s" % (name, pick, q[:60]) for q in quotes if q not in real]
    return bad


def main():
    dk = load()
    raw = json.loads((HERE / "docs-kinds-signals.json").read_text(encoding="utf-8"))

    def of(sig, group, rule):
        return next(r for r in sig[group] if r["rule"] == rule)

    for rule, headings in HEADINGS.items():
        each_entry_matters(dk, raw, rule, of(raw, "heading_rules", rule)["words"], [("a.md", "# A\n\n## %s\n\n%s" % (h, W), rule) for h in headings],
                           lambda s, rule=rule: of(s, "heading_rules", rule)["words"])
    for rule, paths in PATHS.items():
        each_entry_matters(dk, raw, rule, of(raw, "path_rules", rule)["globs"], [(p, W, rule) for p in paths], lambda s, rule=rule: of(s, "path_rules", rule)["globs"])
    each_entry_matters(dk, raw, "verbs", raw["imperative_verbs"],
                       [("a.md", "# A\n\n" + "".join("%d. **%s** the thing that this step of the page names here.\n" % (n, v.title()) for n in (1, 2, 3)), "b-steps") for v in VERBS],
                       lambda s: s["imperative_verbs"])
    each_entry_matters(dk, raw, "columns", of(raw, "body_rules", "b-table")["columns"],
                       [("a.md", "# A\n\n| %s | Meaning |\n|---|---|\n" % c + "| `a` | one of several things that this page lists |\n" * 3, "b-table") for c in COLUMNS],
                       lambda s: of(s, "body_rules", "b-table")["columns"])
    each_entry_matters(dk, raw, "phrases", of(raw, "body_rules", "b-you-will")["phrases"],
                       [("a.md", "# A\n\n%s see it, and %s see it again. %s" % (p, p, W), "b-you-will") for p in PHRASES], lambda s: of(s, "body_rules", "b-you-will")["phrases"])

    sig = dk.prepare(copy.deepcopy(raw))
    prose = "The store keeps one file for each day, because a day is what people look for. " * 12
    got = dk.classify("a.md", "# A\n\n## Why files are kept\n\n" + W + "\n\n## The store\n\n" + prose, signals=sig)
    check("plain prose never makes an answer certain", got["kind"] == "explanation" and got["confidence"] == "uncertain", got)
    got = dk.classify("a.md", "# A\n\n## Options\n\n" + W + "\n\n## Notes\n\n- " + W * 3, signals=sig)
    check("a page that is mostly unrecognised is uncertain", got["kind"] == "reference" and got["confidence"] == "uncertain", got)
    got = dk.classify("a.md", "# A\n\n## Options\n\n" + W, signals=sig)
    check("a page of one strong kind is certain", got["kind"] == "reference" and got["confidence"] == "high" and not got["mixed"], got)
    got = dk.classify("a.md", "# A\n\n```markdown\n## Options\n```\n\n## Why files are kept\n\n" + W, signals=sig)
    check("a heading inside a fence is not a heading", [s["heading"] for s in got["sections"]] == ["Why files are kept"], got)
    got = dk.classify("README.md", "# A\n\n## Quick start\n\n" + W + "\n\n## Options\n\n" + W * 2, signals=sig)
    check("a README stays a how-to and is reported as mixed when it has drifted", got["kind"] == "how-to" and got["mixed"]
          and {k["kind"] for k in got["kinds_found"]} == {"how-to", "reference"}, got)
    got = dk.classify("README.md", "# A\n\n## Quick start\n\n" + W + "\n\n## When NOT to Use\n\n" + W, signals=sig)
    check("a README may say when to use something else", not got["mixed"], got)

    text = GUIDE.read_text(encoding="utf-8")
    check("the guide and the signals file name the same kinds", guide_kinds(text) == set(raw["kinds"]), guide_kinds(text) ^ set(raw["kinds"]))
    check("a kind missing from the guide is noticed", guide_kinds(text.replace("### Tutorial\n", "", 1)) ^ set(raw["kinds"]) == {"tutorial"})

    wrong = examples_wrong(dk, sig, text)
    check("the guide's best example of each type exists and is of that type", not wrong, wrong)
    check("an example that is missing is noticed", len(examples_wrong(dk, sig, text.replace("](../CHANGELOG.md)", "](../NONE.md)"))) == len(wrong) + 1 or wrong)
    check("an example of another type is noticed", len(examples_wrong(dk, sig, text.replace("](../CHANGELOG.md)", "](../AGENTS.md)"))) == len(wrong) + 1 or wrong)

    shown = EXAMPLES.read_text(encoding="utf-8")
    wrong = shown_wrong(text, shown)
    check("the examples page names the guide's examples and quotes them as they are", not wrong, wrong)
    check("an example that differs from the guide's is noticed", len(shown_wrong(text, shown.replace("](../CHANGELOG.md)", "](../README.md)"))) == len(wrong) + 1 or wrong)
    check("a quotation that has changed is noticed", len(shown_wrong(text, shown.replace("A newcomer stops there.", "A newcomer goes on."))) == len(wrong) + 1 or wrong)
    check("a type that is left out is noticed", len(shown_wrong(text, shown.replace("## Changelog\n", "## Notes\n"))) == len(wrong) + 1 or wrong)

    def run(*args):
        r = subprocess.run([sys.executable, str(HERE / "docs-kinds.py"), *map(str, args)], capture_output=True, text=True, encoding="utf-8")
        return r.returncode, r.stdout

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "one.md").write_text("# A\n\n## Options\n\n" + W, encoding="utf-8")
        (tmp / "two.md").write_text("# A\n\n## How to move a file\n\n" + W + "\n\n## Options\n\n" + W, encoding="utf-8")
        code, said = run("classify", "one.md", "--root", tmp, "--json")
        check("one clean page exits 0", code == 0 and json.loads(said)[0]["kind"] == "reference", said)
        code, said = run("classify", "two.md", "--root", tmp)
        check("a mixed page exits 1 and names its headings", code == 1 and "how-to: How to move a file" in said and "reference: Options" in said, said)
        code, said = run("classify", "none.md", "--root", tmp)
        check("a missing file exits 2", code == 2 and "BROKEN" in said, said)
        less = copy.deepcopy(raw)
        less["body_rules"] = [r for r in less["body_rules"] if r["rule"] != "b-steps"]
        (tmp / "less.json").write_text(json.dumps(less), encoding="utf-8")
        code, said = run("--self-test", "--signals-file", tmp / "less.json")
        check("the self-test names a rule that was removed", code == 2 and "b-steps" in said, said)
        code, said = run("--signals", "--signals-file", tmp / "absent.json")
        check("a missing signals file exits 2 and is named", code == 2 and "absent.json" in said, said)
    code, said = run("--signals")
    check("--signals prints every rule", code == 0 and said.split() == dk.rule_names(raw), said)

    failed = results.count(False)
    print("%d checks, %d failed" % (len(results), failed))
    return 1 if failed else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, AttributeError, StopIteration) as exc:
        print("BROKEN: %s: %s" % (type(exc).__name__, exc))
        sys.exit(2)
