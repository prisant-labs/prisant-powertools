# How the docs skills work

What do [`/plab-docs-plan`](skills/plab-docs-plan/README.md), [`/plab-docs-write`](skills/plab-docs-write/README.md) and [`/plab-docs-refresh`](skills/plab-docs-refresh/README.md) count as good documentation, and why do they work the way they do? This page answers that for someone deciding whether to use them, or whether to hold their own project to the same standard. To try them instead, follow the [tutorial](tutorials/document-a-repository.md).

## Why documentation fails

A page can let its reader down in five ways, and each one needs a different remedy. That is the idea behind the whole design.

| What is wrong | What the reader meets | What answers it |
|---|---|---|
| The page does not exist | Silence, and then a guess | `/plab-docs-plan` asks twelve questions of the repository and lists what is missing |
| The page does several jobs at once | Steps buried in options and history | Each page should do one job, and have one of eight types. A checker names the headings that belong to another |
| The page was never true | A command that fails on the first try | `/plab-docs-write` runs the commands and puts their real output on the page |
| The page is no longer true | Instructions for last year's version | `/plab-docs-refresh` compares pages with the repository and corrects what it can prove |
| The page is true, and a newcomer still gets stuck | A word nobody explained | The [cold reader](skills/plab-docs-write/cold-reader.md), an agent that has never seen the project, tries the page |

One tool that promised "better documentation" would hide which of these it had dealt with. A tidy page can be false, and a true page can be impossible to follow.

## The outcome it aims for

Documentation is good enough when four things are true for each reader. They can find that the thing exists. They can use it correctly the first time. They can learn why it is the way it is. They can tell whether it worked, and recover when it did not.

There are three readers, because they need different things. A person who uses the project wants a result. A person who changes it wants the commands and the reasons. A coding agent reads `AGENTS.md` before anything else, and does what it says.

Three readers with four needs make the twelve questions, or cells, of the [documentation standard](../skills/plab-ship/references/documentation-standard.md). `/plab-ship` asks the same twelve of each change before it merges, so the bar for one branch and the bar for the whole repository are the same.

## Why there are two standards

The twelve cells say what must exist. They do not say what a page should look like. For that, the skills use [Diátaxis](https://diataxis.fr/), which sorts pages by what the reader is doing: learning, reaching a goal, looking something up, or understanding.

Diátaxis alone was not enough, for three reasons:

- **It names four types, and a repository holds more.** The [documentation guide](../references/documentation-guide.md#the-eight-types) adds changelogs, decision records, agent instructions and skill references.
- **It does not look for what is missing.** It improves the pages you have.
- **It does not check whether a page is accurate.** Its authors say so: ["Diátaxis cannot address functional quality in documentation"](https://diataxis.fr/quality/). Functional quality is their name for accuracy, completeness and the like.

So the cells find the gap, Diátaxis gives the page its shape, and scripts test the claims.

## Why scripts decide and models advise

Anything that a script can settle, a script settles: whether a path exists, whether a command runs, which gap comes first. The list of missing pages then does not depend on how a model felt about them. One part can vary: an agent answers questions from `AGENTS.md` alone, and each wrong answer adds to the list.

Models do what scripts cannot. One writes the prose. One sorts pages whose type is unclear. One plays the newcomer. Their work is marked as judgment in every report, and a correction that rests on judgment waits for your yes.

The price is that scripts are literal. They match headings and file names, so a good page under an unusual heading can be reported as missing. That trade is deliberate: a wrong gap costs you a glance, and a confident wrong edit costs you your trust in the page.

## Why there are three skills and not one

The first design was one skill with three modes. The maintainer found one command with many states harder to operate than three that each do one thing. Three names also make a promise that a mode cannot: the skill called "plan" has no way to edit a page.

They do not call each other. Each stops with its result, so you can read a plan before anything is written, and a page before anything is merged.

## Pages that fit none of the types

The guide says [where familiar pages fit](../references/documentation-guide.md#where-familiar-pages-fit), and most do. A runbook is a how-to, a glossary is a reference, and an architecture overview is an explanation.

Some files are not documentation in this sense. A specification, a roadmap or a proposal records what someone intended at the time, and it is supposed to age. Correcting it would falsify the record. The report written after an outage is the same kind of record. The skills leave out the folders where this plugin keeps such files. If yours are elsewhere, name them on the `not-docs` line of the [documentation map](skills/plab-docs-refresh/reference.md#the-documentation-map).

When a documentation page fits no type, the plan lists it as unclassified and moves on. That is not counted as a gap. You cannot add a type of your own. More types would make the one-job rule weaker, because almost any mixture could claim a name.

## Folders inside folders

The skills read a page's type from its headings, or from a folder name such as `tutorials`. How deep it sits makes no difference, so a page four folders down is read like any other. The skills follow the folders you have. They do not create a folder for each type, because [Diátaxis warns against empty structures](https://diataxis.fr/how-to-use-diataxis/) that wait to be filled.

A repository that holds several packages is harder, and here the skills are weak. They look in the root and in `docs/` unless the documentation map names more, and they grade the repository as a whole. One well-documented package can hide another that has nothing. The [limits of the plan](skills/plab-docs-plan/reference.md#limits) say what to do about it.

## What it does not solve

- **A complete plan is not good documentation.** It means that a page exists for each question. Whether the page is any good needs a reader.
- **Passing every check is not proof.** Commands and paths are tested. A sentence that misreads the code is not, and the report of each run says so.
- **The cold reader is one reader.** It is patient, it knows a terminal, and it reads each page once.
- **It does not decide what matters.** A small script does not need twelve complete cells. The plan lists, and you choose.

The [examples page](documentation-examples.md) shows what the result looks like: a good page of each type, and a complete sample of what each skill produces.
