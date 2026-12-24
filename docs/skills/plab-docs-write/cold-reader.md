# The cold reader

Can someone who has never seen this project use the page? The person who wrote it cannot answer that, because they already know what it leaves out. The cold reader is an agent that knows nothing about the project. It is told to read the page and nothing else, and it does what the page says.

## Why a newcomer, and not a reviewer

A reviewer who knows the project fills each hole without noticing it. They read "run the tool", and they know which folder to be in. A newcomer stops there.

An agent that has just written the page has the same problem. It has read the code, so it would answer every question correctly, from the code and not from the page. That is why the cold reader starts with an empty context, and why the skill never answers in its place.

Other checks cannot do this job. A script can prove that a command runs and that a path exists. It cannot see that a page never says who the tool is for.

## How it works

The reader gets a throwaway copy of the repository and the paths of the pages to read. It must answer five questions from those pages alone, and quote the line it relied on:

1. What is this for, and who is it for?
2. When should I not use it?
3. What exactly do I run first?
4. What should I see when it worked?
5. What do I do when it fails?

Then it follows the quick start as it is written, inside the copy. It names a step that would change something outside the copy, and does not run it. It reports each question that it could not answer and each step that did not behave as written. It does not suggest improvements, because suggestions have no end and gaps do.

The exact instructions are in the [documentation standard](../../../skills/plab-ship/references/documentation-standard.md#the-cold-reader), which `/plab-ship` uses too. There is one copy, and a script takes it from there for each run.

## Which pages get it, and why not all

The five questions are the questions of someone who wants to use something. They fit a README, a how-to page and a quick start: the pages for people who discover a tool or start to use it.

They do not fit the rest. An explanation has nothing to run first, and a page for maintainers may assume what a newcomer does not know. A reader that asks the wrong questions reports problems that are not there, and people stop reading the report. So the other pages get a cold reader only when you ask.

The maintainer chose this over reading every page and over reading only on request. Reading every page costs an agent for questions that cannot be answered. Reading only on request means that nobody asks on the day it matters.

## The other cold reader, for agents

Agents read documentation too, and they start from `AGENTS.md`. [`/plab-docs-plan`](../plab-docs-plan/reference.md) gives that one file to a Haiku agent and asks where to find things, such as the tests or the rules for a release. A question that it cannot answer becomes a gap in the plan.

The two readers test different things. This one asks whether a person can use a page. That one asks whether an agent can find its way from a single file. It uses a smaller model because finding a line and naming a path is a simpler job than following a page.

## What it costs

The reader is one Sonnet agent for each run, however many pages the run has. In the first real run it cost $0.20 and found two faults in a README of 70 lines: the page never said who the tool was for, or when not to use it. Every command on that page had already passed. The [examples](examples.md) show the run.

Sonnet is enough, because the job needs a careful reader and not a clever one. A stronger model is also better at guessing what the author meant, which is the last thing wanted here.

## How to read its report

The run's record has a table with one row for each problem:

| Result | Means |
|---|---|
| `fixed` | The page was changed, and the scripts checked it again. The reader did not read it a second time |
| `stays: <reason>` | The page was left as it is. Read the reason, and decide whether you agree |

"It answered all five questions, and every step behaved as written" is a good sign and not a proof. It means that one careful newcomer got through. `Not run: <reason>` means that nobody new has tried the page, so try it yourself, or ask a colleague to.

## What it does not prove

- **That the page is true.** A clear page can be wrong, and a newcomer cannot tell.
- **That people will find it.** The reader is handed the page. The link from the README is checked by a script.
- **That every reader will manage.** An agent knows its way around a terminal. Someone who does not may still get stuck.
