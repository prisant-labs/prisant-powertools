# What each profile creates

The files and folders of each profile, and the order in which to create them. `project-types.md` adds to this list, and `reconciliation-rules.md` says what happens to a path that already exists.

| Path | minimal | standard | public |
|---|---|---|---|
| `AGENTS.md`, `CLAUDE.md`, `README.md`, `CHANGELOG.md`, `LICENSE` | yes | yes | yes |
| `.gitignore`, `.gitattributes` | yes | yes | yes |
| `.worktreeinclude` | offered | offered | offered |
| `_local/README.md` and the folders `ideas/`, `research/`, `design/`, `plans/`, `audits/`, `evidence/` | yes | yes | yes |
| `docs/internal/decisions/README.md`, `docs/internal/decisions/0001-use-madr.md` | no | yes | yes |
| `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md` | no | no | yes |
| `.github/PULL_REQUEST_TEMPLATE.md`, and `bug_report.yml`, `feature_request.yml` and `config.yml` in `.github/ISSUE_TEMPLATE/` | no | no | yes |

"Offered" means that the skill asks first and creates the file only after a yes. A `LICENSE` needs a confirmed holder, and `CODE_OF_CONDUCT.md` needs a contact. Without them, the file is not created.

## The order

Create the paths in this order, and leave out those that the profile does not have. Create a folder before the files in it.

| Step | Path |
|---|---|
| 1 | `.gitignore` |
| 2 | `.gitattributes` |
| 3 | `_local/` |
| 4 | `_local/README.md` |
| 5 | The six folders in `_local/`, then those of the project type |
| 6 | `LICENSE` |
| 7 | `AGENTS.md` |
| 8 | `CLAUDE.md` |
| 9 | `README.md` |
| 10 | `CHANGELOG.md` |
| 11 | `docs/internal/decisions/0001-use-madr.md` |
| 12 | `docs/internal/decisions/README.md` |
| 13 | The project type's tracked files |
| 14 | The community files and the `.github/` files |
| 15 | `.worktreeinclude` |

`.gitignore` comes first, and alone, for a reason. Writes that are sent together can finish in any order. Until it holds the `_local/` line, anything written into `_local/` could be committed by mistake. Before step 3, read `.gitignore` and check that it has the line `_local/`. Do not rely on `git check-ignore`, because a rule in the maintainer's own global ignore file can hide a missing line.

## Where decisions live

Decision records go in `docs/internal/decisions/`. There is one exception: a repository that already keeps records in `docs/decisions/`, `docs/adr/` or `doc/adr/` keeps using that folder, and the skill creates no second one.

## What a clone does not carry

Git ignores `_local/`, so a fresh clone has none of its folders. Running the skill again puts them back.
