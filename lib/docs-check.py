#!/usr/bin/env python3
"""Find documentation that is no longer true, without a model.

DS-03 (docs refresh). Reads every Markdown file the documentation map names
(`lib/docs-map.py`) and reports each claim the repository itself disproves.

EXIT-CODE CONTRACT
------------------
  0  the self-test proved every rule, and no claim is false
  1  the self-test proved every rule, and at least one claim is false
  2  BROKEN: a rule could not be proved, the folder is not a git repository, or
     an input could not be read

Never read 2 as clean. `unverified` entries are listed and never set exit 1.
With `--report-only`, findings exit 0, except a document over its size limit.

THE RULES
---------
  path-missing   a cited path that does not exist
  name-missing   a `plab-` skill that has no folder
  flag-missing   a flag the named skill does not define
  count-stale    a stated number of skills that is wrong
  ignored-cite   a cited file that git ignores, so nobody who clones can open it
  version-claim  a skill version in prose, where the version gate does not look
  dash-excluded  a dash in a file the dash gate excludes by name
  budget-over    an always-loaded agent document over its size limit
  fence-unclosed a code block that never closes, which hides the text after it

FALSE, OR UNVERIFIED
--------------------
`false` means the repository disproves the claim. `unverified` means the script
cannot tell: the sentence is conditional or about the future, the document
declares itself a draft, or a skill's page may mean another project. A wrong
`false` costs more trust than a missed claim, so doubt lands on `unverified`.
An unclosed code block in a file under `skills/` is `unverified` too, because its
templates nest blocks on purpose and an agent reads the raw text.

WHICH PATHS ARE ABOUT THIS REPOSITORY
-------------------------------------
A link always is. A backtick span is when its first folder exists here, or when
git records that the path was tracked once. Two things are not claims about this
repository, and are not reported unless git has seen them here: a bare file name
such as `package.json`, and a folder in a skill's page that is neither `skills/`
nor one of that skill's own folders, because a skill's page describes the
project the skill runs in. A bare file name that git has seen is unverified,
unless git records that the file of that name in the top folder was renamed.

Names, flags and paths are read from backtick spans and link targets only, never
from bare prose. Counts are read from prose, in the fixed shapes of COUNT_SHAPES.

Stdlib only. Reads the repository and writes nothing in it; the self-test builds
its fixture in a temporary folder.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
DOCS_MAP_PATH = HERE / "docs-map.py"
SAMPLE = HERE / "examples" / "docs-check-sample" / "tree"
BUDGETS = ".github/docs-budgets.json"
SCHEMA = 1
GIT_ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0", LC_ALL="C")

KNOWN_EXT = (".md", ".py", ".json", ".yml", ".yaml", ".sh", ".mjs", ".js", ".toml", ".txt")
SPAN_RE = re.compile(r"(?<!`)`([^`]+)`(?!`)")
LINK_RE = re.compile(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
FENCE_RE = re.compile(r"^\s*(```+|~~~+)")
# A code block's marker as Markdown reads it: the fence and a label. A backtick fence has no backtick in its label.
FENCE_MARK_RE = re.compile(r"(`{3,}(?=[^`]*$)|~{3,})(.*)$")
LIST_MARK_RE = re.compile(r"(?:[-*+]|\d{1,9}[.)])(?= |$)")
# A page named for a date, a version or a decision number records what was true when it was written.
RECORD_RE = re.compile(r"(?:^|/)(?:\d{4}-|ADR-?\d|v?\d+\.\d+)[^/]*$", re.I)
RELEASE_HEAD_RE = re.compile(r"^## \[\d+\.\d+\.\d+\] - \d{4}-\d{2}-\d{2}")
SENTENCE_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z`*\[(\"])")
NAME_RE = re.compile(r"^/?(?:prisant-powertools:)?(plab-[a-z0-9]+(?:-[a-z0-9]+)*)(?=$|\s)")
FLAG_RE = re.compile(r"^(--[a-z][a-z0-9-]*)(?=$|[\s=])")
FLAG_TOKEN_RE = re.compile(r"(?<![\w-])--[a-z][a-z0-9-]*")
VERSION_RE = re.compile(r"`(plab-[a-z0-9-]+)`\s+v?(\d+\.\d+\.\d+)\b(?!\+)")
VERSION_TAG_RE = re.compile(r"^v?\d+(?:\.\d+)+$")
NOT_A_PATH_RE = re.compile(r"[\s*?<>{}$|=@\"'()\\%,;]|\.\.\.|^[a-z][a-z0-9+.-]*:|^[/~:!-]|YYYY|\bnnnn\b|\bNN\b|X\.Y\.Z|X-\d|\bfoo\b|^path/to/|\.local\.(?:md|json)$", re.I)

EXAMPLE_RE = re.compile(r"\b(?:for example|e\.g\.|such as|placeholder|hypothetical|does not exist|do not exist|no such|not a real|"
                        r"deliberately missing|invalid|would be|has no|have no|takes no|there is no|does not accept|does not take)\b"
                        r"|\b(?:example|wrong|right)[,:]", re.I)
HISTORY_RE = re.compile(r"\b(?:was|were|formerly|previously|renamed from|remove[sd]|retired|replaced|used to)\b|\b\d{4}-\d{2}-\d{2}\b|\bv\d+\.\d", re.I)
OUTPUT_RE = re.compile(r"\b(?:writes?|written|output|lands? in|saved? (?:to|in)|stored in|goes? (?:to|in)|gitignored|creates?|keeps?)\b", re.I)
COUNT_TIED_RE = re.compile(r"\b(?:as of|since|at v|in v)", re.I)
# The sentence is conditional or about the future, so a missing thing does not make it false.
TENTATIVE_RE = re.compile(r"\b(?:if|when|once|until|unless|yet|will|may|might|could|planned|proposed|renamed|no longer|opts? in|opted in|that (?:carries|lacks|has))\b", re.I)
VERSION_TIED_RE = re.compile(r"\b(?:as of|from|since|through|until|added|introduced|first|before|up to|requires?|needs?|at least|or (?:later|newer|above))\b", re.I)
REPO_NAME_RE = re.compile(r"^[A-Za-z0-9][\w.-]*/[\w.-]+$")
DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")

ONES = "one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
WORDS = {w: i + 1 for i, w in enumerate(ONES)}
WORDS["twenty"] = 20
WORDS.update({"twenty-" + w: 20 + i + 1 for i, w in enumerate(ONES[:9])})
NUMBER = r"(%s|\d{1,3})" % "|".join(sorted(WORDS, key=len, reverse=True))
MANUAL = r"(?:manual-only|explicit-invocation|explicit-only)"

# Each shape names what its numbers count. `any` is a total with no stated scope, so it is at most unverified.
COUNT_SHAPES = [
    (("total",), re.compile(r"\b%s (?:general-purpose )?agent skills\b" % NUMBER, re.I)),
    (("total",), re.compile(r"\*\*Skills:?\*\*\s*\|?\s*%s\b" % NUMBER, re.I)),
    (("total",), re.compile(r"\bthe %s skills, one folder each" % NUMBER, re.I)),
    (("manual", "total"), re.compile(r"\b%s of the %s ship with `disable-model-invocation" % (NUMBER, NUMBER), re.I)),
    (("auto",), re.compile(r"\b%s (?:auto-discoverable|auto-invocable)\b" % NUMBER, re.I)),
    # "Three manual-only cases" counts cases, so no noun but `skills` may follow.
    (("manual",), re.compile(r"\b%s %s\b(?!\s+(?!skills\b|only\b)[a-z`*])" % (NUMBER, MANUAL), re.I)),
    (("manual",), re.compile(r"\bthe %s (?:\u270b )?skills (?:that run only|are %s)" % (NUMBER, MANUAL), re.I)),
    (("manual",), re.compile(r"\b(?:each of the|the same) %s (?:is %s|ships with|also carry)" % (NUMBER, MANUAL), re.I)),
    (("any",), re.compile(r"\b(?:the|all) %s (?:agent )?skills\b" % NUMBER, re.I)),
]
STANDING_COUNT_RE = re.compile(r"\*\*Skills:?\*\*|\bskills, one folder each", re.I)


class Broken(Exception):
    pass


def load_map():
    if not DOCS_MAP_PATH.is_file():
        raise Broken("the shared documentation map is missing: %s" % DOCS_MAP_PATH)
    spec = importlib.util.spec_from_file_location("plab_docs_map", DOCS_MAP_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def git(root, *args, stdin=None, ok=(0,)):
    # Bytes, not text: on Windows, text mode writes CRLF to stdin, and git then looks for a path ending in a carriage return.
    try:
        r = subprocess.run(["git", "-C", str(root), "-c", "core.quotepath=off", *args],
                           input=None if stdin is None else stdin.encode("utf-8"), capture_output=True, env=GIT_ENV, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise Broken("git %s could not run: %s" % (args[0], exc))
    if r.returncode not in ok:
        said = r.stderr.decode("utf-8", "replace").strip().splitlines() or ["no message"]
        raise Broken("git %s failed: %s" % (args[0], said[0]))
    return r.stdout.decode("utf-8", "replace").replace("\r\n", "\n")


def read(path):
    try:
        return path.read_bytes().decode("utf-8").replace("\r\n", "\n")
    except (OSError, UnicodeDecodeError) as exc:
        raise Broken("%s could not be read: %s" % (path, exc))


def frontmatter(text):
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return []
    for i, line in enumerate(lines[1:], 1):
        if line.strip() == "---":
            return lines[1:i]
    return []


def field(lines, name):
    for line in lines:
        m = re.match(r"^\s*%s:\s*(.*?)\s*$" % re.escape(name), line)
        if m:
            return m.group(1).strip("\"'")
    return ""


# ---------------------------------------------------------------------------
# The repository: its files, its skills and its documents, read once.
# ---------------------------------------------------------------------------


class Repo:
    def __init__(self, root):
        self.root = Path(root).resolve()
        top = git(self.root, "rev-parse", "--show-toplevel").strip()
        self.root = Path(top)
        self.tracked = [p for p in git(self.root, "ls-files").splitlines() if p]
        # Untracked files that git does not ignore count as existing, so a new page can cite a new script.
        # Git's list, not the disk, decides, so Windows and Linux agree on letter case.
        fresh = [p for p in git(self.root, "ls-files", "--others", "--exclude-standard").splitlines() if p]
        self.files = {p for p in [*self.tracked, *fresh] if (self.root / p).is_file()}
        self.dirs = set()
        for p in self.files:
            while "/" in p:
                p = p.rsplit("/", 1)[0]
                self.dirs.add(p)
        self.names = {p.rsplit("/", 1)[-1] for p in self.files}
        self.docs_map = load_map()
        self.map = self.docs_map.doc_map(self.root)
        self.documents = [r["path"] for r in self.docs_map.mapped_files(self.root) if r["path"] in self.files]
        self.skills = self._skills()
        self._past = None
        self._css = None
        self._ignored = {}

    def _skills(self):
        skills = {}
        for p in sorted(self.files):
            m = re.fullmatch(r"skills/([^/]+)/SKILL\.md", p)
            if not m:
                continue
            text = read(self.root / p)
            head = frontmatter(text)
            flags = set(FLAG_TOKEN_RE.findall(field(head, "argument-hint")))
            for s in self.files:
                if re.fullmatch(r"skills/%s/scripts/[^/]+\.(?:py|sh|mjs|js)" % re.escape(m.group(1)), s):
                    flags.update(FLAG_TOKEN_RE.findall(read(self.root / s)))
            skills[m.group(1)] = {"version": field(head, "version"), "flags": flags,
                                  "mentioned": set(FLAG_TOKEN_RE.findall(text)),
                                  "manual": field(head, "disable-model-invocation") == "true"}
        return skills

    @property
    def counts(self):
        manual = sum(1 for s in self.skills.values() if s["manual"])
        return {"total": len(self.skills), "manual": manual, "auto": len(self.skills) - manual}

    def exists(self, path):
        return path in self.files or path in self.dirs

    def ignored(self, paths):
        todo = sorted({p for p in paths if p not in self._ignored and not p.startswith("../")})
        if todo:
            # Each path is asked twice, because a pattern such as `results/` matches a folder only when the question ends in a slash.
            asked = "".join("%s\n%s/\n" % (p, p) for p in todo)
            hit = set()
            for row in git(self.root, "check-ignore", "-v", "--no-index", "--stdin", stdin=asked, ok=(0, 1)).splitlines():
                rule, _, path = row.partition("\t")
                pattern = rule.split(":", 2)[-1].strip()
                # A blank line in a CRLF .gitignore reaches git as an empty pattern that matches every path ending in a slash.
                if pattern and not pattern.startswith("!"):
                    hit.add(path)
            for p in todo:
                self._ignored[p] = p in hit or p + "/" in hit
        return {p for p in paths if self._ignored.get(p)}

    @property
    def css_variables(self):
        """Names such as `--accent` that a stylesheet here defines. They look like flags and are not."""
        if self._css is None:
            self._css = set()
            for p in self.files:
                if p.endswith((".css", ".html", ".svg")):
                    self._css.update(re.findall(r"(?<![\w-])(--[a-z][a-z0-9-]*)\s*:", (self.root / p).read_bytes().decode("utf-8", "replace")))
        return self._css

    @property
    def past(self):
        """Every path git records as deleted or renamed away and that is not here now: old path to its new names.
        The folders of those files count too."""
        if self._past is None:
            self._past = {}
            head = git(self.root, "rev-parse", "-q", "--verify", "HEAD", ok=(0, 1)).strip()
            log = git(self.root, "log", "--diff-filter=DR", "-M", "--name-status", "--format=") if head else ""
            for line in log.splitlines():
                parts = line.split("\t")
                if len(parts) < 2:
                    continue
                self._past.setdefault(parts[1], set()).update(parts[2:])
                folder = posixpath.dirname(parts[1])
                while folder:
                    self._past.setdefault(folder, set())
                    folder = posixpath.dirname(folder)
            self._past = {p: new for p, new in self._past.items() if not self.exists(p)}
            self.past_names = {p.rsplit("/", 1)[-1] for p in self._past}
        return self._past

    def renamed_to(self, old):
        """The one existing path `old` was renamed to, following later renames, or None."""
        seen, todo, found = set(), [old], set()
        while todo:
            p = todo.pop()
            if p in seen:
                continue
            seen.add(p)
            if p in self.files:
                found.add(p)
            else:
                todo.extend(self.past.get(p, ()))
        return found.pop() if len(found) == 1 else None


# ---------------------------------------------------------------------------
# Documents become lines, and lines become claims.
# ---------------------------------------------------------------------------


class Line:
    def __init__(self, doc, number, text, kind, region, unfinished):
        self.doc, self.number, self.text = doc, number, text
        self.kind, self.region, self.unfinished = kind, region, unfinished

    def sentence(self, pos):
        """The sentence around a position, or the table cell, with every backtick span blanked, so a word
        inside a file name never reads as a cue."""
        blank = SPAN_RE.sub(lambda m: "`" + "\u00b7" * len(m.group(1)) + "`", self.text)
        edges = [0]
        if self.kind == "table":
            edges += [i + 1 for i, ch in enumerate(blank) if ch == "|"]
        edges += [m.end() for m in SENTENCE_RE.finditer(blank)] + [len(blank)]
        edges = sorted(set(edges))
        start = max(e for e in edges if e <= pos)
        later = [e for e in edges if e > pos]
        return blank[start:later[0] if later else len(blank)], start, (later[0] if later else len(blank))


def lines_of(doc, text):
    out = []
    head = frontmatter(text)
    unfinished = field(head, "status") in ("draft", "in-progress")
    in_front, fence, released = bool(head), None, False
    name = doc.rsplit("/", 1)[-1]
    for n, line in enumerate(text.split("\n"), 1):
        if in_front:
            kind = "frontmatter"
            if n > 1 and line.strip() == "---":
                in_front = False
        else:
            m = FENCE_RE.match(line)
            if fence:
                kind = "fence"
                if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence):
                    fence = None
            elif m:
                kind, fence = "fence", m.group(1)
            elif line.lstrip().startswith("|"):
                kind = "table"
            elif line.startswith("#"):
                kind = "heading"
                if line.startswith("## "):
                    released = name == "CHANGELOG.md" and bool(RELEASE_HEAD_RE.match(line))
            else:
                kind = "prose"
        region = "history" if name == "HISTORY.md" or released or RECORD_RE.search(doc) else "present"
        out.append(Line(doc, n, line, kind, region, unfinished))
    # A quoted block that carries a date, such as a recorded decision, says what was true on that date.
    quote = []
    for line in [*out, None]:
        if line and line.kind == "prose" and line.text.lstrip().startswith(">"):
            quote.append(line)
            continue
        if any(DATE_RE.search(q.text) for q in quote):
            for q in quote:
                q.region = "history"
        quote = []
    return out


# One guard per line: the tests replace a line to prove its lookalike depends on it. True suppresses the claim.
GUARDS = {
    "fence": lambda line, sentence: line.kind in ("fence", "frontmatter"),
    "example-sentence": lambda line, sentence: bool(EXAMPLE_RE.search(sentence)),
    "history": lambda line, sentence: line.region == "history" or bool(HISTORY_RE.search(sentence)),
    "output-location": lambda line, sentence: bool(OUTPUT_RE.search(sentence)),
}


def guarded(line, sentence, *names):
    return any(GUARDS[n](line, sentence) for n in names)


def finding(rule, status, line, span, evidence, fix=None, proposal=None, gate=None):
    digest = hashlib.sha1(span.encode("utf-8")).hexdigest()[:8]
    return {"id": "%s:%s:%d:%s" % (rule, line.doc, line.number, digest), "rule": rule, "status": status, "file": line.doc,
            "line": line.number, "claim": line.text, "span": span, "evidence": evidence, "fix": fix, "proposal": proposal, "gate": gate}


def swap(line, start, end, new, basis):
    return {"old": line.text, "new": None, "auto": True, "basis": basis, "at": (start, end, new)}


def join_swaps(found):
    """Give every computed fix on one line the same new line, holding all of them, so applying one never undoes or
    blocks another."""
    rows = {}
    for f in found:
        if f["fix"]:
            rows.setdefault((f["file"], f["line"]), []).append(f["fix"])
    for fixes in rows.values():
        text = fixes[0]["old"]
        for start, end, new in sorted({f.pop("at") for f in fixes}, reverse=True):
            text = text[:start] + new + text[end:]
        for f in fixes:
            f["new"] = text


def spans(line):
    for m in SPAN_RE.finditer(line.text):
        yield m.group(1), m.start(1), m.end(1)


def path_claims(line):
    """Each path the line cites: (as written, cleaned, start, end, is a link)."""
    found = [(t, s, e, False) for t, s, e in spans(line)]
    found += [(m.group(1), m.start(1), m.end(1), True) for m in LINK_RE.finditer(line.text)]
    for token, start, end, link in found:
        path = re.sub(r"#.*$", "", unquote(token) if link else token)
        path = re.sub(r":\d+(?:-\d+)?$", "", path)
        path = path[2:] if path.startswith("./") else path
        if not path or NOT_A_PATH_RE.search(path):
            continue
        if "/" not in path.rstrip("/") and not path.endswith(KNOWN_EXT):
            continue
        yield token, path.rstrip("/"), start, end, link


def resolve(repo, doc, path, link):
    """The repository path a citation means, or None. A link resolves from its own folder, then the root. A span
    may also be written from any folder above the document, or from the folder of the skill a guide is about."""
    folder = posixpath.dirname(doc)
    bases = [folder, ""]
    if not link:
        while folder:
            folder = posixpath.dirname(folder)
            bases.append(folder)
        m = re.match(r"docs/skills/([^/]+)/", doc)
        if m:
            bases.append("skills/" + m.group(1))
    for base in bases:
        full = posixpath.normpath(posixpath.join(base, path))
        if repo.exists(full):
            return full
    if not link:
        # A page outside the skills may name a skill's own file (`references/x.md`), or show how a skill reaches the root (`../../lib/x.py`).
        up = re.sub(r"^(?:\.\./)+", "", path)
        if repo.exists(up):
            return up
        if "/" in path and not page_skill(doc):
            return next(("skills/%s/%s" % (s, path) for s in sorted(repo.skills) if repo.exists("skills/%s/%s" % (s, path))), None)
    return None


def page_skill(doc):
    """The skill a page belongs to, or an empty string."""
    m = re.match(r"(?:docs/)?skills/([^/]+)/", doc)
    return m.group(1) if m else ""


def names_another_repo(repo, line, sentence_start, sentence_end):
    """Whether the sentence names a repository, such as `owner/name`, that is not a path here."""
    return any(sentence_start <= s < sentence_end and REPO_NAME_RE.match(t) and not t.endswith(KNOWN_EXT) and t.split("/")[0] not in repo.dirs
               for t, s, _ in spans(line))


# ---------------------------------------------------------------------------
# The rules. Each takes the repository and a document's lines, and yields findings.
# ---------------------------------------------------------------------------


def rule_path_missing(repo, lines):
    for line in lines:
        skill = page_skill(line.doc)
        for token, path, start, end, link in path_claims(line):
            if resolve(repo, line.doc, path, link):
                continue
            # "`plab-x`'s `references/y.md`" names the skill that owns the file.
            if not link and any(repo.exists("skills/%s/%s" % (n, path)) for n in re.findall(r"plab-[a-z0-9-]+", line.text)):
                continue
            full = posixpath.normpath(posixpath.join(posixpath.dirname(line.doc) if link else "", path))
            first = path.split("/")[0]
            # On a skill's page, `references/x.md` is first the skill's own file.
            own = "skills/%s/%s" % (skill, path) if skill and not link and "/" in path else ""
            own_folder = own and "skills/%s/%s" % (skill, first) in repo.dirs
            own_once = own in repo.past
            if own_once or (first == "references" and line.doc.startswith("skills/")):
                full = own
            tracked_once = full in repo.past
            if not link and "/" not in path:
                if path in repo.names or path not in repo.past_names:
                    continue
            elif not link and not tracked_once:
                here = first in repo.skills or full == own or (own_folder if skill and first != "skills" else first in repo.dirs)
                if not here:
                    continue
            sentence, a, b = line.sentence(start)
            if guarded(line, sentence, "fence", "example-sentence", "history") or repo.ignored([full]):
                continue
            why = "path does not exist: `%s` is not in the repository" % path + (", and git records that it once was" if tracked_once else "")
            unsure = None
            if line.unfinished:
                unsure = "this document declares itself unfinished"
            elif not link and "/" not in path and (skill or not repo.renamed_to(path) or sum(p.rsplit("/", 1)[-1] == path for p in repo.past) > 1):
                unsure = "a file of that name was tracked once, and the text gives no folder"
            elif not link and skill and first != "skills" and full != own:
                unsure = "a skill's page may mean another project"
            elif not link and names_another_repo(repo, line, a, b):
                unsure = "the sentence names another repository"
            elif not link and TENTATIVE_RE.search(sentence):
                unsure = "the sentence is conditional or about the future"
            fix, proposal = None, "Correct the path, or delete the reference."
            moved = repo.renamed_to(full)
            if moved:
                proposal = "The file was renamed to `%s`." % moved
                # A skill's page names its own files from the skill's folder, so a file that left the skill has no computed fix.
                home = "skills/%s/" % skill if full == own else ""
                if not unsure and not link and token == path and moved.startswith(home):
                    fix = swap(line, start, end, moved[len(home):], "git records one rename, from `%s` to `%s`" % (full, moved))
            yield finding("path-missing", "unverified" if unsure else "false", line, token, why + ("; " + unsure if unsure else ""), fix, proposal)


def rule_name_missing(repo, lines):
    if not repo.skills:
        return
    for line in lines:
        for token, start, _ in spans(line):
            m = NAME_RE.match(token)
            if not m or m.group(1) in repo.skills:
                continue
            sentence, _, _ = line.sentence(start)
            if guarded(line, sentence, "fence", "example-sentence", "history"):
                continue
            unsure = line.unfinished or TENTATIVE_RE.search(sentence)
            yield finding("name-missing", "unverified" if unsure else "false", line, m.group(1),
                          "there is no `skills/%s/` folder" % m.group(1), None, "Name a current skill, or delete the mention.")


def rule_flag_missing(repo, lines):
    if not repo.skills:
        return
    # A flag the page shows on another command, such as `claude plugin eval . --runs 1`, belongs to that command.
    others = set()
    for line in lines:
        shown = [line.text] if line.kind == "fence" else [t for t, _, _ in spans(line) if " " in t]
        for text in shown:
            if "plab-" not in text and not text.startswith("-"):
                others.update(FLAG_TOKEN_RE.findall(text))
    page = {page_skill(lines[0].doc)} & set(repo.skills) if lines else set()
    section = set()
    for line in lines:
        if line.kind == "heading":
            section = set(re.findall(r"plab-[a-z0-9-]+", line.text)) & set(repo.skills)
        for token, start, _ in spans(line):
            m = FLAG_RE.match(token)
            if not m:
                continue
            flag = m.group(1)
            if others & set(FLAG_TOKEN_RE.findall(token)) or flag in repo.css_variables:
                continue
            sentence, a, b = line.sentence(start)
            named = {n.group(1) for n in (NAME_RE.match(t) for t, s, _ in spans(line) if a <= s < b) if n and n.group(1) in repo.skills}
            # With no skill in the sentence, the section's heading or the page says whose flag it is, which is never proof.
            context = section or page
            if not (named or context) or flag in others or any(flag in repo.skills[n]["flags"] for n in named | context | page):
                continue
            if not named and any(flag in repo.skills[n]["mentioned"] for n in context | page):
                continue  # SKILL.md names it, and only the context ties the two together
            if guarded(line, sentence, "fence", "example-sentence", "history"):
                continue
            unsure = line.unfinished or len(named) != 1 or any(flag in repo.skills[n]["mentioned"] for n in named)
            who = " or ".join("`%s`" % n for n in sorted(named or context))
            yield finding("flag-missing", "unverified" if unsure else "false", line, flag,
                          "neither the argument hint nor the scripts of %s define `%s`" % (who, flag), None,
                          "Name a flag the skill defines, or delete the mention.")


def number_of(word):
    return int(word) if word.isdigit() else WORDS[word.lower()]


def like(word, value):
    """The value in the style of the word it replaces: digits stay digits, and a capital stays a capital."""
    if word.isdigit():
        return str(value)
    text = next((w for w, n in WORDS.items() if n == value), str(value))
    return text[0].upper() + text[1:] if word[0].isupper() else text


def rule_count_stale(repo, lines):
    if not repo.skills:
        return
    counts = repo.counts
    for line in lines:
        taken = set()
        for scopes, shape in COUNT_SHAPES:
            for m in shape.finditer(line.text):
                for i, scope in enumerate(scopes, 1):
                    start, end, word = m.start(i), m.end(i), m.group(i)
                    if start in taken:
                        continue
                    taken.add(start)
                    stated = number_of(word)
                    if stated == counts.get(scope) or (scope == "any" and (stated < 5 or stated in counts.values())):
                        continue
                    sentence, at, _ = line.sentence(start)
                    # A labelled count and the folder tree stand for the present, whatever else is on the line.
                    standing = STANDING_COUNT_RE.search(line.text)
                    said = "" if standing else sentence
                    if (guarded(line, said, "history") or COUNT_TIED_RE.search(said)
                            or not standing and guarded(line, said, "fence") or guarded(line, said[:start - at], "example-sentence")):
                        continue
                    if scope == "any" and page_skill(line.doc):
                        continue  # a skill's page may count another project's skills
                    if scope == "any" or line.unfinished:
                        yield finding("count-stale", "unverified", line, word,
                                      "the text says %s; the repository has %d skills, %d of them manual-only" % (word, counts["total"], counts["manual"]),
                                      None, "Say what the number counts, or correct it.")
                        continue
                    label = {"total": "skills", "manual": "manual-only skills", "auto": "skills that fire on their own"}[scope]
                    new = like(word, counts[scope])
                    yield finding("count-stale", "false", line, word,
                                  "the text says %s and the repository has %d %s" % (word, counts[scope], label),
                                  swap(line, start, end, new, "counted from skills/*/SKILL.md"), "Replace %s with %s." % (word, new))


def rule_ignored_cite(repo, lines):
    claims = []
    for line in lines:
        for token, path, start, _, link in path_claims(line):
            if "/" not in path or not path.endswith(KNOWN_EXT):
                continue
            full = posixpath.normpath(posixpath.join(posixpath.dirname(line.doc) if link else "", path))
            claims.append((line, token, full, start))
    hit = repo.ignored([c[2] for c in claims])
    for line, token, full, start in claims:
        if full not in hit or full in repo.files:
            continue
        sentence, a, b = line.sentence(start)
        if guarded(line, sentence, "fence", "example-sentence", "history", "output-location"):
            continue
        unsure = line.unfinished or page_skill(line.doc) or names_another_repo(repo, line, a, b)
        yield finding("ignored-cite", "unverified" if unsure else "false", line, token,
                      "git ignores `%s`, so nobody who clones the repository can open it" % full, None,
                      "Cite a tracked file, or say what the file holds instead of pointing at it.")


def rule_version_claim(repo, lines):
    for line in lines:
        if line.kind == "heading" or re.match(r"\*\*Version:\*\*", line.text):
            continue  # the version gate reads these, and its own finding is the report
        for m in VERSION_RE.finditer(line.text):
            skill = repo.skills.get(m.group(1))
            if not skill or not skill["version"] or m.group(2) == skill["version"]:
                continue
            sentence, a, _ = line.sentence(m.start(1))
            # The claim's own `v1.2.3` is not a cue that the sentence is about an old release.
            sentence = sentence[:m.end(1) - a] + sentence[m.end(2) - a:]
            if guarded(line, sentence, "fence", "example-sentence", "history") or VERSION_TIED_RE.search(sentence):
                continue
            gate = {"name": "scripts/version-parity-check.py",
                    "reason": "%s:%d is not one of the places that gate reads" % (line.doc, line.number)}
            yield finding("version-claim", "unverified" if line.unfinished else "false", line, "%s %s" % m.groups(),
                          "`%s` is at %s, and the text says %s" % (m.group(1), skill["version"], m.group(2)),
                          swap(line, m.start(2), m.end(2), skill["version"], "read from skills/%s/SKILL.md" % m.group(1)),
                          "Replace %s with %s." % (m.group(2), skill["version"]), gate)


def rule_dash_excluded(repo, lines):
    gate_path = "scripts/check-dashes.py"
    if not lines or gate_path not in repo.files:
        return
    m = re.search(r"^EXCLUSIONS\s*=\s*\{(.*?)\}", read(repo.root / gate_path), re.S | re.M)
    if not m or lines[0].doc not in re.findall(r"[\"']([^\"']+)[\"']", m.group(1)):
        return
    hits = [line for line in lines if chr(0x2014) in line.text or chr(0x2013) in line.text]
    if hits:
        yield finding("dash-excluded", "unverified", hits[0], chr(0x2014) if chr(0x2014) in hits[0].text else chr(0x2013),
                      "%d line(s) hold an em-dash or an en-dash, and the dash gate excludes this file by name" % len(hits), None,
                      "Keep the exclusion if the dashes are the subject of the page; otherwise remove it.",
                      {"name": gate_path, "reason": "the file is in its EXCLUSIONS set"})


def document_size(text):
    """Bytes with LF line endings plus one per line: the size in a Windows checkout, where Codex counts."""
    return len(text.encode("utf-8")) + text.count("\n")


def rule_budget_over(repo, lines):
    if not lines or lines[0].doc not in repo.budgets:
        return
    limit = repo.budgets[lines[0].doc]
    size = document_size("\n".join(line.text for line in lines))
    if size > limit:
        top = Line(lines[0].doc, 1, "%s: %s bytes" % (lines[0].doc, format(size, ",")), "prose", "present", False)
        yield finding("budget-over", "false", top, lines[0].doc,
                      "%s is %s bytes and its limit is %s" % (lines[0].doc, format(size, ","), format(limit, ",")), None,
                      "Shorten the file, or move detail to the skill's page in `docs/skills/` or to `docs/status-skills.md`.")


def rule_fence_unclosed(repo, lines):
    """Only a bare marker, at least as long as the opening one, closes a block. A marker with a label inside a block
    is therefore taken as the sign of a missing closing marker, even when every marker pairs up. A page that shows such
    a marker on purpose needs a longer outer fence. Only the first fault is reported, because the markers after it can no longer be told apart."""
    opened = inside = None
    items = []  # the column where the text of each open list item starts, outermost first
    for line in lines:
        text = line.text.expandtabs(4)
        if line.kind == "frontmatter" or not text.strip():
            continue
        at = len(text) - len(text.lstrip(" "))
        if opened and at < (items[-1] if items else 0):
            opened = None  # a list item that ends closes the block inside it
        if not opened:
            while items and at < items[-1]:
                items.pop()
            while at - (items[-1] if items else 0) < 4 and LIST_MARK_RE.match(text, at):
                end = LIST_MARK_RE.match(text, at).end()
                rest = len(text) - len(text[end:].lstrip(" "))
                items.append(rest if 1 <= rest - end <= 4 and rest < len(text) else end + 1)
                at = rest
        # Four spaces beyond its container make a line indented code, or text of the open block, and never a marker.
        m = FENCE_MARK_RE.match(text, at) if at - (items[-1] if items else 0) < 4 else None
        if not m:
            continue
        mark, label = m.groups()
        if not opened:
            opened = line, mark, m.group(0).strip()
        elif mark.startswith(opened[1]):
            if label.strip():
                inside = line
                break
            opened = None
    if not opened or not inside and items:
        return  # the end of the page also ends a list item, and the block inside it
    line, _, span = opened
    if inside:
        why = "another code block opens before this one closes, so the page shows the text between them as code"
        proposal = "Close the block before line %d. If the inner block is only being shown, give the outer one a longer fence." % inside.number
    else:
        why = "no marker closes this code block, so the page shows everything after it as code"
        proposal = "Close the block. If it looks closed, an earlier block lacks its closing marker."
    unsure = None
    if line.unfinished:
        unsure = "this document declares itself unfinished"
    elif line.doc.startswith("skills/"):
        unsure = "a skill's own file may nest blocks on purpose, and an agent reads its raw text"
    yield finding("fence-unclosed", "unverified" if unsure else "false", line, span, why + ("; " + unsure if unsure else ""), None, proposal)


# One rule per line: the tests delete a line to prove the self-test notices.
RULES = [
    ("path-missing", rule_path_missing),
    ("name-missing", rule_name_missing),
    ("flag-missing", rule_flag_missing),
    ("count-stale", rule_count_stale),
    ("ignored-cite", rule_ignored_cite),
    ("version-claim", rule_version_claim),
    ("dash-excluded", rule_dash_excluded),
    ("budget-over", rule_budget_over),
    ("fence-unclosed", rule_fence_unclosed),
]


# ---------------------------------------------------------------------------
# One run.
# ---------------------------------------------------------------------------


def load_budgets(repo, given):
    path = Path(given) if given else repo.root / BUDGETS
    if not path.is_file():
        if given:
            raise Broken("the budgets file does not exist: %s" % path)
        return {}, []
    try:
        data = json.loads(read(path))
        budgets = data["budgets"]
        valid = isinstance(budgets, dict) and all(type(v) is int and v > 0 for v in budgets.values())
    except (ValueError, KeyError, TypeError) as exc:
        raise Broken("the budgets file %s is not valid: %s" % (path, exc))
    if not valid:
        raise Broken("the budgets file %s must map each document to a whole number of bytes" % path)
    return budgets, sorted(set(budgets) - repo.files)


def latest_version_tag(repo):
    """The highest version-shaped tag reachable from HEAD. Never `git describe`, which returns the merge check's
    `pre-merge/*` backups. `v1`, a floating major tag, is not a version."""
    if not git(repo.root, "rev-parse", "-q", "--verify", "HEAD", ok=(0, 1)).strip():
        return None
    tags = [t for t in git(repo.root, "tag", "--merged", "HEAD").splitlines() if VERSION_TAG_RE.match(t)]
    return max(tags, key=lambda t: ([int(n) for n in re.findall(r"\d+", t)], t)) if tags else None


def judge_scope(repo, parsed, everything):
    tag = latest_version_tag(repo)
    if everything or not tag:
        return {"mode": "all" if everything else "no-tag", "tag": tag, "documents": [{"file": d, "why": "all"} for d in parsed]}
    # Without rename detection, because a renamed file's old name is the one that documents still cite.
    changed = set(git(repo.root, "diff", "--no-renames", "--name-only", tag).splitlines())
    rows = []
    for doc, lines in parsed.items():
        if doc in changed:
            rows.append({"file": doc, "why": "changed since the tag"})
            continue
        cited = set()
        for line in lines:
            for _, path, _, _, link in path_claims(line):
                here = resolve(repo, doc, path, link)
                bases = [posixpath.dirname(doc)] if link else [posixpath.dirname(doc), "", "skills/" + page_skill(doc)]
                # A file deleted since the tag resolves to nothing, and its citation still brings the document in.
                cited.update([here] if here else [posixpath.normpath(posixpath.join(b, path)) for b in bases])
        hit = sorted(c for c in cited if c in changed or (c in repo.dirs and "/" in c and any(p.startswith(c + "/") for p in changed)))
        if hit:
            rows.append({"file": doc, "why": "cites %s" % hit[0]})
    return {"mode": "since-tag", "tag": tag, "documents": rows}


def analyse(root, budgets=None, everything=False, only=None):
    repo = Repo(root)
    repo.budgets, absent = load_budgets(repo, budgets)
    wanted = {posixpath.normpath(str(p).replace("\\", "/")) for p in only or ()}
    # A new page that is named is read before git tracks it, so it can be checked before it is committed.
    fresh = [p for p in sorted(wanted & repo.files) if p not in repo.tracked and p.endswith(".md")
             and repo.docs_map.layer_of(p, repo.map["globs"]) in repo.docs_map.LAYER_ORDER]
    parsed = {doc: lines_of(doc, read(repo.root / doc)) for doc in [*repo.documents, *fresh]}
    # A document with a size limit is measured even when the map leaves it out.
    extra = {doc: lines_of(doc, read(repo.root / doc)) for doc in repo.budgets if doc in repo.files and doc not in parsed}
    found = []
    for name, rule in RULES:
        for lines in [*parsed.values(), *(extra.values() if name == "budget-over" else ())]:
            found.extend(rule(repo, lines))
    join_swaps(found)
    once = {}
    for f in found:  # a line that names one thing twice has one finding, and its fix already corrects both
        if f["id"] not in once or (f["status"] == "false" and once[f["id"]]["status"] != "false"):
            once[f["id"]] = f
    found = list(once.values())
    for doc in absent:
        found.append(finding("budget-over", "unverified", Line(doc, 0, doc, "prose", "present", False), doc,
                             "the budgets file sets a limit for `%s`, which does not exist" % doc, None, "Correct the budgets file."))
    if only:
        unknown = sorted(wanted - repo.files)
        if unknown:
            raise Broken("--files names a file that is not in the repository: %s" % ", ".join(unknown))
        found = [f for f in found if f["file"] in wanted]
    found.sort(key=lambda f: (f["file"], f["line"], f["rule"], f["span"], f["id"]))
    scope = judge_scope(repo, parsed, everything)
    return {"schema": SCHEMA, "repo": repo.root.name,
            "head": git(repo.root, "rev-parse", "-q", "--verify", "HEAD", ok=(0, 1)).strip() or None,
            "map": {"source": repo.map["source"]}, "latest_version_tag": scope["tag"], "findings": found,
            "gate_gaps": [f["id"] for f in found if f["gate"]], "judge_scope": scope,
            "checked": {"documents": len(parsed), "rules": [name for name, _ in RULES], "skills": len(repo.skills),
                        "budgets": "configured" if repo.budgets else "not configured"}}


def key_of(f):
    """A finding's identity without its line number, so an edit above it does not make it look new."""
    return (f["rule"], f["file"], f["span"], hashlib.sha1(f["evidence"].encode("utf-8")).hexdigest())


def subtract(result, baseline_path):
    try:
        old = json.loads(read(Path(baseline_path)))
        if old["schema"] != SCHEMA:
            raise Broken("the baseline has schema %r, and this script writes %d" % (old["schema"], SCHEMA))
        known = {key_of(f) for f in old["findings"]}
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise Broken("the baseline %s is not an earlier --json output: %s" % (baseline_path, exc))
    result["findings"] = [f for f in result["findings"] if key_of(f) not in known]
    result["gate_gaps"] = [f["id"] for f in result["findings"] if f["gate"]]
    result["baseline"] = len(known)
    return result


def show(result):
    for f in result["findings"]:
        print("%s:%d  %s  %s  %s" % (f["file"], f["line"], f["rule"], f["status"], f["claim"].strip()[:100]))
        print("    %s: %s" % (f["span"] if "`" in f["span"] else "`%s`" % f["span"], f["evidence"]))
    gaps = [f for f in result["findings"] if f["gate"]]
    if gaps:
        print("GATE GAPS")
        for f in gaps:
            print("    %s: %s (%s:%d)" % (f["gate"]["name"], f["gate"]["reason"], f["file"], f["line"]))
    false = sum(1 for f in result["findings"] if f["status"] == "false")
    print("SUMMARY: %d false, %d unverified%s, in %d documents; the judge would read %d of them." % (
        false, len(result["findings"]) - false, " that the baseline does not hold" if "baseline" in result else "",
        result["checked"]["documents"], len(result["judge_scope"]["documents"])))


# ---------------------------------------------------------------------------
# Self-test: every rule finds its planted claim, and every lookalike stays clean.
# ---------------------------------------------------------------------------

# (rule, file, status, the matched token)
PLANTED = [
    ("path-missing", "README.md", "false", "skills/plab-x/missing.md"),
    ("path-missing", "docs/notes.md", "unverified", "scripts/later.py"),
    ("path-missing", "skills/plab-a/SKILL.md", "false", "references/gone.md"),
    ("name-missing", "README.md", "false", "plab-ghost"),
    ("flag-missing", "docs/notes.md", "false", "--no-such-flag"),
    ("count-stale", "AGENTS.md", "false", "Two"),
    ("ignored-cite", "README.md", "false", "private/notes.md"),
    ("version-claim", "docs/notes.md", "false", "plab-a 1.0.0"),
    ("dash-excluded", "docs/dash.md", "unverified", chr(0x2014)),
    ("budget-over", "AGENTS.md", "false", "AGENTS.md"),
    ("fence-unclosed", "docs/blocks.md", "false", "```text"),
    ("fence-unclosed", "skills/plab-a/references/template.md", "unverified", "```markdown"),
]
# (file, text on the line that must stay clean, what keeps it clean)
LOOKALIKES = [
    ("README.md", "Inside a fence", "the fence guard"),
    ("README.md", "skills/plab-demo/example.md", "the example-sentence guard"),
    ("README.md", "plab-ghost2", "the example-sentence guard"),
    ("docs/notes.md", "has no `--no-such-flag`", "the example-sentence guard"),
    ("CHANGELOG.md", "Two general-purpose agent skills", "the history guard"),
    ("README.md", "private/run.md", "the output-location guard"),
    ("docs/notes.md", "was the first version", "the history guard"),
    ("docs/dash2.md", "not excluded", "the dash gate, which reads this file itself"),
    ("README.md", "`package.json`", "the rule that a bare file name is not a path"),
    ("README.md", "Four manual-only cases", "the count shape, which counts skills only"),
    ("docs/notes.md", "needs `plab-a` 1.0.0+", "the rule that a minimum version is not a current one"),
    ("docs/notes.md", "`plab-a`'s `references/rules.md`", "the rule that a named skill owns the file"),
    ("skills/plab-a/SKILL.md", "`docs/decisions.md`", "the rule that a skill's page describes the user's project"),
    ("docs/2026-01-01_record.md", "held the rules", "the rule that a dated page is a record"),
    ("docs/nested.md", "````markdown", "the rule that a longer fence may hold a shorter one"),
]
REQUIRED = ("id", "rule", "status", "file", "line", "claim", "span", "evidence", "proposal")


def fixture_git(repo, *args):
    env = dict(GIT_ENV, GIT_AUTHOR_DATE="2026-01-01T00:00:00Z", GIT_COMMITTER_DATE="2026-01-01T00:00:00Z")
    r = subprocess.run(["git", "-C", str(repo), "-c", "user.name=self-test", "-c", "user.email=self-test@example.invalid",
                        "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false", "-c", "core.autocrlf=false", *args],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, timeout=60)
    if r.returncode != 0:
        raise Broken("self-test fixture: git %s failed: %s" % (args[0], r.stderr.strip()))


def build_fixture(repo):
    if not SAMPLE.is_dir():
        raise Broken("the committed sample is missing: %s" % SAMPLE)
    repo = Path(repo)
    shutil.copytree(SAMPLE, repo, dirs_exist_ok=True)
    (repo / "docs" / "dash.md").write_text("# Dashes\n\nAn em-dash %s here.\n" % chr(0x2014), encoding="utf-8", newline="\n")
    (repo / "docs" / "dash2.md").write_text("# Dashes\n\nThis one is not excluded %s here.\n" % chr(0x2014), encoding="utf-8", newline="\n")
    fixture_git(repo, "init", "-q")
    fixture_git(repo, "add", "-A")
    fixture_git(repo, "commit", "-q", "-m", "one")
    fixture_git(repo, "tag", "v1.0.0")
    (repo / "skills" / "plab-c").mkdir()
    (repo / "skills" / "plab-c" / "SKILL.md").write_text(
        "---\nname: plab-c\ndescription: \"A third skill.\"\nmetadata:\n  version: \"1.0.0\"\n---\n\n# C\n", encoding="utf-8", newline="\n")
    guide = repo / "docs" / "guide.md"
    guide.write_text(guide.read_text(encoding="utf-8") + "\nA line added after the release.\n", encoding="utf-8", newline="\n")
    fixture_git(repo, "add", "-A")
    fixture_git(repo, "commit", "-q", "-m", "two")
    (repo / "private").mkdir()
    (repo / "private" / "notes.md").write_text("# Private\n", encoding="utf-8", newline="\n")


def write_budgets(folder, name, limit):
    path = Path(folder) / name
    path.write_text(json.dumps({"rule": "self-test", "budgets": {"AGENTS.md": limit}}), encoding="utf-8")
    return path


def tree_hash(repo):
    digest = hashlib.sha256()
    for p in sorted(Path(repo).rglob("*")):
        if p.is_file() and ".git" not in p.relative_to(repo).parts:
            digest.update(p.relative_to(repo).as_posix().encode("utf-8") + b"\0" + p.read_bytes())
    return digest.hexdigest()


def self_test():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        repo = Path(tmp) / "repo"
        build_fixture(repo)
        size = document_size(read(repo / "AGENTS.md"))
        over, at = write_budgets(tmp, "over.json", size - 1), write_budgets(tmp, "at.json", size)
        before = tree_hash(repo)
        result = analyse(repo, over)
        for rule, doc, status, span in PLANTED:
            hit = [f for f in result["findings"] if (f["rule"], f["file"], f["span"]) == (rule, doc, span)]
            if not hit:
                raise Broken("self-test: %s did not find its planted claim in %s, so it cannot be trusted" % (rule, doc))
            if hit[0]["status"] != status or not all(hit[0][k] for k in REQUIRED):
                raise Broken("self-test: %s reported its planted claim with a wrong status or an empty field: %r" % (rule, hit[0]))
        for doc, text, why in LOOKALIKES:
            if not any(text in line for line in read(repo / doc).split("\n")):
                raise Broken("self-test: the lookalike %r is not in the sample's %s" % (text, doc))
            wrong = [f for f in result["findings"] if f["file"] == doc and text in f["claim"]]
            if wrong:
                raise Broken("self-test: the lookalike %r in %s was reported by %s; %s should keep it clean" % (text, doc, wrong[0]["rule"], why))
        if len(result["findings"]) != len(PLANTED):
            extra = [f["id"] for f in result["findings"] if (f["rule"], f["file"], f["status"], f["span"]) not in PLANTED]
            raise Broken("self-test: the sample holds %d planted claims and %d were reported: %s" % (len(PLANTED), len(result["findings"]), extra))
        if [f for f in analyse(repo, at)["findings"] if f["rule"] == "budget-over"]:
            raise Broken("self-test: budget-over reported a document exactly at its limit")
        if json.dumps(analyse(repo, over)) != json.dumps(result):
            raise Broken("self-test: two runs on one commit differ")
        if tree_hash(repo) != before:
            raise Broken("self-test: a run changed the repository it read")
    return "canary proved, %d rules, %d planted findings found, %d lookalikes clean" % (len(RULES), len(PLANTED), len(LOOKALIKES))


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Find documentation that is no longer true.")
    parser.add_argument("--repo", default=".", help="the repository to read")
    parser.add_argument("--json", action="store_true", help="print one JSON object")
    parser.add_argument("--files", nargs="+", metavar="PATH", help="report only these files; counts still come from the whole repository")
    parser.add_argument("--all", action="store_true", help="put every document in the judge's scope")
    parser.add_argument("--budgets", metavar="FILE", help="size limits to use instead of %s" % BUDGETS)
    parser.add_argument("--baseline", metavar="FILE", help="an earlier --json output; report only what it does not hold")
    parser.add_argument("--report-only", action="store_true", help="exit 0 on findings, except a document over its size limit")
    parser.add_argument("--self-test", action="store_true", help="prove the rules against the committed sample only")
    args = parser.parse_args(argv)
    try:
        proved = self_test()
        if args.self_test:
            print("CLEAN: %s." % proved)
            return 0
        result = analyse(args.repo, args.budgets, args.all, args.files)
        if args.baseline:
            result = subtract(result, args.baseline)
    except Exception as exc:  # any failure to run is broken, never clean
        print("BROKEN: %s" % (exc if isinstance(exc, Broken) else "%s: %s" % (type(exc).__name__, exc)))
        return 2
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        show(result)
    false = [f for f in result["findings"] if f["status"] == "false"]
    if args.report_only:
        return 1 if any(f["rule"] == "budget-over" for f in false) else 0
    return 1 if false else 0


if __name__ == "__main__":
    sys.exit(main())
