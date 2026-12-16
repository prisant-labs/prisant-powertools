#!/usr/bin/env python3
"""Check that each skill has its three documentation pages, after proving every rule can fail.

USAGE
-----
  skill-docs-check.py [--repo <root>]
  skill-docs-check.py --self-test

EXIT CODES
----------
  0  CLEAN     the self-test passed and every skill checked has its three pages
  1  FINDINGS  the self-test passed and at least one rule failed; each is named
  2  BROKEN    the self-test failed, or the repository could not be read

Never read 2 as clean.

THE RULES (DS-03 AC-14, three pages for each skill)
---------------------------------------------------
For each `skills/<name>/`, in `docs/skills/<name>/`:

  S1  README.md, reference.md and examples.md exist, each with a title and text
  S2  README.md links to the other two, and each of them links back
  S3  reference.md names every flag in the skill's `argument-hint`, and every
      file in its `scripts/` folder except the tests
  S4  examples.md has at least three `##` sections that each show a fenced block
      and carry an `<!-- outcome: ... -->` comment saying how the run ended, and
      at least one run did not end in `ok`
  S5  a skill listed in OLDER has a folder, and still fails one of S1 to S4

OLDER names the skills that predate the rule. S1 to S4 skip them, and S5 makes the
list shrink: converting a skill's pages means deleting its name here.

The check cannot tell whether an example is real or a page is good. A reviewer does.
"""

from __future__ import annotations

import argparse
import re
import sys
import tempfile
from pathlib import Path

OLDER = {
    "plab-ai-review", "plab-audit", "plab-continue-session", "plab-current-status", "plab-guide", "plab-init-project",
    "plab-org-profile-readme", "plab-project-pulse", "plab-release-plan", "plab-resolve-open-items", "plab-ship", "plab-spec",
    "plab-strategy-brief", "plab-usage-audit", "plab-wrap-session",
}
PAGES = ("README.md", "reference.md", "examples.md")
OUTCOMES = ("ok", "empty", "refused", "failed")
FENCE = re.compile(r"^(`{3,}|~{3,})[^\n]*\n.*?^\1[`~]*[ \t]*$", re.M | re.S)
FLAG = re.compile(r"(?<![\w-])--[a-z][a-z0-9-]*")


def named(text, word):
    """The word appears as itself, not as part of a longer name."""
    return re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(word), text) is not None


def links(text):
    return {t.split("#")[0] for t in re.findall(r"\]\(([^)\s]+)\)", FENCE.sub("", text))}


def argument_hint(skill):
    front = skill.read_text(encoding="utf-8").split("\n---", 1)[0]
    m = re.search(r"^argument-hint:[ ]*(.*)$", front, re.M)
    return m.group(1) if m else ""


def example_sections(text):
    """Each `##` section as (has a fenced block, outcome or None). A heading inside a fence is not one."""
    blank = FENCE.sub(lambda m: "\x00FENCE" + "\n" * m.group(0).count("\n"), text)
    out = []
    for part in re.split(r"^## ", blank, flags=re.M)[1:]:
        m = re.search(r"<!-- outcome: ([a-z]+) -->", part)
        out.append(("\x00FENCE" in part, m.group(1) if m else None))
    return out


def check_skill(repo, name):
    folder, skill, bad, text = repo / "docs" / "skills" / name, repo / "skills" / name, [], {}
    for page in PAGES:
        path = folder / page
        if not path.is_file():
            bad.append("S1 docs/skills/%s/%s does not exist" % (name, page))
            continue
        text[page] = path.read_text(encoding="utf-8")
        title, _, body = text[page].partition("\n")
        if not title.startswith("# ") or not body.strip():
            bad.append("S1 docs/skills/%s/%s needs a title on its first line and text under it" % (name, page))
    if len(text) < len(PAGES):
        return bad

    for page in PAGES[1:]:
        if page not in links(text["README.md"]):
            bad.append("S2 docs/skills/%s/README.md does not link to %s" % (name, page))
        if "README.md" not in links(text[page]):
            bad.append("S2 docs/skills/%s/%s does not link back to README.md" % (name, page))

    for flag in sorted(set(FLAG.findall(argument_hint(skill / "SKILL.md")))):
        if not named(text["reference.md"], flag):
            bad.append("S3 docs/skills/%s/reference.md does not name the flag %s" % (name, flag))
    for script in sorted(p.name for p in (skill / "scripts").glob("*") if p.is_file() and not p.name.startswith("test-")):
        if not named(text["reference.md"], script):
            bad.append("S3 docs/skills/%s/reference.md does not name the script %s" % (name, script))

    runs = example_sections(text["examples.md"])
    unknown = sorted({o for _, o in runs if o is not None and o not in OUTCOMES})
    if unknown:
        bad.append("S4 docs/skills/%s/examples.md has an outcome that is not one of %s: %s" % (name, ", ".join(OUTCOMES), ", ".join(unknown)))
    shown = [o for fenced, o in runs if fenced and o in OUTCOMES]
    if len(shown) < 3:
        bad.append("S4 docs/skills/%s/examples.md shows %d run(s) with output and an outcome, and needs 3" % (name, len(shown)))
    if shown and all(o == "ok" for o in shown):
        bad.append("S4 docs/skills/%s/examples.md shows no run that was empty, refused or failed" % name)
    return bad


def check(repo, older):
    repo = Path(repo)
    names = sorted(p.parent.name for p in (repo / "skills").glob("*/SKILL.md"))
    if not names:
        raise OSError("no skills/*/SKILL.md under %s" % repo)
    bad = []
    for name in names:
        found = check_skill(repo, name)
        if name not in older:
            bad += found
        elif not found:
            bad.append("S5 %s now has its three pages, so delete it from OLDER in scripts/skill-docs-check.py" % name)
    bad += ["S5 OLDER names %s, and there is no such skill" % name for name in sorted(older - set(names))]
    return names, bad


# ---------------------------------------------------------------- the self-test

RUN = "## How to %s\n\n<!-- outcome: %s -->\n\n```text\n## not a heading\noutput\n```\n\n"
GOOD = {
    "skills/plab-new/SKILL.md": '---\nname: plab-new\nargument-hint: "[--all] [--out <path>]"\n---\n\n# New\n',
    "skills/plab-new/scripts/make.py": "",
    "skills/plab-new/scripts/test-make.py": "",
    "docs/skills/plab-new/README.md": "# New\n\nSee the [reference](reference.md) and the [examples](examples.md#first).\n",
    "docs/skills/plab-new/reference.md": "# New reference\n\nSee [how to use it](README.md). It takes `--all` and `--out <path>`, and runs `make.py`.\n",
    "docs/skills/plab-new/examples.md": "# New examples\n\nSee [how to use it](README.md).\n\n" + RUN % ("a", "ok") + RUN % ("b", "ok") + RUN % ("c", "refused"),
    "skills/plab-old/SKILL.md": "---\nname: plab-old\n---\n\n# Old\n",
    "docs/skills/plab-old/README.md": "# Old\n\nOne page.\n",
}
D = "docs/skills/plab-new/"
BREAKS = [
    ("S1", D + "reference.md", None, None),
    ("S1", D + "reference.md", "# New reference\n", "New reference\n"),
    ("S2", D + "README.md", "(reference.md)", "(other.md)"),
    ("S2", D + "examples.md", "(README.md)", "(other.md)"),
    ("S3", D + "reference.md", "`--all`", "`--all-files`"),
    ("S3", D + "reference.md", "`make.py`", "`test-make.py`"),
    ("S4", D + "examples.md", "outcome: refused", "outcome: ok"),
    ("S4", D + "examples.md", "outcome: refused", "outcome: fine"),
    ("S4", D + "examples.md", "<!-- outcome: refused -->\n\n```text\n## not a heading\noutput\n```", "<!-- outcome: refused -->"),
    ("S5", "skills/plab-old/SKILL.md", None, None),
]


def build(folder, files):
    for name, text in files.items():
        path = Path(folder) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")


def self_test():
    """Return a list of problems; empty means every rule was proved."""
    problems = []
    older = {"plab-old"}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        build(Path(tmp) / "good", GOOD)
        problems += ["a complete skill fails: " + b for b in check(Path(tmp) / "good", older)[1]]
        for i, (rule, name, old, new) in enumerate(BREAKS):
            files = dict(GOOD)
            if old is None:
                del files[name]
            elif old not in files[name]:
                problems.append("the break for %s changed nothing" % rule)
                continue
            else:
                files[name] = files[name].replace(old, new, 1)
            root = Path(tmp) / str(i)
            build(root, files)
            found = check(root, older)[1]
            if not found or any(not b.startswith(rule) for b in found):
                problems.append("break %d should report %s and nothing else, and reported %s" % (i, rule, found))
        if not any(b.startswith("S5 plab-new now has") for b in check(Path(tmp) / "good", older | {"plab-new"})[1]):
            problems.append("S5 did not report a listed skill that has its pages")
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check that each skill has its three documentation pages.")
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    try:
        problems = self_test()
        if problems:
            print("BROKEN: the check could not prove itself.\n" + "\n".join("  - " + p for p in problems))
            return 2
        if args.self_test:
            print("CLEAN: canary proved, 5 rules fail on their %d breaks." % (len(BREAKS) + 1))
            return 0
        names, bad = check(args.repo, OLDER)
    except (OSError, UnicodeDecodeError) as exc:
        print("BROKEN: %s: %s" % (type(exc).__name__, exc))
        return 2
    for b in bad:
        print("FINDING: " + b)
    older = len(OLDER & set(names))
    print("FINDINGS: %d" % len(bad) if bad else
          "CLEAN: canary proved, %d skill(s) have their three pages, and %d older skill(s) are still to convert." % (len(names) - older, older))
    return 1 if bad else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
