# How to undo a bad change

This page shows how to take a bad change back out of `main` after it has merged, for a maintainer who already merges through pull requests. The undo is always a new commit on a new branch, because `main` requires a pull request and blocks force pushes.

If the change has not merged yet, there is nothing to undo on `main`. Close its pull request, or push a fix to its branch.

## Before you start

1. On an up to date `main`, find the commit that brought the change in. This lists the latest merges, each with its pull request number:

   <!-- expect: Merge pull request -->
   ```bash
   git log --first-parent --merges --oneline -5
   ```

   ```text
   ac7ef49 Merge pull request #134 from prisant-labs/docs/build-test-release
   46034cb Merge pull request #133 from prisant-labs/chore/license-holder
   92200a8 Merge pull request #132 from prisant-labs/claude/gallant-fermat-e1d259
   d3d6278 Merge pull request #131 from prisant-labs/release/v0.18.0
   76ce1d1 Merge pull request #130 from prisant-labs/docs/three-pages-per-skill
   ```
   <!-- ran: exit 0, matched -->

   If `/plab-ship` merged the change, the Merged table of its record names the commit too.

2. Find out whether the change was released. This prints the release tags that contain the commit, and prints nothing when it was not released:

   ```bash
   git tag -l 'v*' --contains <commit>
   ```
   <!-- not run: it holds a placeholder that the reader replaces -->

You do not need to look for a backup. The state of `main` just before a merge is always the first parent of the merge commit, which git writes as `<commit>^1`. The merge check also saves it under `refs/backups/pre-merge/`, but only on the computer that merged.

## Revert the change

1. Start a new branch from the latest `main`:

   ```bash
   git fetch origin
   git switch -c revert/<short-name> origin/main
   ```
   <!-- not run: it holds a placeholder that the reader replaces -->

2. Check whether the commit is a merge commit. Two hashes mean that it is, and one means that it is not:

   ```bash
   git show --no-patch --format=%P <commit>
   ```
   <!-- not run: it holds a placeholder that the reader replaces -->

3. Revert it. For a merge commit, `-m 1` says to go back to the first parent, which is `main` before the merge. For an ordinary commit, leave out `-m 1`:

   ```bash
   git revert -m 1 <commit>
   ```
   <!-- not run: it holds a placeholder that the reader replaces -->

   If git reports a conflict, [resolve it](#resolve-a-conflict) before you go on. Expect one when the change was released.

4. Compare the result with `main` before the merge. If nothing else has merged since, this prints nothing. Otherwise it shows the later changes and none of the bad one:

   ```bash
   git diff --stat <commit>^1 HEAD
   ```
   <!-- not run: it holds a placeholder that the reader replaces -->

5. If the change was released, say in `CHANGELOG.md` that it is gone. Add a line under `## [Unreleased]`, and do not edit the section of the version that shipped it.

6. [Test the change](build-test-release.md#test-a-change), push the branch, and open a pull request. Start its title with `revert:`, such as `revert: the session title step`. Merge it as you merge any other.

7. If the change was released, [release a new version](build-test-release.md#release-a-version). Raise the patch number, and give each skill that the revert changed a new version of its own. Do not delete the old tag or its GitHub Release, because an install may already have that version. [Decision record 0003 (release on merge)](decisions/0003-release-on-merge.md) made this choice.

## Resolve a conflict

A conflict means that a later merge changed the same lines. `CHANGELOG.md` conflicts almost every time after a release, because the release moved its entries under a version heading.

1. List the files in conflict. They are the lines that start with two letters, such as `UU`:

   ```bash
   git status --short
   ```
   <!-- not run: it shows a conflict only while a revert is stopped -->

2. Keep the current `CHANGELOG.md`, because it is the record of what shipped:

   ```bash
   git checkout --ours CHANGELOG.md
   git add CHANGELOG.md
   ```
   <!-- not run: it works only while a revert is stopped -->

3. In each file that people write, keep the later changes and take out the bad one. Then run `git add` on it.

4. For the generated files, keep the current version in the same way as `CHANGELOG.md`, and generate them again once the revert is finished. They are the three manifests, which [Build the manifests](build-test-release.md#build-the-manifests) covers, and `docs/internal/release-plans/INDEX.md`, which `python3 scripts/gen-release-index.py` writes.

5. Finish the revert:

   ```bash
   git revert --continue
   ```
   <!-- not run: it works only while a revert is stopped -->

To give up and put the branch back as it was, run `git revert --abort`.

If many files conflict, later work was built on the bad change. Stop the revert, and fix the fault with an ordinary change instead.

## How to tell it worked

- The checks on the revert's pull request pass.
- After it merges and you pull `main`, the first command on this page shows the merge of your `revert/` branch at the top.
- The thing that was wrong no longer happens when you try it.
- For a released change, the new version is on the [releases page](https://github.com/prisant-labs/prisant-powertools/releases), and `claude plugin list` shows it after an update.

## When it does not work

| What you see | Why | What to do |
|---|---|---|
| `is a merge but no -m option was given.` | The commit is a merge commit, and git needs to know which parent to go back to | Run the revert again with `-m 1` |
| `CONFLICT (content): Merge conflict in CHANGELOG.md` | A later merge or a release changed the same lines | [Resolve the conflict](#resolve-a-conflict) |
| `CONFLICT (modify/delete)` | The bad change added this file, and a later merge edited it | Run `git rm <file>` if nothing needs it now, or `git add <file>` to keep it |
| `Already up to date.` when you merge the fixed branch again | Git still counts the old commits of that branch as merged, although the revert took their content out | On a new branch, revert the revert commit, and add the fix on top of it |
