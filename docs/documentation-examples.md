# Documentation examples

A good page of each type, and a sample of what each docs skill produces. Use it to see what a type looks like before you write one, or to judge what a skill gave you.

Every page here does a real job in this repository, and none was written to be an example. The [documentation guide](../references/documentation-guide.md) has the rules for each type, and [How the docs skills work](how-the-docs-skills-work.md) has the reasons.

## Tutorial

**Page:** [Document your first repository](tutorials/document-a-repository.md)

```text
Notice that you had to be told that command. Tally's README does not give it. That is the kind of gap we are going to find.
```

- Each step ends with something the reader can see, and the page says what to notice in it.
- It offers no choices. The one table of problems comes after the last step.
- The reader breaks the page on purpose in step 5, so the third skill has a real fault to correct.

## How-to

**Page:** [the `plab-docs-write` guide](skills/plab-docs-write/README.md)

```text
| `REFUSED on-default-branch` | Pages are committed as they are finished, and `main` should only get reviewed work | Say yes to the branch the skill offers, or create your own |
```

- The quick start comes first, and "When to use something else" sends the wrong reader away early.
- Each problem is named by the exact words on the screen, because that is what a stuck reader searches for.
- It explains only the options that a first run needs, and links to the reference page for the rest.

## Reference

**Page:** [`plab-ship` reference](skills/plab-ship/reference.md)

```text
| `--no-fetch` | A flag | The skill fetches | Skips `git fetch`, which would otherwise hang when the remote cannot be reached. The comparison with the remote then becomes a named gap |
```

- Every argument has the same four facts: its values, its default, its effect and its name.
- It says what happens when a flag is left out, which is what most readers came to check.
- It gives no advice on when to ship. That is in the guide.

## Explanation

**Page:** [The cold reader](skills/plab-docs-write/cold-reader.md)

```text
A reviewer who knows the project fills each hole without noticing it. They read "run the tool", and they know which folder to be in. A newcomer stops there.
```

- It starts from one question, whether a newcomer can use the page, and every section serves it.
- It gives the options that lost, and what each would have cost.
- It ends with what the idea does not prove.

## Changelog

**Page:** [the changelog](../CHANGELOG.md)

```text
`/plab-docs-plan` finds what is missing, `/plab-docs-write` writes a page and tries its commands, and `/plab-docs-refresh` finds and corrects what is no longer true.
```

- Look at the newest releases, from 0.18.0 up. Older ones were written before the guide, and follow it less closely.
- An entry starts with what changed for the reader, in bold, and puts the details after it.
- The release opens with a paragraph that says who needs to update.

## Decision record

**Page:** [ADR 0003, release on merge](internal/decisions/0003-release-on-merge.md)

```text
- Bad: a bad release is a published version, so the undo is a new patch release rather than deleting a tag.
```

- It lists the bad consequences beside the good ones, so nobody has to rediscover them.
- Each option that lost has its reason, which stops the same discussion from starting again.
- The title holds the decision, so a list of titles is already useful.

## Agent instructions

**Page:** [`AGENTS.md`](../AGENTS.md)

```text
Measured 2026-08-27: a one-word edit inside a 75-column hard-wrapped paragraph produces a 4-line diff, against 1 line for either one-paragraph-per-line or one-sentence-per-line, because the reflow cascades.
```

- The rule about line breaks carries its measurement. An agent that is tempted to undo it can see what it would cost.
- It gives the exact command that runs the tests, and a section says what the checks do not prove.
- It points to longer pages and does not copy them, because every session pays for its length.

## Skill reference

**Page:** [`plab-resolve-open-items`](../skills/plab-resolve-open-items/SKILL.md)

```text
Silence about an item accepts nothing: an omitted D stays unanswered, an omitted Q proceeds on its stated default, and an omitted T stays open.
```

- It says when not to run, with the words that someone would type in each case.
- The rules with no room for judgment are exact, like the one above. Wording is left to the agent.
- Its last table says which file to read at which step, so the agent does not load them all.

## What each skill produces

| Skill | A full sample | A real run |
|---|---|---|
| `/plab-docs-plan` | [A plan with 16 gaps](../skills/plab-docs-plan/examples/sample-plan/2026-12-15_sample-repo_docs-plan.md) | [Its examples](skills/plab-docs-plan/examples.md) |
| `/plab-docs-write` | [How to undo a bad change](internal/undo-a-change.md), a page in this repository | [Its examples](skills/plab-docs-write/examples.md) |
| `/plab-docs-refresh` | [A report with corrected, open and declined findings](../skills/plab-docs-refresh/examples/sample-report/report.md) | [Its examples](skills/plab-docs-refresh/examples.md) |

The plan and the report describe a made-up repository with faults planted in it, because the skills' own checkers are tested on them. They show the full layout, and a real one is usually shorter.

To see the notes that record how each command on a written page was tried, open the page's source. They are comments, so they do not show when the page is displayed.

## Before and after

The sample project in the tutorial starts with [this README](tutorials/examples/tally/README.md). It says what the tool does and what it needs, and every word is true. It never says what to type.

[The first run of `/plab-docs-write`](skills/plab-docs-write/examples.md#how-to-fill-a-gap-from-a-plan) shows part of the page that replaced it. The reader now has one command, its real output, and a way to tell whether it worked.
