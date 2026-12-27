#!/usr/bin/env python3
"""
The release decision and the release workflow's shape (RL-01, release on merge): what `.github/workflows/release-on-merge.yml` does after a merge to `main`, held in a script so it can be proved before any live release.

USAGE
-----
  python3 scripts/release-on-merge.py --self-test                    run the self-test only
  python3 scripts/release-on-merge.py decide [--repo <path>] [--gh <gh>]
  python3 scripts/release-on-merge.py workflow-check [<file>] [--repo <path>]

Every subcommand runs the self-test first, and a self-test failure is exit 2.

EXIT-CODE CONTRACT
------------------
  0  CLEAN    self-test passed AND (decide reached a decision, OR workflow-check found nothing)
  1  FINDINGS self-test passed AND workflow-check found at least one rule broken
  2  BROKEN   the self-test failed, a file, a git answer or a `gh` answer could not be read, or the state is one no step here creates

NEVER INTERPRET 2 AS CLEAN. `scripts/release-check.py`, `scripts/version-parity-check.py` and `scripts/run-tests.py` carry the same contract.

DECIDE
------
`decide` writes `key=value` lines for `action`, `repin`, `version`, `tag`, `marketplace`, `test_command` and `reason`, to stdout always and also to the file `$GITHUB_OUTPUT` names when it is set. A repository that has not opted in (it lacks `RELEASING.md` or `.github/release-on-merge.json`) gets `action=none` before git, `gh` or `library.json` is read. Otherwise the tag is `v` plus `library.json`'s version, and:

  | Tag      | Release  | action           | repin                       |
  |----------|----------|------------------|-----------------------------|
  | exists   | exists   | none             | false                       |
  | absent   | absent   | tag-and-release  | the configuration's plugin.repin |
  | exists   | absent   | release-only     | the configuration's plugin.repin |
  | absent   | exists   | exit 2: a Release without its tag is a state no step here creates |

The tag is read with `git tag -l`, so the workflow's checkout needs `fetch-depth: 0`; `workflow-check` enforces that. The Release is read with `gh release view <tag>`: exit 0 means it exists, a non-zero exit whose message says `not found` means it does not, and any other answer, or a `gh` that will not start, is exit 2, because reading an authentication failure as "no Release" would send the workflow to publish.

WORKFLOW-CHECK
--------------
`workflow-check` reads `.github/workflows/release-on-merge.yml` (or the file named) and the `document-gates` job of `.github/workflows/gate.yml` as text, without a YAML library, because CI's setup-python ships without one. It fails when:

  AC-12   a `uses:` in the release workflow, or in the `document-gates` job, names an owner other than `actions`
  AC-7    no step in the publishing job runs `$TEST_COMMAND`; a publish step comes before that step; the test step carries `continue-on-error: true`, or an `if:` that is not on the decision's `action` output; or a test, publish or repin step's `if:` uses `always()`, `failure()` or `cancelled()`
  AC-8    the publish command appears in more than one job, or without `--notes-file`
  AC-9    a publish step carries no `if:` on the decision's `action` output
  AC-10   a publish step without `--verify-tag`, which can create a tag, is not conditioned on `tag-and-release`
  AC-11   the `dispatches` call carries no `if:` on the decision's `repin` output, or comes before the publish step
  order   the checkout does not set `fetch-depth: 0`, so `git tag -l` could miss the tag
  race    no `concurrency:` with a `group` and `cancel-in-progress: false` (the spec's reliability requirement)
  inject  a `run:` interpolates `${{ github.event`, in the release workflow or in `document-gates`; pull request text reaches a script through `env:` only

When the release workflow is absent, the check reads `document-gates` alone and says so. That is this repository's state until the opt-in phase. An absent workflow in a repository that HAS opted in is a finding: the plan's Rollback section names that state, the opt-in files without the workflow, as the one where `plab-ship` bumps versions that nothing tags.

The publish command is never written out in `gate.yml`: the maintainer's merge check reads every workflow that runs on a push to `main` for that literal text and asks before merging one that has it.

ENCODING IS PINNED. Every subprocess call and every read passes encoding="utf-8"; see `docs/internal/release-plans/plan_04_gates-that-cannot-fail-open/CI-01_ci-bootstrap/spec.md` for why.
"""

import argparse
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

RELEASING = "RELEASING.md"
CONFIG = ".github/release-on-merge.json"
WORKFLOW = ".github/workflows/release-on-merge.yml"
GATE = ".github/workflows/gate.yml"
GATE_JOB = "document-gates"
SEMVER = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
PUBLISH = "gh release create"
STATUS_FUNCTIONS = re.compile(r"\b(always|failure|cancelled)\s*\(\s*\)")
OUTPUT_KEYS = ("action", "repin", "version", "tag", "marketplace", "test_command", "reason")


class Broken(Exception):
    """The input cannot be read or run faithfully. Exit 2, never clean."""


# ------------------------------------------------------------------- decide

def missing_opt_in(repo):
    return [rel for rel in (RELEASING, CONFIG) if not (Path(repo) / rel).is_file()]


def read_text(path):
    try:
        return Path(path).read_text(encoding="utf-8").replace("\r\n", "\n")
    except FileNotFoundError:
        raise Broken("expected file is missing: %s" % path)
    except (OSError, UnicodeDecodeError) as exc:
        raise Broken("could not read %s: %s" % (path, exc))


def read_json(path):
    try:
        return json.loads(read_text(path))
    except json.JSONDecodeError as exc:
        raise Broken("%s is not valid JSON: %s" % (path, exc))


def read_config(repo):
    """The fields `decide` needs. `release-check.py` fails a pull request that breaks these, so here a bad field is BROKEN."""
    cfg = read_json(Path(repo) / CONFIG)
    if not isinstance(cfg, dict):
        raise Broken("%s must hold a JSON object" % CONFIG)
    command = cfg.get("test_command")
    plugin = cfg.get("plugin")
    if not isinstance(command, str) or not command.strip():
        raise Broken("%s: 'test_command' must be a non-empty string" % CONFIG)
    if not isinstance(plugin, dict) or not isinstance(plugin.get("repin"), bool):
        raise Broken("%s: 'plugin.repin' must be true or false" % CONFIG)
    marketplace = plugin.get("marketplace") if plugin["repin"] else ""
    if plugin["repin"] and (not isinstance(marketplace, str) or "/" not in marketplace):
        raise Broken("%s: 'plugin.marketplace' must be an owner/name repository when 'plugin.repin' is true" % CONFIG)
    return command.strip(), plugin["repin"], marketplace


def library_version(repo):
    data = read_json(Path(repo) / "library.json")
    version = data.get("version") if isinstance(data, dict) else None
    if not isinstance(version, str) or not SEMVER.match(version):
        raise Broken("library.json has no top-level 'version' of the form X.Y.Z")
    return version


def tag_exists(repo, tag):
    full = {k: v for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_WORK_TREE")}
    try:
        proc = subprocess.run(["git", "tag", "-l", tag], cwd=str(repo), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              encoding="utf-8", errors="replace", env=full)
    except OSError as exc:
        raise Broken("could not run git: %s" % exc)
    if proc.returncode != 0:
        raise Broken("git tag -l %s failed (exit %d): %s" % (tag, proc.returncode, proc.stderr.strip()))
    return tag in proc.stdout.split()


def release_exists(repo, gh, tag):
    """True or False from `gh release view`. Anything but a clean yes or a `not found` is BROKEN."""
    try:
        proc = subprocess.run(list(gh) + ["release", "view", tag, "--json", "tagName"], cwd=str(repo),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8", errors="replace")
    except OSError as exc:
        raise Broken("the GitHub CLI %r could not start: %s. Without it the Release cannot be read, "
                     "and guessing would publish twice or not at all." % (gh[-1], exc))
    if proc.returncode == 0:
        return True
    message = (proc.stderr or proc.stdout).strip()
    if "not found" in message.lower():
        return False
    raise Broken("gh release view %s exited %d: %s. Only `release not found` reads as no Release."
                 % (tag, proc.returncode, message.splitlines()[0] if message else "(no message)"))


def decide(repo, gh):
    """The release decision for one checkout, as an ordered dict of output keys. `gh` is a command list."""
    repo = Path(repo)
    decision = dict.fromkeys(OUTPUT_KEYS, "")
    decision.update(action="none", repin="false")
    missing = missing_opt_in(repo)
    if missing:
        decision["reason"] = "not opted in: %s missing" % " and ".join(missing)
        return decision
    command, repin, marketplace = read_config(repo)
    version = library_version(repo)
    tag = "v" + version
    has_tag = tag_exists(repo, tag)
    has_release = release_exists(repo, gh, tag)
    decision.update(version=version, tag=tag, test_command=command)
    if has_tag and has_release:
        decision["reason"] = "%s and its Release already exist, so this merge releases nothing" % tag
        return decision
    if has_release and not has_tag:
        raise Broken("the Release for %s exists but the tag does not. No step here creates that state, "
                     "so it is left for a person to read." % tag)
    decision.update(action="release-only" if has_tag else "tag-and-release",
                    repin="true" if repin else "false", marketplace=marketplace if repin else "")
    decision["reason"] = ("%s exists without its Release, so the Release is created for it and no tag is pushed" % tag
                          if has_tag else "%s does not exist, so the tag and its Release are created together" % tag)
    return decision


def write_outputs(decision, output_path=None, echo=True):
    """Print each key=value line, and append them to GITHUB_OUTPUT when it is set. A value with a line break is BROKEN."""
    lines = []
    for key in OUTPUT_KEYS:
        value = str(decision.get(key, ""))
        if "\n" in value or "\r" in value:
            raise Broken("the output %s holds a line break, which GITHUB_OUTPUT would read as a second key" % key)
        lines.append("%s=%s" % (key, value))
    for ln in lines:
        if echo:
            print(ln, flush=True)
    if output_path:
        try:
            with open(output_path, "a", encoding="utf-8", newline="\n") as fh:
                fh.write("".join(ln + "\n" for ln in lines))
        except OSError as exc:
            raise Broken("could not append to GITHUB_OUTPUT %s: %s" % (output_path, exc))


# ----------------------------------------------------------- workflow-check

KEY_LINE = re.compile(r"^(?P<indent> *)(?P<key>[A-Za-z0-9_-]+):(?:\s+(?P<value>.*?))?\s*$")
JOB_LINE = re.compile(r"^  (?P<job>[A-Za-z0-9_-]+):\s*(?:#.*)?$")


def indent_of(line):
    return len(line) - len(line.lstrip(" "))


def code_lines(text):
    """The text's lines, with blank and comment-only lines dropped: a comment is never a command."""
    return [ln.rstrip() for ln in text.replace("\r\n", "\n").split("\n") if ln.strip() and not ln.strip().startswith("#")]


def parse_jobs(text):
    """{job id: {"lines": [...], "steps": [step, ...]}} from a workflow's text. Each step is a dict of its keys,
    with a block value (a `run: |` script, an `env:` map) joined into one string."""
    lines = code_lines(text)
    start = next((i for i, ln in enumerate(lines) if ln.startswith("jobs:")), None)
    if start is None:
        raise Broken("the workflow has no top-level `jobs:` key")
    jobs, current = {}, None
    for ln in lines[start + 1:]:
        if indent_of(ln) == 0:
            break
        m = JOB_LINE.match(ln)
        if m:
            current = jobs.setdefault(m.group("job"), {"lines": [], "steps": []})
            continue
        if current is not None:
            current["lines"].append(ln)
    if not jobs:
        raise Broken("the workflow's `jobs:` key holds no job")
    for job in jobs.values():
        job["steps"] = parse_steps(job["lines"])
    return jobs


def parse_steps(job_lines):
    at = next((i for i, ln in enumerate(job_lines) if ln.strip() == "steps:"), None)
    if at is None:
        return []
    base = indent_of(job_lines[at])
    items, current, item_indent = [], None, None
    for ln in job_lines[at + 1:]:
        ind = indent_of(ln)
        if ind <= base:
            break
        if ln.lstrip().startswith("- ") and (item_indent is None or ind == item_indent):
            item_indent = ind
            current = [" " * (ind + 2) + ln.lstrip()[2:]]
            items.append(current)
        elif current is not None:
            current.append(ln)
    return [parse_step(item, item_indent + 2) for item in items]


def parse_step(item_lines, key_indent):
    step, key = {}, None
    for ln in item_lines:
        m = KEY_LINE.match(ln)
        if m and len(m.group("indent")) == key_indent:
            key = m.group("key")
            value = m.group("value") or ""
            step[key] = "" if value in ("|", ">", "|-", ">-", "|+", ">+") else value
            continue
        if key is not None:
            step[key] = (step[key] + "\n" + ln.strip()).strip()
    return step


def joined_commands(run):
    """The step's commands with backslash and folded continuations joined, so one command is one string."""
    return re.sub(r"\\\n", " ", run or "").replace("\n--", " --")


def concurrency_ok(lines):
    """True when a top-level or job-level `concurrency:` names a group and sets `cancel-in-progress: false`."""
    for i, ln in enumerate(lines):
        m = KEY_LINE.match(ln)
        if not m or m.group("key") != "concurrency" or len(m.group("indent")) not in (0, 4):
            continue
        value = (m.group("value") or "").strip()
        if value.startswith("{"):
            body = value
        else:
            block = []
            for nxt in lines[i + 1:]:
                if indent_of(nxt) <= indent_of(ln):
                    break
                block.append(nxt.strip())
            body = ", ".join(block)
        group = re.search(r"\bgroup:\s*([^,}\s][^,}]*)", body)
        cancel = re.search(r"\bcancel-in-progress:\s*(\w+)", body)
        if group and cancel and cancel.group(1) == "false":
            return True
    return False


def uses_findings(where, lines):
    out = []
    for ln in lines:
        m = re.match(r"^\s*(?:-\s+)?uses:\s*['\"]?([^'\"\s]+)", ln)
        if m:
            owner = m.group(1).split("/")[0]
            if owner != "actions":
                out.append("AC-12: %s uses %s, an action not owned by the `actions` organization" % (where, m.group(1)))
    return out


def inject_findings(where, steps):
    return ["inject: %s step %r interpolates `${{ github.event` inside run:; pass it through env: instead"
            % (where, s.get("name", s.get("id", "?"))) for s in steps if "${{ github.event" in s.get("run", "")]


def step_name(step):
    return step.get("name") or step.get("id") or step.get("uses") or "(unnamed)"


def check_release_workflow(text):
    """Findings for the release workflow's shape."""
    findings = []
    lines = code_lines(text)
    jobs = parse_jobs(text)
    findings += uses_findings("the release workflow", lines)
    if not concurrency_ok(lines):
        findings.append("race: no `concurrency:` with a `group` and `cancel-in-progress: false`, "
                        "so two quick merges could race on one tag")

    publishing = [(jid, job) for jid, job in jobs.items() if any(PUBLISH in s.get("run", "") for s in job["steps"])]
    if len(publishing) > 1:
        findings.append("AC-8: the publish command appears in %d jobs (%s); the tag and the Release belong to one job"
                        % (len(publishing), ", ".join(j for j, _ in publishing)))
    for jid, job in jobs.items():
        steps = job["steps"]
        findings += inject_findings("the release workflow's", steps)
        publish_at = [i for i, s in enumerate(steps) if PUBLISH in s.get("run", "")]
        dispatch_at = [i for i, s in enumerate(steps) if "dispatches" in s.get("run", "")]
        test_at = [i for i, s in enumerate(steps) if re.search(r"\$\{?TEST_COMMAND\b", s.get("run", ""))]
        checkout = [s for s in steps if s.get("uses", "").startswith("actions/checkout")]
        if publish_at:
            if not checkout or not any(re.search(r"\bfetch-depth:\s*0\b", s.get("with", "")) for s in checkout):
                findings.append("order: job %s checks out without `fetch-depth: 0`, so `git tag -l` could miss "
                                "an existing tag" % jid)
            if not test_at:
                findings.append("AC-7: job %s publishes but no step runs $TEST_COMMAND before it" % jid)
        for i in test_at:
            s = steps[i]
            if s.get("continue-on-error", "").strip().lower() == "true":
                findings.append("AC-7: the test step %r carries continue-on-error, so a failing test would not stop the publish"
                                % step_name(s))
            cond = s.get("if", "")
            if cond and "outputs.action" not in cond:
                findings.append("AC-7: the test step %r carries an if: that is not on the decision's action output, "
                                "so it could be skipped while the publish runs" % step_name(s))
        for i in publish_at:
            s = steps[i]
            command = joined_commands(s.get("run", ""))
            cond = s.get("if", "")
            if test_at and i < min(test_at):
                findings.append("AC-7: the publish step %r comes before the step that runs the tests" % step_name(s))
            if "--notes-file" not in command:
                findings.append("AC-8: the publish step %r has no --notes-file, so the notes would not be the CHANGELOG section"
                                % step_name(s))
            if "outputs.action" not in cond:
                findings.append("AC-9: the publish step %r carries no if: on the decision's action output, "
                                "so a merge that releases nothing would publish" % step_name(s))
            if "--verify-tag" not in command and "tag-and-release" not in cond:
                findings.append("AC-10: the publish step %r can create a tag (no --verify-tag) but is not "
                                "conditioned on tag-and-release, so a rerun could push a second tag" % step_name(s))
        for i in dispatch_at:
            s = steps[i]
            if "outputs.repin" not in s.get("if", ""):
                findings.append("AC-11: the dispatch step %r carries no if: on the decision's repin output" % step_name(s))
            if not publish_at or i < min(publish_at):
                findings.append("AC-11: the dispatch step %r comes before the publish step, so a repin could precede its Release"
                                % step_name(s))
        for i in sorted(set(test_at + publish_at + dispatch_at)):
            s = steps[i]
            if STATUS_FUNCTIONS.search(s.get("if", "")):
                findings.append("AC-7: the step %r runs after a failure (%s in its if:)"
                                % (step_name(s), STATUS_FUNCTIONS.search(s["if"]).group(0)))
    return findings


def check_gate_job(text):
    """Findings for gate.yml's document-gates job: only `actions` actions, and no event text inside run:."""
    jobs = parse_jobs(text)
    if GATE_JOB not in jobs:
        raise Broken("gate.yml has no `%s` job, so the job this check guards cannot be read" % GATE_JOB)
    job = jobs[GATE_JOB]
    return uses_findings("the %s job" % GATE_JOB, job["lines"]) + inject_findings("the %s job's" % GATE_JOB, job["steps"])


def workflow_check(repo, workflow_text=None, gate_text=None, workflow_path=None):
    """(lines, findings). Text arguments override the files, for the self-test; pass None for an absent workflow."""
    repo = Path(repo)
    lines, findings = [], []
    reading_files = workflow_text is None and gate_text is None
    if reading_files:
        path = Path(workflow_path) if workflow_path else repo / WORKFLOW
        workflow_text = read_text(path) if path.is_file() else None
        gate_path = repo / GATE
        gate_text = read_text(gate_path) if gate_path.is_file() else None
        if gate_text is None:
            lines.append("gate: %s absent, so the %s job is not read" % (GATE, GATE_JOB))
    if gate_text is not None:
        findings += check_gate_job(gate_text)
        lines.append("gate: the %s job read" % GATE_JOB)
    if workflow_text is None:
        missing = missing_opt_in(repo)
        if missing:
            lines.append("release workflow: %s absent, and this repository has not opted in (%s missing), "
                         "so there is nothing to release with yet" % (WORKFLOW, " and ".join(missing)))
        else:
            findings.append("release workflow: %s absent in a repository that has opted in. That is the partial "
                            "rollback state: plab-ship bumps versions that nothing tags. Restore the workflow or "
                            "delete %s." % (WORKFLOW, CONFIG))
        return lines, findings
    findings += check_release_workflow(workflow_text)
    lines.append("release workflow: read")
    return lines, findings


# ------------------------------------------------------------------ self-test

PIN = "2026-01-01T00:00:00+0000"
PIN_ENV = {"GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@example.invalid", "GIT_AUTHOR_DATE": PIN,
           "GIT_COMMITTER_NAME": "Test", "GIT_COMMITTER_EMAIL": "test@example.invalid", "GIT_COMMITTER_DATE": PIN,
           "GIT_CONFIG_NOSYSTEM": "1"}

GOOD_CONFIG = {"surfaces": [{"path": "library.json", "json": "version"}], "test_command": "python3 scripts/run-tests.py",
               "plugin": {"repin": True, "marketplace": "o/m"}}

# A fake `gh`. It answers `release view <tag>` from the file FAKE_GH_RELEASES names (one tag per line),
# says `release not found` otherwise, and fails like an authentication error when FAKE_GH_MODE is `auth`.
FAKE_GH = r'''
import os, sys
args = sys.argv[1:]
if os.environ.get("FAKE_GH_MODE") == "auth":
    sys.stderr.write("HTTP 401: Bad credentials\n")
    sys.exit(4)
if args[:2] != ["release", "view"] or len(args) < 3:
    sys.stderr.write("fake gh: unexpected call %r\n" % (args,))
    sys.exit(3)
with open(os.environ["FAKE_GH_RELEASES"], encoding="utf-8") as fh:
    known = {line.strip() for line in fh if line.strip()}
if args[2] in known:
    sys.stdout.write('{"tagName": "%s"}\n' % args[2])
    sys.exit(0)
sys.stderr.write("release not found\n")
sys.exit(1)
'''

# The Phase 7 workflow, written out as the plan describes it, so the checker is proved against the
# real shape: two publish steps in one job, one with --verify-tag, each conditioned on the decision.
GOOD_WORKFLOW = """\
# Release on merge (RL-01).
name: Release on merge

on:
  push:
    branches: [main]

permissions:
  contents: write

concurrency:
  group: release-on-merge
  cancel-in-progress: false

jobs:
  release:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Decide whether this merge releases
        id: decide
        env:
          GH_TOKEN: ${{ github.token }}
        run: python3 scripts/release-on-merge.py decide
      - name: Install the test tools
        if: steps.decide.outputs.action != 'none'
        run: sudo apt-get install -y ripgrep && python3 -m pip install --quiet pyyaml
      - name: Run the full tests on the merged commit
        if: steps.decide.outputs.action != 'none'
        env:
          TEST_COMMAND: ${{ steps.decide.outputs.test_command }}
        run: bash -c "$TEST_COMMAND"
      - name: Extract the release notes
        if: steps.decide.outputs.action != 'none'
        env:
          VERSION: ${{ steps.decide.outputs.version }}
        run: python3 scripts/release-notes-from-changelog.py "$VERSION" > release-notes.md
      - name: Create the tag and the Release
        if: steps.decide.outputs.action == 'tag-and-release'
        env:
          GH_TOKEN: ${{ github.token }}
          TAG: ${{ steps.decide.outputs.tag }}
        run: gh release create "$TAG" --target "$GITHUB_SHA" --title "$TAG" --notes-file release-notes.md
      - name: Create the Release for the existing tag
        if: steps.decide.outputs.action == 'release-only'
        env:
          GH_TOKEN: ${{ github.token }}
          TAG: ${{ steps.decide.outputs.tag }}
        run: >-
          gh release create "$TAG" --verify-tag --title "$TAG"
          --notes-file release-notes.md
      - name: Ask the marketplace to repin
        if: steps.decide.outputs.repin == 'true'
        env:
          GH_TOKEN: ${{ secrets.MARKETPLACE_REPIN_TOKEN }}
          MARKETPLACE: ${{ steps.decide.outputs.marketplace }}
          VERSION: ${{ steps.decide.outputs.version }}
          TAG: ${{ steps.decide.outputs.tag }}
        run: |
          # The token is the maintainer's; an empty one fails with a named message.
          if [ -z "$GH_TOKEN" ]; then echo "MARKETPLACE_REPIN_TOKEN is not set"; exit 1; fi
          gh api "repos/$MARKETPLACE/dispatches" -f event_type=repin-plugin \\
            -f "client_payload[plugin]=prisant-powertools" -f "client_payload[version]=$VERSION" \\
            -f "client_payload[tag]=$TAG" -f "client_payload[sha]=$GITHUB_SHA"
"""

GOOD_GATE = """\
name: Gate

on:
  pull_request:
  push:
    branches: [main]

jobs:
  standard-gate:
    runs-on: ubuntu-latest
    steps:
      - uses: product-on-purpose/agent-skills-toolkit@v1
  document-gates:
    name: Document lifecycle
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: The release checks, against this pull request
        if: always() && github.event_name == 'pull_request'
        env:
          PR_TITLE: ${{ github.event.pull_request.title }}
        run: python3 scripts/release-check.py
      - name: The release test command matches this job
        if: always()
        run: python3 scripts/run-tests.py --check-gate
  another-job:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
"""


def _rmtree(path):
    def retry(func, target, _exc):
        os.chmod(target, stat.S_IWRITE)
        func(target)
    if sys.version_info >= (3, 12):
        shutil.rmtree(path, onexc=retry)
    else:
        shutil.rmtree(path, onerror=retry)


def _git(repo, *args, env=None):
    full = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    full.update(env or {})
    proc = subprocess.run(["git"] + list(args), cwd=str(repo), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          encoding="utf-8", errors="replace", env=full)
    if proc.returncode != 0:
        raise Broken("fixture git %s failed: %s" % (" ".join(args), proc.stderr.strip()))
    return proc.stdout.strip()


def self_test():
    """Return a list of failures; empty means every row and every rule was proved to pass and to fail."""
    fails = []
    tmp = tempfile.mkdtemp(prefix="release-on-merge-")
    try:
        _self_test(Path(tmp), fails)
    except Broken as exc:
        fails.append("fixture could not be built: %s" % exc)
    finally:
        _rmtree(tmp)
    return fails


def _self_test(tmp, fails):
    gitconfig = tmp / "empty.gitconfig"
    gitconfig.write_text("", encoding="utf-8")
    env = dict(PIN_ENV, GIT_CONFIG_GLOBAL=str(gitconfig))
    fake = tmp / "fake_gh.py"
    fake.write_text(FAKE_GH, encoding="utf-8")
    releases = tmp / "releases.txt"
    gh = [sys.executable, str(fake)]

    def repo_at(name, version, tagged, opted_in=True, config=None):
        repo = tmp / name
        repo.mkdir()
        _git(repo, "init", "-q", env=env)
        (repo / "library.json").write_text(json.dumps({"name": "t", "version": version}), encoding="utf-8")
        if opted_in:
            (repo / RELEASING).write_text("# Releasing\n", encoding="utf-8")
            (repo / ".github").mkdir()
            (repo / CONFIG).write_text(json.dumps(config or GOOD_CONFIG), encoding="utf-8")
        _git(repo, "add", "-A", env=env)
        _git(repo, "-c", "commit.gpgsign=false", "commit", "-q", "-m", "chore: base", env=env)
        if tagged:
            _git(repo, "tag", "v%s" % version, env=env)
        return repo

    def run_decide(repo, published, mode=""):
        releases.write_text("\n".join(published) + "\n", encoding="utf-8")
        os.environ["FAKE_GH_RELEASES"] = str(releases)
        os.environ["FAKE_GH_MODE"] = mode
        try:
            return decide(repo, gh)
        finally:
            os.environ.pop("FAKE_GH_RELEASES", None)
            os.environ.pop("FAKE_GH_MODE", None)

    def want(label, func, **expected):
        """Run one decision and compare its outputs. A row that raises is reported under its own label, so one
        broken row cannot hide the others."""
        try:
            got = func()
        except Exception as exc:  # noqa: BLE001
            fails.append("%s: expected a decision, got %s: %s" % (label, type(exc).__name__, exc))
            return {}
        for key, value in expected.items():
            if got.get(key) != value:
                fails.append("%s: expected %s=%s, got %s=%r" % (label, key, value, key, got.get(key)))
        return got

    def broken(label, func):
        try:
            func()
        except Broken:
            return
        except Exception as exc:  # noqa: BLE001
            fails.append("%s: expected BROKEN (exit 2), got %s: %s" % (label, type(exc).__name__, exc))
            return
        fails.append("%s: expected BROKEN (exit 2), the decision went quiet instead" % label)

    # Row 1: not opted in. A plain folder with no git and a gh that cannot start: nothing else may be read.
    bare = tmp / "bare"
    bare.mkdir()
    want("row 1 (not opted in)", lambda: decide(bare, ["plab-no-such-gh-executable"]), action="none", repin="false")
    half = tmp / "half"
    (half / ".github").mkdir(parents=True)
    (half / CONFIG).write_text(json.dumps(GOOD_CONFIG), encoding="utf-8")
    got = want("row 1 (configuration without RELEASING.md)", lambda: decide(half, ["plab-no-such-gh-executable"]),
               action="none", repin="false")
    if RELEASING not in got.get("reason", ""):
        fails.append("row 1: the reason must name the missing file, got %r" % got.get("reason"))

    # Row 2: the tag and the Release exist (AC-9).
    done = repo_at("done", "0.16.0", tagged=True)
    want("row 2 (tag and Release exist)", lambda: run_decide(done, ["v0.16.0"]), action="none", repin="false",
         tag="v0.16.0")

    # Row 3: neither exists (AC-8, AC-11).
    fresh = repo_at("fresh", "0.17.0", tagged=False)
    want("row 3 (neither exists)", lambda: run_decide(fresh, ["v0.16.0"]), action="tag-and-release", repin="true",
         version="0.17.0", tag="v0.17.0", marketplace="o/m", test_command="python3 scripts/run-tests.py")
    noplug = repo_at("noplug", "0.17.0", tagged=False,
                     config=dict(GOOD_CONFIG, plugin={"repin": False}))
    want("row 3 with repin false (AC-11, not a plugin)", lambda: run_decide(noplug, []), action="tag-and-release",
         repin="false", marketplace="")

    # Row 4: the tag exists without its Release (AC-10).
    rerun = repo_at("rerun", "0.17.0", tagged=True)
    want("row 4 (tag without Release, AC-10's release-only row)", lambda: run_decide(rerun, ["v0.16.0"]),
         action="release-only", repin="true")

    # Row 5: a Release without its tag is a state no step here creates.
    orphan = repo_at("orphan", "0.17.0", tagged=False)
    broken("row 5 (Release without tag)", lambda: run_decide(orphan, ["v0.17.0"]))

    # gh failures are never read as "no Release".
    broken("gh answers with an authentication failure", lambda: run_decide(fresh, [], mode="auth"))
    broken("gh will not start", lambda: decide(fresh, ["plab-no-such-gh-executable"]))
    badcfg = repo_at("badcfg", "0.17.0", tagged=False, config={"surfaces": []})
    broken("an opted-in configuration without plugin.repin", lambda: run_decide(badcfg, []))

    # The outputs: one key=value line each, and a value with a line break is refused.
    out_file = tmp / "github_output"
    out_file.write_text("earlier=1\n", encoding="utf-8")
    write_outputs(run_decide(fresh, []), str(out_file), echo=False)
    written = out_file.read_text(encoding="utf-8").splitlines()
    if written[0] != "earlier=1" or "action=tag-and-release" not in written or "repin=true" not in written:
        fails.append("outputs: expected the decision appended to GITHUB_OUTPUT, got %r" % written)
    broken("outputs: a value with a line break", lambda: write_outputs({"test_command": "a\nb"}, str(out_file), echo=False))

    # workflow-check: the good fixture passes, and each mutation fails naming its rule.
    norepo = tmp / "norepo"
    norepo.mkdir()
    lines, findings = workflow_check(norepo, GOOD_WORKFLOW, GOOD_GATE)
    if findings:
        fails.append("workflow-check: the Phase 7 workflow must pass, got %r" % findings)

    def mutate(label, has, workflow=GOOD_WORKFLOW, gate=GOOD_GATE, old=None, new=None, in_gate=False):
        if old is not None:
            source = gate if in_gate else workflow
            if source.count(old) < 1:
                fails.append("%s: the mutation's anchor %r is not in the fixture" % (label, old))
                return
            changed = source.replace(old, new, 1)
            if in_gate:
                gate = changed
            else:
                workflow = changed
        try:
            _, got = workflow_check(norepo, workflow, gate)
        except Broken as exc:
            fails.append("%s: expected a finding naming %r, got BROKEN: %s" % (label, has, exc))
            return
        if not any(has in f for f in got):
            fails.append("%s: expected a finding naming %r, got %r" % (label, has, got))

    tag_step = '      - name: Create the tag and the Release\n'
    test_step = '      - name: Run the full tests on the merged commit\n'
    tag_block = GOOD_WORKFLOW[GOOD_WORKFLOW.index(tag_step):GOOD_WORKFLOW.index('      - name: Create the Release for the existing tag')]
    test_block = GOOD_WORKFLOW[GOOD_WORKFLOW.index(test_step):GOOD_WORKFLOW.index('      - name: Extract the release notes')]

    mutate("AC-12: a third-party action", "AC-12", old="actions/setup-python@v5", new="someone/setup-python@v5")
    mutate("AC-12: a third-party action in document-gates", "AC-12", in_gate=True,
           old="      - uses: actions/checkout@v4\n      - name: The release checks",
           new="      - uses: someone/checkout@v4\n      - name: The release checks")
    mutate("AC-7: publish before the tests", "AC-7",
           workflow=GOOD_WORKFLOW.replace(test_block, "").replace(tag_block, tag_block + test_block))
    mutate("AC-7: no test step", "AC-7", workflow=GOOD_WORKFLOW.replace(test_block, ""))
    mutate("AC-7: always() on a publish step", "AC-7",
           old="if: steps.decide.outputs.action == 'tag-and-release'",
           new="if: always() && steps.decide.outputs.action == 'tag-and-release'")
    mutate("AC-7: !cancelled() on a publish step", "AC-7",
           old="if: steps.decide.outputs.action == 'release-only'",
           new="if: ${{ !cancelled() && steps.decide.outputs.action == 'release-only' }}")
    mutate("AC-7: continue-on-error on the test step", "AC-7",
           old='        run: bash -c "$TEST_COMMAND"\n',
           new='        continue-on-error: true\n        run: bash -c "$TEST_COMMAND"\n')
    mutate("AC-7: the test step skipped by an if: not on the decision", "AC-7",
           old="        if: steps.decide.outputs.action != 'none'\n        env:\n          TEST_COMMAND",
           new="        if: false\n        env:\n          TEST_COMMAND")
    mutate("AC-8: publish in a second job", "AC-8",
           workflow=GOOD_WORKFLOW + "  again:\n    runs-on: ubuntu-latest\n    steps:\n"
           + test_block.replace("steps.decide.outputs", "needs.release.outputs")
           + tag_block.replace("steps.decide.outputs", "needs.release.outputs"))
    mutate("AC-8: publish without --notes-file", "AC-8",
           old='--title "$TAG" --notes-file release-notes.md\n      - name: Create the Release for the existing tag',
           new='--title "$TAG" --generate-notes\n      - name: Create the Release for the existing tag')
    mutate("AC-9: a publish step with no if:", "AC-9",
           old="        if: steps.decide.outputs.action == 'tag-and-release'\n", new="")
    mutate("AC-10: a tag-creating publish under release-only", "AC-10",
           old='gh release create "$TAG" --verify-tag --title', new='gh release create "$TAG" --title')
    mutate("AC-11: an unconditioned dispatch", "AC-11", old="        if: steps.decide.outputs.repin == 'true'\n", new="")
    mutate("AC-11: always() on the dispatch", "AC-7",
           old="if: steps.decide.outputs.repin == 'true'", new="if: always() && steps.decide.outputs.repin == 'true'")
    repin_block = GOOD_WORKFLOW[GOOD_WORKFLOW.index("      - name: Ask the marketplace to repin"):]
    mutate("AC-11: the dispatch before the publish", "AC-11",
           workflow=GOOD_WORKFLOW.replace(repin_block, "").replace(test_block, test_block + repin_block))
    mutate("order: a shallow checkout", "fetch-depth", old="          fetch-depth: 0\n", new="          fetch-depth: 1\n")
    mutate("race: no concurrency", "concurrency",
           old="concurrency:\n  group: release-on-merge\n  cancel-in-progress: false\n", new="")
    mutate("race: cancel-in-progress true", "concurrency",
           old="cancel-in-progress: false", new="cancel-in-progress: true")
    lines, got = workflow_check(norepo, GOOD_WORKFLOW.replace(
        "concurrency:\n  group: release-on-merge\n  cancel-in-progress: false\n",
        "concurrency: { group: release-on-merge, cancel-in-progress: false }\n"), GOOD_GATE)
    if got:
        fails.append("race: the inline concurrency form the plan writes must pass, got %r" % got)
    mutate("inject: a run: interpolates the event", "inject",
           old='run: python3 scripts/release-on-merge.py decide',
           new='run: echo "${{ github.event.head_commit.message }}"')
    mutate("inject: a run: in document-gates interpolates the event", "inject", in_gate=True,
           old="run: python3 scripts/release-check.py", new='run: python3 scripts/release-check.py "${{ github.event.pull_request.title }}"')

    commented = GOOD_WORKFLOW + ("  notes:\n    runs-on: ubuntu-latest\n    steps:\n      - name: A comment is not a command\n"
                                 "        run: |\n          # never call gh release create from this job\n          echo ok\n")
    lines, got = workflow_check(norepo, commented, GOOD_GATE)
    if got:
        fails.append("comments: a shell comment naming the publish command must not count as a publish, got %r" % got)

    # The release workflow absent: fine before opting in, a finding after.
    lines, got = workflow_check(norepo, None, GOOD_GATE)
    if got or not any("absent" in ln for ln in lines):
        fails.append("absent workflow, not opted in: expected a line saying so and no finding, got %r %r" % (lines, got))
    optin = tmp / "optin"
    (optin / ".github").mkdir(parents=True)
    (optin / RELEASING).write_text("x", encoding="utf-8")
    (optin / CONFIG).write_text(json.dumps(GOOD_CONFIG), encoding="utf-8")
    lines, got = workflow_check(optin, None, GOOD_GATE)
    if not any("rollback" in f.lower() for f in got):
        fails.append("absent workflow, opted in: expected a finding naming the partial rollback, got %r" % got)
    broken("a gate.yml with no document-gates job", lambda: workflow_check(norepo, GOOD_WORKFLOW,
                                                                         GOOD_GATE.replace("document-gates:", "other-job:")))
    broken("a release workflow with no jobs", lambda: workflow_check(norepo, "name: x\non: push\n", GOOD_GATE))


# ------------------------------------------------------------------------ main

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    ap.add_argument("--self-test", action="store_true", help="run the self-test and exit")
    sub = ap.add_subparsers(dest="command")
    d = sub.add_parser("decide", help="decide what the release workflow does with this checkout")
    d.add_argument("--repo", default=str(ROOT), help="the checkout (default: this repository)")
    d.add_argument("--gh", default="gh", help="the GitHub CLI; a path ending in .py runs with this interpreter")
    w = sub.add_parser("workflow-check", help="check the release workflow's shape and the document-gates job")
    w.add_argument("file", nargs="?", help="the release workflow (default: %s)" % WORKFLOW)
    w.add_argument("--repo", default=str(ROOT), help="the checkout (default: this repository)")
    args = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    if not args.self_test and not args.command:
        ap.error("name a subcommand, decide or workflow-check, or pass --self-test")

    try:
        fails = self_test()
    except Exception as exc:  # noqa: BLE001
        fails = ["unanticipated %s: %s" % (type(exc).__name__, exc)]
    if fails:
        for f in fails:
            print("self-test: " + f, file=sys.stderr)
        print("BROKEN: release-on-merge self-test failed, its results are not trustworthy. Do NOT read this as clean.",
              file=sys.stderr)
        return 2
    print("release-on-merge self-test: PASS (the five decision rows, gh failures, the outputs, and every "
          "workflow rule: actions owner, tests before publish, one publishing job, notes file, the decision's "
          "conditions, the full fetch, concurrency and event interpolation)", flush=True)
    if args.self_test and not args.command:
        return 0

    try:
        if args.command == "decide":
            gh = [sys.executable, args.gh] if args.gh.endswith(".py") else [args.gh]
            decision = decide(args.repo, gh)
            write_outputs(decision, os.environ.get("GITHUB_OUTPUT") or None)
            return 0
        workflow = Path(args.file) if args.file else None
        lines, findings = workflow_check(args.repo, workflow_path=workflow)
    except Broken as exc:
        print("BROKEN: %s\nDo NOT read this as clean." % exc, file=sys.stderr)
        return 2
    except Exception as exc:  # noqa: BLE001
        print("BROKEN: unanticipated %s: %s\nDo NOT read this as clean." % (type(exc).__name__, exc), file=sys.stderr)
        return 2
    for ln in lines:
        print(ln, flush=True)
    if findings:
        for f in findings:
            print("FINDING: " + f)
        print("FINDINGS: %d release workflow rule(s) failed." % len(findings), flush=True)
        return 1
    print("CLEAN: the release workflow and the document-gates job hold every rule.", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
