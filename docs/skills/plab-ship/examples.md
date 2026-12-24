# plab-ship examples

The first section shows the record that a finished run leaves. The rest is real output, from 2026-12-16, from the three scripts that `/plab-ship` runs. The skill itself is not run here, because a run merges branches and can publish a version. Every command below runs on a copy of the small sample project [Tally](../../tutorials/examples/tally/README.md), which counts the words in a folder of text files, or on the sample record that ships with the skill. The output is real and is added by a script. The commands are in order, so each section builds on the one before it. To use the skill, start with [the guide](README.md). For every option, see the [reference](reference.md).

## What a finished run looks like

<!-- outcome: ok -->

A run ends by writing a record to `_local/_shipped/`. This is the middle of the committed sample record in `skills/plab-ship/examples/sample-run/`, which is an invented run. Nothing here was produced by a live run, because a live run merges.

````markdown
## In Plain English

**End-user value:** You can now turn on the example behaviour with one option instead of editing a settings file by hand, and the guide explains what it does and what it defaults to. It is live in the new release. The half-finished export is not included, so exports work as they did before.

**Technical value:** The new option is covered by the existing test suite and described in the design notes, so a later change that breaks it fails a test rather than reaching a user. Every merge has a recorded way back, and a check confirmed that the documents named in this record really changed.

## Merged

| Branch | PR | Commit | Undo point | Merge check |
|---|---|---|---|---|
| `feat/example-flag` | #71 (add the example flag) | 0123abc | pre-merge/2026-11-05-feat-example-flag | VERDICT: merge, 7 checks passed |

## Left Open

- `feat/half-done` (PR #72, a draft of the export): CI failed on its build check, so it stayed open. Next action: fix the failing build.

## Needs Your Decision

- D1 (export file format), home `docs/internal/spec.md`: the export branch cannot finish until you choose a format.
````

Read the plain-English section first: it says what the work gave people, with no file names. Then read Merged, where each row has an undo point, and Left Open, which says what did not merge and why. The Documents section that follows holds a twelve-row table for each merged branch. The scripts below are the parts of a run that you can try yourself.

## How to read a screen that finds nothing

<!-- outcome: ok -->

Make a copy of Tally as a Git repository, and put one documentation change on a branch:

<!-- expect: no output -->
```bash
cp -r docs/tutorials/examples/tally demo
```
<!-- ran: exit 0, matched -->

<!-- expect: no output -->
```bash
git -C demo init -q -b main
```
<!-- ran: exit 0, matched -->

<!-- expect: no output -->
```bash
git -C demo config core.autocrlf false
```
<!-- ran: exit 0, matched -->

<!-- expect: no output -->
```bash
git -C demo add -A && git -C demo commit -q -m "Start from the sample"
```
<!-- ran: exit 0, matched -->

<!-- expect: no output -->
```bash
git -C demo switch -q -c feat/docs-note
```
<!-- ran: exit 0, matched -->

<!-- expect: no output -->
```bash
echo "Tally skips the words in ignore.txt." >> demo/README.md
```
<!-- ran: exit 0, matched -->

<!-- expect: no output -->
```bash
git -C demo commit -q -am "docs: describe the ignore list"
```
<!-- ran: exit 0, matched -->

The skill runs the screen on each branch before it merges. The range says which commits to read: everything on the branch that is not on `main`.

<!-- expect: CLEAN -->
```bash
python skills/plab-ship/scripts/screen-branch.py --repo demo --range main..feat/docs-note
```

```text
CLEAN: nothing under _local/ and no known credential shape in main..feat/docs-note. This is a pattern screen, not proof that no secret exists.
```
<!-- ran: exit 0, matched -->

Read the last sentence of the line. A clean screen means that no known credential shape and no tracked `_local/` file turned up. It does not mean the branch holds no secret.

## How to read a screen that finds something

<!-- outcome: refused -->

Now put three mistakes on a second branch. The first is a file under `_local/`, which is meant to stay on your computer. The second is a file named `.env`. The third is a line that assigns a token. The token is a made-up string, built here so that it matches no real service.

<!-- expect: no output -->
```bash
git -C demo switch -q -c feat/settings
```
<!-- ran: exit 0, matched -->

<!-- expect: no output -->
```bash
mkdir -p demo/_local && echo "private notes" > demo/_local/notes.md
```
<!-- ran: exit 0, matched -->

<!-- expect: no output -->
```bash
echo "FAKE=1" > demo/.env
```
<!-- ran: exit 0, matched -->

<!-- expect: no output -->
```bash
printf 'token = "%s"\n' "fake-not-a-real-token-0123456789" > demo/settings.py
```
<!-- ran: exit 0, matched -->

<!-- expect: no output -->
```bash
git -C demo add -A && git -C demo commit -q -m "Add settings"
```
<!-- ran: exit 0, matched -->

The screen finds all three. The `|| echo` part prints the exit code, which a shell otherwise hides:

<!-- expect: FINDINGS: 3 -->
```bash
python skills/plab-ship/scripts/screen-branch.py --repo demo --range main..feat/settings || echo "exit $?"
```

```text
tracked-local: _local/notes.md is tracked under _local/
sensitive-name: .env has a name that usually holds a credential
credential-pattern: settings.py matched assigned-secret on 1 added line(s)
FINDINGS: 3 in main..feat/settings. Do not merge; report these to the maintainer.
exit 1
```
<!-- ran: exit 0, matched -->

Notice that each line names a file and a rule, and that none of them shows what the file holds. A log of this output cannot leak the value it found. Exit 1 tells the skill to leave the branch open and to put these three lines in its report. You decide what to do next: remove the mistake and commit again, or merge the branch yourself if a match is a false alarm.

## How to read a screen that could not run

<!-- outcome: failed -->

A range that is not written as `<base>..<head>` cannot be read:

<!-- expect: BROKEN -->
```bash
python skills/plab-ship/scripts/screen-branch.py --repo demo --range feat/settings || echo "exit $?"
```

```text
BROKEN: the range must read <base>..<head>: feat/settings
exit 2
```
<!-- ran: exit 0, matched -->

Exit 2 is not a clean result. The skill treats it like a finding, so the branch stays open. Give the range with the two dots, such as `main..feat/settings`.

## How to read the facts that a run starts from

<!-- outcome: ok -->

Step 1 of a run gathers the facts about the repository in one call, and writes them to a file. The skill writes the file to a temporary folder. Here it goes into the sample repository, to keep the page short. The command starts in the repository's own folder and names the script by the folder it came from:

<!-- expect: facts: demo on feat/settings -->
```bash
(cd demo && python "$OLDPWD/skills/plab-ship/scripts/derive-ship-facts.py" --repo . --no-fetch --out facts.json)
```

```text
facts: demo on feat/settings, latest version tag None, 0 open pull request(s), 2 gap(s); wrote facts.json
```
<!-- ran: exit 0, matched -->

The single summary line says that the facts were gathered, and that two things could not be read. Tally has no `origin` remote, so there was nothing to compare with, and it has no GitHub remote, so the skill cannot read pull requests. Each of those is a named gap, and the skill lists every gap under Unverified in its record. One of the facts matters to the screen, the list of tracked files under `_local/`:

<!-- expect: _local/notes.md -->
```bash
grep -A2 '"tracked_local_files"' demo/facts.json
```

```text
  "tracked_local_files": [
    "_local/notes.md"
  ],
```
<!-- ran: exit 0, matched -->

The facts also hold the repository's documentation map, which says which files are documents for which reader. Tally has no map file of its own, so the skill detected one and proposes it in the record:

<!-- expect: "source": "detected" -->
```bash
grep '"source": "detected"' demo/facts.json
```

```text
    "source": "detected",
```
<!-- ran: exit 0, matched -->

## How to read a facts run that stopped

<!-- outcome: failed -->

Name a folder that does not exist, and the script stops:

<!-- expect: no such folder -->
```bash
python skills/plab-ship/scripts/derive-ship-facts.py --repo no-such-folder --no-fetch --out facts.json || echo "exit $?"
```

```text
BROKEN: no such folder: no-such-folder
exit 2
```
<!-- ran: exit 0, matched -->

Exit 2 means that no facts were gathered. The skill reports the cause and stops, and it never goes on with facts it does not have.

## How to check a record that is not in the right folder

<!-- outcome: failed -->

The sample record can be checked directly, but it fails rule R1, because it does not sit in a `_local/_shipped/` folder:

<!-- expect: R1 -->
```bash
python skills/plab-ship/scripts/ship-check.py skills/plab-ship/examples/sample-run/2026-11-05_example-flag-shipped.md || echo "exit $?"
```

```text
self-test: PASS (the sample is clean and each of 11 rules failed its own mutation)
R1: the file is not in a `_local/_shipped/` folder: <repository>/skills/plab-ship/examples/sample-run/2026-11-05_example-flag-shipped.md
FINDINGS: 1 rule failure(s) in skills/plab-ship/examples/sample-run/2026-11-05_example-flag-shipped.md
exit 1
```
<!-- ran: exit 0, matched -->

Exit 1 means that the checker proved its rules and that your record broke one. The line names the rule, so the [reference](reference.md#the-rules-of-ship-checkpy) tells you what it wants. To see a clean check, put the record where a run puts it:

<!-- expect: no output -->
```bash
mkdir -p demo/_local/_shipped && cp skills/plab-ship/examples/sample-run/2026-11-05_example-flag-shipped.md demo/_local/_shipped/
```
<!-- ran: exit 0, matched -->

<!-- expect: CLEAN -->
```bash
python skills/plab-ship/scripts/ship-check.py demo/_local/_shipped/2026-11-05_example-flag-shipped.md
```

```text
self-test: PASS (the sample is clean and each of 11 rules failed its own mutation)
CLEAN: canary proved, demo/_local/_shipped/2026-11-05_example-flag-shipped.md satisfies every rule (R8 to R10 skipped: no --repo given).
```
<!-- ran: exit 0, matched -->

The line ends with "R8 to R10 skipped". Without `--repo`, the checker cannot compare the record with the real commits, and it says so. The skill always passes `--repo`.

## How to read a record that broke a rule

<!-- outcome: failed -->

Take away one line that a record must hold, the `**Cold reader:**` line of the branch's documents block, and check again:

<!-- expect: no output -->
```bash
sed -i 's/^[*][*]Cold reader:.*$//' demo/_local/_shipped/2026-11-05_example-flag-shipped.md
```
<!-- ran: exit 0, matched -->

<!-- expect: R6 -->
```bash
python skills/plab-ship/scripts/ship-check.py demo/_local/_shipped/2026-11-05_example-flag-shipped.md || echo "exit $?"
```

```text
self-test: PASS (the sample is clean and each of 11 rules failed its own mutation)
R6: `feat/example-flag` has no `**Cold reader:**` line
FINDINGS: 1 rule failure(s) in demo/_local/_shipped/2026-11-05_example-flag-shipped.md
exit 1
```
<!-- ran: exit 0, matched -->

The failure names the rule, R6, and the branch it found the fault in. The skill fixes the record and runs the check again. A rule that fails on a record's content is for the skill to fix. A failure of the checker itself, which is exit 2, is not: the skill reports the record as unchecked.
