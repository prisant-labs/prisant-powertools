# Documentation templates

A starting outline for each type of page in the [documentation guide](documentation-guide.md). Copy one, replace everything in angle brackets, and delete any section that does not apply. Do not leave a heading with nothing under it. Two sections always apply to a how-to page: how to tell it worked, and what to do when it does not.

The outlines are defaults, not forms. Keep the order, because each section depends on the one before it. Change the headings to the words your reader would search for.

## Contents

- [Tutorial](#tutorial)
- [How-to](#how-to)
- [Reference](#reference)
- [Explanation](#explanation)
- [Changelog entry](#changelog-entry)
- [Decision record](#decision-record)
- [Agent instructions](#agent-instructions)
- [Skill reference](#skill-reference)
- [A skill's three pages](#a-skills-three-pages)
- [Repository README](#repository-readme)

## Tutorial

````markdown
# <The thing the reader will build>

In this tutorial, we will <build one concrete thing>. At the end you will have <the visible result>.

You need <prerequisites, each with a way to check it>.

## 1. <First small result>

<One sentence of context.>

```bash
<command>
```

The output should look like this:

```text
<real output>
```

Notice <the one line that matters>.

## 2. <Next small result>

## What you built

<Two sentences on what now exists, and a link to the how-to page for real use.>
````

## How-to

````markdown
# How to <reach one goal>

This page shows how to <goal>, for <who already knows what>.

## Before you start

- <A condition, and how to check it>

## Steps

1. <Verb> <one action>.

   ```bash
   <command>
   ```

2. If <condition>, <verb> <action>.

## How to tell it worked

<What the reader sees, and where.>

## When it does not work

| What you see | Why | What to do |
|---|---|---|
| <The exact message, copied from a real failure> | <Cause> | <Action> |
````

## Reference

````markdown
# <Thing> reference

<One sentence that says what the thing is.> To use it, see [<how-to page>](<link>).

## Synopsis

```text
<command> <required> [--optional <value>]
```

## Options

| Option | Values | Default | Effect |
|---|---|---|---|
| `<flag>` | <allowed values> | <default> | <what it changes> |

## Output

| File or field | Contents |
|---|---|

## Exit codes

| Code | Meaning |
|---|---|

## Limits

- <What it does not do or does not prove>
````

## Explanation

````markdown
# <The subject, so that "About <subject>" reads well>

<The question this page answers, and the short answer.>

## <The problem it solves>

## <How the parts relate>

## <Why this way and not another>

<Each alternative that was considered, and why it lost.>

## <What it does not solve>
````

## Changelog entry

````markdown
## [Unreleased]

### Added

- **<What the reader can now do>.** <How to use it, in one or two sentences.>

### Changed

- **<What behaves differently>.** <What it did before, and what the reader must do, if anything.>

### Fixed

- **<What was wrong, as the reader saw it>.** <What happens now.>
````

## Decision record

Name the file with the next number and the title in kebab case, such as `0004-store-logs-locally.md`.

````markdown
---
status: <proposed, accepted, rejected, deprecated or superseded by NNNN>
date: <YYYY-MM-DD>
decision-makers: [<who>]
---

# <The problem and the chosen solution, in one line>

## Context and Problem Statement

<What forced a choice, and what would happen without one.>

## Considered Options

- <Option 1>
- <Option 2>

## Decision Outcome

Chosen option: "<option>", because <reason>.

### Consequences

- Good, because <effect>
- Bad, because <cost that was accepted>
````

## Agent instructions

````markdown
# AGENTS.md

<What the project is, in two sentences.>

## Commands

- Test: `<exact command>`
- Build: `<exact command>`

## Conventions

- <A rule that is not obvious from the code>, because <reason>.

## Boundaries

- Never <action>, because <consequence>.
- Ask before <action>.

## Where to look

- <Subject>: `<path>`
````

## Skill reference

`SKILL.md`:

````markdown
---
name: <folder-name>
description: <What it does, in the third person. Use when <the words a user would say>. Do NOT use for <the nearest wrong request>.>
---

# <Skill>

<What a run produces, in one or two sentences.>

## Input

| Input | Default | Options |
|---|---|---|

## Workflow

1. <Verb> <action>. Run `scripts/<name>.py` once. On exit 2, report and stop.
2. Read `references/<file>.md`, then <action>.

## Constraints

- Never <action>.

## References

| File | Read it at |
|---|---|
````

A file under `references/`: a title, one sentence saying when to read it, a table of contents if it passes 100 lines, then one subject.

## A skill's three pages

The set each skill has under `docs/skills/<name>/`.

`README.md`, an [entrance page](documentation-guide.md#where-familiar-pages-fit):

````markdown
# <skill-name>

**Version:** <X.Y.Z>
**Source:** [`skills/<name>/`](../../../skills/<name>/)

<What it does for you, in two sentences.> Every flag and file is in the [reference](reference.md), and real runs are in the [examples](examples.md).

## Quick start

1. <What must be true first.>
2. Type:

   ```text
   /<skill-name>
   ```

3. <What you see, and what to do with it.>

## When to use it

## When to use something else

| You want | Use |
|---|---|

## How to tell it worked

## Troubleshooting

| What you see | Why | What to do |
|---|---|---|
````

`reference.md`, a reference, follows the [reference](#reference) outline, with sections for its arguments, outputs, files read, settings, scripts with their exit codes, agents it launches with their models, and limits.

`examples.md`, a how-to with one section per real situation:

````markdown
# <skill-name> examples

Real runs, with their real output. <Where they were run, and on what date.>

## How to <handle a common situation>

<The situation, in one sentence.>

```text
<what was typed>
```

```text
<real output, trimmed; say so if it was>
```

<What to notice, and what to do next.>

## How to <read a run that refused, found nothing or failed>
````

## Repository README

````markdown
# <Project>

**<What it does, in one line.>**

<Who it is for, and what it is not for.>

## Install

## First run

<The shortest path to one useful result, what the reader will see, and what to do if they do not see it.>

## What is in it

<A list of links, each with one line.>

## Getting help and contributing

## License
````
