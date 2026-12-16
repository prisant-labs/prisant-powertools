#!/usr/bin/env python3
"""Keep one documentation run honest: what it may write, what it changed elsewhere, and what it reports.

USAGE
-----
  write-run.py start  --repo <root> --run <folder> --plan <plan.md> --gap gap-NN
  write-run.py start  --repo <root> --run <folder> --cell <cell> --kind <kind> --path <path>
  write-run.py pages  --repo <root> --run <folder>      check <folder>/pages.json before a page is written
  write-run.py sweep  --repo <root> --run <folder>      what the new pages made untrue elsewhere
  write-run.py reader --repo <root> --run <folder>      write the cold reader's prompt, when a page needs one
  write-run.py report --repo <root> --run <folder> --out-dir <dir> --byline <name> [--no-reader "<why>"]

`<folder>` is a new folder outside the repository. `start` writes `run.json` and
`before.json` there, the writer adds `pages.json`, and the other scripts add their results.
Only `report` writes in the project, and only its one file.

THE PAGE LIST
-------------
`pages.json` is a list of at most five objects, the run's target among them:

  path, kind, summary     required; `summary` is a short phrase for the commit and the report
  reader_sentence         required outside docs/internal/; one sentence on what a reader gains
  split_from              the listed page that this one's content was split off
  link                    {"file", "after", "line"}: the line to add, and the whole line it follows
  no_link                 why no link is needed, in place of `link`
  corrects                true when an existing page said something false, and this run corrects it
  cell, cold_read         another cell than the target's, and true to ask for the cold reader

EXIT CODES
----------
  0  the step is done
  1  REFUSED, or a finding that must be settled first; each is named, and nothing was written
  2  BROKEN: an input could not be read
"""

from __future__ import annotations

import argparse
import importlib.util
import itertools
import posixpath
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pagelib as lib  # noqa: E402

STANDARD = lib.ROOT / "skills" / "plab-ship" / "references" / "documentation-standard.md"
FRONT_DOORS = ("README.md", "AGENTS.md", "CLAUDE.md")  # in the root folder, so nothing has to lead to them
SURFACE_NAMES = ("README.md", "index.md", "INDEX.md", "AGENTS.md")


class Refused(Exception):
    """The run must not go on. Each reason starts with a name that does not change."""


def sibling(skill, name):
    """A script of another skill in this plugin, loaded as a module."""
    path = lib.ROOT / "skills" / skill / "scripts" / name
    spec = importlib.util.spec_from_file_location(name.replace("-", "_")[:-3], path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def documents(repo):
    """Every mapped Markdown document that is there now, with its text."""
    return {r["path"]: lib.read(Path(repo) / r["path"]) for r in lib.docs_map.mapped_files(repo) if (Path(repo) / r["path"]).is_file()}


def inbound(docs, path):
    return sorted({d for d, text in docs.items() if d != path and any(target == path for _, target, _ in lib.links(d, text))})


def surfaces(docs, path):
    """Where a reader would look for this page: the entrance pages, and any document that lists its neighbours."""
    folder = posixpath.dirname(path)
    out = {}
    for d, text in docs.items():
        near = {t for _, t, _ in lib.links(d, text) if posixpath.dirname(t) == folder and t not in (d, path)}
        if d != path and (d.rsplit("/", 1)[-1] in SURFACE_NAMES or len(near) >= 2):
            out[d] = len(near)
    return out


def unsafe(path):
    return (not path or path != posixpath.normpath(path) or path.startswith(("/", "..")) or "\\" in path or ":" in path
            or path.startswith(("_local/", ".git/")) or path == "CHANGELOG.md" or not path.endswith(".md"))


def layer(repo, path):
    return lib.docs_map.layer_of(path, lib.docs_map.doc_map(repo)["globs"])


def branch_rule(repo):
    branch, default = lib.branch_state(repo)
    if not branch:
        raise Refused("detached-head: no branch is checked out. Create one first; this run writes nothing")
    if not default:
        raise Refused("default-branch-unknown: git does not say which branch is the default. Run `git config init.defaultBranch <name>` in the repository, then start again")
    if branch == default:
        raise Refused("on-default-branch: `%s` is the default branch. Create a branch first; this run writes nothing" % branch)
    return branch


# ---------------------------------------------------------------- start


def gap_target(repo, plan_path, gap_id):
    """The gap's cell, kind and path, after checking that the repository still has it."""
    plan = sibling("plab-docs-plan", "plan-check.py").Plan(lib.read(plan_path), Path(plan_path).name)
    row = next((r for r in plan.rows("Gaps") if r[0] == gap_id), None)
    if row is None or len(row) != 7:
        raise Refused("gap-not-in-plan: %s holds no %s" % (Path(plan_path).name, gap_id))
    cell, kind, path, evidence = row[1], row[2], row[3].strip("`"), row[5]
    derive = sibling("plab-docs-plan", "derive-docs-facts.py")
    try:
        facts = derive.derive(repo)
    except derive.Broken as exc:
        raise lib.Broken(str(exc))
    if plan.front.get("repo") != facts["repo"]:
        raise Refused("plan-of-another-repository: the plan is for %s, and this is %s" % (plan.front.get("repo"), facts["repo"]))
    if "%s|%s" % (cell, path) not in {g["key"] for g in facts["gap_candidates"]}:
        # An agent found a question gap, so the only check without one is whether the page it read has changed.
        asked = re.search(r"question \S+ `", evidence)
        commit = plan.front.get("commit", "")
        now = Path(repo) / path
        if not asked or lib.text_at(repo, commit, path) != (lib.read(now) if now.is_file() else None):
            raise Refused("evidence-no-longer-holds: the repository no longer has %s (%s). Run /plab-docs-plan again" % (gap_id, evidence))
    return {"cell": cell, "kind": kind, "path": path, "gap": gap_id, "plan": Path(plan_path).name, "evidence": evidence}


def start(args):
    given = [args.cell, args.kind, args.path]
    if args.gap and not args.plan:
        raise Refused("gap-without-plan: a gap id means nothing without its plan. Pass --plan <file>; two plans can use one id for different pages")
    if args.plan and not args.gap:
        raise Refused("plan-without-gap: pass --gap gap-NN with the plan")
    if args.plan and any(given):
        raise Refused("two-targets: pass a plan and a gap, or a cell, a kind and a path")
    if not args.plan and not any(given):
        raise Refused("no-target: pass --plan and --gap, or --cell, --kind and --path")
    if not args.plan and not all(given):
        raise Refused("partial-explicit-target: --cell, --kind and --path are needed together")
    branch = branch_rule(args.repo)
    target = gap_target(args.repo, args.plan, args.gap) if args.plan else {"cell": args.cell, "kind": args.kind, "path": args.path, "gap": None, "plan": None, "evidence": "named by the maintainer"}
    if target["cell"] not in lib.CELLS:
        raise Refused("unknown-cell: `%s` is not a reader and a depth, such as human/use" % target["cell"])
    entry_rules(args.repo, target, target["cell"])
    docs, path = documents(args.repo), target["path"]
    here = Path(args.repo) / path
    exists = here.is_file() and bool(lib.read(here).strip())
    run = {"schema": 1, "target": target, "branch": branch, "base": lib.git(args.repo, "rev-parse", "HEAD").strip(), "change": "expand" if exists else "new",
           "linked_from": inbound(docs, path), "surfaces": sorted(surfaces(docs, path), key=lambda d: (d.count("/"), d)), "changed_before": lib.changed_files(args.repo)}
    folder = Path(args.run)
    if folder.resolve().is_relative_to(Path(args.repo).resolve()):
        raise Refused("run-folder-inside: --run must be outside the repository, so that its files are never taken for documentation")
    folder.mkdir(parents=True, exist_ok=True)
    lib.save(folder / "before.json", lib.docs_check(args.repo))
    lib.save(folder / "run.json", run)
    print("Target: %s `%s`, %s, for %s%s." % ("write" if run["change"] == "new" else "expand", path, target["kind"], target["cell"], " (%s)" % target["gap"] if target["gap"] else ""))
    print("Evidence: %s." % target["evidence"])
    print("Linked already from: %s." % ", ".join(run["linked_from"]) if run["linked_from"] else "No page links to it. A link can go in: %s." % ", ".join(run["surfaces"]))


# ---------------------------------------------------------------- the page list


def entry_rules(repo, entry, cell):
    path = entry["path"]
    if unsafe(path):
        raise Refused("path-unsafe: `%s` must be a Markdown file inside the repository, written with `/`, and not CHANGELOG.md or a file under _local/" % path)
    if entry["kind"] not in lib.KINDS:
        raise Refused("unknown-kind: `%s` is not one of %s" % (entry["kind"], ", ".join(lib.KINDS)))
    found = layer(repo, path)
    if found not in lib.LAYERS:
        raise Refused("not-documentation: the documentation map does not count `%s` as documentation" % path)
    if found != cell.split("/")[0]:
        raise Refused("wrong-reader: the documentation map gives `%s` to the %s reader, and the cell is %s" % (path, found, cell))


def check_pages(repo, run, pages, accepted):
    """Complete the page list in place, or raise Refused. Nothing has been written yet."""
    if not isinstance(pages, list) or not pages or not all(isinstance(p, dict) for p in pages):
        raise lib.Broken("pages.json must be a list of pages")
    if len(pages) > lib.MAX_PAGES:
        kinds = {}
        for p in pages:
            kinds.setdefault(p.get("kind"), []).append(str(p.get("path")))
        raise Refused("too-many-pages: %d pages, and a run writes at most %d. Nothing was written. Split it, for example: %s"
                      % (len(pages), lib.MAX_PAGES, "; ".join("%s (%s)" % (k, ", ".join(v)) for k, v in kinds.items())))
    paths = [p.get("path") for p in pages]
    if len(set(paths)) != len(paths):
        raise Refused("page-listed-twice: each page is listed once")
    if run["target"]["path"] not in paths:
        raise Refused("target-not-listed: the run's target, `%s`, is not in the list" % run["target"]["path"])
    docs, changed = documents(repo), set(lib.changed_files(repo))
    for p in pages:
        for field in ("path", "kind", "summary"):
            if not isinstance(p.get(field), str) or not p[field].strip():
                raise Refused("missing-field: %s needs `%s`" % (p.get("path") or "a page", field))
        path = p["path"]
        p.setdefault("cell", run["target"]["cell"])
        if p["cell"] not in lib.CELLS:
            raise Refused("unknown-cell: `%s` is not a reader and a depth, such as human/use" % p["cell"])
        entry_rules(repo, p, p["cell"])
        if not path.startswith("docs/internal/") and not str(p.get("reader_sentence", "")).strip():
            raise Refused("missing-field: `%s` needs `reader_sentence`, one sentence on what a reader gains" % path)
        if path in changed and path not in accepted:
            raise Refused("page-has-changes: `%s` has uncommitted changes that this run did not make. Commit them first" % path)
        before = lib.text_at(repo, run["base"], path)
        was = lib.kinds.classify(path, before) if before and before.strip() else None
        p["change"] = "expand" if was else "new"
        if was and was["confidence"] == "high" and was["kind"] != p["kind"]:
            raise Refused("kind-changes: `%s` is %s, and the list says %s. Put the new content on a page of its own" % (path, was["kind"], p["kind"]))
        if path == run["target"]["path"]:
            if p.get("split_from"):
                raise Refused("split-from: the target itself is not split off another page")
            if not was and p["kind"] != run["target"]["kind"]:
                raise Refused("kind-changes: the target is %s, and the list says %s" % (run["target"]["kind"], p["kind"]))
        elif p.get("split_from") not in [x for x in paths if x != path]:
            raise Refused("split-from: `%s` must name the listed page it was split off in `split_from`, because a run fills one target only" % path)
        link = p.get("link")
        if link:
            if not isinstance(link, dict) or not all(isinstance(link.get(k), str) and link[k].strip() for k in ("file", "after", "line")):
                raise Refused("link: the link to `%s` needs `file`, `after` and `line`" % path)
            check_link(repo, docs, changed, run, path, link)
        if path in FRONT_DOORS:
            p["no_link"] = "it is where a reader starts"
        p["linked_from"] = inbound(docs, path) or ([p["split_from"]] if p.get("split_from") else [])
        if not link and not p["linked_from"] and not p.get("no_link"):
            raise Refused("no-link: nothing links to `%s`. Give a `link` in one of %s, or say why none is needed in `no_link`" % (path, ", ".join(sorted(surfaces(docs, path))) or "its folder's README.md"))
    return pages


def check_link(repo, docs, changed, run, path, link):
    where = link["file"]
    if where in changed and where not in run["changed_before"]:
        raise Refused("link: `%s` was edited by hand. Undo that; the link is added when the page is committed" % where)
    if where in changed:
        raise Refused("link: `%s` has uncommitted changes. Commit them first" % where)
    if where not in surfaces(docs, path):
        raise Refused("link: `%s` is not where a reader would look for this page. Use one of %s" % (where, ", ".join(sorted(surfaces(docs, path)))))
    if docs[where].splitlines().count(link["after"]) != 1:
        raise Refused("link: the line in `after` must be in `%s` exactly once, as a whole line" % where)
    if "\n" in link["line"] or path not in [t for _, t, _ in lib.links(where, link["line"])]:
        raise Refused("link: the line for `%s` must be one line that links to `%s`" % (where, path))


def pages_step(args, folder, run):
    already = folder / "accepted.json"
    accepted = lib.read_json(already, "accepted list") if already.is_file() else []
    pages = check_pages(args.repo, run, lib.read_json(folder / "pages.json", "page list"), accepted)
    lib.save(folder / "pages.json", pages)
    lib.save(already, sorted({*accepted, *(p["path"] for p in pages)}))
    print("%d page(s) to write:" % len(pages))
    for p in pages:
        how = "link from `%s`" % p["link"]["file"] if p.get("link") else "linked from %s" % ", ".join("`%s`" % x for x in p["linked_from"]) if p["linked_from"] else "no link: %s" % p["no_link"]
        print("- %s `%s` (%s; %s)" % ("write" if p["change"] == "new" else "expand", p["path"], p["kind"], how))


# ---------------------------------------------------------------- the sweep


def sweep(repo, run, pages, before):
    """(findings in the run's own pages, findings elsewhere). Only what this run caused."""
    paths = {p["path"] for p in pages}
    inside, outside = [], []
    for f in lib.docs_check(repo, baseline=before)["findings"]:
        if f["file"] not in paths and f["status"] == "false":  # page-check.py reads the run's own pages in full
            outside.append("%s:%d  %s (%s)" % (f["file"], f["line"], f["evidence"], f["rule"]))
    docs = documents(repo)
    docs.update({p: lib.read(Path(repo) / p) for p in paths if (Path(repo) / p).is_file()})
    for p in pages:
        old = lib.text_at(repo, run["base"], p["path"]) or ""
        gone = set(lib.slugs(old)) - set(lib.slugs(docs.get(p["path"], "")))
        for d, text in sorted(docs.items()):
            for line, target, anchor in lib.links(d, text):
                if target == p["path"] and anchor in gone:
                    (inside if d in paths else outside).append("%s:%d  links to `%s#%s`, a heading this run renamed or removed (anchor)" % (d, line, target, anchor))
        if p["change"] == "new":
            for d, near in sorted(surfaces(docs, p["path"]).items()):
                listed = [t for _, t, _ in lib.links(d, docs[d])]
                if near >= 2 and d not in paths and p["path"] not in listed and (p.get("link") or {}).get("file") != d:
                    outside.append("%s:1  links to %d pages beside `%s` and not to it (index-entry)" % (d, near, p["path"]))
    return inside, outside


def sweep_step(args, folder, run):
    inside, outside = sweep(args.repo, run, lib.load_pages(folder), folder / "before.json")
    lib.save(folder / "sweep.json", {"inside": inside, "outside": outside})
    for f in inside:
        print("FIX NOW  " + f)
    for f in outside:
        print("REPORT   " + f)
    print("%s: %d to fix in this run's pages, %d to report. This script edits nothing." % ("FINDINGS" if inside else "CLEAN", len(inside), len(outside)))
    return 1 if inside else 0


# ---------------------------------------------------------------- the cold reader


def cold_read(page):
    """Discover and Use pages for people, and any page the maintainer asked for (DS-02 D2, which pages get the cold reader)."""
    return page["cell"] in ("human/discover", "human/use") or page.get("cold_read") is True


def reader_text(standard=None):
    """The cold reader's instructions, taken from the documentation standard so that there is one copy."""
    section = re.search(r"^## The cold reader\n(.*?)(?=^## )", lib.read(standard or STANDARD), re.M | re.S)
    text = "\n".join(re.sub(r"^> ?", "", line) for line in section.group(1).splitlines() if line.startswith(">")) if section else ""
    numbers = re.findall(r"^(\d)\. .+\?$", text, re.M)
    if numbers != list("12345"):
        raise lib.Broken("the documentation standard no longer holds the cold reader's five questions; found %s" % (", ".join(numbers) or "none"))
    return text


def reader_step(args, folder, run):
    pages = [p["path"] for p in lib.load_pages(folder) if cold_read(p)]
    if not pages:
        print("No cold reader: no page is for a person who discovers or uses something.")
        return 0
    copy = next(folder / ("reader-%d" % n) for n in itertools.count(1) if not (folder / ("reader-%d" % n)).exists())
    text = reader_text()
    lib.throwaway_copy(args.repo, copy)
    (folder / "cold-reader.txt").write_text(
        "%s\n\nThe documents:\n\n%s\n\nYour throwaway folder is `%s`. Run the quick start there, and change nothing outside it. Never push, publish, install software, sign in, or start a session with a model: name such a step and do not run it.\n\n"
        "Reply with one JSON list and nothing else. Give one object for each question you could not answer and each step that did not behave as written, and `[]` when there is none:\n\n"
        '[{"page": "<path>", "where": "question 1 to 5, or the step", "problem": "<one sentence>"}]\n'
        % (text.strip(), "\n".join("- `%s`" % (copy / p).as_posix() for p in pages), copy.as_posix()), encoding="utf-8", newline="\n")
    print("cold-reader.txt: %d page(s). Give it to one agent with model: sonnet." % len(pages))
    return 0


def reader_result(folder, pages, why):
    """The cold reader's findings, each settled, or the reason it did not run."""
    if not any(cold_read(p) for p in pages):
        return None, "Not needed: no page is for a person who discovers or uses something."
    path = folder / "cold-reader.json"
    if not path.is_file():
        if why:
            return None, "Not run: %s." % why.rstrip(".")
        raise Refused("cold-reader-missing: save the reply as cold-reader.json, or say why it did not run with --no-reader")
    found = lib.read_json(path, "cold reader's reply")
    if not isinstance(found, list) or not all(isinstance(g, dict) and str(g.get("problem", "")).strip() for g in found):
        raise lib.Broken("cold-reader.json must be a list of objects, each with a `problem`")
    for g in found:
        if g.get("fixed") is not True and not str(g.get("reason", "")).strip():
            raise Refused('cold-reader-open: "%s" needs `"fixed": true`, or a `reason` why it stays' % g["problem"])
    return found, None


# ---------------------------------------------------------------- the report


def strays(repo, run, pages):
    """Files that changed and are not this run's to change."""
    allowed = {p["path"] for p in pages} | {p["link"]["file"] for p in pages if p.get("link")} | set(run["changed_before"])
    committed = [p for p in lib.git(repo, "diff", "--name-only", "-z", run["base"], "HEAD").split("\0") if p]
    return sorted({*committed, *lib.changed_files(repo)} - allowed)


def changelog(pages):
    """One line for each change that a reader would notice. The run never opens CHANGELOG.md."""
    out = {}
    for p in pages:
        head = "Added" if p["change"] == "new" else "Fixed" if p.get("corrects") else "Changed"
        if not p["path"].startswith("docs/internal/"):
            out.setdefault(head, []).append("- **%s.** %s" % (p["summary"].strip()[:1].upper() + p["summary"].strip()[1:].rstrip("."), p["reader_sentence"].strip()))
    return [line for head in ("Added", "Changed", "Fixed") if head in out for line in ["### %s" % head, "", *out[head], ""]]


def cell_text(value):
    return re.sub(r"\s+", " ", str(value)).replace("|", "\\|").strip() or "-"


def table(head, rows):
    return ["| %s |" % " | ".join(head), "|%s|" % "|".join(["---"] * len(head))] + ["| %s |" % " | ".join(cell_text(c) for c in r) for r in rows]


def report_step(args, folder, run):
    pages = lib.load_pages(folder)
    done = {c["path"]: c for c in lib.read_json(folder / "commits.json", "commits")}
    commands = lib.load_record(folder / "commands.json")
    swept = lib.read_json(folder / "sweep.json", "sweep")
    extra = strays(args.repo, run, pages)
    if extra:
        raise Refused("stray-files: this run may change only its pages and their links, and these changed too: %s" % ", ".join(extra))
    found, no_reader = reader_result(folder, pages, args.no_reader)
    held = [c for c in done.values() if c["state"] == "held"]
    t = run["target"]
    answer = "%d of %d page%s committed on `%s`%s. Nothing was pushed." % (len(done) - len(held), len(pages), " is" if len(pages) == 1 else "s are", run["branch"], ", and %d held" % len(held) if held else "")
    lines = ["---", "type: docs-write-run", "date: %s" % args.date, "branch: %s" % run["branch"], "base: %s" % run["base"], "target: %s" % t["path"], "gap: %s" % (t["gap"] or "none"), "plan: %s" % (t["plan"] or "none"), "---", "",
             "# Documentation written: %s" % t["path"], "", "## The Answer", "", answer, "", "Why this page: %s." % t["evidence"].rstrip("."), "", "## Pages", ""]
    lines += table(["Page", "Kind", "Change", "Found from", "Result"],
                   [["`%s`" % p["path"], p["kind"], "new" if p["change"] == "new" else "expanded", p["link"]["file"] if p.get("link") else ", ".join(p["linked_from"]) or p["no_link"],
                     done[p["path"]]["commit"][:10] if done[p["path"]]["state"] == "committed" else "held: " + "; ".join(done[p["path"]]["why"])] for p in pages])
    lines += ["", "## Commands", ""]
    lines += table(["Page", "Command", "Result"], [["`%s`" % r["page"], "`%s`" % r["command"].strip().split("\n")[0].replace("`", ""), "ran, exit %d" % r["exit"] if r["status"] == "ran" else "not run: " + r["reason"]] for r in commands]) if commands else ["The pages show no commands."]
    lines += ["", "## Cold Reader", ""]
    if found is None:
        lines.append(no_reader)
    elif found:
        lines += table(["Page", "Where", "Problem", "Result"], [["`%s`" % Path(str(g.get("page", "-"))).name, g.get("where", "-"), g["problem"], "fixed" if g.get("fixed") is True else "stays: " + g["reason"]] for g in found])
    else:
        lines.append("It answered all five questions, and every step behaved as written.")
    lines += ["", "## Pages This Run Made Untrue", ""] + (["- " + f for f in swept["outside"]] + ["", "None of these was edited. `/plab-docs-refresh` can fix them."] if swept["outside"] else ["None."])
    drafts = changelog([p for p in pages if done[p["path"]]["state"] == "committed"])
    lines += ["", "## Draft Changelog Lines", ""] + (["For `CHANGELOG.md`, which this run did not edit:", "", "```markdown", *drafts[:-1], "```"] if drafts else ["None: no page outside `docs/internal/` was added or changed."])
    unproved = ["`%s` in `%s` was not run: %s." % (r["command"].strip().split("\n")[0].replace("`", ""), r["page"], r["reason"]) for r in commands if r["status"] != "ran"]
    unproved += [no_reader] if no_reader and no_reader.startswith("Not run") else []
    unproved.append("Whether the prose is right where no command or path proves it. Read each page before you merge.")
    lines += ["", "## What I Don't Know", ""] + ["- " + u for u in unproved]
    names = ("%s_%s%s.md" % (args.date, re.sub(r"[^a-z0-9]+", "-", args.byline.lower()).strip("-") or "run", "-%d" % n if n > 1 else "") for n in itertools.count(1))
    before = folder / "record.txt"  # where this run's record went, so that a corrected page does not leave an old record beside the new one
    mine = Path(lib.read(before).strip()) if before.is_file() else None
    out = mine if mine and mine.is_file() and mine.parent == Path(args.out_dir).resolve() else next(p for p in (Path(args.out_dir) / name for name in names) if not p.exists())
    out.parent.mkdir(parents=True, exist_ok=True)
    before.write_text(str(out.resolve()), encoding="utf-8")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("Wrote %s" % out.as_posix())
    print(answer)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Keep one documentation run honest.")
    sub = ap.add_subparsers(dest="step", required=True)
    for name in ("start", "pages", "sweep", "reader", "report"):
        p = sub.add_parser(name)
        p.add_argument("--repo", required=True)
        p.add_argument("--run", required=True)
        if name == "start":
            for option in ("--plan", "--gap", "--cell", "--kind", "--path"):
                p.add_argument(option)
        if name == "report":
            p.add_argument("--out-dir", required=True)
            p.add_argument("--byline", required=True)
            p.add_argument("--no-reader")
            p.add_argument("--date", default=date.today().isoformat())
    args = ap.parse_args(argv)
    folder = Path(args.run)
    try:
        if args.step == "start":
            start(args)
            return 0
        run = lib.load_run(args.repo, folder)
        return {"pages": pages_step, "sweep": sweep_step, "reader": reader_step, "report": report_step}[args.step](args, folder, run) or 0
    except Refused as exc:
        print("REFUSED %s" % exc)
        return 1
    except (lib.Broken, lib.kinds.Broken, lib.docs_map.Broken, OSError, KeyError, TypeError, ValueError, AttributeError) as exc:
        print("BROKEN: %s%s" % ("" if type(exc).__name__ == "Broken" else type(exc).__name__ + ": ", exc))
        return 2


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
