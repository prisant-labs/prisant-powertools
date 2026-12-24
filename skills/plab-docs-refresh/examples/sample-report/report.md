# Documentation refresh: sample

## Answer

The skill count in the README was out of date and is corrected. One page promises a record of its changes and keeps none.

Checked 16 documents: 4 applied, 3 to ask about, 1 judged by a model, 1 declined, 3 unverified.

## Applied

Each of these is corrected, in the commit it names.

### A count that is out of date in `AGENTS.md`, line 3

- **Id:** `count-stale:AGENTS.md:3:16e018ec`
- **File:** `AGENTS.md`
- **Line:** 3
- **Claim:** `Two general-purpose agent skills for the sample repository.`
- **Evidence:** the text says Two and the repository has 3 skills
- **Proposed fix:** replace the line with `Three general-purpose agent skills for the sample repository.`
- **Commit:** `1f4829fb0`
- **Decided by:** the script, which computed the new text from the repository

### A path that does not exist in `README.md`, line 3

- **Id:** `path-missing:README.md:3:3b2226b2`
- **File:** `README.md`
- **Line:** 3
- **Claim:** ``The file `skills/plab-x/missing.md` holds the rules. The guide is `docs/guide.md`.``
- **Evidence:** path does not exist: `skills/plab-x/missing.md` is not in the repository
- **Proposed fix:** replace the line with ``The guide is `docs/guide.md`. It holds the rules. Read it first.``
- **Commit:** `77b277bfb`
- **Decided by:** the maintainer

### A skill that does not exist in `README.md`, line 5

- **Id:** `name-missing:README.md:5:ebd1200f`
- **File:** `README.md`
- **Line:** 5
- **Claim:** ``Run `plab-ghost` first.``
- **Evidence:** there is no `skills/plab-ghost/` folder
- **Proposed fix:** delete the line
- **Commit:** `77b277bfb`
- **Decided by:** the maintainer

### A version that is out of date in `docs/notes.md`, line 7

- **Id:** `version-claim:docs/notes.md:7:c07b8ffc`
- **File:** `docs/notes.md`
- **Line:** 7
- **Claim:** `` `plab-a` 1.0.0 is the current version. ``
- **Evidence:** `plab-a` is at 1.1.0, and the text says 1.0.0
- **Proposed fix:** replace the line with `` `plab-a` 1.1.0 is the current version. ``
- **Commit:** `1f4829fb0`
- **Decided by:** the script, which computed the new text from the repository

## Asked

The repository disproves each of these. Answer by number, such as `1 y, 2 n`, or with the words to use.

### 1. A citation of a file git ignores in `README.md`, line 7

- **Id:** `ignored-cite:README.md:7:35e0384f`
- **File:** `README.md`
- **Line:** 7
- **Claim:** ``See `private/notes.md` for the details.``
- **Evidence:** git ignores `private/notes.md`, so nobody who clones the repository can open it
- **Proposed fix:** Cite a tracked file, or say what the file holds instead of pointing at it.
- **Confidence:** high, because a script found it and the repository disproves it

### 2. A code block that never closes in `docs/blocks.md`, line 3

- **Id:** `fence-unclosed:docs/blocks.md:3:b83e1773`
- **File:** `docs/blocks.md`
- **Line:** 3
- **Claim:** ```` ```text ````
- **Evidence:** another code block opens before this one closes, so the page shows the text between them as code
- **Proposed fix:** Close the block before line 8. If the inner block is only being shown, give the outer one a longer fence.
- **Confidence:** high, because a script found it and the repository disproves it

### 3. A path that does not exist in `skills/plab-a/SKILL.md`, line 13

- **Id:** `path-missing:skills/plab-a/SKILL.md:13:8ac1e06d`
- **File:** `skills/plab-a/SKILL.md`
- **Line:** 13
- **Claim:** ``The limits are in `references/gone.md`.``
- **Evidence:** path does not exist: `references/gone.md` is not in the repository
- **Proposed fix:** Correct the path, or delete the reference.
- **Confidence:** high, because a script found it and the repository disproves it

## Judged by a model

No script can prove these. A model read the document and judged that it contradicts itself. Answer by number.

### 4. A promise the document does not keep in `docs/log.md`, line 3

- **Id:** `judged-self-promise:docs/log.md:3:bd06475a`
- **File:** `docs/log.md`
- **Line:** 3
- **Claim:** `Every change to this page is recorded at the end of it.`
- **Evidence:** The page ends without any record of changes.
- **Proposed fix:** replace the line with `Changes to this page are in the git history.`
- **Confidence:** medium
- **Held:** the line has changed since the report

## Declined

The maintainer chose to leave each of these as it is.

### A flag that does not exist in `docs/notes.md`, line 3

- **Id:** `flag-missing:docs/notes.md:3:02bccc8d`
- **File:** `docs/notes.md`
- **Line:** 3
- **Claim:** `` `plab-a` accepts `--no-such-flag` on every run. `plab-a` accepts `--known` too. ``
- **Evidence:** neither the argument hint nor the scripts of `plab-a` define `--no-such-flag`
- **Proposed fix:** Name a flag the skill defines, or delete the mention.

## Unverified

A script noticed each of these and could not tell whether it is wrong. Most are fine. None is a claim that the document is false.

### A dash the gate does not see in `docs/dash.md`, line 3

- **Id:** `dash-excluded:docs/dash.md:3:1b93795b`
- **File:** `docs/dash.md`
- **Line:** 3
- **Claim:** `An em-dash -- here.`
- **Evidence:** 1 line(s) hold an em-dash or an en-dash, and the dash gate excludes this file by name
- **Proposed fix:** Keep the exclusion if the dashes are the subject of the page; otherwise remove it.

### A path that does not exist in `docs/notes.md`, line 11

- **Id:** `path-missing:docs/notes.md:11:dd347782`
- **File:** `docs/notes.md`
- **Line:** 11
- **Claim:** ``The file `scripts/later.py` will be added in the next release.``
- **Evidence:** path does not exist: `scripts/later.py` is not in the repository; the sentence is conditional or about the future
- **Proposed fix:** Correct the path, or delete the reference.

### A code block that never closes in `skills/plab-a/references/template.md`, line 3

- **Id:** `fence-unclosed:skills/plab-a/references/template.md:3:8ff31ffe`
- **File:** `skills/plab-a/references/template.md`
- **Line:** 3
- **Claim:** ```` ```markdown ````
- **Evidence:** another code block opens before this one closes, so the page shows the text between them as code; a skill's own file may nest blocks on purpose, and an agent reads its raw text
- **Proposed fix:** Close the block before line 6. If the inner block is only being shown, give the outer one a longer fence.

## Gate gaps

An existing check should have caught each of these, so the check needs a fix as well as the document.

- `dash-excluded:docs/dash.md:3:1b93795b`: `scripts/check-dashes.py`, because the file is in its EXCLUSIONS set
- `version-claim:docs/notes.md:7:c07b8ffc`: `scripts/version-parity-check.py`, because docs/notes.md:7 is not one of the places that gate reads

## Size limits

The repository sets no size limits for its agent documents.

## Changelog draft

- Fixed: a statement in `AGENTS.md` that was no longer true (`AGENTS.md:3`)
- Fixed: a statement in `README.md` that was no longer true (`README.md:3`)
- Fixed: a statement in `README.md` that was no longer true (`README.md:5`)
- Fixed: a statement in `README.md` that was no longer true (`README.md:7`)
- Fixed: a statement in `docs/blocks.md` that was no longer true (`docs/blocks.md:3`)
- Fixed: a statement in `docs/notes.md` that was no longer true (`docs/notes.md:7`)
- Fixed: a statement in `skills/plab-a/SKILL.md` that was no longer true (`skills/plab-a/SKILL.md:13`)
- Fixed: a statement in `docs/log.md` that was no longer true (`docs/log.md:3`)

## Coverage

- **Repository:** `sample` at `6a95a3927`, on branch `docs/refresh`
- **Rules run on every document:** path-missing, name-missing, flag-missing, count-stale, ignored-cite, version-claim, dash-excluded, budget-over, fence-unclosed
- **Documentation map:** detected, so a finding here is less certain
- **Documents the judge read:** 1 of 4 in scope (changed since `v1.0.0`, or citing a file that did)
- **In scope and not judged:** `README.md`, `docs/guide.md`, `skills/plab-c/SKILL.md`
- **Judged finding dropped:** docs/log.md:3, because the quote is not on that line
