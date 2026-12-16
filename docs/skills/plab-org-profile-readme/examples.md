# plab-org-profile-readme examples

Runs with their real output. This skill reads a GitHub organization and opens a pull request, so no example here touches GitHub. Every run below is a script of the skill, run on the committed sample in [`skills/plab-org-profile-readme/examples/sample-run/`](../../../skills/plab-org-profile-readme/examples/sample-run/) or on a damaged copy of it, or on a small recorded response that the example writes first. The sample is an invented organization called `example-org`. Output comes from the run, and a `[...]` would mark a cut. To use the skill, start with [the guide](README.md). For every option, see the [reference](reference.md).

Each block was run in a throwaway copy of this repository. The slash command that starts the skill in Claude Code is not shown being run, because it would read a real organization.

## What the profile page looks like

<!-- outcome: ok -->

This is the first 38 lines of `skills/plab-org-profile-readme/examples/sample-run/README.md`, the committed sample page of the invented organization `example-org`. It is what a run writes to `profile/README.md` in the `.github` repository.

````markdown
<a id="readme-top"></a>

<div align="center">

# Example Org

**Small tools for people who live in their editors.**

</div>

Every project is built for daily use. Version badges update themselves, and everything else is written by hand.

**Status**

- 🟢 **Stable:** 1.0 or later
- 🟡 **Beta:** released, but not yet 1.0
- 🟠 **Pre-release:** no release yet, so you build from source

**Tags**

- 🚀 **Start here:** the best first project in its category

## At a glance

### Tools

- 🔧 **[alpha-tool](#-alpha-tool)** · 🟢 Stable · 🚀 Start here<br>A command-line tool that tidies project folders

- 🧰 **[beta-kit](#-beta-kit)** · 🟡 Beta<br>Building blocks for small editor plugins

### Utilities

- 📝 **[gamma-notes](#-gamma-notes)** · 🟠 Pre-release<br>Plain-text notes with dated headings

- 🔀 **[delta-fork](#-delta-fork)** · 🟢 Stable<br>A maintained fork of an upstream file picker

---

````

Read it from the top. The intro and the legends are shared text that the standard fixes. Under "At a glance", each project has a status label and a one-line description, grouped by category. Every project then has its own block further down, with badges, recent releases and a hand-written status line.

## How to check a page against its standard

<!-- outcome: ok -->

The sample page, its facts, its standard and a pull request body are in `examples/sample-run/`. This is the check that a run ends with. The `--instructions-given` flag says that the run carried an instruction, so the body must have a section for it.

<!-- expect: CLEAN: canary proved -->
```bash
cd skills/plab-org-profile-readme
python scripts/profile-check.py --page examples/sample-run/README.md --facts examples/sample-run/facts.json --standard examples/sample-run/standard.json --pr-body examples/sample-run/pr-body.md --instructions-given
```

```text
CLEAN: canary proved, examples\sample-run\README.md satisfies every rule that ran.
```
<!-- ran: exit 0, matched -->

Notice the words "canary proved". Before it looked at the page, the checker broke the sample once for each of its fourteen rules and confirmed that each rule failed. The `--self-test` flag runs only that proof:

<!-- expect: 14 rules -->
```bash
python scripts/profile-check.py --self-test
```

```text
CLEAN: canary proved, 14 rules (R1, R2, R3, R4, R5, R6, R7, R8, R9, R10, R11, R12, R13, R14) each fail their mutation of the committed sample.
```
<!-- ran: exit 0, matched -->

## How to read a check that has no standard

<!-- outcome: failed -->

An organization may have a page and no standard. The checker then runs without `--standard`. The same sample page now fails, because the standard is where the sample excludes a placeholder repository and includes a fork:

<!-- expect: FINDINGS: canary proved -->
```bash
python scripts/profile-check.py --page examples/sample-run/README.md --facts examples/sample-run/facts.json || echo "exit code: $?"
```

```text
FINDING R1: sandbox-placeholder is covered but has no entry on the page and is not excluded
FINDING R2: line 98 links to delta-fork, a fork the standard does not include
SKIPPED: R8, R9, R10, R11, R12, R13, because there is no standard. Run with --setup to establish one.
FINDINGS: canary proved, 2 finding(s) against examples\sample-run\README.md.
exit code: 1
```
<!-- ran: exit 0, matched -->

Notice three things. Exit 1 means findings, and each `FINDING` names its rule and a line. The `SKIPPED` line names the six standard rules that did not run, so a check with no standard is never mistaken for a full one. And the two findings are not mistakes on the page. They are what the skill would put to you as a question: ignore `sandbox-placeholder`, and include `delta-fork`. Run the skill with `--setup` to record your answers.

## How to read a stale release and a leaked private name

<!-- outcome: failed -->

A copy of the sample page was damaged twice. The line for release v1.2.0 of `alpha-tool` was deleted, so the page names an older release as its newest. A sentence was added that contains `secret-project`, a made-up name whose digest the sample facts hold as a private repository.

<!-- expect: FINDING R3 -->
```bash
cp -r examples/sample-run damaged
sed -i '/\[v1.2.0\](https/d' damaged/README.md
echo "See also secret-project." >> damaged/README.md
python scripts/profile-check.py --page damaged/README.md --facts damaged/facts.json --standard damaged/standard.json || echo "exit code: $?"
```

```text
FINDING R3: line 53 names v1.1.0 as the newest release of alpha-tool; the newest is v1.2.0 (skip it in the standard, with a reason, only if it changed nothing a user would notice)
FINDING R7: the page names a private repository at line 116 (name withheld)
FINDINGS: canary proved, 2 finding(s) against damaged\README.md.
exit code: 1
```
<!-- ran: exit 0, matched -->

Notice that the R7 line does not repeat the name. The checker knows only the digest of a private name, so it can say where the name is and cannot say what it is. Fix the page and run the checker again. For R3, the message says the one case in which you leave the page alone: add the release to the standard's `skip_releases`, with a reason, when it changed nothing a user would notice.

## How to write a first page from a standard

<!-- outcome: ok -->

When an organization has a standard and no page, the skill writes a scaffold. The scaffold fills everything the facts hold and marks every sentence a person should write.

<!-- expect: prose markers to replace -->
```bash
python scripts/scaffold-page.py --standard examples/sample-run/standard.json --facts examples/sample-run/facts.json --out scaffold.md
head -12 scaffold.md
```

```text
wrote scaffold.md with 17 prose markers to replace
# Example Org

<!-- describe: what Example Org makes, in one sentence -->

Every project is built for daily use. Version badges update themselves, and everything else is written by hand.

## At a glance

### Tools

- **[alpha-tool](#alpha-tool)** · 🟢 Stable<br><!-- describe: alpha-tool, one line -->
```
<!-- ran: exit 0, matched -->

```text
wrote scaffold.md with 17 prose markers to replace
# Example Org

<!-- describe: what Example Org makes, in one sentence -->

Every project is built for daily use. Version badges update themselves, and everything else is written by hand.

## How to read a refusal for a user account

<!-- outcome: refused -->

The facts script reads GitHub, so this run reads a recorded response instead. The example writes one file, in the layout the [reference](reference.md#scripts) describes, that says the owner is a user account. Nothing here reaches GitHub.

<!-- expect: is a user account -->
```bash
mkdir fixture
echo '{"login": "example-user", "type": "User"}' > fixture/users__example-user.json
python scripts/derive-profile-facts.py example-user --fixture fixture || echo "exit code: $?"
```

```text
BROKEN: plab-org-profile-readme covers organization profile pages; example-user is a user account
exit code: 2
```
<!-- ran: exit 0, matched -->

Exit 2 is a stop, never a clean result. The skill reports the cause and does nothing else. Give it an organization instead.

