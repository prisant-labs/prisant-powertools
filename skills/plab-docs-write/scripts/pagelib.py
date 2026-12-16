"""What the docs-write scripts share: the plugin's libraries, and the commands on a page.

Not a command. `lib/docs-kinds.py` and `lib/docs-map.py` are loaded as modules, and
`lib/docs-check.py` is run as a command, because it proves its own rules on every run.

THE EVIDENCE ON A PAGE
----------------------
A command block is a fenced block whose language is one of COMMAND_INFOS. It carries its
evidence in comments, which a Markdown renderer hides, so the reader sees the command and
its real output and nothing else:

    <!-- expect: ready -->
    ```bash
    python tool.py --go
    ```

    ```text
    ready
    ```
    <!-- ran: exit 0, matched -->

`expect` is a phrase that the output must hold, or `no output`. `run-commands.py` writes
the output and the last line. A command that was not run ends with a reason instead:

    <!-- not run: it publishes to a remote -->
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COMMAND_INFOS = {"bash", "sh", "shell", "zsh", "powershell", "pwsh", "ps1", "cmd", "bat", "batch"}
MIXED_INFOS = {"console", "shell-session", "shellsession", "sh-session", "bash-session", "terminal", "fish"}  # a command and its output in one block, or a shell that is not run here
LOOKS_RUN = re.compile(r"(?:\$ |(?:python3?|node|npm|npx|git|gh|bash|pip|claude|codex) )")
GIT_ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0", LC_ALL="C")
NO_OUTPUT = "no output"
KINDS = json.loads((ROOT / "lib" / "docs-kinds-signals.json").read_text(encoding="utf-8"))["kinds"]
LAYERS, DEPTHS = ("human", "technical", "agentic"), ("discover", "use", "understand", "trust")
CELLS = ["%s/%s" % (layer, depth) for layer in LAYERS for depth in DEPTHS]
MAX_PAGES = 5

# What must never run, even in a throwaway copy: each changes something outside it, costs money, or cannot be undone. No list of patterns is
# complete, so run-commands.py also gives each command an empty home folder, no remote, no saved sign-in and no caller's variables.
NEVER_RUN = [
    ("it publishes to a remote", r"\bgit\b[^\n|;&]*\bpush\b|\b(?:npm|yarn|pnpm|cargo|poetry)\s+publish\b|\btwine\s+upload\b|\bdocker\s+push\b"),
    ("it merges or rewrites branches", r"\bgit\b[^\n|;&]*(?<![\w/.-])(?:merge|rebase|pull)(?![\w/.-])|\bgit\s+reset\s+--hard\b|\bgit\s+clean\b"),
    ("it creates a tag", r"\bgit\b[^\n|;&]*\btag\s+(?!(?:-l|-n\d*|--list|--contains|--no-contains|--points-at|--merged|--no-merged)\b)\S"),
    ("it changes something on GitHub", r"\bgh(?:\s+-{1,2}\S+(?:\s+[^\s-]\S*)?)*\s+(?:pr|issue|release|repo|api|workflow|secret|run)\b(?!\s+(?:view|list|status|checks|diff)\b)"),
    ("it installs software", r"\b(?:pip3?|pipx|conda|npm|yarn|pnpm|brew|apt(?:-get)?|winget|choco|scoop|cargo|uv)\s+(?:\S+\s+)*?(?:install|add|i|ci|upgrade|update)\b|\bnpx\s+(?:-y|--yes)\b|\buvx\b|\bpipx\s+run\b"),
    ("it reads or changes this computer's settings", r"\bgit\b[^\n|;&]*\bconfig\b[^\n|;&]*--(?:global|system)\b|\b(?:npm|yarn|pnpm|pip3?)\s+config\s+set\b|\b(?:setx|schtasks|crontab)\b|\breg\s+(?:add|delete|import)\b"),
    ("it starts a model session, which costs money", r"(?:^|[|;&(`]\s*|\n\s*|\b(?:env|time|xargs|exec|nohup|command)\s+(?:\w+=\S*\s+)*|\s-c\s*)[\"']?(?:claude|codex)(?![\w./\\-])(?!\s+--(?:version|help)\b)"),
    ("it needs administrator rights", r"\b(?:sudo|doas|runas)\b"),
    ("it runs a downloaded script", r"\b(?:curl|wget|iwr|irm)\b[^\n]*\|\s*(?:ba|z)?sh\b|\biex\b"),
]
PLACEHOLDER = re.compile(r"(?<!<)<[A-Za-z](?:[^<>\n]*[^<>\s])?>|(?:^|\s)\[[a-z]{3,}(?:[ -][a-z]+)*\]", re.M)
OUTSIDE = re.compile(r"(?:^|[\s=\"'(>|;&,`])(?:[A-Za-z]:[\\/]|/(?!dev/null\b)(?:[\w.*-]|(?=[\s;|&)]|$))|~(?=[\\/\s;|&)]|$)|\.\.(?=[\\/\s;|&)\"']|$))"
                     r"|\$\{?(?:HOME|USERPROFILE|APPDATA|LOCALAPPDATA)\b|\$env:(?:HOME\w*|USERPROFILE|\w*APPDATA)\b|%(?:HOME\w*|USERPROFILE|\w*APPDATA)%", re.M | re.I)


class Broken(Exception):
    pass


def library(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_")[:-3], ROOT / "lib" / name)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


kinds = library("docs-kinds.py")
docs_map = library("docs-map.py")


def git(repo, *args, env=None, ok=(0,)):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, env=env or GIT_ENV, timeout=120)
    if r.returncode not in ok:
        raise Broken("git %s failed: %s" % (args[0], r.stderr.decode("utf-8", "replace").strip()))
    return r.stdout.decode("utf-8", "replace")


def text_at(repo, ref, path):
    """A file's text at a commit, or None when it was not there."""
    r = subprocess.run(["git", "-C", str(repo), "show", "%s:%s" % (ref, path)], capture_output=True, env=GIT_ENV, timeout=60)
    return r.stdout.decode("utf-8", "replace").replace("\r\n", "\n") if r.returncode == 0 else None


def read(path):
    return Path(path).read_text(encoding="utf-8")


def read_json(path, what):
    try:
        return json.loads(read(path))
    except (OSError, ValueError) as exc:
        raise Broken("cannot read the %s in %s: %s" % (what, path, exc))


def styled(path, text):
    """`text` as bytes, with the line endings that the file at `path` has now, and its missing last line break."""
    old = Path(path).read_bytes() if Path(path).is_file() else b""
    if old and not old.endswith(b"\n"):
        text = text.rstrip("\n")
    return (text.replace("\n", "\r\n") if old.count(b"\r\n") * 2 > old.count(b"\n") else text).encode("utf-8")


def texts(value, *names):
    return isinstance(value, dict) and all(isinstance(value.get(n), str) and value[n].strip() for n in names)


def known_commit(repo, ref):
    if not git(repo, "rev-parse", "-q", "--verify", "%s^{commit}" % ref, ok=(0, 1, 128)).strip():
        raise Broken("the repository has no commit `%s` to compare with" % ref)
    return ref


def load_run(repo, folder):
    run = read_json(Path(folder) / "run.json", "run")
    if not texts(run, "base", "branch") or not isinstance(run.get("target"), dict):
        raise Broken("run.json is not what the `start` step wrote")
    known_commit(repo, run["base"])
    return run


def load_pages(folder):
    """The page list, after the `pages` step has checked it."""
    pages = read_json(Path(folder) / "pages.json", "page list")
    if not isinstance(pages, list) or not pages or not all(texts(p, "path", "kind", "summary", "change") for p in pages):
        raise Broken("pages.json is not a list that the `pages` step has checked")
    return pages


def load_record(path):
    rows = read_json(path, "record of commands")
    if not isinstance(rows, list) or not all(texts(r, "page", "status") and isinstance(r.get("command"), str) and
                                             (isinstance(r.get("exit"), int) and isinstance(r.get("output"), str) if r["status"] == "ran" else texts(r, "reason")) for r in rows):
        raise Broken("%s is not a record that run-commands.py wrote" % path)
    return rows


def save(path, value):
    Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def docs_check(repo, files=None, baseline=None):
    """The findings of lib/docs-check.py. Anything but a completed run is Broken."""
    args = [sys.executable, str(ROOT / "lib" / "docs-check.py"), "--repo", str(repo), "--json"]
    args += ["--baseline", str(baseline)] if baseline else []
    args += ["--files", *files] if files else []
    r = subprocess.run(args, capture_output=True, env=GIT_ENV, timeout=300)
    out = r.stdout.decode("utf-8", "replace")
    if r.returncode not in (0, 1):
        raise Broken("lib/docs-check.py could not check the pages: %s" % out.strip())
    return json.loads(out)


def branch_state(repo):
    """(branch, default branch). Either is an empty string when git does not know it. The only branch there is counts as the default."""
    branch = git(repo, "branch", "--show-current").strip()
    head = git(repo, "symbolic-ref", "-q", "refs/remotes/origin/HEAD", ok=(0, 1)).strip()
    default = head.rsplit("/", 1)[-1] if head else ""
    if not default:
        names = git(repo, "for-each-ref", "--format=%(refname:short)", "refs/heads").split()
        theirs = git(repo, "for-each-ref", "--format=%(refname:lstrip=3)", "refs/remotes/origin").split()
        named = git(repo, "config", "--get", "init.defaultBranch", ok=(0, 1)).strip()
        default = next((n for n in ("main", "master") if n in names + theirs), "") or (named if named in names else "") or (branch if len(names) < 2 else "")
    return branch, default


def changed_files(repo):
    """Every path that differs from HEAD or is untracked, and not ignored."""
    out = git(repo, "diff", "--name-only", "-z", "HEAD").split("\0") + git(repo, "ls-files", "--others", "--exclude-standard", "-z").split("\0")
    return sorted({p for p in out if p})


def throwaway_copy(repo, folder):
    """A clone with the uncommitted changes in it. It has no remote, so nothing in it can push back."""
    repo, folder = Path(repo).resolve(), Path(folder)
    r = subprocess.run(["git", "clone", "-q", "--no-hardlinks", str(repo), str(folder)], capture_output=True, env=GIT_ENV, timeout=300)
    if r.returncode:
        raise Broken("the throwaway copy could not be made: %s" % r.stderr.decode("utf-8", "replace").strip())
    git(folder, "remote", "remove", "origin")
    for path in changed_files(repo):
        source, target = repo / path, folder / path
        if source.is_file():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
        elif target.is_file():
            target.unlink()


def links(page, text):
    """Every relative link on a page: (line number, the repository path it means, the anchor)."""
    folder, out, fence = Path(page).parent.as_posix(), [], False
    for n, line in enumerate(text.splitlines(), 1):
        if re.match(r"\s*(```|~~~)", line):
            fence = not fence
        if fence:
            continue
        for pointed, plain in re.findall(r"\]\((?:<([^>]+)>|([^)\s]+))(?:\s+\"[^\"]*\")?\)", line):
            target = pointed or plain
            if re.match(r"[a-z][a-z0-9+.-]*:", target):
                continue
            path, _, anchor = unquote(target).partition("#")
            full = os.path.normpath(os.path.join(folder, path)).replace("\\", "/") if path else page
            out.append((n, full, anchor))
    return out


def slugs(text):
    """The anchors GitHub gives a page's headings."""
    out, seen = [], {}
    for s in kinds.sections(text):
        words = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s["heading"])
        slug = re.sub(r"[^\w\- ]", "", words.strip().lower()).replace(" ", "-")
        if slug:
            n = seen.get(slug, 0)
            seen[slug] = n + 1
            out.append("%s-%d" % (slug, n) if n else slug)
    return out


class Block:
    """One command block: where it starts and ends, its evidence, and the lines that hold the evidence."""

    def __init__(self, info, indent, body, first, last):
        self.info, self.indent, self.command = info, indent, "\n".join(body)
        self.first, self.last, self.end = first, last, last  # 0-based lines of the fence; `end` is the last line of its evidence
        self.expect = self.output = self.status = self.note = None

    @property
    def line(self):
        return self.first + 1


def fences(lines):
    out, i = [], 0
    while i < len(lines):
        m = re.match(r"^(\s*)(```+|~~~+)\s*([\w-]*)", lines[i])
        if not m:
            i += 1
            continue
        end = next((j for j in range(i + 1, len(lines)) if re.match(r"^\s*%s+\s*$" % re.escape(m.group(2)), lines[j])), len(lines) - 1)
        indent = len(m.group(1))
        body = [line[indent:] if line[:indent].isspace() or not indent else line.lstrip() for line in lines[i + 1:end]]
        out.append((m.group(3).lower(), m.group(1), body, i, end))
        i = end + 1
    return out


def command_blocks(text):
    lines = text.splitlines()
    every = fences(lines)
    out = []

    def after(i):
        while i < len(lines) and not lines[i].strip():
            i += 1
        return i

    for info, indent, body, first, last in every:
        if info not in COMMAND_INFOS:
            continue
        b = Block(info, indent, body, first, last)
        m = re.match(r"^\s*<!-- expect: (.+?) -->\s*$", lines[first - 1]) if first else None
        b.expect = m.group(1) if m else None
        n, output = after(last + 1), None
        shown = next((f for f in every if f[3] == n and f[0] == "text"), None)
        if shown:
            n, output, b.end = after(shown[4] + 1), "\n".join(shown[2]), shown[4]  # an output without a result after it is old, so a run replaces it
        m = re.match(r"^\s*<!-- (ran|not run): (.+?) -->\s*$", lines[n]) if n < len(lines) else None
        if m:
            b.status, b.note, b.end = m.group(1), m.group(2), n
            b.output = output if output is not None else ""
        out.append(b)
    return out


def start_folder(root, page, text):
    """The folder a page's commands start in: the root, unless the page about a sample project names another."""
    named = re.search(r"^<!-- start in: (.+?) -->\s*$", text, re.M)
    if not named:
        return Path(root)
    folder = (Path(root) / named.group(1)).resolve()
    if not folder.is_dir() or not folder.is_relative_to(Path(root).resolve()):
        raise Broken("%s says `start in: %s`, which is not a folder of the repository" % (page, named.group(1)))
    return folder


def refusal(block):
    """Why a command must not be run, or an empty string."""
    command = re.sub(r"[\\`^]\r?\n[ \t]*", " ", block.command)  # one command written over several lines
    for reason, pattern in NEVER_RUN:
        if re.search(pattern, command):
            return reason
    if PLACEHOLDER.search(command):
        return "it holds a placeholder that the reader replaces"
    if OUTSIDE.search(command):
        return "it names a path outside the repository"
    return ""
