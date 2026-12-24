# How the skill treats what is already there

A repository with some files in it is the normal case. These rules keep every one of those files safe, and make a second run harmless.

## The rules

1. **Two changes are made without asking.** The skill creates a missing file or folder, and it adds missing lines to the end of `.gitignore`.
2. **Three creations need a yes first.** They are `.gitattributes` in a repository that already has work in it, `.worktreeinclude`, and `LICENSE`, whose holder must be confirmed.
3. **Every other change to an existing file is shown first and needs its own yes.** Show the exact lines. One yes covers one change.
4. **No answer means no.** The change is not made, and the report says so.
5. **Nothing is moved, renamed or deleted.** That includes folders in `_local/` that the table does not name. A folder from an older version stays where it is.
6. **Nothing is committed or pushed, and no GitHub setting is changed.**

## When a file counts as there

A file under another usual name or in another usual place is there. Do not create a second one. List it under "Already fine", with its real path. Use that real path in every file this run creates: with a `NEWS.md`, the templates' links to `CHANGELOG.md` and their mentions of it become `NEWS.md`.

| Scaffold file | Also counts |
|---|---|
| `README.md`, `CHANGELOG.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md` | The same name in any letter case, with `.txt`, `.rst` or no extension |
| `CHANGELOG.md` | `CHANGES`, `HISTORY` or `NEWS`, with any of those extensions |
| `LICENSE` | `LICENSE.md`, `LICENSE.txt`, `LICENCE` or `COPYING` |
| `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, the pull request template | The same file in the root, in `.github/` or in `docs/` |
| The three files in `.github/ISSUE_TEMPLATE/` | Any file in that folder, or a single `ISSUE_TEMPLATE.md`. The three are created together or not at all |

## `.gitignore`

- Add only the lines that are missing, at the end. Never remove, reorder or repeat a line.
- Treat `.env.*` and `!.env.example` as a pair. Unless the file already has both in that order, add both at the end in that order. Git lets the last matching line win, so `.env.*` alone at the end would ignore `.env.example` again.
- Make sure that this file has the line `_local/` before you create anything inside that folder. A rule in the maintainer's global ignore file does not count, because nobody else has it.

## `.gitattributes`

Create it without asking only when every tracked file is one that this skill could itself have created, such as a `README.md`, a `LICENSE` and a `.gitignore`. Otherwise ask, and say that existing files may show as changed.

## Decision records

Look for records in `docs/internal/decisions/`, `docs/decisions/`, `docs/adr/` and `doc/adr/`. A record is any Markdown file there, such as `0001-use-sqlite.md` or `ADR-0001-use-sqlite.md`, except a `README.md`, an index and a template.

The skill creates `0001-use-madr.md` only when the repository has no decision record. When records exist in any of those folders, it creates no record, no second folder and no `README.md` for them. The report names the folder it found.

## Community files

These are `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, the pull request template and the issue templates.

GitHub shows an owner's shared copies in every repository that lacks its own. Look for them before you create any:

1. Read the owner from the `origin` remote. With no GitHub owner there is nothing to check, so create the files.
2. Run `gh api repos/OWNER/.github`. "Not Found" (404) means that the owner shares none, so create the files. If the owner's `.github` repository is private, GitHub does not share its files, so create them too.
3. If the owner's `.github` repository is public, look for each file in its `.github/` folder, its root and its `docs/` folder, with `gh api repos/OWNER/.github/contents/PATH`. Do not create a file that is there. List it under "Already fine", and name its source. Whether the project's own repository is public or private makes no difference.
4. Treat the issue templates as one unit. When the owner shares any file in `.github/ISSUE_TEMPLATE/`, create none of the three, because GitHub stops showing the shared ones as soon as a repository has one of its own.
5. If `gh` is missing, is signed out or fails in any other way, the check did not run. Create no community file, and say so under "Not added, and why".

## "Needs a look"

This list is closed. Report a condition only if it is in the table, and report every one that is true. The conditions are about files that already exist, so go through all eleven in every run, whatever the profile is. An old `SECURITY.md` is reported in a `standard` run too.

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

How to find them:

- **The import.** `CLAUDE.md` loads `AGENTS.md` only when the line `@AGENTS.md` stands outside every code span and code block.
- **The size.** Count bytes, not characters.
- **Tracked private files.** Run `git ls-files _local`.
- **The routing table.** It is the table whose first column names the folders. Compare it with the one in `seed-templates.md`, plus the project type's rows. The 1.3.1 template is the file that says "This pattern supersedes the older `_NOTES/` convention".
- **Unlisted folders.** Compare the folders in `_local/` with the routing table and with the folders of all eight project types, not only the type of this run. `plab-init-project/` is known, because 1.3.1 made it.
- **The holder.** Compare the copyright line with the stored name. With no stored name there is nothing to compare.
- **Old community texts.** The 1.3.1 code of conduct says that it is adapted from "version 2.1" and has no contact. The 1.3.1 security policy says "We will acknowledge receipt within 48 hours".
- **Private vulnerability reporting.** For a public repository, run `gh api repos/OWNER/REPO/private-vulnerability-reporting`. If it cannot be read, say nothing. The setting is under Settings, then "Advanced Security".
- **Tests and linting.** Look for pytest, Vitest, Jest, ESLint or Ruff settings that do not already leave out `_local/`. A tool that skips what Git ignores needs nothing.
- **Model lines.** Look for `*.stl`, `*.3mf` and `*.step` in `.gitattributes`.

Replacing an old code of conduct needs a contact, so ask for the contact and the yes in one question. With no contact, the file stays as it is, and the report names the condition.

## Running again

A second run finds everything in place, adds nothing and changes nothing. Running with a larger profile adds only the files that the larger profile has. An `AGENTS.md` from the first run is not changed. When the decision records are new and an existing `AGENTS.md` does not name their folder, say so after the report, with the line that the maintainer can add.
