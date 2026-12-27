#!/usr/bin/env python3
"""
Every skill's SKILL.md stays small enough to survive a long session. Invoked by CI.

EXIT-CODE CONTRACT
------------------
  0  CLEAN    self-test proved AND every SKILL.md is at or under the limit
  1  FINDINGS self-test proved AND at least one SKILL.md is over it
  2  BROKEN   the self-test failed, no skill was found, or a file is not readable UTF-8

NEVER INTERPRET 2 AS CLEAN.

WHY A LIMIT
-----------
When Claude Code compacts a long session it keeps only the first part of each skill it
loaded, about 20,000 bytes. plab-wrap-session had grown to 35,467 bytes, and it runs at the
end of a session, when that cut has usually happened: its last sections, the continuation
prompt and the self-check, were the ones lost (H-08, core-skill fixes, 2026-12-27).

A file over the limit is shortened by moving detail to the skill's references/ folder and
saying in SKILL.md when to read it. Do not raise the limit to make a file pass.

Bytes are counted with LF line endings, so a Windows checkout and CI give one answer.
"""

import argparse
import sys
import tempfile
from pathlib import Path

LIMIT = 20_000
ROOT = Path(__file__).resolve().parent.parent


class Broken(Exception):
    """The check could not read what it judges. Exit 2, never clean."""


def sizes(root):
    """[(skill name, bytes)] for every skills/*/SKILL.md, largest first."""
    out = []
    for path in sorted((root / "skills").glob("*/SKILL.md")):
        try:
            text = path.read_bytes().decode("utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            raise Broken("cannot read %s: %s" % (path, exc))
        out.append((path.parent.name, len(text.replace("\r\n", "\n").encode("utf-8"))))
    if not out:
        raise Broken("no skills/*/SKILL.md under %s" % root)
    return sorted(out, key=lambda row: -row[1])


def over(rows):
    return [(name, size) for name, size in rows if size > LIMIT]


def self_test():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        try:
            sizes(root)
        except Broken:
            pass
        else:
            raise Broken("self-test: a tree with no skill was not refused")
        files = {
            "at-limit": b"x" * LIMIT,
            "over-limit": b"x" * (LIMIT + 1),
            "crlf": b"xxx\r\n" * (LIMIT // 4),  # at the limit with LF, over it as stored
            "wide": "\u00e9".encode("utf-8") * (LIMIT // 2 + 1),  # over in bytes, under in characters
        }
        for name, data in files.items():
            (root / "skills" / name).mkdir(parents=True)
            (root / "skills" / name / "SKILL.md").write_bytes(data)
        got = sorted(name for name, _ in over(sizes(root)))
        if got != ["over-limit", "wide"]:
            raise Broken("self-test: expected over-limit and wide, got %s" % got)
        (root / "skills" / "wide" / "SKILL.md").write_bytes(b"\xff\xfe")
        try:
            sizes(root)
        except Broken:
            pass
        else:
            raise Broken("self-test: a file that is not UTF-8 was not refused")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Fail when a skill's SKILL.md is over %d bytes." % LIMIT)
    parser.add_argument("--root", type=Path, default=ROOT, help="the repository to check (default: this one)")
    args = parser.parse_args(argv)
    try:
        self_test()
        rows = sizes(args.root)
    except Broken as exc:
        print("BROKEN: %s" % exc, file=sys.stderr)
        return 2
    bad = over(rows)
    for name, size in bad:
        print("  skills/%s/SKILL.md: %d bytes, %d over the limit of %d. Move detail to skills/%s/references/."
              % (name, size, size - LIMIT, LIMIT, name))
    if bad:
        print("FINDINGS: %d skill(s) over the limit." % len(bad))
        return 1
    print("CLEAN: canary proved, %d skills checked, the largest is %s at %d of %d bytes."
          % (len(rows), rows[0][0], rows[0][1], LIMIT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
