# How to build, test and release the plugin

This page shows how to turn a finished change into a released version, for a maintainer who already knows the repository. [Architecture overview](architecture.md) explains how the parts fit together.

There is nothing to compile. "Build" here means generating the plugin manifests from `library.json`.

## Before you start

- **A full clone.** Some checks compare your work with the latest version tag, so run `git fetch --tags` first.
- **Python 3.12,** the version that CI uses. On Windows, Python also needs the `tzdata` package.
- **Node.js and a clone of [`agent-skills-toolkit`](https://github.com/product-on-purpose/agent-skills-toolkit).** Use the `v1.24.0` tag or a later one. Older releases are too old: the generator must copy the `codex.interface` fields of `library.json`, and the check must accept a plugin without a tier. This page writes the clone's folder as `<toolkit>`.
- **The GitHub CLI,** signed in, for the release steps.

Run every command from the root of this repository.

## Build the manifests

Do this after you change `library.json`, or the name or description of a skill.

1. Edit `library.json` or the skill's `SKILL.md`. Never edit `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json` or `manifest.generated.json`, because the next build overwrites them.

2. Generate the three files. The command prints nothing when it succeeds:

   ```bash
   node <toolkit>/scripts/generators/gen-manifest.mjs . --write --target=all
   ```
   <!-- not run: it holds a placeholder that the reader replaces -->

3. Read `git diff`, and check that only the fields you meant to change are different.

## Test a change

1. Run every check that this repository owns. It takes from a few minutes to about 25 on a busy Windows machine, keeps going after a failure, and ends with `CLEAN` when everything passed:

   ```bash
   python3 scripts/run-tests.py
   ```
   <!-- not run: it takes longer than the two minutes a command on this page may take -->

   After a version change, `scripts/version-parity-check.py` alone gives a faster first answer.

2. Grade the repository against the skill library standard, which the first command leaves out:

   ```bash
   node <toolkit>/scripts/check.mjs .
   ```
   <!-- not run: it holds a placeholder that the reader replaces -->

   The last line must say `0 error(s)`. The check runs the toolkit's core rules and the house rules that `askit.config.json` names. Lines marked `advisory` do not count as errors.

3. Push your branch and open a pull request. The Gate workflow runs both sets of checks again. `main` refuses a pull request until its Standard and Document lifecycle checks pass.

## Release a version

The short way is to type `/plab-ship --release` in Claude Code. It chooses the version and does the steps below, and [its guide](../skills/plab-ship/README.md) says when it stops to ask. Follow the steps yourself when you want to control each one.

### Prepare the release pull request

1. Run the skill behaviour suite, as [`evals/README.md`](../../evals/README.md) describes. CI does not run it, because every case is a paid model session.

2. Compare `skills/plab-usage-audit/references/pricing.json` with [Anthropic's published prices](https://platform.claude.com/docs/en/about-claude/pricing). Every model the page lists as current needs a row, and each row needs the page's input, output and cache-read price. Put today's date in `as_of`. A model without a row adds $0 to every figure in `/plab-usage-audit`.

3. Run Claude Code's strict validator in a clean clone, because files that git ignores can change its answer. The last line must say `Validation passed`:

   ```bash
   git clone --quiet . ../powertools-validate
   claude plugin validate ../powertools-validate --strict
   ```
   <!-- not run: it writes a clone outside this repository, and needs Claude Code -->

4. Create a branch, and choose the version. Raise the patch number for fixes, and the minor number for additions or, below 1.0.0, for breaking changes.

5. Set the plugin's version in `library.json` and on the `**Plugin version:**` line of `docs/status-skills.md`.

6. Give each skill that changed since the last release its own new version, if it does not have one yet. Set it in the skill's `SKILL.md`, in `library.json`, in both places in `docs/status-skills.md`, and in the skill's guide under `docs/skills/`. Add a row to the skill's `HISTORY.md`.

7. Replace `Unreleased` with the new version in the Release column of every `HISTORY.md` that has it. No check catches one that you miss, so search for them. The command lists each one, and prints nothing when none is left:

   <!-- expect: no output -->
   ```bash
   git grep -n "| Unreleased |" -- "skills/*/HISTORY.md" || true
   ```
   <!-- ran: exit 0, matched -->

8. In `CHANGELOG.md`, put a `## [<version>] - YYYY-MM-DD` heading under `## [Unreleased]`, above the entries that ship. This section becomes the release notes.

9. Put the same date in the two `Released YYYY-MM-DD.` sentences in `library.json`.

10. [Build the manifests](#build-the-manifests), then [test the change](#test-a-change).

11. Preview the release notes. Use your new version in place of `0.18.0`, and leave out `head` to read all of them:

   <!-- expect: A minor release. -->
   ```bash
   python3 scripts/release-notes-from-changelog.py 0.18.0 | head -n 1
   ```

   ```text
   A minor release. Three new skills look after a repository's documentation: /plab-docs-plan finds what is missing, /plab-docs-write writes a page and tries its commands, and /plab-docs-refresh finds and corrects what is no longer true. Every skill now has a guide, a reference and worked examples. /plab-ship 1.3.0 also fixes two cases in which its screen missed a credential, so update if you use it. One thing is removed: /plab-guide 2.3.0 no longer renders PDFs with Microsoft Edge, and needs Chrome or Chromium.
   ```
   <!-- ran: exit 0, matched -->

12. Open a pull request titled `chore(release): release v<version>`, and merge it when the checks pass.

### Publish it

1. Tag the merge commit on `main`, and push the tag. This publishes the release, so check the version first:

   ```bash
   git switch main
   git pull
   git tag -a v<version> -m "v<version>"
   git push origin v<version>
   ```
   <!-- not run: it publishes to a remote -->

2. The tag starts the workflow in `.github/workflows/publish-release.yml`, which creates the GitHub Release. Confirm that it succeeded:

   ```bash
   gh run list --workflow publish-release.yml --limit 1
   ```
   <!-- not run: it needs a GitHub sign-in -->

3. Open a pull request in [`prisant-labs/agent-plugins`](https://github.com/prisant-labs/agent-plugins). In the `prisant-powertools` entry of its [marketplace file](https://github.com/prisant-labs/agent-plugins/blob/main/.claude-plugin/marketplace.json), change `ref`, `version` and the `Released` date in the description. Add a line to that repository's `CHANGELOG.md`. Until this merges, nobody receives the new version.

4. Update Claude Code and Codex separately, with the commands under "To update after a release" in the [README](../../README.md), and restart both.

## How to tell it worked

- The [releases page](https://github.com/prisant-labs/prisant-powertools/releases) shows the new version as the latest, with your changelog section as its notes.
- `claude plugin list` and `codex plugin list` both show the new version.
- In a new session, something that only the new version does works. A version number in a list does not prove that the session loaded it.

## When it does not work

| What you see | Why | What to do |
|---|---|---|
| `--target=all requires --write` | The generator refuses to write several files without being told to | Add `--write` |
| `manifest-drift (U8)`, from the grade | `library.json` changed after the last build | Build the manifests again |
| `claims plugin version 0.18.0, but library.json declares 0.18.1` | One place still has the old version | Change the file that the message names |
| `CHANGELOG.md has no '## [0.18.1] - YYYY-MM-DD' heading` | The version moved before its changelog section existed | Add the section with its date |
| `says Released 2026-12-22, but CHANGELOG.md dates version 0.18.0 2026-12-16` | The two dates differ | Use one date in both files, then build again |
| `changed since v0.18.0 (...) but metadata.version is still 1.3.4` | A skill changed and kept its version. This blocks only once the plugin's version has moved | Raise the skill's version, as in step 6 of the release pull request |
| `CHANGELOG.md has no section for 0.18.1. Refusing to publish an empty release.` | The tagged commit has no section for that version | Fix the changelog through a pull request, and release it as the next version |
| On Windows, `test-collect.py` ends in `FileNotFoundError` | Python has no `tzdata` package | Install `tzdata`, or use a Python that has it |
