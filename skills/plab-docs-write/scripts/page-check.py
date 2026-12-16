#!/usr/bin/env python3
"""Check documentation pages before they are committed, after proving that every rule can fail.

USAGE
-----
  page-check.py <page> [<page> ...] [--repo <root>] [--kind <kind>] [--base <ref>] [--record <json>]
  page-check.py --run <folder> [--repo <root>]        the page list, the base commit and the record of one run
  page-check.py --self-test

EXIT CODES
----------
  0  CLEAN     the self-test passed and every page satisfies every rule
  1  FINDINGS  the self-test passed and at least one rule failed; each is named
  2  BROKEN    the self-test failed, or an input could not be read

Never read 2 as clean.

THE RULES (DS-02, docs write)
-----------------------------
  K1-one-kind      the page does one job; each heading that does another one is named
  K2-right-kind    the page is the kind it was listed as, and an expanded page keeps the kind it had at --base
  K3-split-linked  a page that was split off is linked from the page it came from (--run)
  C1-evidence      every command states what to expect, and either ran, exited 0 and showed it, or says why it was not run
  C2-never-run     a command that must never run does not claim that it ran
  C3-record        what the page says a command printed is what run-commands.py recorded (--record)
  N1-exists        every path, skill and flag that the page names exists, as lib/docs-check.py finds
  N2-script-flag   every flag on a command line exists in the script that the line starts
  D1-dashes        no em-dash and no en-dash

The kinds come from lib/docs-kinds.py. A page whose kind that script is not sure of passes
K2, because its shape does not say. pagelib.py describes the evidence that C1 to C3 read.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pagelib as lib  # noqa: E402

SAMPLE = lib.HERE.parent / "examples" / "sample-page"


class Page:
    def __init__(self, repo, entry, text=None):
        self.path, self.entry = entry["path"], entry
        self.text = lib.read(Path(repo) / self.path) if text is None else text
        self.found = lib.kinds.classify(self.path, self.text)
        self.blocks = lib.command_blocks(self.text)


def k1(p, ctx):
    if p.found["mixed"]:
        for k in p.found["kinds_found"]:
            for s in p.found["sections"]:
                if k["kind"] != p.found["kind"] and s["kind"] == k["kind"] and s["heading"] in k["headings"]:
                    yield s["line"], 'the heading "%s" is %s, and the page is %s. Move it to a page of its own' % (s["heading"], k["kind"], p.found["kind"])


def k2(p, ctx):
    sure = p.found["confidence"] == "high"
    wanted = p.entry.get("kind")
    if wanted and sure and p.found["kind"] != wanted:
        yield 1, "the page was listed as %s and reads as %s" % (wanted, p.found["kind"])
    before = lib.text_at(ctx["repo"], ctx["base"], p.path) if ctx["base"] else None
    if before and before.strip():
        was = lib.kinds.classify(p.path, before)
        if sure and was["confidence"] == "high" and was["kind"] != p.found["kind"]:
            yield 1, "the page was %s at %s and is now %s" % (was["kind"], ctx["base"][:12], p.found["kind"])


def k3(p, ctx):
    for other in ctx["pages"]:
        if other.entry.get("split_from") == p.path and other.path not in [target for _, target, _ in lib.links(p.path, p.text)]:
            yield 1, "`%s` was split off this page, and this page does not link to it" % other.path


def c1(p, ctx):
    for info, _, body, first, _ in lib.fences(p.text.splitlines()):
        if info in lib.MIXED_INFOS or (not info and body and lib.LOOKS_RUN.match(body[0])):
            yield first + 1, "a command belongs in a `bash` block of its own, so that it can be run. Its output goes in a `text` block"
    lines, shown = p.text.splitlines(), set()
    for _, _, _, first, last in lib.fences(lines):
        shown.update(range(first, last + 1))
    for n, line in enumerate(lines):
        m = re.match(r"\s*(?:>\s*)+(?:```+|~~~+)\s*([\w-]+)", line)
        if m and n not in shown and m.group(1).lower() in lib.COMMAND_INFOS | lib.MIXED_INFOS:
            yield n + 1, "a command inside a quote cannot be run. Take the block out of the quote"
    for b in p.blocks:
        name = b.command.strip().splitlines()[0] if b.command.strip() else "(empty)"
        if b.status is None:
            yield b.line, "the command `%s` has no result. Run run-commands.py, or say why it was not run" % name
        elif b.status == "ran":
            m = re.match(r"exit (-?\d+), (matched|not matched)$", b.note)
            if not m:
                yield b.line, "the result of `%s` is not in the form that run-commands.py writes" % name
            elif m.group(1) != "0":
                yield b.line, "the command `%s` exited %s" % (name, m.group(1))
            elif not b.expect:
                yield b.line, "the command `%s` does not state what to expect" % name
            elif not (b.output.strip() == "" if b.expect == lib.NO_OUTPUT else b.expect in b.output):
                yield b.line, "the output of `%s` does not hold `%s`" % (name, b.expect)


def c2(p, ctx):
    for b in p.blocks:
        if b.status == "ran" and lib.refusal(b):
            yield b.line, "`%s` must not be run, because %s, and the page says that it ran" % (b.command.strip().splitlines()[0], lib.refusal(b))


def c3(p, ctx):
    if ctx["record"] is None:
        return
    recorded = [r for r in ctx["record"] if r["page"] == p.path]
    for n, b in enumerate(p.blocks):  # by position, because one command can be on a page twice with different results
        if b.status is None:
            continue
        name, same = (b.command.strip().splitlines() or ["(empty)"])[0], recorded[n] if n < len(recorded) else None
        if not same or same["command"] != b.command:
            yield b.line, "no run of `%s` is recorded at this place on the page. Run run-commands.py again" % name
        elif same["status"] != b.status:
            yield b.line, "the page says that `%s` was %s, and the record says %s" % (name, b.status, same["status"])
        elif b.status == "ran" and (same["output"].strip() != b.output.strip() or not b.note.startswith("exit %d," % same["exit"])):
            yield b.line, "the page does not show what `%s` printed" % name


def n1(p, ctx):
    for f in ctx["exists"]:
        if f["file"] == p.path and f["status"] == "false" and f["rule"] != "budget-over":
            yield f["line"], "%s (%s)" % (f["evidence"], f["rule"])


def n2(p, ctx):
    root = Path(ctx["repo"]).resolve()
    here = lib.start_folder(root, p.path, p.text)
    for b in p.blocks:
        for line in re.split(r"\n|&&|;", b.command):
            moved = re.match(r"\s*cd\s+[\"']?([^\s\"']+)", line)
            if moved:
                there = (here / moved.group(1)).resolve()
                here = there if there.is_dir() and there.is_relative_to(root) else here
                continue
            m = re.match(r"\s*(?:python3?|node|bash|sh)\s+([\w./-]+\.(?:py|mjs|js|sh))\b(.*)", line)
            script = here / m.group(1) if m else None
            if not script or not script.is_file():
                continue
            known = lib.read(script)
            for flag in re.findall(r"(?<![\w-])--[a-z][a-z0-9-]*", m.group(2)):
                if flag == "--help" and "argparse" in known:
                    continue
                if not re.search(re.escape(flag) + r"(?![\w-])", known):
                    yield b.line, "`%s` does not define `%s`" % (m.group(1), flag)


def d1(p, ctx):
    for n, line in enumerate(p.text.splitlines(), 1):
        if chr(0x2013) in line or chr(0x2014) in line:
            yield n, "the line holds an em-dash or an en-dash"


RULES = {"K1-one-kind": k1, "K2-right-kind": k2, "K3-split-linked": k3, "C1-evidence": c1, "C2-never-run": c2, "C3-record": c3,
         "N1-exists": n1, "N2-script-flag": n2, "D1-dashes": d1}


def check(repo, entries, base=None, record=None, exists=None):
    pages = [Page(repo, e) for e in entries]
    exists = lib.docs_check(repo, [p.path for p in pages])["findings"] if exists is None else exists
    ctx = {"repo": repo, "pages": pages, "base": base, "record": record, "exists": exists}
    return ["%s  %s:%d  %s" % (name, p.path, line, why) for p in pages for name, rule in RULES.items() for line, why in rule(p, ctx)]


# ---------------------------------------------------------------- the self-test

WORDS = "These words only fill the section so that it is long enough to count. " * 6
FLAGS = "\n## Flags\n\n| Flag | Meaning |\n|---|---|\n" + "| `--go` | starts the tool and prints one word when it is ready for you |\n" * 5 + "\n" + WORDS + "\n"


def put(old, new):
    def change(t):
        if t.count(old) < 1:
            raise lib.Broken("the sample page no longer holds %r" % old)
        return t.replace(old, new, 1)
    return change


BREAKS = {
    "K1-one-kind": lambda t: t + FLAGS,
    "K2-right-kind": lambda t: "# The demo tool\n" + FLAGS * 2,
    "K3-split-linked": put("[the other page](other.md)", "the other page"),
    "C1-evidence": put("<!-- ran: exit 0, matched -->", "<!-- ran: exit 1, matched -->"),
    "C2-never-run": put("<!-- not run: it publishes to a remote -->", "<!-- ran: exit 0, matched -->"),
    "C3-record": put("ready to go", "ready to go, and more"),
    "N1-exists": put("skills/plab-demo/scripts/tool.py` ", "skills/plab-demo/scripts/gone.py` "),
    "N2-script-flag": put("tool.py --go", "tool.py --nosuch"),
    "D1-dashes": put("one word", "one" + chr(0x2014) + "word"),
}


def self_test():
    universe = lib.read_json(SAMPLE / "universe.json", "sample files")
    text = lib.read(SAMPLE / "page.md")
    folder = Path(tempfile.mkdtemp(prefix="page-check-"))
    try:
        for path, body in {**universe["files"], "docs/page.md": text}.items():
            (folder / path).parent.mkdir(parents=True, exist_ok=True)
            (folder / path).write_text(body, encoding="utf-8", newline="\n")
        lib.git(folder, "init", "-q", "-b", "main")
        lib.git(folder, "add", "-A")
        lib.git(folder, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "core.autocrlf=false", "commit", "-q", "-m", "sample")
        entries = [{"path": "docs/page.md", "kind": "how-to"}, {"path": "docs/other.md", "kind": "reference", "split_from": "docs/page.md"}]

        def findings(changed, exists=()):
            (folder / "docs" / "page.md").write_text(changed, encoding="utf-8", newline="\n")
            return check(folder, entries, "HEAD", universe["record"], exists)

        clean = findings(text, None)
        if clean:
            raise lib.Broken("the sample page is not clean: %s" % clean)
        for name, change in BREAKS.items():
            if not any(f.startswith(name) for f in findings(change(text), None if name == "N1-exists" else ())):
                raise lib.Broken("%s does not notice its planted fault" % name)
        if set(BREAKS) != set(RULES):
            raise lib.Broken("the rules and their planted faults differ: %s" % sorted(set(BREAKS) ^ set(RULES)))
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    return "%d rules, %d planted faults found" % (len(RULES), len(BREAKS))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check documentation pages before they are committed.")
    ap.add_argument("pages", nargs="*")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--run")
    ap.add_argument("--kind", choices=lib.KINDS)
    ap.add_argument("--base")
    ap.add_argument("--record")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    try:
        proved = self_test()
        if args.self_test:
            print("OK: %s" % proved)
            return 0
        entries, base, record = [{"path": Path(p).as_posix(), "kind": args.kind} for p in args.pages], args.base, None
        if args.run:
            entries, base = lib.load_pages(args.run), lib.load_run(args.repo, args.run)["base"]
            args.record = Path(args.run) / "commands.json"
        if not entries:
            raise lib.Broken("give at least one page, --run or --self-test")
        if base:
            lib.known_commit(args.repo, base)
        if args.record:
            record = lib.load_record(args.record)
        found = check(args.repo, entries, base, record)
    except (lib.Broken, lib.kinds.Broken, OSError, KeyError, ValueError, TypeError, AttributeError) as exc:
        print("BROKEN: %s%s" % ("" if isinstance(exc, (lib.Broken, lib.kinds.Broken)) else type(exc).__name__ + ": ", exc))
        return 2
    for f in found:
        print(f)
    skipped = "" if record is not None else " C3-record was skipped, because no --record was given."
    print("%s: %s; %d page(s), %d finding(s).%s" % ("FINDINGS" if found else "CLEAN", proved, len(entries), len(found), skipped))
    return 1 if found else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
