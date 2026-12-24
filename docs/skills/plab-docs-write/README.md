# plab-docs-write

**Version:** 1.0.0
**Source:** [`skills/plab-docs-write/`](../../../skills/plab-docs-write/)

Write a documentation page that is true. The skill runs the commands on the page and puts their real output there, or says why one was not run. It asks an agent that has never seen the project to follow the pages that new users read, and it commits each page on your branch. Every option, rule and limit is in the [reference](reference.md), and real runs are in the [examples](examples.md).

The skill runs only when you type its name. It never pushes, merges or releases. To learn it together with the other two docs skills, on a small sample project, follow the [tutorial](../../tutorials/document-a-repository.md). A [diagram](../plab-docs-plan/README.md#how-to-use-the-three-docs-skills-together) shows how the three fit together.

## Quick start

1. Find out what to write. Run [`/plab-docs-plan`](../plab-docs-plan/README.md), and choose a gap from the plan it saves.

2. Create a branch, or let the skill offer you one:

   <!-- expect: no output -->
   ```bash
   git switch --quiet --create docs/quick-start
   ```
   <!-- ran: exit 0, matched -->

3. In Claude Code, name the plan and the gap:

   ```text
   /plab-docs-write --plan _output/plab-docs-plan/2026-12-15_tally_docs-plan.md --gap gap-07
   ```

4. Read the list of pages that the reply shows. The skill does not wait for an answer, so interrupt it if a page does not belong.

5. Read the report. It names each page with its commit, everything that was not proved, and what to do next.

6. Read the pages themselves. The skill proves commands and paths, and only you can judge the rest.

When you already know what you want, name the target instead of a gap:

```text
/plab-docs-write --cell human/use --kind how-to --path docs/backup.md
```

The cell says who the page is for and what they need, and the kind is one of the [eight types](../../../references/documentation-guide.md#the-eight-types) of page. The [reference](reference.md#arguments) lists the values.

## When to use it

- A plan shows a gap that you want filled.
- You added a feature, and people need a page about it.
- A page needs a new section, and its examples must be real.

## When to use something else

| You want | Use |
|---|---|
| To know which page to write | [`/plab-docs-plan`](../plab-docs-plan/README.md) |
| To correct pages that are no longer true | [`/plab-docs-refresh`](../plab-docs-refresh/README.md) |
| A guide to a tool or a subject outside your repository, in four formats | [`/plab-guide`](../plab-guide/README.md) |
| To write down what to build | [`/plab-spec`](../plab-spec/README.md) |
| To merge the branch when the pages are done | [`/plab-ship`](../plab-ship/README.md) |

## How to tell it worked

- `git log` shows one commit for each page, such as `docs(readme): add a quick start to the README`.
- The page shows each command with its real output.
- The report says how many pages were committed, and ends with what nobody has proved.
- `git status` shows no uncommitted page, unless one was held.

## Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| `REFUSED on-default-branch` | Pages are committed as they are finished, and `main` should only get reviewed work | Say yes to the branch the skill offers, or create your own |
| `REFUSED gap-without-plan` | Two plans can use one id for different pages | Add `--plan` with the plan's path |
| `REFUSED evidence-no-longer-holds` | The page was written, or the repository changed, after the plan was made | Run `/plab-docs-plan` again and use the new plan |
| `REFUSED too-many-pages` | The subject needs more than five pages, which is too much to review at once | Choose one part from the split the skill proposes |
| `HELD`, with a rule and a line | The page holds something private: a credential, a `_local/` path, an email address or a home folder | Remove it and run the skill again, or commit the page yourself if it is meant to be there |
| `FAILED`, with a command | The command exited with an error, or its output does not hold the words the page promises | The skill fixes the page, or tells you that the program is wrong |
| The page says `not run` next to a command | It would publish, install, cost money or touch something outside the project | Run it yourself once, to be sure it is right |
