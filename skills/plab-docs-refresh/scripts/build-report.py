#!/usr/bin/env python3
"""Write the refresh report from the run file and the words a person reads first.

USAGE
-----
  build-report.py --run <run.json> --words <words.json> --out <report.md>

The run file comes from `apply-fixes.py`. The words file is the only part the
model writes:

  {"answer": "<what matters most, in plain English>",
   "changelog": {"<file>:<line>": "<what was wrong, as a reader would see it>"}}

Everything else in the report is generated, so a finding cannot be left out, and
the report can be rebuilt after each round of answers.

EXIT CODES
----------
  0  the report was written
  1  the words file is incomplete; each missing part is named and nothing is written
  2  broken: an input could not be read
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

RULES = {
    "path-missing": "a path that does not exist",
    "name-missing": "a skill that does not exist",
    "flag-missing": "a flag that does not exist",
    "count-stale": "a count that is out of date",
    "ignored-cite": "a citation of a file git ignores",
    "version-claim": "a version that is out of date",
    "budget-over": "an agent document over its size limit",
    "fence-unclosed": "a code block that never closes",
    "judged-self-promise": "a promise the document does not keep",
    "judged-tense": "two statements that cannot both be true",
}
CLAIM_LENGTH = 220


def clip(text, at, length):
    """The text, cut at spaces around the `length` characters at `at` when it is long."""
    if len(text) <= CLAIM_LENGTH:
        return text
    start = max(0, at - 80)
    end = min(len(text), max(start + CLAIM_LENGTH, at + length))
    if start:
        start = text.find(" ", start, at) + 1 or start
    if end < len(text):
        space = text.rfind(" ", at + length, end)
        end = space if space > 0 else end
    return ("[...] " if start else "") + text[start:end].strip() + (" [...]" if end < len(text) else "")


def clip_claim(finding):
    """The line as written, around the words that are wrong."""
    text, span = " ".join(finding["claim"].split()), " ".join(finding["span"].split())
    return clip(text, max(text.find(span), 0), len(span))


def clip_new(finding):
    """The proposed line, around the part that differs from the old one."""
    old, new = " ".join(finding["fix"]["old"].split()), " ".join(finding["fix"]["new"].split())
    at = len(os.path.commonprefix([old, new]))
    tail = len(os.path.commonprefix([old[at:][::-1], new[at:][::-1]]))
    return clip(new, at, len(new) - tail - at)


def quoted(text):
    """Inline code that survives backticks in the text."""
    fence = "`"
    while fence in text:
        fence += "`"
    pad = " " if text.startswith("`") or text.endswith("`") else ""
    return fence + pad + text + pad + fence


def group(run, finding):
    if finding["id"] in run["run"]["applied"]:
        return "Applied"
    if run["run"]["answers"].get(finding["id"]) == "declined":
        return "Declined"
    return {"judged": "Judged by a model", "false": "Asked"}.get(finding["status"], "Unverified")


def changelog_places(run):
    """One draft line per corrected place that a user of the project can read."""
    places = []
    for f in run["findings"]:
        place = "%s:%d" % (f["file"], f["line"])
        internal = f["file"].startswith("docs/internal/") or Path(f["file"]).name.upper().startswith("CHANGELOG")
        if group(run, f) not in ("Unverified", "Declined") and f["rule"] != "budget-over" and not internal and place not in places:
            places.append(place)
    return places


def counts_line(run):
    n = {}
    for f in run["findings"]:
        n[group(run, f)] = n.get(group(run, f), 0) + 1
    return ("Checked %d documents: %d applied, %d to ask about, %d judged by a model, %d declined, %d unverified."
            % (run["checked"]["documents"], n.get("Applied", 0), n.get("Asked", 0), n.get("Judged by a model", 0), n.get("Declined", 0), n.get("Unverified", 0)))


def block(run, finding, number):
    fix, state = finding.get("fix") or {}, run["run"]
    title = "%s in `%s`, line %d" % (RULES.get(finding["rule"], finding["rule"]), finding["file"], finding["line"])
    out = ["### %s%s" % ("%d. " % number if number else "", title[0].upper() + title[1:]), "",
           "- **Id:** `%s`" % finding["id"], "- **File:** `%s`" % finding["file"], "- **Line:** %d" % finding["line"],
           "- **Claim:** %s" % quoted(clip_claim(finding)), "- **Evidence:** %s" % finding["evidence"]]
    if "new" in fix and fix["new"] is None:
        out.append("- **Proposed fix:** delete the line")
    elif fix.get("new"):
        out.append("- **Proposed fix:** replace the line with %s" % quoted(clip_new(finding)))
    else:
        out.append("- **Proposed fix:** %s" % (finding.get("proposal") or "None; look at the line."))
    if finding["id"] in state["applied"]:
        out.append("- **Commit:** `%s`" % state["applied"][finding["id"]][:9])
        out.append("- **Decided by:** %s" % ("the maintainer" if finding["id"] in state["answers"] else "the script, which computed the new text from the repository"))
    elif number:
        out.append("- **Confidence:** %s" % finding.get("confidence", "high, because a script found it and the repository disproves it"))
    if finding["id"] in state["held"]:
        out.append("- **Held:** %s" % state["held"][finding["id"]])
    return out + [""]


def build(run, words):
    """Return (report text, list of missing parts)."""
    state, missing = run["run"], []
    answer = (words.get("answer") or "").strip()
    if not answer:
        missing.append("`answer`: say what matters most, in plain English")
    drafts = words.get("changelog") or {}
    places = changelog_places(run)
    for p in places:
        if not (drafts.get(p) or "").strip():
            missing.append("`changelog` has no words for %s" % p)
    for p in drafts:
        if p not in places:
            missing.append("`changelog` names %s, which needs no changelog line" % p)

    out = ["# Documentation refresh: %s" % run["repo"], "", "## Answer", "", answer, "", counts_line(run), ""]
    number = 0
    intro = {
        "Applied": "Each of these is corrected, in the commit it names.",
        "Asked": "The repository disproves each of these. Answer by number, such as `1 y, 2 n`, or with the words to use.",
        "Judged by a model": "No script can prove these. A model read the document and judged that it contradicts itself. Answer by number.",
        "Declined": "The maintainer chose to leave each of these as it is.",
        "Unverified": "A script noticed each of these and could not tell whether it is wrong. Most are fine. None is a claim that the document is false.",
    }
    for name in ("Applied", "Asked", "Judged by a model", "Declined", "Unverified"):
        found = [f for f in run["findings"] if group(run, f) == name]
        out += ["## " + name, ""] + ([intro[name], ""] if found else ["None.", ""])
        for f in found:
            number += name in ("Asked", "Judged by a model")
            out += block(run, f, number if name in ("Asked", "Judged by a model") else None)
    by_id = {f["id"]: f for f in run["findings"]}
    out += ["## Gate gaps", ""]
    gaps = [by_id[i] for i in run.get("gate_gaps", []) if i in by_id]
    out += (["An existing check should have caught each of these, so the check needs a fix as well as the document.", ""]
            + ["- `%s`: `%s`, because %s" % (f["id"], f["gate"]["name"], f["gate"]["reason"]) for f in gaps] if gaps else ["None."]) + [""]
    over = [f for f in run["findings"] if f["rule"] == "budget-over"]
    out += ["## Size limits", ""]
    if run["checked"].get("budgets") != "configured":
        out += ["The repository sets no size limits for its agent documents.", ""]
    else:
        out += (["- `%s`: %s" % (f["file"], f["evidence"]) for f in over] or ["Every agent document is within its limit."]) + [""]
    out += ["## Changelog draft", ""]
    out += (["- Fixed: %s (`%s`)" % ((drafts.get(p) or "").strip(), p) for p in places] or ["No correction here is one a user of the project would notice."]) + [""]
    scope = run["judge_scope"]
    out += ["## Coverage", "", "- **Repository:** `%s` at `%s`, on %s" % (run["repo"], run["head"][:9], "branch `%s`" % state["branch"] if state["branch"] else "no branch"),
            "- **Rules run on every document:** %s" % ", ".join(run["checked"]["rules"]),
            "- **Documentation map:** %s" % {"settings": "the repository's own"}.get(run["map"]["source"], "detected, so a finding here is less certain"),
            "- **Documents the judge read:** %d of %d in scope (%s)" % (len(state["judged_read"]), len(scope["documents"]),
             "every document" if scope["mode"] != "since-tag" else "changed since `%s`, or citing a file that did" % scope["tag"])]
    out += ["- **A mistake in the documentation map:** `%s`, line %d. %s" % (p["file"], p["line"], p["what"]) for p in run["map"].get("problems", [])]
    if state["judged_missing"]:
        out.append("- **In scope and not judged:** %s" % ", ".join("`%s`" % f for f in state["judged_missing"]))
    for d in state["dropped"]:
        out.append("- **Judged finding dropped:** %s, because %s" % (d["where"], d["reason"]))
    if not state["may_apply"]:
        out.append("- **Nothing was applied,** because %s" % ("this is the default branch" if state["branch"] else "no branch is checked out"))
    return "\n".join(out).rstrip("\n") + "\n", missing


def main(argv=None):
    ap = argparse.ArgumentParser(description="Write the refresh report from the run file and the words file.")
    ap.add_argument("--run", required=True)
    ap.add_argument("--words", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    try:
        run, words = (json.loads(Path(p).read_text(encoding="utf-8")) for p in (args.run, args.words))
        text, missing = build(run, words)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print("BROKEN: cannot build the report: %s: %s" % (type(exc).__name__, exc))
        return 2
    if missing:
        print("INCOMPLETE: nothing was written. The words file needs:\n" + "\n".join("  - " + m for m in missing))
        return 1
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(text, encoding="utf-8", newline="\n")
    print("wrote %s" % args.out)
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
