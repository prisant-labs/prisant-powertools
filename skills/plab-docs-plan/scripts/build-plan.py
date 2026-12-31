#!/usr/bin/env python3
"""Turn the documentation facts into one ranked plan file.

USAGE
-----
  build-plan.py prompts --facts <facts.json> --repo <root> --out-dir <dir> [--questions <json>]
  build-plan.py build   --facts <facts.json> --repo <root> (--out-dir <dir> | --out <plan.md>)
                        [--confirmations <json>] [--answers <json>] [--questions <json>] [--date YYYY-MM-DD]

`prompts` writes the text for the two helpers, and only those that are needed:
`confirm-kinds.txt` names the pages whose kind the script could not settle, at most 40,
and `cold-reader.txt` holds AGENTS.md and the routing questions. It prints what it wrote.

`build` writes the plan. With `--out-dir` it names the file itself,
`<date>_<repo>_docs-plan.md`, with `-2` and so on for a later plan on one day, because
`derive-docs-facts.py --plans` finds an earlier plan by that name. Every row comes from the facts, so a model never ranks or words
a gap. `--confirmations` is `{path: {"kind": ..., "reason": ...}}`, and `--answers` is
`{"rq-01": "...", ...}`. Without them the plan is complete and says what was not run.

THE ROUTING QUESTIONS
---------------------
A question whose expected answer is not in AGENTS.md fails, and is never sent to a model,
which could only guess. The others pass when the answer holds the expected words. The
committed questions belong to one repository, which `applies_to` names; in any other they
are not asked unless `--questions` gives that repository's own.

EXIT CODES
----------
  0  written
  2  BROKEN: an input could not be read, or the output file exists already
"""

from __future__ import annotations

import argparse
import itertools
import json
import re
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "references"
DEPTHS = ["discover", "use", "understand", "trust"]
CAP = 40
RANKING = ("Gaps are ordered by depth, Discover then Use then Understand then Trust, and within a depth by evidence of need: a question an agent answered wrongly, "
           "then a surface with no page, then something missing from an absent cell, then something missing from a partial cell, then path order.")
NO_MIXED = "No mixed-kind pages. %d pages were classified as one kind."
OUT_OF_SCOPE = ("This plan does not report a version number that disagrees with a manifest. The repository's own gates do, such as `scripts/version-parity-check.py`. "
                "It does not report a statement that is no longer true. `/plab-docs-refresh` does.")


class Broken(Exception):
    pass


def read_json(path, what):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise Broken("cannot read the %s in %s: %s" % (what, path, exc))


def sort_key(gap):
    return DEPTHS.index(gap["cell"].split("/")[1]), -gap["evidence_rank"], gap["proposed_path"], gap["cell"]


def check_questions(data):
    """Refuse a question that could not fail, or that has no cell, before anyone answers it."""
    if not isinstance(data, dict) or not isinstance(data.get("questions"), list):
        raise Broken("the routing questions need an object with a list named `questions`")
    cells, seen = ["%s/%s" % (layer, depth) for layer in ("human", "technical", "agentic") for depth in DEPTHS], set()
    for n, q in enumerate(data["questions"], 1):
        if not isinstance(q, dict) or not all(isinstance(q.get(k), str) and q[k].strip() for k in ("id", "question", "cell")):
            raise Broken("routing question %d needs `id`, `question` and `cell`, each with text" % n)
        groups = q.get("expect")
        if not isinstance(groups, list) or not groups or not all(isinstance(g, list) and g and all(isinstance(s, str) and s.strip() for s in g) for g in groups):
            raise Broken('`expect` of %s must be a list of lists of words, such as [["make test"], ["tests/", "test folder"]]' % q["id"])
        if q["cell"] not in cells:
            raise Broken("the cell of %s must be a reader and a depth, such as `agentic/use`, not `%s`" % (q["id"], q["cell"]))
        if q["id"] in seen:
            raise Broken("the id %s is used twice in the routing questions" % q["id"])
        seen.add(q["id"])


def check_answers(answers):
    if not isinstance(answers, dict):
        raise Broken("the answers must be one object, with a question's id and its answer on each line")
    for key, said in answers.items():
        if said is not None and not isinstance(said, str):
            raise Broken("the answer to %s must be text" % key)
    return answers


def load_questions(repo, path=None):
    """The questions for this repository, or None when the committed ones are another's."""
    data = read_json(path or DATA / "routing-questions.json", "routing questions")
    check_questions(data)
    rule = data.get("applies_to")
    if rule and not path:
        try:
            if rule["contains"] not in (Path(repo) / rule["file"]).read_text(encoding="utf-8"):
                return None
        except OSError:
            return None
    return data["questions"]


def holds(text, question):
    return all(any(s.lower() in text.lower() for s in group) for group in question["expect"])


def score(questions, agents_md, answers):
    """One row for each question: its result, and the reason when it fails. With no answers, because no agent was
    asked, only the questions that AGENTS.md cannot answer have a result."""
    rows = []
    for q in questions:
        if answers is None and holds(agents_md, q):
            continue
        said = ((answers or {}).get(q["id"]) or "").strip()
        reason = ("the expected answer is not in AGENTS.md" if not holds(agents_md, q)
                  else "not answered" if not said or said.upper().startswith("NOT FOUND")
                  else "" if holds(said, q) else "answered wrongly")
        rows.append({"id": q["id"], "question": q["question"], "cell": q["cell"], "result": "fail" if reason else "pass", "reason": reason})
    return rows


def merge(gaps):
    """One gap for each page in each cell. Two reasons for one page are one thing to write."""
    out = {}
    for g in gaps:
        kept = out.get(g["key"])
        if not kept:
            out[g["key"]] = dict(g)
        else:
            first, second = (g, kept) if g["evidence_rank"] > kept["evidence_rank"] else (kept, g)
            out[g["key"]] = dict(first, evidence=first["evidence"] if second["evidence"] in first["evidence"] else "%s; %s" % (first["evidence"], second["evidence"]))
    return sorted(out.values(), key=sort_key)


def number(gaps, previous, last):
    """A gap keeps its earlier id. A new one takes the number after the highest ever given, so a closed gap's number never returns."""
    for g in gaps:
        g["id"] = previous.get(g["key"])
        if not g["id"]:
            last += 1
            g["id"] = "gap-%02d" % last
    return gaps, last


def cell_text(value):
    return re.sub(r"\s+", " ", str(value)).replace("|", "\\|").strip() or "-"


def table(head, rows):
    return ["| %s |" % " | ".join(head), "|%s|" % "|".join(["---"] * len(head))] + ["| %s |" % " | ".join(cell_text(c) for c in row) for row in rows]


def evidence(cell):
    """Each file once, with everything it was counted for."""
    seen = {}
    for f in cell["files"]:
        words = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", f["evidence"])
        seen.setdefault(f["path"], []).append(re.sub(r"[`()]", "", words))
    return "; ".join(["`%s` (%s)" % (path, ", ".join(dict.fromkeys(why))) for path, why in seen.items()] + [n["note"].replace("not-applicable:", "one need does not apply:") for n in cell["notes"]])


def plural(n, word):
    return "%d %s%s" % (n, word, "" if n == 1 else "s")


def build(facts, confirmations, scored, unasked, day):
    unknown, kinds_unsettled = [], []
    inventory = []
    for r in facts["inventory"]:
        kind, source, note = r["kind"], "script", r["unclassified_reason"]
        settled = confirmations.get(r["path"]) if r["confidence"] == "uncertain" else None
        if settled:
            kind, source, note = settled["kind"], "sonnet", settled["reason"]
        elif r["confidence"] == "uncertain" and r["real_content"]:
            kinds_unsettled.append(r["path"])
            note = note or "uncertain: the headings do not settle it"
        inventory.append([("`%s`" % r["path"]), r["layer"], kind, source, note])
    gaps = [dict(g) for g in facts["gap_candidates"]]
    for q in scored or []:
        if q["result"] == "fail":
            gaps.append({"cell": q["cell"], "kind_needed": "agent-instructions", "proposed_path": "AGENTS.md", "reader": "agentic", "evidence_rank": 4,
                         "evidence": "question %s `%s` failed: %s" % (q["id"], q["question"].replace("`", ""), q["reason"]), "key": "%s|AGENTS.md" % q["cell"]})
    gaps, last = number(merge(gaps), facts["previous_gaps"], facts["last_gap"])
    present = sum(c["state"] == "present" for c in facts["cells"])

    if gaps:
        top = gaps[0]
        answer = ("This repository has %s in its documentation, and %d of its 12 cells %s complete. Start with %s, `%s`, because %s."
                  % (plural(len(gaps), "gap"), present, "is" if present == 1 else "are", top["id"], top["proposed_path"], top["evidence"].split("; ")[0]))
    else:
        answer = "No gap was found: all 12 cells are complete, and every surface has a page. That means each kind of page exists. It does not mean that the pages are good or true."

    lines = ["---", "type: docs-plan", "repo: %s" % facts["repo"], "commit: %s" % facts["commit"], "generated: %s" % day, "map-source: %s" % facts["map"]["source"],
             "ranking: depth-then-evidence", "previous: %s" % (facts["previous"] or "none"), "cell-count: %d" % len(facts["cells"]), "gap-count: %d" % len(gaps), "last-gap: %d" % last,
             "inventory-count: %d" % len(inventory), "---", "", "# Documentation plan: %s" % facts["repo"], "", "## The Answer", "", answer, "", "## Gaps", ""]
    if gaps:
        lines += table(["ID", "Cell", "Kind needed", "Proposed path", "Reader", "Evidence", "Evidence rank"],
                       [[g["id"], g["cell"], g["kind_needed"], "`%s`" % g["proposed_path"], g["reader"], g["evidence"], g["evidence_rank"]] for g in gaps])
    else:
        lines.append("None.")
    lines += ["", "## Ranking Rule", "", RANKING, "", "## The Twelve Cells", ""]
    lines += table(["Cell", "Question", "State", "Files and evidence", "Missing"],
                   [[c["cell"], c["question"], c["state"], evidence(c),
                     "; ".join(m["needs"] for m in c["missing"])] for c in facts["cells"]])
    lines += ["", "## Reader Needs", ""] + table(["Need", "State", "Evidence"], [[n["need"], n["state"], n["evidence"]] for n in facts["reader_needs"]])
    s = facts["surfaces"]
    lines += ["", "## Surfaces", "", "%s, %s with a page." % (plural(s["count"], "surface"), s["pages"]), ""]
    lines += ["- `%s` has no page. Proposed: `%s`" % (m["name"], m["proposed_path"]) for m in s["missing"]] or ["None is missing a page."]
    lines += ["", "## Agent Cold Reader", ""]
    if scored and unasked:
        lines += ["No agent was asked. These questions fail without one, because `AGENTS.md` does not hold the answer.", ""]
    elif scored:
        lines += ["An agent read `AGENTS.md` and nothing else, and then answered these questions.", ""]
    if scored:
        lines += table(["Question", "Asked", "Result", "Reason"], [[q["id"], q["question"].replace("`", ""), q["result"], q["reason"]] for q in scored])
    else:
        lines.append("Not run.")
    if unasked or not scored:
        unknown.append("Whether an agent finds what it needs in `AGENTS.md`: %s." % ("%s %s not asked" % (plural(unasked, "question"), "was" if unasked == 1 else "were") if unasked else "no routing question was asked"))
    lines += ["", "## Mixed-Kind Pages", ""]
    lines += ["- `%s`: %s" % (p["path"], "; ".join("%s in %s" % (k["kind"], ", ".join('"%s"' % h for h in k["headings"])) if k["headings"] else "%s, as an entrance page" % k["kind"] for k in p["kinds_found"])) for p in facts["mixed"]["pages"]] or [NO_MIXED % facts["mixed"]["clean"]]
    lines += ["", "## Inventory", ""] + table(["Path", "Layer", "Kind", "Source", "Notes"], inventory)
    if facts["map"]["proposed_text"]:
        here = facts["map"]["file"]
        why = ("`%s` is there, but no line in it could be used, so the layers above were detected. Correct that file. Do not save this over it: the text below is only what was detected." % here if facts["map"]["exists"]
               else "This repository has no map, so the layers above were detected. To keep them, save this as `%s` and commit it." % here)
        lines += ["", "## Proposed Documentation Map", "", why, "", "```markdown", facts["map"]["proposed_text"].rstrip(), "```"]
    lines += ["", "## Out of Scope", "", OUT_OF_SCOPE, "", "## What I Don't Know", ""]
    unknown.append("Whether a page that counts as present is any good. A cell is graded by headings and files, not by reading the prose.")
    unknown += ["Whether every page went to the right reader, because the documentation map has a mistake. `%s`, line %d: %s." % (p["file"], p["line"], p["what"].rstrip(".")) for p in facts["map"]["problems"]]
    if kinds_unsettled:
        unknown.append("The kind of %s, marked uncertain in the inventory." % plural(len(kinds_unsettled), "page"))
    unknown += ["What `%s` says: it could not be read (%s)." % (u["source"], u["reason"]) for u in facts["unreadable"]]
    if facts["dirty"]:
        unknown.append("Whether the commit above matches what was read: the repository had uncommitted changes.")
    lines += ["- " + u for u in unknown]
    return "\n".join(lines) + "\n"


def agents_text(repo, facts):
    """AGENTS.md, or None when git does not track it or it cannot be read. The facts name an unreadable page."""
    try:
        return (Path(repo) / "AGENTS.md").read_text(encoding="utf-8") if facts["agent_doc"]["tracked"] else None
    except (OSError, UnicodeDecodeError):
        return None


def prompts(facts, repo, questions, out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    wrote = []
    pages = [r["path"] for r in facts["inventory"] if r["confidence"] == "uncertain" and r["real_content"]]
    if pages:
        root = next(p for p in HERE.parents if (p / "lib" / "docs-kinds.py").is_file())
        kinds = read_json(root / "lib" / "docs-kinds-signals.json", "page kinds")["kinds"]
        text = (DATA / "confirm-kinds-prompt.md").read_text(encoding="utf-8")
        for key, value in {"guide": (root / "references" / "documentation-guide.md").as_posix(), "kinds": ", ".join("`%s`" % k for k in kinds),
                           "repo": Path(repo).resolve().as_posix(), "pages": "\n".join("- `%s`" % p for p in pages[:CAP])}.items():
            text = text.replace("{%s}" % key, value)
        (out_dir / "confirm-kinds.txt").write_text(text, encoding="utf-8", newline="\n")
        wrote.append("confirm-kinds.txt: %s%s" % (plural(min(len(pages), CAP), "page"), ", and %d over the limit of %d stay uncertain" % (len(pages) - CAP, CAP) if len(pages) > CAP else ""))
    else:
        wrote.append("No page needs a helper to settle its kind.")
    agents = agents_text(repo, facts)
    if agents is None:
        wrote.append("No cold reader: AGENTS.md %s." % ("could not be read" if facts["agent_doc"]["tracked"] else "is not tracked"))
    elif questions is None:
        wrote.append("No cold reader: the committed questions are for another repository. Pass --questions to ask your own.")
    else:
        ask = [q for q in questions if holds(agents, q)]
        if ask:
            text = (DATA / "cold-reader-prompt.md").read_text(encoding="utf-8").replace("{questions}", "\n".join("- %s: %s" % (q["id"], q["question"]) for q in ask)).replace("{agents_md}", agents)
            (out_dir / "cold-reader.txt").write_text(text, encoding="utf-8", newline="\n")
            wrote.append("cold-reader.txt: %s" % plural(len(ask), "question"))
        if len(ask) < len(questions):
            wrote.append("Failed without asking, because AGENTS.md does not hold the answer: %s" % ", ".join(q["id"] for q in questions if q not in ask))
    return wrote


def check_confirmations(confirmations):
    if not isinstance(confirmations, dict):
        raise Broken("the confirmations must be one object, with a page's path and its kind on each line")
    kinds = read_json(next(p for p in HERE.parents if (p / "lib" / "docs-kinds.py").is_file()) / "lib" / "docs-kinds-signals.json", "page kinds")["kinds"]
    for path, c in confirmations.items():
        if not isinstance(c, dict) or c.get("kind") not in kinds + ["unclassified"] or len(str(c.get("reason", "")).split()) < 3:
            raise Broken("the confirmation for %s needs one of the eight kinds or `unclassified`, and a reason of at least three words" % path)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Turn the documentation facts into one ranked plan file.")
    sub = ap.add_subparsers(dest="step", required=True)
    for name in ("prompts", "build"):
        p = sub.add_parser(name)
        p.add_argument("--facts", required=True)
        p.add_argument("--repo", required=True)
        p.add_argument("--questions")
        if name == "prompts":
            p.add_argument("--out-dir", required=True)
        else:
            where = p.add_mutually_exclusive_group(required=True)
            where.add_argument("--out")
            where.add_argument("--out-dir")
            p.add_argument("--confirmations")
            p.add_argument("--answers")
            p.add_argument("--date", default=date.today().isoformat())
    args = ap.parse_args(argv)
    try:
        facts = read_json(args.facts, "facts")
        questions = load_questions(args.repo, args.questions)
        if args.step == "prompts":
            print("\n".join(prompts(facts, args.repo, questions, args.out_dir)))
            return 0
        if args.out_dir:
            names = ("%s_%s_docs-plan%s.md" % (args.date, facts["repo"], "-%d" % n if n > 1 else "") for n in itertools.count(1))
            out = next(p for p in (Path(args.out_dir) / name for name in names) if not p.exists())
        else:
            out = Path(args.out)
        if out.exists():
            raise Broken("%s exists already, and a plan is never overwritten" % out)
        confirmations = read_json(args.confirmations, "confirmations") if args.confirmations else {}
        check_confirmations(confirmations)
        answers = check_answers(read_json(args.answers, "answers")) if args.answers else None
        agents = agents_text(args.repo, facts)
        scored = score(questions, agents, answers) if questions and agents is not None else []
        unasked = len(questions) - len(scored) if questions and agents is not None else 0
        text = build(facts, confirmations, scored, unasked, args.date)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8", newline="\n")
    except (Broken, OSError, KeyError, ValueError, UnicodeDecodeError) as exc:
        print("BROKEN: %s%s" % ("" if isinstance(exc, Broken) else type(exc).__name__ + ": ", exc))
        return 2
    print("Wrote %s" % out.as_posix())
    print(text.split("## The Answer\n\n", 1)[1].split("\n", 1)[0])
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
