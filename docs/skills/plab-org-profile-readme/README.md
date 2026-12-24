# plab-org-profile-readme

**Version:** 1.1.0
**Source:** [`skills/plab-org-profile-readme/`](../../../skills/plab-org-profile-readme/)

Keep a GitHub organization's front page true to its public repositories, and in the format you chose. Each run opens or updates one pull request in the organization's `.github` repository. You review it and merge it, because the skill never merges. Every flag, file and rule is in the [reference](reference.md), real runs are in the [examples](examples.md), and the reasoning behind the design is in [how it works](how-it-works.md).

The page is `profile/README.md` in `<org>/.github`, which GitHub shows on the organization's front page. Its format is recorded beside it in `profile/standard.json`, which the skill calls the standard. The skill runs only when you type its name.

## Quick start

If you do not have the plugin yet, [install it](../../../README.md#-quick-start) first.

1. Check what you need. You need Python 3, and the GitHub command line `gh`, signed in with an account that can write to the organization's `.github` repository. Run `gh auth status` to see whether you are signed in. The skill reads every repository in the organization, and it writes only to `.github`, on a branch.
2. In Claude Code, type the command below, with your organization's name in place of `example-org`:

   ```text
   /plab-org-profile-readme example-org --setup
   ```

3. Answer the setup questions. The first run has to establish the standard. You pick one of three built-in formats, adopt the page you already have, or name your own sections. You also set seven options, such as badges and recent releases. The [reference](reference.md#the-three-built-in-standards) describes the three formats.
4. If public repositories are not on the page yet, the skill asks once whether to add or ignore each one. An ignored repository is recorded in the standard with your reason.
5. Open the pull request it links. It carries the page and the standard, and its body says what changed and why. Review it, then merge it yourself.

From the second run on, leave out `--setup`. The skill reads the standard and brings the page up to date.

```text
/plab-org-profile-readme example-org
```

To carry out an instruction on the same run, quote it after the organization, such as `"mark the new repository as experimental"`.

## When to use it

- An organization's page has drifted. A repository is missing, a release is stale, or a count is wrong.
- You want the page to follow a standard that a checker enforces.
- A refresh pull request is waiting for review and has gone stale. The next run updates that pull request instead of opening a second one.
- You want a repository left off the page for good. Tell the skill, for example `"ignore scratch-repo: it holds experiments, not a project"`. The reason is recorded in the standard.

## When to use something else

| You want | Use |
|---|---|
| To edit one repository's own README | Edit it yourself. This skill only reads those |
| To change a user account's profile page, `<user>/<user>/README.md` | Edit it yourself. A user account is refused |
| To merge the update | Merge the pull request on GitHub. The skill never merges |
| To name a private repository on the page | Nothing. The skill refuses, and a private repository is never named |

## How to tell it worked

The run ends in one of two ways. It prints a pull request link, or it says the page is current and opens nothing. Both are normal.

To check a page yourself, clone `<org>/.github` and switch to the branch. Then gather the facts and run the checker, from the plugin's `skills/plab-org-profile-readme/scripts/` folder. The [README](../../../README.md#-quick-start) says where the plugin's folder is.

```bash
python derive-profile-facts.py <org> --out facts.json
python profile-check.py --page <clone>/profile/README.md --facts facts.json --standard <clone>/profile/standard.json
```
<!-- not run: it holds a placeholder that the reader replaces, and it reads GitHub -->

Exit 0 and a line that begins `CLEAN: canary proved` mean every rule passed. The [examples](examples.md#how-to-check-a-page-against-its-standard) show that line, and the lines a failing page produces.

## Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| The run asks which organization you mean | You gave none, and the skill never guesses from the folder you are in | Type the organization's name |
| The run stops at its first step and names a cause | `gh` is not signed in, the owner does not exist, or it is a user account | Run `gh auth status`, sign in with `gh auth login` if needed, and check the name |
| The run asks you to create a `.github` repository | The organization has none, and the skill never creates a repository | Create a public `.github` repository, then run again |
| The run says there is nothing to check, or reports findings and opens nothing | There is no standard, so at most the seven fact rules ran | Run it again with `--setup` |
| The run names another open pull request that edits the page | A second one would sit beside it | Tell the skill how to proceed, or merge or close the other one |
| `FINDING` lines remain at the end of a run | A fact needs your call, such as a release to skip | Add the repository, ignore it, or skip the release with a reason. Then run again |
| `BROKEN:` or exit 2 from the checker | The checker could not prove its own rules, or could not read an input. The page is unchecked, and never clean | Run `python profile-check.py --self-test`. If it fails, the installed skill is damaged, so reinstall the plugin |
| The push or the pull request is refused | Your `gh` account cannot write to `<org>/.github` | Ask an organization owner for write access, then run again |
| The skill refuses an instruction | It would name a private repository, commit to the default branch, or merge | Reword it. These three are always refused |

The skill ships with the plugin. See the [root README](../../../README.md) to install it in Claude Code or Codex.
