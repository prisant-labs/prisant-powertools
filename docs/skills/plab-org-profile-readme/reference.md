# plab-org-profile-readme reference

Arguments, files, rules, scripts and limits of the skill. To use it, see [the guide](README.md). For real output, see the [examples](examples.md). For why it is built this way, see [how it works](how-it-works.md).

## Synopsis

```text
/plab-org-profile-readme <org> [--setup] ["<instructions>"]
```

| Argument | Default | Effect |
|---|---|---|
| `<org>` | Required | A GitHub organization. A user account is refused. With none given, the skill asks, and never infers it from the folder you are in |
| `--setup` | Off | Establish or revise the organization's standard, then write the page to it |
| `"<instructions>"` | None | Free text, applied on top of what the facts require. Examples: `"add a Start here section"`, `"ignore scratch-repo: it holds experiments, not a project"` |

The skill is manual-only. Claude Code reads that from `disable-model-invocation: true` in `SKILL.md`, and Codex from `policy.allow_implicit_invocation: false` in `agents/openai.yaml`.

### What an instruction may do

An instruction may change the page beyond what the facts require, for example "mark the new repository as experimental". When the instruction needs the standard itself to change, such as a new section, the skill changes the standard on the same branch and says so. The changes it causes are listed under "From your instructions" in the pull request body.

An instruction to ignore a repository adds the repository to the standard's `exclude` list with your reason, and removes its entry from the page. The reason must be at least three words, so the skill asks for one when you give none. Ignoring needs a standard to record the exclusion in, so with none the skill says so and suggests `--setup`. To stop ignoring a repository, remove its exclusion, and the next run adds it.

The skill refuses an instruction that would name a private repository, commit to the default branch, or merge.

## What a run does, by state

The skill reads the first row that matches.

| State | What the skill does |
|---|---|
| `<org>/.github` does not exist | Stops and asks you to create it. It never creates a repository |
| `--setup` was given | Sets up the standard, then writes the page |
| No page and no standard | Says there is nothing to check, suggests `--setup`, opens nothing |
| A page and no standard | Runs the checker without a standard, reports its findings and the rules it skipped, suggests `--setup`, opens nothing |
| A standard and no page | Writes the page from a scaffold |
| A page and a standard | Changes the page only where the facts or your instruction require it |

When the facts show another open pull request that edits the page, such as one from an older automation, the skill names it and asks how to proceed before it opens anything.

## Output

| Output | Where | Notes |
|---|---|---|
| A branch named `plab-org-profile-readme/<YYYY-MM-DD>` | `<org>/.github` | The prefix is how a later run recognises the pull request as its own |
| The page | `profile/README.md` on that branch | |
| The standard | `profile/standard.json` on that branch | Written after `--setup`, or when an instruction or an ignored repository changes it |
| One pull request | `<org>/.github` | Opened, or updated in place when an earlier run's pull request is still open. Its body follows the shape below |
| A short report | In the session | The pull request, what changed and why, every NOTE from the checker, and anything unverified |

When the checked page is identical to the current one, no branch is made, no pull request is opened, and the report says the page is current. The skill never commits to the default branch, and never merges.

### The pull request body

The checker's rule R14 requires `## From the repositories`, and also `## From your instructions` when you gave instructions. It does not check the other parts. A section with nothing in it says "None."

| Section | Holds |
|---|---|
| The first sentence | What the pull request does for the page |
| `## From the repositories` | New projects added, repositories ignored with their reasons, what changed for each repository with the fact behind it, and releases skipped with their reasons |
| `## From your instructions` | What changed because of an instruction. Required only when the run carried instructions |
| `## Noticed but not changed` | Anything stale or odd left for you, and every NOTE from the checker |

The body names no private repository.

## The three built-in standards

| Standard | Shape | Suits |
|---|---|---|
| **Catalog** | A header, a status legend, an index by category, then a section per project with badges and recent releases, and a footer | Many projects, browsed by kind |
| **Compact** | A header and one table: project, description, status, latest release | A small organization, or one whose visitors want a list |
| **Showcase** | A header, a few featured projects described at length, then a short list of the rest | Two or three flagship projects |

Each has a sample page in [`examples/standards/`](../../../skills/plab-org-profile-readme/examples/standards/) and a specification in [`references/standards/`](../../../skills/plab-org-profile-readme/references/standards/).

| Option | Catalog | Compact | Showcase |
|---|---|---|---|
| `recent_changes` | 3 | `false` | `false` |
| `badges` | `release`, `license` | `false` | `release` |
| `grouping` | `category` | `none` | `none` |
| `order` | `category` | `alphabetical` | `latest_release` |
| `featured` | None | None | At least one, set in `--setup` |

The status labels for all three are 🟢 Stable, 🟡 Beta, 🟠 Pre-release and 🟤 Maintenance. Catalog adds the tags 🚀 Start here, 🆕 New and 🧪 Experimental. A project is Stable when its newest stable release is 1.0 or later, or when it is a live service. It is Beta when it is released but below 1.0, or has only a prerelease. It is Pre-release when it has no release. Maintenance is used only when the project's own README says development has stopped.

## The standard

The standard is one JSON file, `profile/standard.json`, beside the page. GitHub renders only `profile/README.md`, but anyone who browses `.github` can read the standard, so it never names a private repository. A standard that breaks this format is broken input, exit 2, and never a finding against the page.

| Field | Meaning |
|---|---|
| `format` | `1` |
| `org`, `display_name` | The organization's login, and the name the page's title shows |
| `base` | `catalog`, `compact` or `showcase` for a built-in standard, `adopted` for one read from an existing page, or `custom` |
| `sections` | The page's headings in order. Each is `{id, kind, heading}` with kind `fixed`, a heading the page must carry such as `"## Projects"`. A `{id, kind: "categories", level}` section stands for one heading per category at that level |
| `options` | The seven options below |
| `categories` | Ordered `{name, repos}`. Each repository sits under its category's heading. Grouping by category needs at least one |
| `exclude` | `{repo, reason}` for a covered repository the page leaves out, which is how a repository is ignored. The reason is at least three words |
| `include` | `{repo, reason}` for a public fork the page shows. Forks are left out unless included |
| `skip_releases` | `{repo, tag, reason}` for a release the page leaves out because it changed nothing a user would notice |

| Option | Values | Checked by |
|---|---|---|
| `recent_changes` | `false`, or the most entries one recent-changes block may hold | R11 |
| `badges` | `false`, or the kinds allowed: `release`, `license`, `ci`, `dynamic`, `static`, `other` | R10 |
| `status_labels` | `false`, or the vocabulary of labels and tags, each written as it appears, such as `"🟢 Stable"` | R12 |
| `grouping` | `none`, or `category` | R8 |
| `featured` | The repositories shown first, in order, as a "start here" list | R13 |
| `order` | `category`, `latest_release` or `alphabetical`: how the scaffold orders entries. Not checked, because a hand-ordered page is often deliberate | None |
| `shared_text` | `{id, text}` passages that must appear exactly, which keeps sibling organization pages aligned | R9 |

## Words the checker uses

| Word | Meaning |
|---|---|
| Covered repository | One the page must account for. It is public, not a fork, not archived, and not `.github` |
| Entry | A heading, list item or table row whose first link points at the root of one of the organization's repositories, `https://github.com/<org>/<repo>`. A link to a release, a file or an in-page anchor does not make an entry |
| Recent-changes block | Starts at a bold line beginning `**Recent` and ending `:**`, and holds the bullets under it |
| Label | A short segment that starts with an emoji, in a line split on ` · ` or in a table cell |
| Stated version | The first release link for a repository: the first bullet of Catalog's recent-releases block, or Compact's latest-release cell. Showcase states versions only through release badges, which update themselves, so R3 has nothing to compare there |
| Ignored repository | A covered repository the page leaves out on purpose. It is in the standard's `exclude` list with a reason |

## The fourteen rules

`profile-check.py` runs these. A line that begins `FINDING` fails the page. A line that begins `NOTE` does not.

| Rule | Fails when |
|---|---|
| R1 | A covered repository, or a fork the standard includes, has no entry and is not excluded. Also fails when a repository is both listed and excluded. An exclusion the facts no longer cover is a NOTE |
| R2 | The page links to a repository that is archived, a fork the standard does not include, private or missing |
| R3 | The first release link for a repository does not name its newest release, not counting a release in `skip_releases` |
| R4 | A release link names a tag that does not exist in its repository |
| R5 | A shields badge names another organization, or a repository the page does not list and the standard does not cover |
| R6 | A badge reads a list by position, such as `$.plugins[1]`. This is a NOTE, because adding an entry to the list changes what it shows |
| R7 | A word on the page, in the pull request body or in the standard is a private repository's name, matched by digest |
| R8 | A section of the standard is missing or out of order, a repository sits under the wrong category, or a scaffold marker is left |
| R9 | A shared-text passage does not appear exactly |
| R10 | A badge appears when badges are off, or a kind is not allowed |
| R11 | A recent-changes block appears when recent changes are off, or is longer than the set count |
| R12 | A status label or tag is not in the vocabulary |
| R13 | The featured repositories are not the page's first entries, in order |
| R14 | The pull request body lacks `From the repositories`, or, with `--instructions-given`, lacks `From your instructions` |

R1 to R7 need no standard. R8 to R13 run only with one, and the checker names them as skipped without it. R14 runs only when a body is given.

## Files it reads

| File | Purpose | When it is missing |
|---|---|---|
| `<org>/.github`, `profile/README.md` | The current page | The facts report the page as `missing`. When there is a standard, a scaffold is written |
| `<org>/.github`, `profile/standard.json` | The standard | The facts report it as `missing`, and the run checks the page against the seven fact rules only |
| Every repository of the organization | Descriptions, topics, licenses, releases and tags. Each repository's own README and release notes are the source of the prose | A failed GitHub call, other than "not found", stops the run with exit 2 |
| Open pull requests of `<org>/.github` | An earlier run's pull request, found by its branch prefix, and any other pull request that edits the page | None are reported |

The facts script writes one JSON file. Its fields, including `covered`, `public_forks`, `archived`, `counts`, `private_digests`, `open_pr` and `profile`, are listed in [`references/facts-format.md`](../../../skills/plab-org-profile-readme/references/facts-format.md). A private repository appears only as the SHA-256 digest of its lowercased name.

## Scripts

The skill runs these for you. Each can also be run alone, from the plugin's `skills/plab-org-profile-readme/scripts/` folder.

| Script | Usage | Does | Exit 0 | Exit 1 | Exit 2 |
|---|---|---|---|---|---|
| `derive-profile-facts.py` | `<org> [--fixture <dir>] [--json] [--out <file>] [--save <dir>]` | Reads the organization through `gh` in one call. `--fixture` reads recorded responses instead. `--json` prints the facts. `--out` writes them. `--save` writes the current page to `<dir>/current-page.md` and the standard to `<dir>/standard.json` | The facts were gathered. A missing `.github`, page or standard is reported as `missing` | Not used | The owner is a user account or does not exist, or a GitHub call failed for a reason other than "not found" |
| `profile-check.py` | `--page <file> --facts <file> [--standard <file>] [--pr-body <file>] [--instructions-given]`, or `--self-test` | Proves the fourteen rules, then checks the page. Reads files only | The self-test passed and every rule that ran passed | The self-test passed and at least one rule failed | The self-test failed, or an input could not be read or is invalid |
| `scaffold-page.py` | `--standard <file> --facts <file> --out <file>` | Writes a first page. Every heading, entry, label, badge and release link comes from the facts, and every sentence a person should write is a marker, `<!-- describe: <what> -->` | The page was written | Not used | An input is missing or invalid, or a repository has no category. Nothing is written |
| `write-standard.py` | `--base catalog\|compact\|showcase\|custom\|adopted --answers <file> --out <file>`, and for `adopted` also `--from-page <file> --facts <file>` | Writes the standard from a base and the setup answers | The standard was written and passes the format check | Not used | An input is missing or invalid, or the result would not validate. Nothing is written |

Exit 2 never means clean. The scaffold's markers cannot be opened as a pull request, because R8 rejects a page that still holds one.

`derive-profile-facts.py` has no exit 1, because it reports facts and judges nothing. In `--fixture` mode, each GitHub path maps to one file: the path with its query string removed and every `/` replaced by `__`. A JSON response is `<name>.json` and a raw file is `<name>.raw`. A missing file means GitHub answered 404.

### The answers file

`write-standard.py` reads the answers of the setup interview. Only `org` and `display_name` are required for a built-in base, and `sections` for a custom one.

```json
{"org": "example-org", "display_name": "Example Org",
 "options": {"badges": false},
 "categories": [{"name": "Tools", "repos": ["alpha-tool"]}],
 "exclude": [{"repo": "x", "reason": "a placeholder with no project"}],
 "include": [],
 "skip_releases": [],
 "sections": []}
```

With `--base adopted`, the script reads an existing page and records what it already does: its level-1 and level-2 headings as sections in order, a level-2 heading with entries under it as a category, the badge kinds it uses, its longest recent-changes block, and its status labels and tags. A covered repository with no entry becomes an exclusion, and a fork with an entry becomes an inclusion. Each carries "confirm" in its reason until you confirm or correct it.

## Limits

- It proves the page's facts and its structure. It does not prove the prose is true or well written.
- It covers organizations only. A user account is refused.
- It covers public, non-fork, non-archived repositories. A fork appears only when the standard includes it, with a reason.
- It writes only to `<org>/.github`, on a branch, and never merges.
- The facts hold up to five releases for each repository, newest first, and every tag name.
- A badge that reads a list by position is reported as a note and does not fail the page.
- Adoption turns the existing page into a rule, accidents included. Review what `--setup` recorded.
