#!/usr/bin/env python3
"""Check a refresh report against its run file, after proving every rule can fail.

USAGE
-----
  report-check.py <report.md> --run <run.json> [--repo <root>]
  report-check.py --self-test

EXIT CODES
----------
  0  CLEAN     the self-test passed and the report satisfies every rule
  1  FINDINGS  the self-test passed and at least one rule failed; each is named
  2  BROKEN    the self-test failed, or an input could not be read

Never read 2 as clean. Every run first checks the committed sample in
`examples/sample-report/`, then breaks it once per rule and confirms that the
rule reports the break.

THE RULES (DS-03, docs refresh)
-------------------------------
  R1  the sections are exactly SECTIONS, in order, and the Answer is not empty
  R2  every finding appears once, in the section its status calls for
  R3  every finding carries its file, line, claim, evidence and proposed fix,
      and one the maintainer is asked about carries a number and a confidence
  R4  every gate gap is listed and names the gate
  R5  every applied fix names its commit and who decided it, and a held fix
      gives its reason
  R6  the changelog draft holds one `Fixed` line for each corrected place
      outside `docs/internal/` that was not declined, and no other
  R7  the Answer's counts match the run file
  R8  every document in scope that nobody judged, and every judged finding
      that was dropped, is listed under Coverage
  R9  with --repo, the fix commits change only the files of applied fixes,
      and never a changelog
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

SECTIONS = ["Answer", "Applied", "Asked", "Judged by a model", "Declined", "Unverified", "Gate gaps", "Size limits", "Changelog draft", "Coverage"]
PARTS = ["File", "Line", "Claim", "Evidence", "Proposed fix"]
SAMPLE = Path(__file__).resolve().parent.parent / "examples" / "sample-report"


def sections(text):
    out, name = {}, None
    order = []
    for line in text.splitlines():
        if line.startswith("## "):
            name = line[3:].strip()
            order.append(name)
            out[name] = []
        elif name:
            out[name].append(line)
    return order, {k: "\n".join(v).strip() for k, v in out.items()}


def blocks(body):
    """Each `###` block as (title, {label: text})."""
    out = []
    for chunk in re.split(r"^### ", body, flags=re.M)[1:]:
        title, _, rest = chunk.partition("\n")
        out.append((title, {m.group(1): m.group(2).strip() for m in re.finditer(r"^- \*\*([^*]+?):\*\*[ ]?(.*)$", rest, re.M)}))
    return out


def is_changelog(path):
    return path.rsplit("/", 1)[-1].upper().startswith("CHANGELOG")


def check(text, run, commit_files=None):
    bad, state = [], run["run"]
    order, body = sections(text)
    if order != SECTIONS:
        bad.append("R1 the sections are %s, not %s" % (order, SECTIONS))
        return bad
    answer = [p for p in body["Answer"].split("\n\n") if p.strip()]
    if len(answer) < 2:
        bad.append("R1 the Answer holds no words besides the counts")

    want = {}
    for f in run["findings"]:
        want[f["id"]] = ("Applied" if f["id"] in state["applied"] else "Declined" if state["answers"].get(f["id"]) == "declined" else "Judged by a model" if f["status"] == "judged"
                         else "Asked" if f["status"] == "false" else "Unverified")
    by_id, seen, numbers = {f["id"]: f for f in run["findings"]}, {}, []
    for name in ("Applied", "Asked", "Judged by a model", "Declined", "Unverified"):
        for title, part in blocks(body[name]):
            fid = part.get("Id", "").strip("`")
            if fid not in want:
                bad.append("R2 %s: `%s` is not a finding of this run" % (name, fid or title))
                continue
            seen[fid] = seen.get(fid, 0) + 1
            if want[fid] != name:
                bad.append("R2 `%s` is under %s and belongs under %s" % (fid, name, want[fid]))
            for p in PARTS:
                if not part.get(p):
                    bad.append("R3 `%s` has no %s" % (fid, p))
            f = by_id[fid]
            if part.get("File", "").strip("`") != f["file"] or part.get("Line") != str(f["line"]):
                bad.append("R3 `%s` names the wrong place" % fid)
            if any(word not in part.get("Claim", "") for word in f["span"].split()):
                bad.append("R3 `%s` does not quote the words it is about" % fid)
            if name in ("Asked", "Judged by a model"):
                m = re.match(r"(\d+)\. ", title)
                numbers.append(int(m.group(1)) if m else None)
                if not re.match(r"(high|medium|low)\b", part.get("Confidence", "")):
                    bad.append("R3 `%s` has no confidence of high, medium or low" % fid)
            if fid in state["applied"] and part.get("Commit", "").strip("`") != state["applied"][fid][:9]:
                bad.append("R5 `%s` was applied and does not name its commit" % fid)
            if fid in state["applied"] and not part.get("Decided by", "").startswith("the maintainer" if fid in state["answers"] else "the script"):
                bad.append("R5 `%s` does not say who decided it" % fid)
            if fid in state["held"] and not part.get("Held"):
                bad.append("R5 `%s` was held and does not say why" % fid)
    for fid in want:
        if seen.get(fid, 0) != 1:
            bad.append("R2 `%s` appears %d times, not once" % (fid, seen.get(fid, 0)))
    if numbers != list(range(1, len(numbers) + 1)):
        bad.append("R3 the questions are numbered %s, not from 1 without a gap" % numbers)

    for fid in run.get("gate_gaps", []):
        if not re.search(r"^- `%s`: .*%s" % (re.escape(fid), re.escape(by_id[fid]["gate"]["name"])), body["Gate gaps"], re.M):
            bad.append("R4 the gate gap `%s` is missing or does not name its gate" % fid)

    places = {"%s:%d" % (f["file"], f["line"]) for f in run["findings"]
              if want[f["id"]] not in ("Unverified", "Declined") and f["rule"] != "budget-over" and not f["file"].startswith("docs/internal/") and not is_changelog(f["file"])}
    drafts = re.findall(r"^- Fixed: (.*) \(`([^`]+)`\)$", body["Changelog draft"], re.M)
    lines = [l for l in body["Changelog draft"].splitlines() if l.startswith("- ")]
    if len(lines) != len(drafts) or any(not words.strip() for words, _ in drafts) or sorted(p for _, p in drafts) != sorted(places):
        bad.append("R6 the changelog draft covers %s and should cover %s" % (sorted(p for _, p in drafts), sorted(places)))

    tally = [sum(v == s for v in want.values()) for s in ("Applied", "Asked", "Judged by a model", "Declined", "Unverified")]
    counts = "Checked %d documents: %d applied, %d to ask about, %d judged by a model, %d declined, %d unverified." % (run["checked"]["documents"], *tally)
    if counts not in body["Answer"]:
        bad.append("R7 the Answer does not say: %s" % counts)

    for f in state["judged_missing"]:
        if not re.search(r"not judged:\*\*.*`%s`" % re.escape(f), body["Coverage"]):
            bad.append("R8 `%s` was in scope, was not judged, and is not listed" % f)
    for d in state["dropped"]:
        if "dropped:** %s," % d["where"] not in body["Coverage"]:
            bad.append("R8 the dropped judged finding at %s is not listed" % d["where"])

    if commit_files is not None:
        allowed = {by_id[i]["file"] for i in state["applied"]}
        for name in sorted(commit_files):
            if name not in allowed or is_changelog(name):
                bad.append("R9 a fix commit changed `%s`, which no applied fix names" % name)
    return bad


def files_in_commits(repo, run):
    files = set()
    for commit in set(run["run"]["applied"].values()):
        r = subprocess.run(["git", "-C", str(repo), "show", "--name-only", "--format=", "-z", commit], capture_output=True, timeout=60)
        if r.returncode:
            raise OSError("git cannot read commit %s" % commit[:9])
        files |= {f for f in r.stdout.decode("utf-8", "replace").split("\0") if f.strip()}
    return files


def mutations(text, run):
    """One break per rule, as (rule, report text, files in the fix commits)."""
    applied = {f["file"] for f in run["findings"] if f["id"] in run["run"]["applied"]}
    first_unverified = text.index("### ", text.index("## Unverified"))
    end = text.index("\n### ", first_unverified) if "\n### " in text[first_unverified:text.index("## Gate gaps")] else text.index("## Gate gaps")
    judged = text[text.index("### ", text.index("## Judged by a model")):text.index("## Declined")]
    yield "R1", text.replace("## Size limits\n", "## Budgets\n"), applied
    yield "R2", text[:first_unverified] + text[end:], applied
    yield "R2", text.replace(judged, "").replace("## Unverified\n", "## Unverified\n\n" + judged, 1), applied
    yield "R3", re.sub(r"^- \*\*Evidence:\*\*.*\n", "", text, count=1, flags=re.M), applied
    yield "R3", re.sub(r"^- \*\*Confidence:\*\*.*\n", "", text, count=1, flags=re.M), applied
    yield "R4", re.sub(r"(## Gate gaps\n(?:.*\n)*?- `[^`]+`: ).*", r"\1a check", text, count=1), applied
    yield "R5", re.sub(r"^- \*\*Commit:\*\*.*\n", "", text, count=1, flags=re.M), applied
    yield "R5", text.replace("- **Decided by:** the maintainer", "- **Decided by:** the script", 1), applied
    yield "R5", re.sub(r"^- \*\*Held:\*\*.*\n", "", text, count=1, flags=re.M), applied
    yield "R6", text.replace("- Fixed: ", "- Fixed: another line (`docs/other.md:1`)\n- Fixed: ", 1), applied
    yield "R7", re.sub(r"Checked \d+ documents", "Checked 9999 documents", text, count=1), applied
    yield "R8", re.sub(r"^- \*\*In scope and not judged:\*\*.*\n", "", text, flags=re.M), applied
    yield "R8", re.sub(r"^- \*\*Judged finding dropped:\*\*.*\n", "", text, flags=re.M), applied
    yield "R9", text, applied | {"CHANGELOG.md"}


def self_test():
    """Return a list of problems; empty means every rule was proved."""
    try:
        text = (SAMPLE / "report.md").read_text(encoding="utf-8")
        run = json.loads((SAMPLE / "run.json").read_text(encoding="utf-8"))
        applied = {f["file"] for f in run["findings"] if f["id"] in run["run"]["applied"]}
        problems = ["the sample fails: " + b for b in check(text, run, applied)]
        for rule, broken, files in mutations(text, run):
            if broken == text and files == applied:
                problems.append("the break for %s changed nothing" % rule)
            elif not any(b.startswith(rule) for b in check(broken, run, files)):
                problems.append("%s did not report its break" % rule)
        return problems
    except (OSError, ValueError, KeyError) as exc:
        return ["the sample could not be used: %s: %s" % (type(exc).__name__, exc)]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check a refresh report against its run file.")
    ap.add_argument("report", nargs="?")
    ap.add_argument("--run")
    ap.add_argument("--repo", help="also check what the fix commits changed")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    problems = self_test()
    if problems:
        print("BROKEN: the checker could not prove itself.\n" + "\n".join("  - " + p for p in problems))
        return 2
    if args.self_test:
        print("CLEAN: canary proved, 9 rules fail on their breaks.")
        return 0
    if not args.report or not args.run:
        print("BROKEN: give a report and --run, or --self-test")
        return 2
    try:
        run = json.loads(Path(args.run).read_text(encoding="utf-8"))
        bad = check(Path(args.report).read_text(encoding="utf-8"), run, files_in_commits(args.repo, run) if args.repo else None)
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as exc:
        print("BROKEN: an input could not be read: %s: %s" % (type(exc).__name__, exc))
        return 2
    for b in bad:
        print("FINDING: " + b)
    print("FINDINGS: %d" % len(bad) if bad else "CLEAN: canary proved, and the report satisfies every rule.")
    return 1 if bad else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
