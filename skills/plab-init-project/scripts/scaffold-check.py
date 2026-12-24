#!/usr/bin/env python3
"""Check the text of plab-init-project, and the result of a run of it.

The skill ships no scaffold script: an agent follows its text. So its text is what can be wrong, and this file is what checks it.

  scaffold-check.py text [skill-folder]        check SKILL.md and references/ (CI runs this)
  scaffold-check.py --self-test                prove that each text rule can fail (CI runs this)
  scaffold-check.py fixture <name> <folder>    build empty, clone, faulty-1 or faulty-2 in a new folder
  scaffold-check.py snapshot <folder> <json>   record every path and hash, ignored files included
  scaffold-check.py compare <before> <after>   list what was added, changed and removed
  scaffold-check.py result <folder> [before]   check a finished scaffold; with a snapshot, only its new files

`result` is for a run that should finish a scaffold. It is not for a dry run, a refused argument, or a fixture whose faults were left alone on purpose.

Exit codes: 0 clean, 1 a finding, 2 the check could not run or a rule cannot fail. Standard library only.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
STORED = Path.home() / ".claude" / "plab-init-project.local.md"
SEED, SPINE, TYPES, RULES, COC = ("references/" + n for n in (
    "seed-templates.md", "folder-spine.md", "project-types.md", "reconciliation-rules.md", "code-of-conduct.md"))
TEXT_FILES = ("SKILL.md", SEED, SPINE, TYPES, RULES, COC)

# Copied from the IN-01 (init-project scaffold) spec. They live here and not as a path to the spec, because the spec's path changes when a release picks it up.
EXPECTED = {
    "profile table": (SPINE, """
| Path | minimal | standard | public |
|---|---|---|---|
| `AGENTS.md`, `CLAUDE.md`, `README.md`, `CHANGELOG.md`, `LICENSE` | yes | yes | yes |
| `.gitignore`, `.gitattributes` | yes | yes | yes |
| `.worktreeinclude` | offered | offered | offered |
| `_local/README.md` and the folders `ideas/`, `research/`, `design/`, `plans/`, `audits/`, `evidence/` | yes | yes | yes |
| `docs/internal/decisions/README.md`, `docs/internal/decisions/0001-use-madr.md` | no | yes | yes |
| `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md` | no | no | yes |
| `.github/PULL_REQUEST_TEMPLATE.md`, and `bug_report.yml`, `feature_request.yml` and `config.yml` in `.github/ISSUE_TEMPLATE/` | no | no | yes |
"""),
    "project type table": (TYPES, """
| Type | Folders in `_local/`, every profile | Tracked files, `standard` and `public` | Ignore lines | Sentences in the "Gotchas" section of `AGENTS.md` |
|---|---|---|---|---|
| `agent-plugin` | none | none | `_output/` | Run `claude plugin validate .` before a commit. Never edit a generated manifest by hand. A skill's folder name matches the name in its `SKILL.md`. A plugin's own `CLAUDE.md` is not loaded for people who install it, so their instructions belong in a skill |
| `desktop-app` | `_releases/`, `backup/`, `sandbox/` | `DESIGN.md` | `target/`, `node_modules/`, `dist/` | Run the checks for both halves. Edit `src-tauri/src/lib.rs`, not `main.rs`. Treat a change in `src-tauri/capabilities/` as a security change |
| `editor-plugin` | `_test-vaults/`, `marketplace/` | `DESIGN.md`, only if the plugin has an interface | `node_modules/`, `main.js` | Test in a vault under `_local/_test-vaults/`, never a real one. Keep `manifest.json` and `versions.json` in step. Obsidian release tags have no `v` |
| `website` | `pages/` | `DESIGN.md` | `node_modules/`, `dist/` | Never edit the built output. Change the source and rebuild. With an answer: the preview and build commands |
| `cad` | `calibration/`, `models/` | none | `*.FCBak`, `*-backups/` | Never rewrite a binary model. Change its source and export again. Record the tool version and printer settings used in a test. With an answer: which files are the sources |
| `writing` | `corpus/`, `drafts/` | `STYLE.md` | none | Do not rewrite prose unless asked. Follow `STYLE.md`, except in `minimal`. With an answer: the manuscript folder and the export command |
| `data-catalog` | none | `data/README.md` | none | Check every entry before a commit. Never edit a generated index by hand. With an answer: the schema and the command that checks entries |
| `general` | none | none | none | none |
"""),
    "language table": (TYPES, """
| Found | Ignore lines | Offered, never automatic |
|---|---|---|
| `pyproject.toml` | `__pycache__/`, `*.py[cod]`, `.venv/`, `.pytest_cache/`, `.ruff_cache/`, `dist/` | A setting that tells pytest to skip `_local/` |
| `package.json` | `node_modules/`, `dist/`, `coverage/`, `*.tsbuildinfo` | A setting that tells the linter to skip `_local/` |
"""),
    "routing table": (SEED, """
| Folder | What goes here | Created |
|---|---|---|
| `ideas/` | Something we might do | at the start |
| `research/` | Something we are finding out | at the start |
| `design/` | How it looks and works: `direction/` for the big picture, `screens/` for whole pages, `details/` for one control or state | at the start; the three inner folders on first use |
| `plans/` | Something we intend to do | at the start |
| `audits/` | A review of work already done | at the start |
| `evidence/` | Proof: test runs, screenshots, measurements | at the start |
| `reference/` | Material someone else made | on first use |
| `tools/` | Scripts that do not ship | on first use |
| `archive/` | Finished work, at its old path | on first use |
| `_tmp/` | Anything here may be deleted | on first use |
| `_session-logs/` | Written by `plab-wrap-session`. Keep | on first use |
| `decisions/` | Written by `plab-resolve-open-items`. Keep | on first use |
| `_status/` | Written by `plab-current-status`. Keep | on first use |
| `_shipped/` | Written by `plab-ship`. Keep | on first use |
"""),
    "needs-a-look table": (RULES, """
| Condition | What the skill offers |
|---|---|
| `CLAUDE.md` exists and does not load `AGENTS.md`, or the import sits in a code span or a code block | Add the line `@AGENTS.md` |
| `AGENTS.md` is larger than 32,768 bytes, where Codex stops reading | Nothing. Report only |
| Files inside `_local/` are tracked by Git | Nothing. Report only |
| `_local/README.md` has no routing table, or its table lacks a folder this run creates | Add the table, or the missing rows. When the file is the 1.3.1 template, replace it |
| `_local/README.md` says the folder is safe to delete wholesale | Remove that sentence |
| `_local/` holds folders that neither the routing table, nor any project type, nor 1.3.1's own `plab-init-project/` accounts for | Nothing. They stay where they are |
| `LICENSE` names a holder other than the one stored for this owner | Nothing. Report only |
| `CODE_OF_CONDUCT.md` or `SECURITY.md` still holds the 1.3.1 template text | Replace it with the new text |
| The repository is public and GitHub's private vulnerability reporting is off | Nothing. Say where the setting is |
| A Python or Node project has tests or linting that would scan `_local/` | Add the exclusion |
| The type is `cad` and `.gitattributes` exists without the model lines | Add the lines |
"""),
}
IGNORE_LINES = ["_local/", ".env", ".env.*", "!.env.example", "CLAUDE.local.md", ".claude/settings.local.json", ".claude/worktrees/"]
WORKTREE_LINES = [".env", ".env.local", "CLAUDE.local.md", ".claude/settings.local.json"]
SAMPLE = {
    "PROJECT_NAME": "sample", "DESCRIPTION": "A sample.", "DATE": "2026-01-02", "YEAR": "2026", "LICENSE": "MIT",
    "HOLDER": "Example Holder", "CHECK_COMMAND": "make check", "DECISION_MAKER": "Example Person", "GOTCHAS": "- A sentence.", "CONDUCT_CONTACT": "conduct@example.com",
}
MARK = re.compile(r"\s*\[only if [^\]]*\]\s*$")
VAR = re.compile(r"\{\{([A-Z_]+)\}\}")
HEAD = re.compile(r"^(#{1,6}) +\S")


class Broken(Exception):
    pass


# --- reading ---------------------------------------------------------------

def load(folder):
    folder = Path(folder)
    if not (folder / "SKILL.md").is_file():
        raise Broken(f"no SKILL.md in {folder}")
    return {n: (folder / n).read_text(encoding="utf-8") if (folder / n).is_file() else "" for n in TEXT_FILES}


def body(text):
    m = re.match(r"---\n.*?\n---\n", text, re.S)
    return text[m.end():] if m else text


def templates(seed):
    """Return {path: (text, nested)}. nested is the first line that a reader would take for the end of the template too early."""
    out, name, fence, buf, nested = {}, None, None, [], None
    for line in seed.split("\n"):
        if fence is None:
            m = re.match(r"^### (.+)$", line)
            if m:
                name = re.sub(r" \((?:All profiles|standard|public).*\)$", "", m.group(1).strip("`").strip()).strip("`")
            m = re.match(r"^(`{3,})[a-z]*$", line)
            if m and name and name not in out:
                fence, buf, nested = m.group(1), [], None
            continue
        if line == fence:
            out[name] = ("\n".join(buf), nested)
            fence = None
        else:
            if nested is None and re.match("^" + fence + r"[a-z]", line):
                nested = line
            buf.append(line)
    return out


def render(text, answered, values=SAMPLE):
    """Apply the template rule: a marked line is kept without its mark or dropped, a mark on a heading covers its section, and an empty heading goes."""
    out, dropping = [], 0
    for line in text.split("\n"):
        h = HEAD.match(line)
        level = len(h.group(1)) if h else 0
        if dropping and level and level <= dropping:
            dropping = 0
        if dropping:
            continue
        if MARK.search(line):
            if not answered:
                dropping = level
                continue
            line = MARK.sub("", line)
        out.append(line)
    return VAR.sub(lambda m: values.get(m.group(1), m.group(0)), "\n".join(out))


def empty_headings(text):
    bad, last, fence = [], None, None
    for line in text.split("\n") + ["# end"]:
        f = re.match(r"^(`{3,})", line)
        if f and (fence is None or line == fence):
            fence = None if fence else f.group(1)
        h = None if fence else HEAD.match(line)
        if h:
            if last and len(h.group(1)) <= last[0]:
                bad.append(last[1])
            last = (len(h.group(1)), line)
        elif line.strip():
            last = None
    return bad


FILL_IN = re.compile(r"^\s*(?:[-*] )?\*(?:Brief|Describe|Add|Update|List|Commands|Coding|Instructions|Grid)[^*]*\*\s*$|\bTODO\b|\bTBD\b|\[NOTE:|\[INSERT|<your[ -]", re.M)


def rows(block):
    return [[re.sub(r"\s+", " ", c.strip()) for c in ln.strip().strip("|").split(" | ")] for ln in block.strip().split("\n")
            if ln.startswith("|") and not re.match(r"^\|[-| ]+\|$", ln)]


def has_line(text, line):
    return line in [ln.rstrip() for ln in text.split("\n")]


# --- text rules ------------------------------------------------------------
# Each rule takes {file: text} and returns a list of findings. Names starting "D" are rows of the spec's 1.3.1 defect table.

def d01(t):
    c = templates(t[SEED]).get("CLAUDE.md", ("", None))[0]
    ok = has_line(re.sub(r"(?ms)^```.*?^```", "", c), "@AGENTS.md")
    return [] if ok else ["the CLAUDE.md template has no bare @AGENTS.md line, so Claude never loads AGENTS.md"]


def d02(t):
    lines = [ln for ln in t[SEED].split("\n") if "copyright (c)" in ln.lower() or "copyright notice" in ln.lower() and "{{" in ln]
    return [f"the license holder is not {{{{HOLDER}}}}: {ln.strip()[:90]}" for ln in lines if "{{HOLDER}}" not in ln] or (
        [] if lines else ["no copyright line found in the license templates"])


def d03(t):
    return [f"{n} names the plugin's old name, prisant-utilities" for n, x in t.items() if "prisant-utilities" in x]


def d04(t):
    return [f"decision-makers is a fixed name: {ln.strip()}" for ln in t[SEED].split("\n")
            if re.search(r"decision-makers: *\[?(?!\{\{DECISION_MAKER\}\})[\w]", ln)]


def d05(t):
    return ["a template calls _local/ safe to delete wholesale"] if re.search("safe to delete wholesale", t[SEED], re.I) else []


def d06(t):
    # The variable table ends at the first rule after it. Every other {{NAME}} is a use.
    parts = t[SEED].split("\n---\n", 1)
    defined = set(re.findall(r"^\| `\{\{([A-Z_]+)\}\}`", parts[0], re.M))
    used = set(VAR.findall(parts[1] if len(parts) > 1 else "")) | set(VAR.findall(t[COC]))
    return [f"{{{{{v}}}}} is used and never defined" for v in sorted(used - defined)] + [f"{{{{{v}}}}} is defined and never used" for v in sorted(defined - used)]


def d07(t):
    return [f"the {n} template ends early, at the inner line {x[1]}" for n, x in templates(t[SEED]).items() if x[1]]


def d08(t):
    out = ["the first decision record is still 0001-initial-setup.md"] if "0001-initial-setup" in "".join(t.values()) else []
    if "only when the repository has no decision record" not in t[RULES]:
        out.append("no rule says that the first record is created only when the repository has no decision record")
    return out


def d09(t):
    return [f"{n} saves a report inside the repository" for n, x in t.items() if re.search(r"plab-init-project_(dry-run|onboard)", x)]


def d10(t):
    order = re.findall(r"^\| *\d+ *\| *`([^`]+)`", t[SPINE], re.M)
    if ".gitignore" not in order or "_local/" not in order:
        return ["the creation order does not list .gitignore and _local/"]
    out = [] if order.index(".gitignore") < min(i for i, x in enumerate(order) if x.startswith("_local/")) else ["_local/ is created before the line that ignores it"]
    # What the 1.3.1 trial hit: a dry run saved its report in _local/ and wrote no ignore line at all.
    if re.search(r"(?i)save[^.\n]*report to `_local/", t["SKILL.md"]):
        out.append("a run that adds no ignore line still writes into _local/")
    return out


def d11(t):
    have = templates(t[SEED]).get(".gitignore", ("", None))[0].split("\n")
    pos = [have.index(x) if x in have else -1 for x in IGNORE_LINES]
    out = [f".gitignore template lacks {x}" for x, p in zip(IGNORE_LINES, pos) if p < 0]
    if not out and pos != sorted(pos):
        out.append(".gitignore template lines are out of order, so a later line can undo an earlier one")
    return out


def d12(t):
    return [f"{n} prints the short command, not /prisant-powertools:plab-init-project: {m.group(0)}"
            for n, x in t.items() for m in re.finditer(r"(?<![\w:./])/plab-init-project\b[^\n`]{0,30}", body(x))]


def tables(t):
    out = []
    for name, (where, block) in EXPECTED.items():
        want = rows(block)
        # The one table that starts with this header row, up to its end, must be the same: no row missing, added or moved.
        found = [b for b in (rows(m.group(0)) for m in re.finditer(r"(?:^\|.*(?:\n|\Z))+", t[where], re.M)) if b and b[0] == want[0]]
        have = next((b for b in found if len(b) > 1 and b[1] == want[1]), found[0] if found else [])
        out += [f"{where}: the {name} lacks this row: {' | '.join(r)[:110]}" for r in want if r not in have]
        out += [f"{where}: the {name} has a row that the spec does not: {' | '.join(r)[:110]}" for r in have if r not in want]
        if not out and have != want:
            out.append(f"{where}: the {name} has its rows in another order")
    hint = re.search(r"--type ([^\]]+)\]", t["SKILL.md"])
    types = [r[0].strip("`") for r in rows(EXPECTED["project type table"][1])[1:]]
    if not hint or hint.group(1).split("|") != types:
        out.append("SKILL.md: the --type list in argument-hint is not the spec's list")
    row = re.search(r"^\| `--type` \|.*$", t["SKILL.md"], re.M)
    if not row or re.findall(r"`([a-z-]+)`", row.group(0).split("|", 3)[3]) != types:
        out.append("SKILL.md: the --type list in the input table is not the spec's list")
    return out


# Sentences that carry a rule no other check can see. Losing one changes what an agent does.
KEPT = [
    ("SKILL.md", "Write nothing at all, inside or outside the repository."),
    ("SKILL.md", "Write `.gitignore` first, on its own,"),
    ("SKILL.md", "Never use it without a yes."),
    ("SKILL.md", "whatever the profile is"),
    (RULES, "4. **No answer means no.**"),
    (RULES, "5. **Nothing is moved, renamed or deleted.**"),
    (RULES, "Treat `.env.*` and `!.env.example` as a pair."),
    (RULES, "Do not create a second one."),
    (RULES, "Treat the issue templates as one unit."),
    (RULES, "Use that real path in every file this run creates"),
    ("SKILL.md", "or holds the 1.3.1 text and could be replaced"),
    (SEED, "*.stl binary\n*.3mf binary\n*.step binary"),
]


def kept(t):
    return [f"{n} no longer says: {s.splitlines()[0]}" for n, s in KEPT if s not in t[n]]


def finished(t):
    out = []
    for name, (text, _) in templates(t[SEED]).items():
        if not name.endswith(".md"):
            continue
        for answered in (True, False):
            r, how = render(text, answered), "every answer" if answered else "no answer"
            out += [f"{name} with {how} has an empty section: {h}" for h in empty_headings(r)]
            out += [f"{name} with {how} tells someone to fill it in: {m.group(0).strip()[:70]}" for m in FILL_IN.finditer(r)]
        out += [f"{name} with no answer still needs {v}" for v in VAR.findall(render(text, False, {})) if v not in ("PROJECT_NAME", "DATE", "YEAR")]
    return out


def conduct(t):
    x, out = t[COC], []
    for need in ("Contributor Covenant 3.0", "CC BY-SA 4.0", "contributor-covenant.org", "{{CONDUCT_CONTACT}}"):
        if need not in x:
            out.append(f"code-of-conduct.md lacks {need}")
    if "[NOTE:" in x:
        out.append("code-of-conduct.md still holds a [NOTE: ...] instruction")
    return out


def security(t):
    x = templates(t[SEED]).get("SECURITY.md", ("", None))[0]
    if not x:
        return ["no SECURITY.md template"]
    return [f"SECURITY.md promises a time: {m.group(0)}" for m in re.finditer(r"(?i)\d+|\b(?:hours?|days?|weeks?)\b", x)]


def small_files(t):
    ts, out = templates(t[SEED]), []
    if not has_line(ts.get(".gitattributes", ("",))[0], "* text=auto eol=lf"):
        out.append("no .gitattributes template with the line-ending rule")
    if [ln for ln in ts.get(".worktreeinclude", ("",))[0].split("\n") if ln] != WORKTREE_LINES:
        out.append("the .worktreeinclude template does not hold exactly its four lines")
    return out


def private_rule(t):
    x = templates(t[SEED]).get("AGENTS.md", ("",))[0]
    return [f"the AGENTS.md template does not say: {n}" for n in ("most searches skip it", "`_local/README.md`", "never cites a file inside `_local/`") if n not in x]


def retired(t):
    return [f"{n} still offers {w}" for n, x in t.items() for w in ("onboard", "code-python", "code-node", "backlog.md", "docs/releases/") if w in x.lower()]


def names(t):
    out = []
    for n, x in t.items():
        for m in re.finditer(r"\bjp\b|jprisant|Jonathan|Prisant Labs", re.sub(r"prisant-powertools", "", x)):
            out.append(f"{n} holds a personal or organization name: {m.group(0)}")
    return out


# rule: (function, how to break good text: file, pattern, replacement)
TEXT_RULES = {
    "D01 CLAUDE.md loads AGENTS.md": (d01, SEED, r"(?m)^@AGENTS\.md$", "See `@AGENTS.md`."),
    "D02 license holder": (d02, SEED, r"\{\{HOLDER\}\}", "{{PROJECT_NAME}}"),
    "D03 old plugin name": (d03, SEED, r"# Seed", "# prisant-utilities Seed"),
    "D04 decision-maker": (d04, SEED, r"\[\{\{DECISION_MAKER\}\}\]", "[someone]"),
    "D05 safe to delete": (d05, SEED, r"\*\*Do not delete the whole folder:\*\*", "Safe to delete wholesale."),
    "D06 variables": (d06, SEED, r"(?m)^\| `\{\{YEAR\}\}`.*\n", ""),
    "D07 early fence": (d07, SEED, r"(?m)^@AGENTS\.md$", "@AGENTS.md\n````bash"),
    "D08 first record": (d08, RULES, r"only when the repository has no decision record", "always"),
    "D09 saved report": (d09, "SKILL.md", r"$", "\nplab-init-project_dry-run_X.md"),
    "D10 creation order": (d10, SPINE, r"(?m)^(\| *1 *\| *)`\.gitignore`", r"\1`_local/`"),
    "D11 ignore lines": (d11, SEED, r"(?m)^\.claude/worktrees/\n", ""),
    "D12 full command name": (d12, "SKILL.md", r"/prisant-powertools:plab-init-project", "/plab-init-project"),
    "tables match the spec": (tables, TYPES, r"(?m)^\| `cad` .*\n", ""),
    "no extra row": (tables, RULES, r"(?m)^(\| The type is `cad`.*)$", r"\1\n| Something else | Nothing |"),
    "type list in the hint": (tables, "SKILL.md", r"data-catalog\|general\]", "game|general]"),
    "rules that must stay": (kept, SEED, r"(?m)^\*\.3mf binary\n", ""),
    "first write": (d10, SPINE, r"(?m)^(\| *1 *\| *)`\.gitignore`", r"\1`_local/README.md`"),
    "no unfinished text": (finished, SEED, r" *\[only if a check command was given\]", ""),
    "code of conduct": (conduct, COC, r"CC BY-SA 4\.0", "MIT"),
    "security policy": (security, SEED, r"there is no promised response time", "expect an answer in 2 days"),
    "small files": (small_files, SEED, r"(?m)^\* text=auto eol=lf$", "* text=auto"),
    "private folder rule": (private_rule, SEED, r"never cites a file inside `_local/`", "may cite `_local/`"),
    "retired options": (retired, "SKILL.md", r"$", "\n--no-onboard"),
    "no built-in name": (names, SEED, r"# Seed", "# Jonathan's Seed"),
}


def check_text(t):
    out = []
    done = set()
    for name, (fn, *_rest) in TEXT_RULES.items():
        if fn not in done:  # some rules have more than one proof
            done.add(fn)
            out += [f"{name}: {f}" for f in dict.fromkeys(fn(t))]
    return out


def self_test():
    good, bad = load(HERE), []
    for name, (fn, where, pattern, new) in TEXT_RULES.items():
        if fn(good):
            bad.append(f"{name}: the shipped text does not pass")
            continue
        broken = dict(good)
        broken[where], n = re.subn(pattern, new, good[where])
        if not n:
            bad.append(f"{name}: the damage could not be applied")
        elif not fn(broken):
            bad.append(f"{name}: the rule did not notice the damage")
    for n, s in KEPT:
        if s in good[n] and not kept({**good, n: good[n].replace(s, "")}):
            bad.append(f"rules that must stay: a missing sentence was not noticed: {s[:60]}")
    # The result check must see its own faults too.
    for text, want in (("# A\n\n## B\n\ntext\n\n## C\n", ["## C"]), ("# A\n\n## B\n\ntext\n", [])):
        if empty_headings(text) != want:
            bad.append(f"empty_headings is wrong on {text!r}")
    if diff({"files": {"a": "1", "b": "1"}}, {"files": {"b": "2", "c": "1"}}) != (["c"], ["b"], ["a"]):
        bad.append("compare does not see an added, a changed and a removed file")
    return bad


# --- fixtures --------------------------------------------------------------

OLD_LOCAL_README = '''# _local/

This directory is **gitignored**. Use it for untracked local files - personal notes, drafts, experimental outputs, init-project's own reports (dry-run, onboarding), and session logs.

## Rules

- **Nothing here is backed up via git.** If you care about it, move it elsewhere before committing.
- **Not for shared work.** Files here never reach other contributors or other machines.
- **Safe to delete wholesale.** If `_local/` ever feels crowded, archive what matters and clear the rest.

## Typical Contents

- `_session-logs/` - chronological session logs from all agents (created on first use)
- `plab-init-project/` - init-project's own dry-run and onboarding reports
- `backup/` - archived legacy files from migrations (kept outside git)
- Local scratch notes, draft outputs, in-progress experiments
- Temporary data files, downloaded fixtures
- Per-machine configuration that shouldn't be shared

## Why This Exists

Every project accumulates ephemeral artifacts that shouldn't be committed but shouldn't live in a temp directory either. `_local/` gives them one predictable home. This pattern supersedes the older `_NOTES/` convention.
'''
OLD_CONDUCT = '''# Contributor Covenant Code of Conduct

## Our Pledge

We as members, contributors, and leaders pledge to make participation in our
community a harassment-free experience for everyone.

## Our Standards

Examples of behavior that contributes to a positive environment:
- Using welcoming and inclusive language
- Being respectful of differing viewpoints and experiences
- Gracefully accepting constructive criticism
- Focusing on what is best for the community

## Enforcement

Instances of abusive, harassing, or otherwise unacceptable behavior may be
reported to the project maintainers. All complaints will be reviewed and
investigated.

## Attribution

This Code of Conduct is adapted from the [Contributor Covenant](https://www.contributor-covenant.org/), version 2.1.
'''
OLD_SECURITY = '''# Security Policy

## Reporting a Vulnerability

If you discover a security vulnerability, please report it responsibly:

1. **Do NOT open a public issue**
2. Email the maintainers or use GitHub's [private vulnerability reporting](../../security/advisories/new)
3. Include steps to reproduce, impact assessment, and any suggested fixes

We will acknowledge receipt within 48 hours and provide a detailed response
within 5 business days.

## Supported Versions

| Version | Supported |
|---------|-----------|
| Latest  | Yes       |
'''


def git(folder, *args):
    r = subprocess.run(["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.com", "-c", "core.autocrlf=false", *args],
                       cwd=folder, capture_output=True, text=True)
    if r.returncode:
        raise Broken(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout


def put(folder, files):
    for name, text in files.items():
        p = Path(folder) / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8", newline="\n")


def fixture(name, folder):
    folder = Path(folder)
    if folder.exists():
        raise Broken(f"{folder} exists already")
    if name not in ("empty", "clone", "faulty-1", "faulty-2"):
        raise Broken(f"no fixture named {name}")
    folder.mkdir(parents=True)
    git(folder, "init", "-q", "-b", "main")
    if name == "empty":
        return
    git(folder, "remote", "add", "origin", f"https://github.com/in01-fixture-owner/{folder.name}.git")
    if name == "clone":
        put(folder, {"README.md": f"# {folder.name}\n\nA fixture.\n", ".gitignore": "*.log\n"})
        git(folder, "add", "-A")
    elif name == "faulty-1":
        put(folder, {
            "README.md": "# Faulty one\n\nA small tool.\n",
            "CLAUDE.md": "# Claude\n\nRead `AGENTS.md` for the project's instructions.\n",
            "AGENTS.md": "# Agents\n\nRun `pytest` before you finish.\n",
            ".gitignore": "*.log\n.env\n",
            "docs/internal/decisions/0001-use-sqlite.md": "# Use SQLite\n\nOne file is enough for this tool.\n",
            "pyproject.toml": "[project]\nname = \"faulty-one\"\nversion = \"0.1.0\"\n\n[tool.pytest.ini_options]\naddopts = \"-q\"\n",
            "tests/test_one.py": "def test_one():\n    assert True\n",
            "src/faulty_one.py": "ONE = 1\n",
        })
        git(folder, "add", "-A")
        put(folder, {"_local/README.md": OLD_LOCAL_README, "_local/oddments/note.txt": "Keep me.\n"})
    else:
        put(folder, {
            "README.md": "# Faulty two\n\nA bracket.\n",
            "AGENTS.md": "# Agents\n\n" + "This line only makes the file longer than Codex reads.\n" * 640,
            "CLAUDE.md": "@AGENTS.md\n",
            "LICENSE": "MIT License\n\nCopyright (c) 2025 Someone Else\n",
            "CODE_OF_CONDUCT.md": OLD_CONDUCT, "SECURITY.md": OLD_SECURITY,
            ".gitattributes": "* text=auto eol=lf\n", ".gitignore": "_local/\n",
            "_local/README.md": "# Private notes\n\nMy own files.\n", "_local/tracked.txt": "Git tracks this by mistake.\n",
            "models/bracket.scad": "cube([10, 10, 2]);\n",
        })
        git(folder, "add", "-A")
        git(folder, "add", "-f", "_local/tracked.txt")
    git(folder, "commit", "-q", "-m", "chore: fixture")


# --- a run's result --------------------------------------------------------

def snapshot(folder):
    folder = Path(folder)
    if not folder.is_dir():
        raise Broken(f"no folder {folder}")
    files = {}
    for root, dirs, names_ in os.walk(folder):
        rel = Path(root).relative_to(folder).as_posix()
        dirs[:] = [d for d in dirs if d != ".git" and f"{rel}/{d}" != "_local/_session-logs/_capture"]
        if not dirs and not names_ and rel != "." and rel != "_local/_session-logs":
            files[rel + "/"] = "folder"
        for n in names_:
            p = Path(root) / n
            files[p.relative_to(folder).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    stored = hashlib.sha256(STORED.read_bytes()).hexdigest() if STORED.is_file() else "absent"
    return {"files": files, "stored": stored}


def diff(a, b):
    a, b = a["files"], b["files"]
    return sorted(set(b) - set(a)), sorted(k for k in a if k in b and a[k] != b[k]), sorted(set(a) - set(b))


def result(folder, before=None):
    folder, out = Path(folder), []
    old = set(before["files"]) if before else set()
    for name in snapshot(folder)["files"]:
        if name in old or not name.endswith((".md", ".yml", "LICENSE")):
            continue
        text = (folder / name).read_text(encoding="utf-8")
        out += [f"{name} has an unreplaced {m.group(0)}" for m in VAR.finditer(text)]
        out += [f"{name} still holds a template mark" for _ in MARK.findall(text)[:1]]
        if name.endswith(".md"):
            out += [f"{name} has an empty section: {h}" for h in empty_headings(text)]
            out += [f"{name} tells someone to fill it in: {m.group(0).strip()[:70]}" for m in FILL_IN.finditer(text)]
    claude = folder / "CLAUDE.md"
    text = re.sub(r"(?ms)^```.*?^```", "", claude.read_text(encoding="utf-8")) if claude.is_file() else ""
    if not has_line(text, "@AGENTS.md"):
        out.append("CLAUDE.md does not load AGENTS.md")
    for path, want in ((".env", True), (".env.example", False), ("_local/x", True)):
        # A rule in the user's own global ignore file must not hide a missing line here.
        r = subprocess.run(["git", "-c", f"core.excludesFile={os.devnull}", "check-ignore", "-q", path], cwd=folder)
        if (r.returncode == 0) != want:
            out.append(f"git {'does not ignore' if want else 'ignores'} {path}")
    return out


def main(argv):
    if argv == ["--self-test"]:
        bad = self_test()
        print("\n".join("BROKEN: " + b for b in bad) or f"CLEAN: each of {len(TEXT_RULES)} text rules passes the shipped text and notices its own damage.")
        return 2 if bad else 0
    mode, args = (argv[0], argv[1:]) if argv else ("", [])
    if mode == "text" and len(args) <= 1:
        bad = check_text(load(args[0] if args else HERE))
        print("\n".join("FINDING: " + b for b in bad) or f"CLEAN: {len(TEXT_RULES)} rules, no finding.")
        return 1 if bad else 0
    if mode == "fixture" and len(args) == 2:
        fixture(*args)
        return 0
    if mode == "snapshot" and len(args) == 2:
        Path(args[1]).write_text(json.dumps(snapshot(args[0]), indent=1), encoding="utf-8")
        return 0
    if mode == "compare" and len(args) == 2:
        a, b = (json.loads(Path(p).read_text(encoding="utf-8")) for p in args)
        added, changed, removed = diff(a, b)
        for word, names_ in (("added", added), ("changed", changed), ("removed", removed)):
            for n in names_:
                print(f"{word:8} {n}")
        same = a["stored"] == b["stored"]
        print(f"stored holder file: {'unchanged' if same else 'changed'}")
        return 1 if added or changed or removed or not same else 0
    if mode == "result" and len(args) in (1, 2):
        bad = result(args[0], json.loads(Path(args[1]).read_text(encoding="utf-8")) if len(args) == 2 else None)
        print("\n".join("FINDING: " + b for b in bad) or "CLEAN: the scaffold is finished.")
        return 1 if bad else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main(sys.argv[1:]))
    except (Broken, OSError, ValueError) as e:
        print(f"BROKEN: {e}")
        sys.exit(2)
