#!/usr/bin/env python3
"""
what-it-is: A extractor that turns one CHANGELOG.md version section into release-note text.
what-it-does: Reads CHANGELOG.md, finds the section for a given version, strips fixed-width
  formatting (fenced blocks and inline code spans), pins relative links to the version's tag,
  and writes the result to stdout.
why: A hand-cut git tag is only a ref. GitHub shows a Release only when something creates one,
  and for thirteen tags nothing did. This is the piece that was missing. It deliberately does
  not decide a version, bump a file, or create a tag: the CHANGELOG entry and the tag are both
  authored by a human, and this only publishes what they already wrote.
used-by: .github/workflows/publish-release.yml, scripts/release-check.py, and runnable by hand
  for a dry run.

FIXED-WIDTH TEXT IS REMOVED ON PURPOSE. Release notes are read on a web page, in email
digests, and in the GitHub mobile app, where a monospace run wraps badly and a fenced block
scrolls sideways. The maintainer's instruction is that tags and release notes carry no
fixed-width content. Inline code spans become plain text; fenced blocks are dropped whole,
because a code block in a changelog entry is illustration rather than substance, and half a
code block is worse than none.

STRIPPING THE BACKTICKS MUST NOT CHANGE WHAT THE READER SEES. A code span also tells Markdown
to leave its contents alone, so without the backticks `docs/skills/<name>/` becomes an HTML
tag that GitHub deletes, and the underscores in a path become emphasis. Every character of a
code span that Markdown acts on is therefore escaped. A bare `@v4` would link to, and could
notify, the GitHub user of that name; neither a backslash nor an HTML entity stops that, so an
empty HTML comment breaks the mention instead. Both were checked with `gh api markdown`.

RELATIVE LINKS ARE PINNED TO THE TAG. They work when CHANGELOG.md is read in the repository,
and GitHub does not resolve them on a Release page. Each inline link becomes
`<repository>/blob/v<version>/<path>`, where the repository address is the `repository` field
of library.json. That file is read only when the section holds a relative link, so a section
without one needs no address. Images and reference-style links are not handled, because the
changelog uses neither.

THREE-STATE, MATCHING EVERY OTHER SCRIPT IN THIS DIRECTORY.
  exit 0  the section was found and printed
  exit 1  no section for that version, so the caller must not publish an empty release
  exit 2  BROKEN: CHANGELOG.md missing, unreadable, not valid UTF-8, a relative link with no
          repository address to pin it to, or the self-test failed

NEVER INTERPRET 2 AS CLEAN. An empty stdout with a zero exit would publish a release with no
notes, which reads as a release that had nothing to say rather than one whose extraction
broke. That is the fail-open-by-omission the other gates in this directory exist to close.

ENCODING IS PINNED. Every read passes encoding="utf-8". `docs/internal/release-plans/plan_04_gates-that-cannot-fail-open/CI-01_ci-bootstrap/spec.md`
records why: Python's text mode defaults to the locale encoding, which is cp1252 on this
maintainer's machine, and cp1252 cannot represent the same bytes UTF-8 can, so an unpinned
read can silently see the wrong thing and report a clean result that is really a broken one.
"""

import argparse
import io
import json
import os
import re
import sys

CHANGELOG = "CHANGELOG.md"
MANIFEST = "library.json"

CODE_SPAN = re.compile(r"`([^`]+)`")
# What Markdown acts on inside running text. The colon counts only in `://`, where it would start an autolink.
MARKDOWN_ACTIVE = re.compile(r"[\\*_\[\]<>&~|]|:(?=//)")
BARE_MENTION = re.compile(r"(?<!\w)@(?=\w)")
# The start of an inline link's target, unless that target is an anchor, `//host` or has a scheme.
RELATIVE_LINK = re.compile(r"\]\((?!#|//|[A-Za-z][A-Za-z0-9+.-]*:|\))(?:\./|/)?")


# The rendering fixtures: (what the case proves, changelog text, release-note text that renders as meant).
# The paths with placeholders, `pre-merge/*`, `**Version:**` and `@v4` are shapes this repository's CHANGELOG has used.
FIXTURE_ADDRESS = "https://github.com/example/repo"
FIXTURE_BLOB = FIXTURE_ADDRESS + "/blob/v1.2.0/"
RENDERING_CASES = [
    ("a relative link is pinned to the tag",
     "Its [guide](docs/skills/plab-docs-plan/README.md) helps.",
     "Its [guide](" + FIXTURE_BLOB + "docs/skills/plab-docs-plan/README.md) helps."),
    ("a relative link keeps its fragment and title, and loses a leading ./",
     'See [a](./docs/a.md#part "Title").',
     'See [a](' + FIXTURE_BLOB + 'docs/a.md#part "Title").'),
    ("a relative link whose text is a code span is pinned",
     "[`docs/status_skills.md`](docs/status_skills.md)",
     "[docs/status\\_skills.md](" + FIXTURE_BLOB + "docs/status_skills.md)"),
    ("absolute, mail, protocol-relative and anchor links are left alone",
     "[a](https://example.com/x_y) [b](mailto:a@example.com) [c](//example.com/z) [d](#added)",
     "[a](https://example.com/x_y) [b](mailto:a@example.com) [c](//example.com/z) [d](#added)"),
    ("link syntax inside a code span is not rewritten",
     "Write `[main](docs/a.md)`.",
     "Write \\[main\\](docs/a.md)."),
    ("angle brackets from a code span do not become an HTML tag",
     "Pages live in `docs/skills/<name>/`.",
     "Pages live in docs/skills/\\<name\\>/."),
    ("other Markdown characters from a code span stay literal",
     "`pre-merge/*`, `**Version:**`, `_unassigned/<id>_<slug>`, `&lt;`, `a\\*b`, `https://example.com/a_b`",
     "pre-merge/\\*, \\*\\*Version:\\*\\*, \\_unassigned/\\<id\\>\\_\\<slug\\>, \\&lt;, a\\\\\\*b, "
     "https\\://example.com/a\\_b"),
    ("a bare @name from a code span does not mention a GitHub user",
     "Moved `@v4` and `actions/checkout@v4`.",
     "Moved @<!-- -->v4 and actions/checkout@v4."),
    ("Markdown outside code spans is untouched",
     "**Bold** and _emphasis_ stay, and so does `plain code`.",
     "**Bold** and _emphasis_ stay, and so does plain code."),
]


class Broken(Exception):
    """A failure of this script or its inputs, never a property of one version section."""


def literal(code):
    """The contents of a code span, as plain text that renders exactly as the span showed it."""
    return BARE_MENTION.sub("@<!-- -->", MARKDOWN_ACTIVE.sub(r"\\\g<0>", code))


def to_release_text(text, version, address):
    """Remove fenced blocks, turn code spans into plain text, and pin relative links to the tag.

    Splitting on code spans first is what keeps the last two apart: odd pieces are code, so link
    syntax shown in a code span is escaped and never rewritten.
    """
    text = re.sub(r"^```.*?^```", "", text, flags=re.M | re.S)
    pieces = CODE_SPAN.split(text)
    for i, piece in enumerate(pieces):
        if i % 2:
            pieces[i] = literal(piece)
        else:
            pieces[i] = RELATIVE_LINK.sub(lambda _: "](%s/blob/v%s/" % (address(), version), piece)
    return "".join(pieces).strip()


def extract(changelog_text, version, address):
    """Return the body of the section for `version`, or None when there is no such section.

    `address` is a function returning the repository's web address. It is called only when the
    section holds a relative link, so a repository without one can still be read.

    A section runs from its own `## [x.y.z]` heading to the next `## [` heading or end of file.
    The version is matched literally rather than as a pattern, so a version containing regex
    metacharacters cannot widen the match.
    """
    pattern = r"^## \[%s\].*?$(.*?)(?=^## \[|\Z)" % re.escape(version)
    match = re.search(pattern, changelog_text, flags=re.M | re.S)
    if match is None:
        return None
    return to_release_text(match.group(1), version, address)


def read_changelog(root):
    path = os.path.join(root, CHANGELOG)
    try:
        return io.open(path, encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as exc:
        raise Broken("could not read %s: %s" % (path, exc))


def parse_address(manifest_text):
    """The repository's web address from library.json text: its `repository` field without `.git`."""
    try:
        address = json.loads(manifest_text).get("repository")
    except (ValueError, AttributeError) as exc:
        raise Broken("%s is not a JSON object: %s" % (MANIFEST, exc))
    if not isinstance(address, str) or not address.startswith("https://"):
        raise Broken("the section has a relative link, and %s has no https `repository` address to pin it to" % MANIFEST)
    return address.rstrip("/").removesuffix(".git")


def read_address(root):
    path = os.path.join(root, MANIFEST)
    try:
        return parse_address(io.open(path, encoding="utf-8").read())
    except (OSError, UnicodeDecodeError) as exc:
        raise Broken("the section has a relative link, and %s could not be read: %s" % (path, exc))


def self_test():
    """Prove the extractor against a fixture before any real result is trusted.

    A script that cannot show it still works is not a script anyone should believe, which is
    the rule the detector gates in this directory were built on. These properties are proven:
    a section is found and bounded by the next heading, a missing version returns None rather
    than the whole file, inline code becomes plain text, a fenced block is removed whole, a
    version's regex metacharacters cannot widen the match, every RENDERING_CASES entry comes out
    as written there, and the repository address is asked for only when a link needs it.
    """
    fixture = "\n".join([
        "# Changelog",
        "",
        "## [Unreleased]",
        "",
        "- pending work",
        "",
        "## [1.2.0] - 2026-01-02",
        "",
        "Real prose with `inline code` in it.",
        "",
        "```",
        "a fenced block that must not survive",
        "```",
        "",
        "Trailing sentence.",
        "",
        "## [1.1.0] - 2026-01-01",
        "",
        "Older entry that must not leak upward.",
        "",
    ])

    def unneeded():
        raise Broken("self-test: the repository address was asked for by a section with no relative link")

    got = extract(fixture, "1.2.0", unneeded)
    if got is None:
        raise Broken("self-test: the 1.2.0 section was not found")
    if "Older entry" in got:
        raise Broken("self-test: the section ran past the next heading")
    if "`" in got:
        raise Broken("self-test: an inline code span survived")
    if "fenced block" in got:
        raise Broken("self-test: a fenced block survived")
    if "inline code" not in got or "Trailing sentence." not in got:
        raise Broken("self-test: real prose was lost while stripping formatting")
    if extract(fixture, "9.9.9", unneeded) is not None:
        raise Broken("self-test: a missing version did not return None")
    if extract(fixture, "1.2.0", unneeded) != got:
        raise Broken("self-test: extraction is not deterministic")
    # A version carrying regex metacharacters must be matched literally, never as a pattern.
    if extract(fixture, "1.2..", unneeded) is not None:
        raise Broken("self-test: the version was treated as a regex and widened the match")

    failures = []
    for name, source, want in RENDERING_CASES:
        shown = extract("## [1.2.0] - 2026-01-02\n\n%s\n" % source, "1.2.0", lambda: FIXTURE_ADDRESS)
        if shown != want:
            failures.append("%s\n    wanted %s\n    got    %s" % (name, want, shown))
    if failures:
        raise Broken("self-test: %d rendering case(s) failed\n  - %s" % (len(failures), "\n  - ".join(failures)))

    if parse_address('{"repository": "%s.git"}' % FIXTURE_ADDRESS) != FIXTURE_ADDRESS:
        raise Broken("self-test: the repository address was not read from its `repository` field")
    try:
        parse_address('{"name": "no-address"}')
    except Broken:
        pass
    else:
        raise Broken("self-test: a missing repository address was accepted, which would publish a dead link")
    return True


def main():
    parser = argparse.ArgumentParser(
        description="Print one CHANGELOG version section as release-note text, with no fixed-width content."
    )
    parser.add_argument("version", nargs="?", help="version without a leading v, for example 0.5.3")
    parser.add_argument("--root", default=".", help="repository root holding CHANGELOG.md")
    parser.add_argument("--self-test", action="store_true", help="run the self-test and exit")
    args = parser.parse_args()

    try:
        self_test()
        if args.self_test:
            sys.stdout.write("self-test: PASS (bounded section, missing version, inline code, fenced block, literal version match, pinned links, literal code text)\n")
            return 0
        if not args.version:
            raise Broken("a version argument is required unless --self-test is given")

        version = args.version.lstrip("v")
        body = extract(read_changelog(args.root), version, lambda: read_address(args.root))
        if body is None:
            sys.stderr.write(
                "FINDING: CHANGELOG.md has no section for %s. Refusing to publish an empty release.\n"
                "Add the section, or publish by hand if this tag is deliberately undocumented.\n" % version
            )
            return 1
        if not body:
            sys.stderr.write("FINDING: the section for %s is empty after stripping formatting.\n" % version)
            return 1

        sys.stdout.write(body + "\n")
        return 0
    except Broken as exc:
        sys.stderr.write("BROKEN: %s\n" % exc)
        return 2


if __name__ == "__main__":
    sys.exit(main())
