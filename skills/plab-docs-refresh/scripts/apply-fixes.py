#!/usr/bin/env python3
"""Join the judge's findings to the script's, and apply the fixes a run may apply.

USAGE
-----
  apply-fixes.py batches --repo <root> --findings <facts.json>
  apply-fixes.py combine --repo <root> --findings <facts.json> [--judged <judged.json>] --out <run.json>
  apply-fixes.py apply   --repo <root> --run <run.json> [--ids <id> ...] [--dry-run]

`batches` splits the documents the judge should read into groups, one group per
agent, by size, so that no agent gets more than it reads with care.

`combine` starts the run file. It takes the output of `lib/docs-check.py --json`
and the judge's `{"read": [<file>, ...], "findings": [...]}`, drops every judged
finding whose quote is not on its line, gives the rest an id, and records which
documents in the judge's scope nobody read.

`apply` applies fixes in one commit and writes what happened into the run file.
Without `--ids` it takes every finding whose `fix.auto` is true: a script found
it and the replacement text was computed from the repository. With `--ids` it
takes exactly the named findings, which the maintainer accepted.

A fix is held, with its reason recorded, when its line no longer matches the
text the report quoted, when its file has uncommitted edits, or when its file
is a changelog, which only the maintainer or `/plab-ship` edits. On the default
branch, or with no branch checked out, nothing is applied at all.

EXIT CODES
----------
  0  the step ran; read `held` in the run file for what was not applied
  1  refused: nothing was applied, and the reason is printed
  2  broken: an input could not be read, or git failed. Never read as applied
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

KINDS = ("self-promise", "tense")
CONFIDENCE = ("high", "medium", "low")
BATCH_BYTES = 120_000
BATCH_DOCUMENTS = 12


class Broken(Exception):
    pass


class Refused(Exception):
    pass


def git(repo, *args, ok=(0,)):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, timeout=120)
    if r.returncode not in ok:
        raise Broken("git %s failed: %s" % (args[0], r.stderr.decode("utf-8", "replace").strip()))
    return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else None


def load(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise Broken("cannot read %s: %s" % (path, exc))


def save(path, data):
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def lines_of(path):
    """Every line with its own ending, so that a fix keeps the file's line endings."""
    try:
        return path.read_bytes().decode("utf-8").splitlines(keepends=True)
    except (OSError, UnicodeDecodeError):
        return []


def split_ending(line):
    body = line.rstrip("\r\n")
    return body, line[len(body):]


def branches(repo):
    """The branch checked out (None when detached), and the default branch."""
    current = (git(repo, "symbolic-ref", "--short", "-q", "HEAD", ok=(0, 1)) or "").strip() or None
    named = (git(repo, "symbolic-ref", "--short", "-q", "refs/remotes/origin/HEAD", ok=(0, 1)) or "").strip()
    if named:
        return current, named.split("/", 1)[1]
    for name in ("main", "master"):
        if git(repo, "rev-parse", "-q", "--verify", "refs/heads/" + name, ok=(0, 1)):
            return current, name
    return current, None


def judged_id(item):
    digest = hashlib.sha1(item["quote"].encode("utf-8")).hexdigest()[:8]
    return "judged-%s:%s:%d:%s" % (item["kind"], item["file"], item["line"], digest)


def batches(repo, facts):
    """Documents in order, a new group whenever the next one would pass either limit."""
    groups, size = [], 0
    for d in facts["judge_scope"]["documents"]:
        n = (Path(repo) / d["file"]).stat().st_size
        if not groups or size + n > BATCH_BYTES or len(groups[-1]) == BATCH_DOCUMENTS:
            groups.append([])
            size = 0
        groups[-1].append(d["file"])
        size += n
    return groups


def combine(repo, facts, judged):
    for key in ("findings", "judge_scope", "checked"):
        if key not in facts:
            raise Broken("the findings file has no `%s`; is it the output of docs-check.py --json?" % key)
    current, default = branches(repo)
    scope = [d["file"] for d in facts["judge_scope"]["documents"]]
    read = judged.get("read", [])
    dropped, kept = [], []
    for item in judged.get("findings", []):
        where = "%s:%s" % (item.get("file"), item.get("line"))
        problem = None
        if item.get("kind") not in KINDS or item.get("confidence") not in CONFIDENCE:
            problem = "its kind or confidence is not one the report knows"
        elif item.get("file") not in scope:
            problem = "the file is not in the judge's scope"
        elif not isinstance(item.get("line"), int) or not item.get("quote") or not item.get("why"):
            problem = "it has no line, quote or reason"
        else:
            lines = lines_of(Path(repo) / item["file"])
            if not 1 <= item["line"] <= len(lines) or item["quote"] not in lines[item["line"] - 1]:
                problem = "the quote is not on that line"
        if problem:
            dropped.append({"where": where, "quote": item.get("quote", ""), "reason": problem})
            continue
        text = split_ending(lines[item["line"] - 1])[0]
        new = item.get("new")
        fix = {"old": text, "new": new, "auto": False, "basis": "proposed by the judge"} if new and new != text else None
        finding = {"id": judged_id(item), "rule": "judged-" + item["kind"], "status": "judged", "file": item["file"],
                   "line": item["line"], "claim": text, "span": item["quote"], "evidence": item["why"], "fix": fix,
                   "proposal": item.get("proposal") or ("Replace the line as shown." if fix else "Decide whether to keep the promise or remove it."),
                   "gate": None, "confidence": item["confidence"]}
        if finding["id"] not in {f["id"] for f in kept}:
            kept.append(finding)
    run = dict(facts)
    run["findings"] = facts["findings"] + kept
    run["run"] = {"branch": current, "default_branch": default, "may_apply": bool(current) and current != default,
                  "judged_read": sorted(set(read) & set(scope)), "judged_missing": [f for f in scope if f not in read],
                  "dropped": dropped, "applied": {}, "held": {}}
    return run


def held_reason(repo, finding, root_files):
    path = finding["file"]
    if Path(path).name.upper().startswith("CHANGELOG"):
        return "only the maintainer or /plab-ship edits a changelog"
    if path not in root_files:
        return "git does not track the file"
    if git(repo, "status", "--porcelain", "--", path).strip():
        return "the file has uncommitted edits"
    lines = lines_of(Path(repo) / path)
    n = finding["line"]
    if not 1 <= n <= len(lines) or split_ending(lines[n - 1])[0] != finding["fix"]["old"]:
        return "the line has changed since the report"
    return None


def apply(repo, run, ids, dry):
    state = run.get("run")
    if state is None:
        raise Broken("this is not a run file; make one with `combine`")
    current, default = branches(repo)
    if not current:
        raise Refused("no branch is checked out, so nothing was applied")
    if current == default:
        raise Refused("`%s` is the default branch, so nothing was applied. Create a branch and run again" % current)
    by_id = {f["id"]: f for f in run["findings"]}
    if ids:
        for i in ids:
            if i not in by_id:
                raise Refused("no finding has the id %s" % i)
            if not (by_id[i].get("fix") or {}).get("new"):
                raise Refused("%s has no replacement text, so it needs an edit by hand" % i)
        chosen = [by_id[i] for i in dict.fromkeys(ids)]
    else:
        chosen = [f for f in run["findings"] if (f.get("fix") or {}).get("auto")]
    chosen = [f for f in chosen if f["id"] not in state["applied"]]
    root_files = set((git(repo, "ls-files", "-z") or "").split("\0"))
    before = git(repo, "status", "--porcelain")

    # Two findings on one line can share one corrected line, so group by the edit.
    edits, held = {}, {}
    for f in chosen:
        reason = held_reason(repo, f, root_files)
        key = (f["file"], f["line"])
        if reason is None and key in edits and edits[key][0] != f["fix"]["new"]:
            reason = "another fix changes the same line; run again after it lands"
        if reason:
            held[f["id"]] = reason
        else:
            edits.setdefault(key, (f["fix"]["new"], []))[1].append(f["id"])
    done = [i for _, found in edits.values() for i in found]
    if dry or not edits:
        if not dry:
            state["held"].update(held)
        return {"applied": done if dry else [], "held": held, "commit": None, "dry_run": dry}

    files = sorted({f for f, _ in edits})
    originals = {f: (Path(repo) / f).read_bytes() for f in files}
    try:
        for name in files:
            lines = lines_of(Path(repo) / name)
            for (f, n), (new, _) in edits.items():
                if f == name:
                    lines[n - 1] = new + split_ending(lines[n - 1])[1]
            (Path(repo) / name).write_bytes("".join(lines).encode("utf-8"))
        body = "\n".join("- %s line %d" % (f, n) for f, n in sorted(edits))
        count = len(edits)
        subject = "docs: correct %d %s found by the docs check" % (count, "statement" if count == 1 else "statements")
        git(repo, "commit", "-q", "-m", subject, "-m", body, "--only", "--", *files)
    except (Broken, OSError) as exc:
        for name, data in originals.items():
            (Path(repo) / name).write_bytes(data)
        raise Broken("the fixes were undone because the commit failed: %s" % exc)
    commit = git(repo, "rev-parse", "HEAD").strip()
    if git(repo, "status", "--porcelain") != before:
        raise Broken("commit %s was made, but the working tree is not as it was before; look at `git status`" % commit[:9])
    for i in done:
        state["applied"][i] = commit
        state["held"].pop(i, None)
    state["held"].update(held)
    return {"applied": done, "held": held, "commit": commit, "dry_run": False}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Join the judge's findings to the script's, and apply the fixes a run may apply.")
    sub = ap.add_subparsers(dest="step", required=True)
    b = sub.add_parser("batches", help="split the judge's documents into groups, one per agent")
    b.add_argument("--repo", required=True)
    b.add_argument("--findings", required=True)
    c = sub.add_parser("combine", help="start the run file")
    c.add_argument("--repo", required=True)
    c.add_argument("--findings", required=True, help="the output of docs-check.py --json")
    c.add_argument("--judged", help="the judge's findings; leave it out when the judge did not run")
    c.add_argument("--out", required=True)
    a = sub.add_parser("apply", help="apply fixes in one commit")
    a.add_argument("--repo", required=True)
    a.add_argument("--run", required=True)
    a.add_argument("--ids", nargs="+", help="findings the maintainer accepted")
    a.add_argument("--dry-run", action="store_true", help="say what would be applied, and change nothing")
    args = ap.parse_args(argv)
    try:
        git(args.repo, "rev-parse", "--is-inside-work-tree")
        if args.step == "batches":
            print(json.dumps(batches(args.repo, load(args.findings)), indent=2, ensure_ascii=False))
        elif args.step == "combine":
            run = combine(args.repo, load(args.findings), load(args.judged) if args.judged else {})
            save(args.out, run)
            judged = sum(f["status"] == "judged" for f in run["findings"])
            print("run file written: %d from the script, %d judged, %d judged findings dropped, %d documents not judged; fixes %s be applied on this branch"
                  % (len(run["findings"]) - judged, judged, len(run["run"]["dropped"]), len(run["run"]["judged_missing"]),
                     "may" if run["run"]["may_apply"] else "may not"))
        else:
            run = load(args.run)
            result = apply(args.repo, run, args.ids, args.dry_run)
            if not args.dry_run:
                save(args.run, run)
            print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except Refused as exc:
        print("REFUSED: %s." % str(exc).rstrip("."))
        return 1
    except (Broken, subprocess.TimeoutExpired, OSError) as exc:
        print("BROKEN: %s" % exc)
        return 2


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
