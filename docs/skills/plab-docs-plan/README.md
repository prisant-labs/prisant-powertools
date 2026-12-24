# plab-docs-plan

**Version:** 1.0.0
**Source:** [`skills/plab-docs-plan/`](../../../skills/plab-docs-plan/)

Find out what documentation your repository is missing, and what to write first. Every option, rule and limit is in the [reference](reference.md), and real runs are in the [examples](examples.md).

The skill runs only when you type its name. It writes a plan and no documentation. To learn it together with the other two docs skills, on a small sample project, follow the [tutorial](../../tutorials/document-a-repository.md).

## Quick start

If you do not have the plugin yet, [install it](../../../README.md#-quick-start) first.

1. In Claude Code, open the repository and type:

   ```text
   /plab-docs-plan
   ```

2. Read the reply. It says how many gaps there are, what to write first, and the first five gaps with their reasons.

3. Open the plan it names, under `_output/plab-docs-plan/`. The Gaps table lists every page to write, in order.

4. Write the first page. The **Kind needed** column says what type of page it is, and the [documentation templates](../../../references/documentation-templates.md) have an outline for each type.

5. Run the skill again. The gap you closed is gone, and every other gap keeps its id.

To plan for a repository that you do not have open, give its folder: `/plab-docs-plan ../other-project`. The plan is saved in the project you are in.

## When to use it

- You start or take over a repository, and want to know what its readers lack.
- You have an hour to write documentation, and want to spend it on the right page.
- You added skills or commands, and want to know which have no page.

## When to use something else

| You want | Use |
|---|---|
| To find statements that are no longer true | [`/plab-docs-refresh`](../plab-docs-refresh/README.md) |
| To know what is wrong with a whole repository, and not only its documentation | [`/plab-audit`](../plab-audit/README.md) |
| To learn what makes a good page of each type | The [documentation guide](../../../references/documentation-guide.md), and the [examples page](../../documentation-examples.md), which shows one of each |
| To know why the docs skills work the way they do | [How the docs skills work](../../how-the-docs-skills-work.md) |

## How to use the three docs skills together

Start with whichever skill matches what you know. This one finds missing pages, [`/plab-docs-write`](../plab-docs-write/README.md) writes them, and [`/plab-docs-refresh`](../plab-docs-refresh/README.md) corrects the ones that are no longer true.

```mermaid
%% top to bottom: the usual order; the arrows back up are why it is a loop and not a list
flowchart TD
    P["/plab-docs-plan<br/>finds missing pages"]
    Y(["You already know<br/>which page you want"])
    W["/plab-docs-write<br/>writes the pages"]
    B["Your branch<br/>you review and merge"]
    F["/plab-docs-refresh<br/>corrects old pages"]
    P -->|"a gap id"| W
    Y -->|"a cell, a kind and a path"| W
    W -->|"one commit for each page"| B
    W -.->|"names older pages<br/>it made untrue"| F
    B -->|"later, the<br/>project changes"| F
    F -->|"commits<br/>corrections"| B
```

After you merge, plan again: the gap you filled is gone from the new plan. None of the three pushes, merges or starts another, so you decide when to run the next one.

## How to read the plan

The plan asks twelve questions: what each of three readers needs at each of four depths.

| Reader | Is |
|---|---|
| human | Someone who uses the project |
| technical | Someone who changes the project |
| agentic | A coding agent that works in it |

| Depth | Asks |
|---|---|
| discover | Does the reader know that it exists? |
| use | Can they do it correctly the first time? |
| understand | Is the reason recorded? |
| trust | Can they confirm that it worked, and recover when it did not? |

Each pair, such as `human/use`, is a **cell**. It is `present`, `partial` or `absent`, and the plan names the files it counted. Gaps are in order of depth, because nobody needs the reasons for something they cannot find.

You do not have to fill every gap. A small script may never need a decision record. The plan says what is missing, and you decide what matters.

## How to ask an agent questions about another repository

The plan can test whether an agent finds its way in your repository after reading `AGENTS.md` alone. The committed questions are about this plugin, so in your repository they are not asked until you write your own:

1. Copy [`routing-questions.json`](../../../skills/plab-docs-plan/references/routing-questions.json) into your repository, and delete the `applies_to` line.
2. Replace the questions. Ask what an agent gets wrong when it guesses, such as "What command runs the tests?". In `expect`, put the words that a right answer must hold, as a list of lists: `[["make test"]]`. The [reference](reference.md#routing-questions) explains each field.
3. Run `/plab-docs-plan --questions <your file>`.

Each question that is answered wrongly becomes part of a gap for `AGENTS.md`.

## How to tell it worked

- The reply names a plan file, and the plan begins with an answer of one or two sentences.
- The skill runs its own checker, which ends with `CLEAN: canary proved, <plan> satisfies every rule`. "Canary proved" means that the checker first caught a planted mistake, so its answer can be trusted.
- `git status` shows no change, unless you let the skill save a documentation map. The skill asks before it writes to an `_output/` folder that git does not ignore.

## Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| `BROKEN: git rev-parse failed: fatal: not a git repository` | The skill reads tracked files only | Open a git repository, or run `git init` and commit your files |
| `BROKEN: <folder> is inside a git repository, not its root` | Half a repository would give a wrong plan | Give the repository's top folder |
| A gap for something you have | A script matches headings and file names, so it can miss a page with an unusual heading. It also reads only files that git tracks | Commit the file, or use a common heading such as "Quick start" or "Troubleshooting". If the page is fine as it is, ignore the gap |
| A cell marked present by a page that does not help | The script checks that a page exists and says something, and not that it is good | Read the files the cell names. The plan lists them for this reason |
| `The kind of N pages, marked uncertain in the inventory` | The helper that settles page kinds did not run, or there were more than 40 such pages | The gaps are still right. Run again if you need the kinds |
| The plan lists files that are not documentation, or misses some | The repository has no [documentation map](../plab-docs-refresh/reference.md#the-documentation-map), the file that says which pages are documentation and for whom, so the skill guessed | Let the skill save the map it proposes, then edit that file |
