#!/usr/bin/env python3
"""Fixture tests for check-log.py. No test framework required.

Run: python skills/plab-wrap-session/scripts/test-check-log.py

Every case writes a throwaway log file and a throwaway --repo-root into a
temp directory, matching the precedent set by test-organize-logs.py and
test-derive-log-facts.py in this same directory. Most cases run check-log.py
against this skill's own real path-citation-check.py and
derive-log-facts.py, which is deliberate integration coverage; two cases
(missing-siblings, stub-detector-broken) run it from a scratch copy of the
scripts directory instead, so they can exercise a missing or broken sibling
without ever touching the shipped detectors.
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SCRIPT = SCRIPT_DIR / "check-log.py"

EM_DASH = chr(0x2014)
CROSS = chr(0x274C)  # never the literal glyph in a committed file

results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))
    suffix = f"  |  {detail}" if detail and not ok else ""
    print(f"{'PASS' if ok else 'FAIL'}  {name}{suffix}")


def run_check(log_path: Path, root: Path, mode: str = "deep", json_out: bool = True):
    args = [sys.executable, str(SCRIPT), str(log_path), "--repo-root", str(root), "--mode", mode]
    if json_out:
        args.append("--json")
    return subprocess.run(
        args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30
    )


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# Fixture builders
# ---------------------------------------------------------------------------

DEFAULT_FIELDS = {
    "date": "2026-10-16T09:00:00-07:00",
    "type": "session-log",
    "machine": "test-machine",
    "repo": "acme/example",
    "branch": "main",
    "summary": '"A short fixture summary"',
    "files-changed": "[]",
    "commit-range": "aaaaaaa..bbbbbbb",
    "latest-tag": "v1.0.0",
    "decisions-count": "2",
}


def make_frontmatter(overrides: dict | None = None, omit: list[str] | None = None) -> str:
    fields = dict(DEFAULT_FIELDS)
    if overrides:
        fields.update(overrides)
    omit = omit or []
    lines = ["---"]
    for key, value in fields.items():
        if key in omit:
            continue
        lines.append(f"{key}: {value}")
    lines.append("---")
    return "\n".join(lines)


DECISIONS_TWO = (
    "## Decisions Made\n\n"
    "1. **Decision one.** Reasoning for the first decision.\n"
    "2. **Decision two.** Reasoning for the second decision.\n\n"
)

WAITING_OK = (
    "## Waiting on You\n\n"
    "- **Item one** (blocked since 2026-10-01). Detail about item one.\n\n"
)

WAITING_NOTHING_PENDING = "## Waiting on You\n\nNothing pending.\n\n"

LEDGER_OK = (
    "## Uncertainty Ledger\n\n"
    "| # | Claim | Confidence | Blast radius | Verified? | What would settle it |\n"
    "|---|---|---|---|---|---|\n"
    "| 1 | Fixture claim | Low | Low | no | Nothing yet |\n\n"
)

WYMNR_OK = (
    "## What You May Not Realize\n\n"
    "- **Low.** Fixture item citing a source. Source: this fixture.\n\n"
)


def build_log(frontmatter: str, *sections: str) -> str:
    body = "# Session log\n\n" + "".join(sections)
    return frontmatter + "\n\n" + body


def clean_deep_log() -> str:
    return build_log(make_frontmatter(), DECISIONS_TWO, WAITING_OK, LEDGER_OK, WYMNR_OK)


def session_field_cases(root: Path) -> None:
    """W-07 AC-3: the three optional session fields. A log that carries them
    and a log that carries none are both clean; a malformed value is a finding."""
    good = {
        "date": "2026-11-10T20:00:00-08:00",
        "session-id": "d7a7141e-930b-4a78-9521-6b03879064a3",
        "session-start": '"2026-11-10T19:10:29.691Z"',
        "carried-from": "2026-11-08_21-24_claude_rm-01-built-org-profile-readme-1-1-0.md",
    }
    cases = [
        ("all three W-07 fields, well formed", good, "clean"),
        ("session-id without session-start, as when no transcript was found",
         {"session-id": "abc"}, "clean"),
        ("a session-start that is not ISO 8601", dict(good, **{"session-start": "yesterday"}), "findings"),
        ("a carried-from with a directory in it",
         dict(good, **{"carried-from": "_local/_session-logs/2026-11-08_21-24_claude_x.md"}), "findings"),
        ("a carried-from that is not a session-log file name",
         dict(good, **{"carried-from": "notes.md"}), "findings"),
    ]
    for i, (label, fields, want) in enumerate(cases):
        repo = root / f"w07-{i}"
        repo.mkdir()
        log = write(repo / "log.md", build_log(make_frontmatter(fields), DECISIONS_TWO, WAITING_OK,
                                               LEDGER_OK, WYMNR_OK))
        proc = run_check(log, repo, mode="deep")
        data = json.loads(proc.stdout)
        got = data["checks"].get("session-fields", {}).get("state")
        check(f"W-07 AC-3: {label} is {want}", got == want, str(data["checks"].get("session-fields")))

    repo = root / "w07-none"
    repo.mkdir()
    log = write(repo / "log.md", clean_deep_log())
    data = json.loads(run_check(log, repo, mode="deep").stdout)
    check("W-07 AC-3: a log with none of the fields is clean, and the whole log still is",
          data["checks"].get("session-fields", {}).get("state") == "clean" and data["overall"] == "clean",
          str(data["checks"].get("session-fields")))

    # Canary, in process: a session-field check that always passes must be caught
    # by the malformed session-start case above.
    spec = importlib.util.spec_from_file_location("check_log_under_test", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    bad = root / "w07-canary"
    bad.mkdir()
    bad_log = write(bad / "log.md", build_log(make_frontmatter(dict(good, **{"session-start": "yesterday"})),
                                              DECISIONS_TWO, WAITING_OK, LEDGER_OK, WYMNR_OK))
    original = mod.check_session_fields
    mod.check_session_fields = lambda *args, **kwargs: {"state": "clean", "detail": "mutant"}
    try:
        mutated = mod.run_all_checks(bad_log, str(bad), "deep")
    finally:
        mod.check_session_fields = original
    check("W-07 AC-3 canary: an always-clean session-field check is caught",
          mutated["session-fields"]["state"] != "findings", str(mutated.get("session-fields")))
    real = mod.run_all_checks(bad_log, str(bad), "deep")
    check("W-07 AC-3 canary: the real check flags the same log",
          real["session-fields"]["state"] == "findings", str(real.get("session-fields")))

    session_order_cases(root, mod)
    contract_cases(root, mod)
    outcome_cases(root, mod)


def session_order_cases(root: Path, mod) -> None:
    """1.11.1: a log's own times must agree with its session fields. The file
    name and `date` are the wrap's time, `session-start` is the session's, and
    `carried-from` names an earlier log. On 2026-11-11 a wrap copied its
    session's start time into `date` and the file name, so the log sorted two
    days before the log it carried from. These are that log's real values."""
    start = '"2026-11-10T00:35:22.294Z"'
    carried = "2026-11-11_15-20_claude_readme-list-layout-shipped.md"
    cases = [
        ("a log named and dated at its wrap time, after the log it carried from",
         "2026-11-11_20-26_claude_release-tag-readers.md",
         {"date": "2026-11-11T20:26:59-08:00", "session-start": start, "carried-from": carried}, "clean"),
        ("the 2026-11-11 slip: session start copied into date and the file name",
         "2026-11-09_16-35_claude_release-tag-readers.md",
         {"date": "2026-11-09T16:35:22-08:00", "session-start": start, "carried-from": carried}, "findings"),
        ("a date earlier than session-start",
         "2026-11-11_20-26_claude_x.md",
         {"date": "2026-11-09T10:00:00-08:00", "session-start": start}, "findings"),
        ("a file name older than its carried-from log, with a correct date",
         "2026-11-09_16-35_claude_x.md",
         {"date": "2026-11-11T20:26:59-08:00", "session-start": start, "carried-from": carried}, "findings"),
        ("a file name in the same minute as its carried-from log",
         "2026-11-11_15-20_claude_second-wrap.md",
         {"date": "2026-11-11T15:20:40-08:00", "session-start": start, "carried-from": carried}, "clean"),
        ("a file name with no time stamp, which cannot be ordered",
         "log.md",
         {"date": "2026-11-11T20:26:59-08:00", "session-start": start, "carried-from": carried}, "clean"),
    ]
    for i, (label, name, fields, want) in enumerate(cases):
        repo = root / f"order-{i}"
        repo.mkdir()
        log = write(repo / name, build_log(make_frontmatter(fields), DECISIONS_TWO, WAITING_OK,
                                           LEDGER_OK, WYMNR_OK))
        data = json.loads(run_check(log, repo, mode="deep").stdout)
        got = data["checks"].get("session-fields", {}).get("state")
        check(f"session order: {label} is {want}", got == want, str(data["checks"].get("session-fields")))

    # Canary, in process: with the ordering rules removed, the real slip passes,
    # so the case above is what would notice their removal.
    bad = root / "order-canary"
    bad.mkdir()
    slip = write(bad / "2026-11-09_16-35_claude_release-tag-readers.md",
                 build_log(make_frontmatter({"date": "2026-11-09T16:35:22-08:00", "session-start": start,
                                             "carried-from": carried}),
                           DECISIONS_TWO, WAITING_OK, LEDGER_OK, WYMNR_OK))
    original = mod.session_order_findings
    mod.session_order_findings = lambda *args, **kwargs: []
    try:
        mutated = mod.run_all_checks(slip, str(bad), "deep")
    finally:
        mod.session_order_findings = original
    check("session order canary: without the ordering rules the real slip passes",
          mutated["session-fields"]["state"] == "clean", str(mutated.get("session-fields")))
    real = mod.run_all_checks(slip, str(bad), "deep")
    check("session order canary: the real check flags the same log",
          real["session-fields"]["state"] == "findings", str(real.get("session-fields")))


# ---------------------------------------------------------------------------
# D-10 (log-format contract): every copy of the field list agrees with the
# schema. The schema's three tier tables are the one list of fields; the
# copies are check-log.py's Tier 1 lists, the field lines of
# derive-log-facts.py's text output, wrap SKILL.md's Frontmatter block, the
# template's three frontmatter blocks, and the fields lib/session-logs.py and
# continue's reconcile.py read. Each assertion is a function of text, so a
# canary can hand it a mutated copy and prove it fails.
# ---------------------------------------------------------------------------

import re  # noqa: E402

SKILL_DIR = SCRIPT_DIR.parent
REPO_ROOT = SCRIPT_DIR.parents[2]
SCHEMA = SKILL_DIR / "references" / "frontmatter-schema.md"
TEMPLATE = SKILL_DIR / "references" / "session-log-template.md"
SKILL_MD = SKILL_DIR / "SKILL.md"
LIB_SESSION_LOGS = REPO_ROOT / "lib" / "session-logs.py"
RECONCILE = REPO_ROOT / "skills" / "plab-continue-session" / "scripts" / "reconcile.py"
DERIVE = SCRIPT_DIR / "derive-log-facts.py"

# A line in derive-log-facts.py's `Frontmatter fields` block that is not a
# frontmatter field: `base` is the diff base the script reports so the agent
# can judge commit-range, and nothing writes it into a log.
NOT_A_FIELD = {"base"}
SHELL_IN_CELL = re.compile(r"`(hostname|git [^`]*)`")


def schema_rows(schema_text: str) -> dict[str, dict]:
    """{field: {"tier": n, "derive": cell}} from the three tier tables. A row is
    a table line whose first cell is one backtick-quoted name."""
    rows: dict[str, dict] = {}
    tier = None
    for line in schema_text.splitlines():
        heading = re.match(r"^## Tier (\d)\b", line)
        if heading:
            tier = int(heading.group(1))
            continue
        if line.startswith("## "):
            tier = None
            continue
        if tier is None:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        name = re.fullmatch(r"`([a-z][a-z0-9-]*)`", cells[0]) if cells else None
        if name and len(cells) >= 3:
            rows[name.group(1)] = {"tier": tier, "derive": cells[2]}
    return rows


def block_keys(block: str) -> list[str]:
    return re.findall(r"^([a-z][a-z0-9-]*):", block, re.MULTILINE)


def template_blocks(template_text: str) -> list[str]:
    """The frontmatter of each mode skeleton: the `---` block that opens each
    ```markdown fence."""
    return re.findall(r"```markdown\n---\n(.*?)\n---", template_text, re.DOTALL)


def skill_block(skill_text: str) -> str:
    match = re.search(r"```yaml\n---\n(.*?)\n---", skill_text, re.DOTALL)
    return match.group(1) if match else ""


def lib_fields(lib_text: str) -> list[str]:
    match = re.search(r"^FIELDS = \((.*?)\)", lib_text, re.MULTILINE)
    return re.findall(r'"([a-z][a-z0-9-]*)"', match.group(1)) if match else []


def reconcile_fields(reconcile_text: str) -> list[str]:
    match = re.search(r"FRONTMATTER_SCALAR = re\.compile\(\s*r'\^\(([^)]*)\)", reconcile_text)
    return match.group(1).split("|") if match else []


def derive_fields(output: str) -> set[str]:
    """Field names derive-log-facts.py prints under `Frontmatter fields`, plus
    carried-from, which the wrap copies from the `carry-forward:` line."""
    names: set[str] = set()
    lines = output.splitlines()
    if "Frontmatter fields" in lines:
        for line in lines[lines.index("Frontmatter fields") + 1:]:
            if not line.strip():
                break
            match = re.match(r"^  ([a-z][a-z0-9-]*)[: (]", line)
            if match:
                names.add(match.group(1))
    if any(line.startswith("  carry-forward:") for line in lines):
        names.add("carried-from")
    return names - NOT_A_FIELD


def contract_problems(schema_text: str, tier1_code: list[str], derived: set[str], skill_text: str,
                      template_text: str, lib_text: str, reconcile_text: str) -> list[str]:
    rows = schema_rows(schema_text)
    fields = set(rows)
    tier1 = {f for f, r in rows.items() if r["tier"] == 1}
    problems = []
    if tier1 != set(tier1_code):
        problems.append(f"schema Tier 1 {sorted(tier1)} differs from check-log.py's {sorted(tier1_code)}")
    for name in sorted(derived - fields):
        problems.append(f"derive-log-facts.py prints '{name}', which the schema does not list")
    for name, row in sorted(rows.items()):
        if "derive-log-facts.py" in row["derive"] and name not in derived:
            problems.append(f"the schema says derive-log-facts.py produces '{name}', but its output has no such line")
        if name in derived and SHELL_IN_CELL.search(row["derive"]):
            problems.append(f"the schema restates how '{name}' is derived; that is the script's job")
    blocks = [("wrap SKILL.md's Frontmatter block", skill_block(skill_text))]
    blocks += [(f"template frontmatter block {i + 1}", b) for i, b in enumerate(template_blocks(template_text))]
    if len(blocks) != 4:
        problems.append(f"expected SKILL.md's block and three template blocks, found {len(blocks)} blocks")
    for label, block in blocks:
        keys = set(block_keys(block))
        for name in sorted(tier1 - keys):
            problems.append(f"{label} lacks Tier 1 field '{name}'")
        for name in sorted(keys - fields):
            problems.append(f"{label} carries '{name}', which the schema does not list")
    for label, read in (("lib/session-logs.py", lib_fields(lib_text)), ("reconcile.py", reconcile_fields(reconcile_text))):
        if not read:
            problems.append(f"could not find the fields {label} reads")
        for name in sorted(set(read) - fields):
            problems.append(f"{label} reads '{name}', which the schema does not list")
    return problems


def derive_output(root: Path) -> str:
    """derive-log-facts.py's text output on a one-commit fixture repository,
    with an empty transcript directory so no real session is read."""
    repo = root / "contract-repo"
    repo.mkdir()
    env = os.environ.copy()
    env.update({"GIT_AUTHOR_NAME": "T", "GIT_AUTHOR_EMAIL": "t@example.invalid",
                "GIT_COMMITTER_NAME": "T", "GIT_COMMITTER_EMAIL": "t@example.invalid"})
    for args in (["init", "-q", "-b", "main"], ["add", "-A"], ["commit", "-q", "-m", "init"]):
        if args[0] == "add":
            write(repo / "README.md", "fixture\n")
        subprocess.run(["git", *args], cwd=repo, env=env, capture_output=True, check=True)
    transcripts = root / "contract-transcripts"
    transcripts.mkdir()
    proc = subprocess.run(
        [sys.executable, str(DERIVE), str(repo), "--session-id", "contract-test",
         "--transcript-dir", str(transcripts)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60, env=env,
    )
    return proc.stdout


def contract_cases(root: Path, mod) -> None:
    texts = {
        "schema_text": SCHEMA.read_text(encoding="utf-8"),
        "skill_text": SKILL_MD.read_text(encoding="utf-8"),
        "template_text": TEMPLATE.read_text(encoding="utf-8"),
        "lib_text": LIB_SESSION_LOGS.read_text(encoding="utf-8"),
        "reconcile_text": RECONCILE.read_text(encoding="utf-8"),
    }
    tier1_code = list(mod.TIER1_REQUIRE_NONEMPTY) + list(mod.TIER1_REQUIRE_PRESENT_ONLY)
    derived = derive_fields(derive_output(root))
    check("D-10 contract: derive-log-facts.py's output was read", {"machine", "repo", "branch"} <= derived,
          f"read {sorted(derived)}")
    problems = contract_problems(tier1_code=tier1_code, derived=derived, **texts)
    check("D-10 contract: every copy of the field list agrees with the schema", not problems,
          "; ".join(problems))

    # Canaries: each mutation breaks one rule, and must be reported.
    schema = texts["schema_text"]
    mutants = [
        ("a Tier 1 row dropped from the schema",
         dict(texts, schema_text=re.sub(r"^\| `latest-tag` \|.*\n", "", schema, flags=re.MULTILINE)), None),
        ("a shell command restated in a derived field's cell",
         dict(texts, schema_text=re.sub(r"^(\| `machine` \| [^|]+\| )[^|]+\|",
                                        r"\1`hostname` |", schema, flags=re.MULTILINE)), None),
        ("a Tier 1 field removed from a template block",
         dict(texts, template_text=texts["template_text"].replace("latest-tag:", "latest-tagg:", 1)), None),
        ("a Tier 1 field removed from wrap SKILL.md's block",
         dict(texts, skill_text=texts["skill_text"].replace("\nmachine:", "\nmachinery:", 1)), None),
        ("a field the schema does not list, read by lib/session-logs.py",
         dict(texts, lib_text=texts["lib_text"].replace('"carried-from")', '"carried-from", "mystery")', 1)), None),
        ("a field the schema does not list, read by reconcile.py",
         dict(texts, reconcile_text=texts["reconcile_text"].replace("commit-range)", "commit-range|mystery)", 1)), None),
        ("a field derive-log-facts.py prints that the schema does not list",
         texts, derived | {"mystery"}),
    ]
    for label, mutated, mutated_derived in mutants:
        found = contract_problems(tier1_code=tier1_code, derived=mutated_derived or derived, **mutated)
        new = [p for p in found if p not in problems]
        check(f"D-10 contract canary: {label} is reported", bool(new), "no new problem reported")


OUTCOME_LOG = "2026-11-13_01-43_claude_v0140-shipped-release-on-merge-brief.md"


def outcome_cases(root: Path, mod) -> None:
    """C-04 (consumption disposition): resumed-from and resumed-from-outcome
    are written together or not at all, and the outcome is one of three."""
    cases = [
        ("resumed-from with outcome fulfilled", {"resumed-from": OUTCOME_LOG, "resumed-from-outcome": "fulfilled"}, "clean"),
        ("resumed-from with outcome ignored", {"resumed-from": OUTCOME_LOG, "resumed-from-outcome": "ignored"}, "clean"),
        ("resumed-from without an outcome", {"resumed-from": OUTCOME_LOG}, "findings"),
        ("an outcome without resumed-from", {"resumed-from-outcome": "superseded"}, "findings"),
        ("an outcome outside the three values", {"resumed-from": OUTCOME_LOG, "resumed-from-outcome": "partial"}, "findings"),
        ("an empty outcome", {"resumed-from": OUTCOME_LOG, "resumed-from-outcome": ""}, "findings"),
        ("neither field", {}, "clean"),
    ]
    for i, (label, fields, want) in enumerate(cases):
        repo = root / f"outcome-{i}"
        repo.mkdir()
        log = write(repo / "log.md", build_log(make_frontmatter(fields), DECISIONS_TWO, WAITING_OK,
                                               LEDGER_OK, WYMNR_OK))
        data = json.loads(run_check(log, repo, mode="deep").stdout)
        got = data["checks"].get("session-fields", {}).get("state")
        check(f"C-04: {label} is {want}", got == want, str(data["checks"].get("session-fields")))


def main() -> int:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        root = Path(tmp)

        # ------------------------------------------------------------------
        # 1. A fully clean deep log exits 0 and every check reports clean.
        # ------------------------------------------------------------------
        repo1 = root / "repo1"
        repo1.mkdir()
        log1 = write(repo1 / "log.md", clean_deep_log())
        proc = run_check(log1, repo1, mode="deep")
        check("clean deep log exits 0", proc.returncode == 0, proc.stdout + proc.stderr)
        data = json.loads(proc.stdout)
        check("clean deep log: overall is clean", data["overall"] == "clean", str(data))
        check(
            "clean deep log: every check reports clean",
            all(r["state"] == "clean" for r in data["checks"].values()),
            str(data["checks"]),
        )

        # ------------------------------------------------------------------
        # 2. A long dash in a log is not a finding, and no dash check runs
        #    (H-05, retire dash enforcement).
        # ------------------------------------------------------------------
        repo2 = root / "repo2"
        repo2.mkdir()
        dashed_decisions = DECISIONS_TWO.replace(
            "Reasoning for the first decision.",
            f"Reasoning {EM_DASH} with a dash right here.",
        )
        log2 = write(repo2 / "log.md", build_log(make_frontmatter(), dashed_decisions, WAITING_OK, LEDGER_OK, WYMNR_OK))
        proc = run_check(log2, repo2, mode="deep")
        data = json.loads(proc.stdout)
        check("a log with an em-dash is clean", proc.returncode == 0 and data["overall"] == "clean", proc.stdout)
        check("no dashes check is reported", "dashes" not in data["checks"], str(sorted(data["checks"])))

        # ------------------------------------------------------------------
        # 3. A missing path citation is caught by the path-citation pass-through.
        # ------------------------------------------------------------------
        repo3 = root / "repo3"
        repo3.mkdir()
        missing_path_decisions = DECISIONS_TWO.replace(
            "Reasoning for the first decision.",
            "Reasoning, see `missing/nope.md` for the source.",
        )
        log3 = write(repo3 / "log.md", build_log(make_frontmatter(), missing_path_decisions, WAITING_OK, LEDGER_OK, WYMNR_OK))
        proc = run_check(log3, repo3, mode="deep")
        data = json.loads(proc.stdout)
        check("missing path citation exits 1", proc.returncode == 1, proc.stdout)
        check(
            "missing path citation: path-citations check reports findings",
            data["checks"]["path-citations"]["state"] == "findings",
            str(data["checks"]["path-citations"]),
        )

        # ------------------------------------------------------------------
        # 4. decisions-count mismatch (frontmatter says 3, body has 2).
        # ------------------------------------------------------------------
        repo4 = root / "repo4"
        repo4.mkdir()
        log4 = write(
            repo4 / "log.md",
            build_log(make_frontmatter({"decisions-count": "3"}), DECISIONS_TWO, WAITING_OK, LEDGER_OK, WYMNR_OK),
        )
        proc = run_check(log4, repo4, mode="deep")
        data = json.loads(proc.stdout)
        check("decisions-count mismatch exits 1", proc.returncode == 1, proc.stdout)
        check(
            "decisions-count mismatch reported",
            data["checks"]["decisions-count"]["state"] == "findings"
            and "3" in data["checks"]["decisions-count"]["detail"][0]
            and "2" in data["checks"]["decisions-count"]["detail"][0],
            str(data["checks"]["decisions-count"]),
        )

        # ------------------------------------------------------------------
        # 5. decisions-count missing entirely in deep mode is a finding.
        # ------------------------------------------------------------------
        repo5 = root / "repo5"
        repo5.mkdir()
        log5 = write(
            repo5 / "log.md",
            build_log(make_frontmatter(omit=["decisions-count"]), DECISIONS_TWO, WAITING_OK, LEDGER_OK, WYMNR_OK),
        )
        proc = run_check(log5, repo5, mode="deep")
        data = json.loads(proc.stdout)
        check(
            "missing decisions-count in deep mode is a finding",
            data["checks"]["decisions-count"]["state"] == "findings",
            str(data["checks"]["decisions-count"]),
        )

        # ------------------------------------------------------------------
        # 6. decisions-count is skipped, not failed, in quick mode.
        # ------------------------------------------------------------------
        repo6 = root / "repo6"
        repo6.mkdir()
        log6 = write(
            repo6 / "log.md",
            build_log(make_frontmatter(omit=["decisions-count"]), WAITING_OK),
        )
        proc = run_check(log6, repo6, mode="quick")
        data = json.loads(proc.stdout)
        check(
            "quick mode skips decisions-count rather than flagging it",
            data["checks"]["decisions-count"]["state"] == "skipped",
            str(data["checks"]["decisions-count"]),
        )
        check("quick mode: no ledger/WYMNR keys at all", "uncertainty-ledger" not in data["checks"] and "what-you-may-not-realize" not in data["checks"])
        check("quick mode, otherwise clean, exits 0", proc.returncode == 0, proc.stdout)

        # ------------------------------------------------------------------
        # 7. summary over 120 characters is a finding.
        # ------------------------------------------------------------------
        repo7 = root / "repo7"
        repo7.mkdir()
        long_summary = '"' + ("x" * 130) + '"'
        log7 = write(
            repo7 / "log.md",
            build_log(make_frontmatter({"summary": long_summary}), DECISIONS_TWO, WAITING_OK, LEDGER_OK, WYMNR_OK),
        )
        proc = run_check(log7, repo7, mode="deep")
        data = json.loads(proc.stdout)
        check(
            "summary over 120 chars is a finding",
            data["checks"]["summary-length"]["state"] == "findings",
            str(data["checks"]["summary-length"]),
        )

        # ------------------------------------------------------------------
        # 8. summary missing is a finding (and also a Tier 1 finding).
        # ------------------------------------------------------------------
        repo8 = root / "repo8"
        repo8.mkdir()
        log8 = write(
            repo8 / "log.md",
            build_log(make_frontmatter(omit=["summary"]), DECISIONS_TWO, WAITING_OK, LEDGER_OK, WYMNR_OK),
        )
        proc = run_check(log8, repo8, mode="deep")
        data = json.loads(proc.stdout)
        check("missing summary: summary-length is a finding", data["checks"]["summary-length"]["state"] == "findings")
        check("missing summary: tier1-frontmatter is also a finding", data["checks"]["tier1-frontmatter"]["state"] == "findings")

        # ------------------------------------------------------------------
        # 9. Tier 1 non-empty field missing ('machine').
        # ------------------------------------------------------------------
        repo9 = root / "repo9"
        repo9.mkdir()
        log9 = write(
            repo9 / "log.md",
            build_log(make_frontmatter(omit=["machine"]), DECISIONS_TWO, WAITING_OK, LEDGER_OK, WYMNR_OK),
        )
        proc = run_check(log9, repo9, mode="deep")
        data = json.loads(proc.stdout)
        check(
            "missing 'machine' is a Tier 1 finding naming the field",
            data["checks"]["tier1-frontmatter"]["state"] == "findings"
            and any("machine" in d for d in data["checks"]["tier1-frontmatter"]["detail"]),
            str(data["checks"]["tier1-frontmatter"]),
        )

        # ------------------------------------------------------------------
        # 10. Tier 1 present-only field missing ('latest-tag', the W-02 addition).
        # ------------------------------------------------------------------
        repo10 = root / "repo10"
        repo10.mkdir()
        log10 = write(
            repo10 / "log.md",
            build_log(make_frontmatter(omit=["latest-tag"]), DECISIONS_TWO, WAITING_OK, LEDGER_OK, WYMNR_OK),
        )
        proc = run_check(log10, repo10, mode="deep")
        data = json.loads(proc.stdout)
        check(
            "missing 'latest-tag' is a Tier 1 finding naming the field",
            data["checks"]["tier1-frontmatter"]["state"] == "findings"
            and any("latest-tag" in d for d in data["checks"]["tier1-frontmatter"]["detail"]),
            str(data["checks"]["tier1-frontmatter"]),
        )

        # ------------------------------------------------------------------
        # 11. Waiting on You section missing entirely.
        # ------------------------------------------------------------------
        repo11 = root / "repo11"
        repo11.mkdir()
        log11 = write(
            repo11 / "log.md",
            build_log(make_frontmatter(), DECISIONS_TWO, LEDGER_OK, WYMNR_OK),
        )
        proc = run_check(log11, repo11, mode="deep")
        data = json.loads(proc.stdout)
        check("missing Waiting on You section is a finding", data["checks"]["waiting-on-you"]["state"] == "findings")

        # ------------------------------------------------------------------
        # 12. Waiting on You item missing the (blocked since ...) marker.
        # ------------------------------------------------------------------
        repo12 = root / "repo12"
        repo12.mkdir()
        undated_waiting = "## Waiting on You\n\n- **Item one.** No date marker here.\n\n"
        log12 = write(
            repo12 / "log.md",
            build_log(make_frontmatter(), DECISIONS_TWO, undated_waiting, LEDGER_OK, WYMNR_OK),
        )
        proc = run_check(log12, repo12, mode="deep")
        data = json.loads(proc.stdout)
        check(
            "undated Waiting on You item is a finding",
            data["checks"]["waiting-on-you"]["state"] == "findings"
            and any("blocked since" in d for d in data["checks"]["waiting-on-you"]["detail"]),
            str(data["checks"]["waiting-on-you"]),
        )

        # ------------------------------------------------------------------
        # 13. Waiting on You item begins with 'Optional', plain and bold.
        # ------------------------------------------------------------------
        repo13 = root / "repo13"
        repo13.mkdir()
        optional_waiting = (
            "## Waiting on You\n\n"
            "- Optional: a plain-text optional item (blocked since 2026-10-01).\n"
            "- **Optional:** a bold optional item (blocked since 2026-10-01).\n\n"
        )
        log13 = write(
            repo13 / "log.md",
            build_log(make_frontmatter(), DECISIONS_TWO, optional_waiting, LEDGER_OK, WYMNR_OK),
        )
        proc = run_check(log13, repo13, mode="deep")
        data = json.loads(proc.stdout)
        optional_findings = [d for d in data["checks"]["waiting-on-you"]["detail"] if "Optional" in d]
        check(
            "both plain and bold 'Optional' items are flagged",
            data["checks"]["waiting-on-you"]["state"] == "findings" and len(optional_findings) == 2,
            str(data["checks"]["waiting-on-you"]),
        )

        # ------------------------------------------------------------------
        # 14. Waiting on You with explicit 'Nothing pending.' is clean.
        # ------------------------------------------------------------------
        repo14 = root / "repo14"
        repo14.mkdir()
        log14 = write(
            repo14 / "log.md",
            build_log(make_frontmatter(), DECISIONS_TWO, WAITING_NOTHING_PENDING, LEDGER_OK, WYMNR_OK),
        )
        proc = run_check(log14, repo14, mode="deep")
        data = json.loads(proc.stdout)
        check("'Nothing pending.' is clean", data["checks"]["waiting-on-you"]["state"] == "clean", str(data["checks"]["waiting-on-you"]))

        # ------------------------------------------------------------------
        # 14b. An indented sub-bullet under a dated top-level item is not its
        # own item (found on the real 2026-10-07 log; see derive-log-facts.py's
        # extract_waiting_on_you()). A dated top-level item carrying indented
        # sub-bullets must stay clean, not generate one undated finding per
        # sub-bullet.
        # ------------------------------------------------------------------
        repo14b = root / "repo14b"
        repo14b.mkdir()
        waiting_with_subbullets = (
            "## Waiting on You\n\n"
            "- **Approve the thing** (blocked since 2026-10-07). It would:\n"
            "  - unify the criteria in one place;\n"
            "  - write the follow-up doc.\n\n"
        )
        log14b = write(
            repo14b / "log.md",
            build_log(make_frontmatter(), DECISIONS_TWO, waiting_with_subbullets, LEDGER_OK, WYMNR_OK),
        )
        proc = run_check(log14b, repo14b, mode="deep")
        data = json.loads(proc.stdout)
        check(
            "indented sub-bullets under a dated top-level item are not flagged as undated items",
            data["checks"]["waiting-on-you"]["state"] == "clean",
            str(data["checks"]["waiting-on-you"]),
        )

        # ------------------------------------------------------------------
        # 15/16. Deep mode: Uncertainty Ledger missing, then present-but-empty.
        # ------------------------------------------------------------------
        repo15 = root / "repo15"
        repo15.mkdir()
        log15 = write(
            repo15 / "log.md",
            build_log(make_frontmatter(), DECISIONS_TWO, WAITING_OK, WYMNR_OK),
        )
        proc = run_check(log15, repo15, mode="deep")
        data = json.loads(proc.stdout)
        check("missing Uncertainty Ledger is a finding", data["checks"]["uncertainty-ledger"]["state"] == "findings")

        repo16 = root / "repo16"
        repo16.mkdir()
        empty_ledger = "## Uncertainty Ledger\n\n## What You May Not Realize\n\n"
        log16 = write(
            repo16 / "log.md",
            build_log(make_frontmatter(), DECISIONS_TWO, WAITING_OK, empty_ledger),
        )
        proc = run_check(log16, repo16, mode="deep")
        data = json.loads(proc.stdout)
        check("empty Uncertainty Ledger is a finding", data["checks"]["uncertainty-ledger"]["state"] == "findings")
        check("empty What You May Not Realize is also a finding", data["checks"]["what-you-may-not-realize"]["state"] == "findings")

        # ------------------------------------------------------------------
        # 17. Deep mode: both deep sections present with their empty markers is clean.
        # ------------------------------------------------------------------
        repo17 = root / "repo17"
        repo17.mkdir()
        markers = "## Uncertainty Ledger\n\nNothing material.\n\n## What You May Not Realize\n\nNothing surfaced.\n\n"
        log17 = write(
            repo17 / "log.md",
            build_log(make_frontmatter(), DECISIONS_TWO, WAITING_OK, markers),
        )
        proc = run_check(log17, repo17, mode="deep")
        data = json.loads(proc.stdout)
        check("'Nothing material.' satisfies the ledger check", data["checks"]["uncertainty-ledger"]["state"] == "clean")
        check("'Nothing surfaced.' satisfies the WYMNR check", data["checks"]["what-you-may-not-realize"]["state"] == "clean")
        check("fully populated deep log exits 0", proc.returncode == 0, proc.stdout)

        # ------------------------------------------------------------------
        # 18. final mode never evaluates the two deep-only sections.
        # ------------------------------------------------------------------
        repo18 = root / "repo18"
        repo18.mkdir()
        log18 = write(
            repo18 / "log.md",
            build_log(make_frontmatter(), DECISIONS_TWO, WAITING_OK),
        )
        proc = run_check(log18, repo18, mode="final")
        data = json.loads(proc.stdout)
        check(
            "final mode has no uncertainty-ledger or what-you-may-not-realize keys",
            "uncertainty-ledger" not in data["checks"] and "what-you-may-not-realize" not in data["checks"],
            str(data["checks"]),
        )
        check("final mode, otherwise clean, exits 0", proc.returncode == 0, proc.stdout)

        # ------------------------------------------------------------------
        # 19. A nonexistent log path is BROKEN, not a finding.
        # ------------------------------------------------------------------
        repo19 = root / "repo19"
        repo19.mkdir()
        proc = run_check(repo19 / "does-not-exist.md", repo19, mode="deep", json_out=False)
        check("nonexistent log path exits 2 (broken)", proc.returncode == 2, proc.stdout + proc.stderr)
        check("nonexistent log path reports BROKEN in stderr", "BROKEN" in proc.stderr, proc.stderr)

        # ------------------------------------------------------------------
        # 20. check-log.py copied alone, with no sibling scripts, is BROKEN.
        # ------------------------------------------------------------------
        isolated = root / "isolated-check-log"
        isolated.mkdir()
        shutil.copy2(SCRIPT, isolated / "check-log.py")
        repo20 = root / "repo20"
        repo20.mkdir()
        log20 = write(repo20 / "log.md", clean_deep_log())
        proc = subprocess.run(
            [sys.executable, str(isolated / "check-log.py"), str(log20), "--repo-root", str(repo20), "--json"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30,
        )
        check("check-log.py with no siblings exits 2 (broken)", proc.returncode == 2, proc.stdout + proc.stderr)

        # ------------------------------------------------------------------
        # 21. A broken sibling detector makes the whole result broken, and the
        #     other checks still run rather than being short-circuited.
        # ------------------------------------------------------------------
        # The scratch copy mirrors the plugin's layout, because derive-log-facts.py
        # loads the shared session-log rules from <plugin>/lib/ (W-07).
        scratch_plugin = root / "scratch-plugin"
        scratch = scratch_plugin / "skills" / "plab-wrap-session" / "scripts"
        scratch.mkdir(parents=True)
        for name in ("check-log.py", "path-citation-check.py", "derive-log-facts.py"):
            shutil.copy2(SCRIPT_DIR / name, scratch / name)
        (scratch_plugin / "lib").mkdir()
        shutil.copy2(SCRIPT_DIR.parents[2] / "lib" / "session-logs.py", scratch_plugin / "lib" / "session-logs.py")
        (scratch / "path-citation-check.py").write_text(
            "import sys\nprint('BROKEN: stub detector', file=sys.stderr)\nsys.exit(2)\n",
            encoding="utf-8",
        )
        repo21 = root / "repo21"
        repo21.mkdir()
        log21 = write(repo21 / "log.md", clean_deep_log())
        proc = subprocess.run(
            [sys.executable, str(scratch / "check-log.py"), str(log21), "--repo-root", str(repo21), "--json"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30,
        )
        check("a broken sibling detector exits 2 overall", proc.returncode == 2, proc.stdout + proc.stderr)
        data = json.loads(proc.stdout)
        check("the broken detector's own check is reported broken", data["checks"]["path-citations"]["state"] == "broken", str(data["checks"]["path-citations"]))
        check(
            "other checks still ran rather than being short-circuited",
            data["checks"]["tier1-frontmatter"]["state"] == "clean"
            and data["checks"]["decisions-count"]["state"] == "clean"
            and data["checks"]["waiting-on-you"]["state"] == "clean",
            str(data["checks"]),
        )

        # ------------------------------------------------------------------
        # 22. Encoding robustness, write side: an undated Waiting on You item
        #     containing a non-ASCII character is echoed verbatim in its
        #     finding line. The TEXT output path (render_text's print() calls,
        #     not --json: json.dumps() defaults to ensure_ascii=True, which
        #     already escapes the character to a plain-ASCII "❌" and
        #     never exercises this bug) must not crash writing that line to a
        #     pipe whose encoding cannot represent the character. -X utf8=0,
        #     PYTHONUTF8=0 and LC_ALL=C force Python out of UTF-8 mode so the
        #     test does not depend on ambient locale state.
        # ------------------------------------------------------------------
        repo22 = root / "repo22"
        repo22.mkdir()
        undated_nonascii_waiting = f"## Waiting on You\n\n- **Approve the thing {CROSS}.** No date marker here, on purpose.\n\n"
        log22 = write(
            repo22 / "log.md",
            build_log(make_frontmatter(), DECISIONS_TWO, undated_nonascii_waiting, LEDGER_OK, WYMNR_OK),
        )
        enc_env = os.environ.copy()
        enc_env["PYTHONUTF8"] = "0"
        enc_env["LC_ALL"] = "C"
        proc = subprocess.run(
            [sys.executable, "-X", "utf8=0", str(SCRIPT), str(log22), "--repo-root", str(repo22), "--mode", "deep"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", env=enc_env, timeout=30,
        )
        check(
            "a non-ASCII character in a flagged Waiting on You item does not crash on write",
            proc.returncode == 1,
            proc.stdout[-300:] + "\n" + proc.stderr[-1200:],
        )
        if proc.returncode == 1:
            check(
                "the finding still names the undated item, cross mark included",
                CROSS in proc.stdout,
                proc.stdout,
            )

        session_field_cases(root)

    failed = [name for name, ok, _ in results if not ok]
    print()
    print(f"{len(results) - len(failed)}/{len(results)} checks passed.")
    if failed:
        print("FAILED: " + ", ".join(failed))
        return 1
    print("ALL PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
