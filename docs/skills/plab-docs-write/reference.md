# plab-docs-write reference

Arguments, output, rules, scripts and limits of the skill. To use it, see [the guide](README.md). For real output, see the [examples](examples.md). For the agent that tests each page, see [the cold reader](cold-reader.md).

## Synopsis

```text
/plab-docs-write --plan <plan.md> --gap gap-NN
/plab-docs-write --cell <cell> --kind <kind> --path <path>
```

The skill is manual-only. Claude Code reads that from `disable-model-invocation: true` in `SKILL.md`, and Codex from `policy.allow_implicit_invocation: false` in `agents/openai.yaml`.

## Arguments

Give one of the two forms, whole. The skill never looks for the newest plan and never chooses a gap.

| Argument | Values | Effect |
|---|---|---|
| `--plan <plan.md>` | A file that [`/plab-docs-plan`](../plab-docs-plan/reference.md#output) wrote | Says which plan the gap id belongs to |
| `--gap gap-NN` | An id in that plan | Gives the cell, the kind and the path |
| `--cell <cell>` | `human`, `technical` or `agentic`, then `/`, then `discover`, `use`, `understand` or `trust` | Who the page is for, and what they need from it |
| `--kind <kind>` | `tutorial`, `how-to`, `reference`, `explanation`, `changelog`, `decision-record`, `agent-instructions` or `skill-reference` | Which of the [eight types](../../../references/documentation-guide.md#the-eight-types) the page is |
| `--path <path>` | A Markdown file inside the repository | Where the page goes. `CHANGELOG.md` and anything under `_local/` are refused |

## Output

| What | Where |
|---|---|
| One commit for each page, with the link that leads to it | The current branch, as `docs(<page>): <summary>` |
| The record of the run | `_output/plab-docs-write/YYYY-MM-DD_<byline>.md`, where the byline is a short name for the agent that wrote it, such as `claude`, and `-2` when another run has that name. A second report of one run replaces the first |
| The run's own files | A folder outside the repository, which can be deleted afterwards |

The record holds the pages, every command with its result, what the cold reader found, the pages elsewhere that this run made untrue, draft changelog lines, and what nobody has proved.

## A run from start to finish

The boxes with rounded ends are the four ways a run can end. The names of the refusals are under [Rules](#rules).

```mermaid
%% top to bottom: a run only moves down, except when a page has to be fixed
flowchart TD
    T["A target: a gap from a plan,<br/>or a cell, a kind and a path"] --> S{{"Is the target<br/>allowed?"}}
    S -->|"no"| R(["Refused<br/>before the run starts"])
    S -->|"yes"| L{{"Is the list of<br/>pages allowed?"}}
    L -->|"no, such as<br/>more than five"| X(["Refused<br/>no page is written"])
    L -->|"yes"| W["Write or fix the pages"]
    W --> C{{"Do the commands, the page rules<br/>and the sweep all pass?"}}
    C -->|"no"| W
    C -->|"yes"| N{{"Does the cold reader<br/>find a problem to fix?"}}
    N -->|"yes"| W
    N -->|"no, not needed,<br/>or already asked"| M{{"Does the screen find<br/>anything private?"}}
    M -->|"yes"| H(["Held<br/>the page stays uncommitted"])
    M -->|"no"| K(["Committed<br/>one commit for each page"])
```

The screen judges each page by itself, so one run can commit some pages and hold others. Both results go in the record.

## The evidence on a page

Each command has its own code block, and comments around it that a reader of the rendered page does not see. In the Markdown source it looks like this:

````markdown
<!-- expect: 3  garden -->
```bash
python tally.py notes
```

```text
  3  garden
  2  tomatoes
```
<!-- ran: exit 0, matched -->
````

| Comment | Written by | Means |
|---|---|---|
| `expect: <phrase>` | The writer | The output must hold this phrase exactly. `no output` means that silence is the right result |
| `ran: exit <N>, matched` | The script | The command ran, and its output held the phrase |
| `ran: exit <N>, not matched` | The script | It did not, so the page cannot be committed |
| `not run: <reason>` | Either | The command was not run, and why |
| `start in: <folder>` | The writer, once for a page | The page's commands start in this folder of the repository, and not at its root |

A block runs when it is marked `bash`, `sh`, `shell`, `zsh`, `powershell`, `pwsh`, `ps1`, `cmd`, `bat` or `batch`. A block that mixes a command with its output, such as `console`, fails the check, and so does a command inside a quote.

Output longer than 30 lines is cut to its first 12 lines, its last 5, and the line that holds the phrase. `[...]` marks each cut.

### Commands that never run

The script refuses these whatever the page says, and puts the reason on the page:

- a push or a publish, a merge or a rebase, a hard reset or a clean, and a new tag
- anything that changes GitHub, such as `gh pr create`
- an install or an upgrade, and anything that downloads a program to run it, such as `npx --yes`
- a change to this computer's settings, such as `git config --global` or `setx`
- a session with a model, such as `claude -p`
- anything with administrator rights, and any script piped from the network
- a command with a placeholder in it, such as `<file>`
- a command that names a place outside the repository, such as `..`, `~`, `$HOME` or a full path

### What a command can see

The list above can never be complete, so each command also runs with little within its reach:

| It gets | It does not get |
|---|---|
| A copy of the repository, with no remote | Your repository, or a place to push to |
| An empty home folder and empty temporary folders | Your files, settings and saved sign-ins |
| `PATH`, the language and the system's own variables | Every other variable of yours, whatever its name |
| A neutral name and address for git | Your git settings |
| 120 seconds, after which it and everything it started are stopped | A way to keep running |

This is not a sandbox. A command still runs as you, so a program that is on your `PATH` and knows a full path could write there.

## Rules

### What a run may write

| Refusal | When |
|---|---|
| `no-target`, `partial-explicit-target`, `gap-without-plan`, `plan-without-gap`, `two-targets` | The arguments are not one whole form |
| `gap-not-in-plan`, `plan-of-another-repository` | The plan does not hold the gap, or is about another repository |
| `evidence-no-longer-holds` | The repository no longer has the gap |
| `on-default-branch`, `detached-head` | There is no branch to commit on |
| `default-branch-unknown` | Git does not say which branch is the default. Set `init.defaultBranch` in the repository |
| `run-folder-inside` | The folder for the run's own files is inside the repository |
| `unknown-cell`, `unknown-kind`, `path-unsafe`, `not-documentation`, `wrong-reader` | The target does not fit the documentation map |
| `too-many-pages` | The list holds more than five pages |
| `kind-changes`, `split-from` | A page would change its kind, or belongs to another gap |
| `no-link`, `link` | Nothing leads to the page, or the link is in the wrong place |
| `page-has-changes`, `stray-files` | Someone else's work is in the way, or the run changed a file that is not its own |

### What a page must satisfy

| Rule | The page fails when |
|---|---|
| `K1-one-kind` | It mixes kinds. Each heading that does another job is named |
| `K2-right-kind` | It is not the kind it was listed as, or an existing page changed its kind |
| `K3-split-linked` | It does not link to a page that was split off it |
| `C1-evidence` | A command has no result, failed, did not show what the page expects, or is in a block that cannot be run |
| `C2-never-run` | A command that must never run claims that it ran |
| `C3-record` | The result on the page is not the one that the script recorded at that place |
| `N1-exists` | It names a path, a skill or a skill's flag that does not exist, or it has a code block that never closes |
| `N2-script-flag` | A command uses a flag that its script does not define |
| `D1-dashes` | It holds an em-dash or an en-dash |

### What holds a page back

The screen reads only the lines that a commit would add. It names the rule and the line, and never the value.

| Rule | Holds |
|---|---|
| `credential` | A shape that `/plab-ship`'s screen knows, such as a GitHub token or a private key |
| `local-path` | A path under `_local/`, which nobody else can open |
| `email` | An address that is not in an example domain, such as `example.com` |
| `home-path` | A home folder with a real name in it. `C:\Users\<name>` passes |

A held page stays in your folder, uncommitted. Its link is not added, and a listed page that links to it is held too.

## Files it reads

| File | Purpose | When it is missing |
|---|---|---|
| `.claude/plab-ship.local.md` | The [documentation map](../plab-docs-refresh/reference.md#the-documentation-map): which files are documentation, and for which reader | The layers are detected |
| `references/documentation-guide.md`, in the plugin | What each kind of page is for, and its best practices | The plugin is damaged. Install it again |
| `references/documentation-templates.md`, in the plugin | The outline for each kind | As above |

## Scripts

The skill runs these for you, from its `scripts/` folder. `<run>` is the folder that holds one run's files.

| Script | Does | Exit 0 | Exit 1 | Exit 2 |
|---|---|---|---|---|
| `write-run.py start` | Checks the target and the branch | The run may go on | Refused | An input could not be read |
| `write-run.py pages` | Checks the list of pages before one is written | The list is good | Refused | An input could not be read |
| `run-commands.py` | Runs each command in a throwaway copy, and puts the output on the page | Every command that ran did what its page says | A command failed | The copy could not be made |
| `page-check.py` | Checks the pages with nine rules, after proving that each rule can fail | Every page is clean | A rule failed | A rule could not be proved |
| `write-run.py sweep` | Finds what the new pages made untrue elsewhere | Nothing to fix in this run's pages | A link between this run's pages is broken | An input could not be read |
| `write-run.py reader` | Writes the cold reader's prompt and its throwaway copy | Written, or not needed | Not used | The cold reader's instructions in the [documentation standard](../../../skills/plab-ship/references/documentation-standard.md#the-cold-reader) are not whole |
| `commit-pages.py` | Checks and screens each page, and commits it | Every page was committed | A page was held, or nothing was committed | A screen rule could not be proved |
| `write-run.py report` | Writes the record | Written | Something is unsettled, such as a cold reader's problem | An input could not be read |

`pagelib.py` holds what they share, and `test-write-scripts.py` tests them all on throwaway repositories. Exit 2 never means clean.

You can check any page without the skill. `--kind` is optional:

```text
python <skill>/scripts/run-commands.py --repo . docs/backup.md
python <skill>/scripts/page-check.py --repo . --kind how-to docs/backup.md
```

The first edits the page: it adds the output of each command.

## Agents it starts

| Agent | Model | Reads | When |
|---|---|---|---|
| The [cold reader](cold-reader.md) | Sonnet | The pages that people use, in a throwaway copy, and nothing else | A page is for `human/discover` or `human/use`, or you ask for it |

## Limits

- The throwaway copy is not a sandbox. [What a command can see](#what-a-command-can-see) says what is kept from it and what is not.
- A command that needs your settings, a sign-in or a variable of yours fails here. Mark it `not run`, and say why. The same is true of tools that keep themselves in your home folder, such as Rust's `cargo` when `rustup` installed it.
- A command that ends in an error cannot be shown with its output, because an error fails the check. Error messages on a page are described in prose.
- The screen finds common shapes. It does not find a password written without quotes, such as `password: x`. A clean result does not prove that a page holds nothing private.
- Nothing checks whether the prose is right. The record says so each time.
- The cold reader reads a page once. After a fix, the scripts run again, and the reader does not.
- The kind of a page is judged by its English headings.
- The agent that writes can still misread your code. Review the page before you merge it.
