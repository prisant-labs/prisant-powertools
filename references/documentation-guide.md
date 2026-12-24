# Documentation guide

The types of documentation page, how to structure each one, and what makes one good. It is for a person or an agent about to write, restructure or review a page. Choose the type first, then write from that type's outline.

It works with two other files. [`documentation-templates.md`](documentation-templates.md) has a starting outline for each type. The [examples page](../docs/documentation-examples.md) shows a good page of each type and says what to notice in it. The [documentation standard](../skills/plab-ship/references/documentation-standard.md) says which readers need what, in twelve cells, and is the bar a shipped change must meet. This guide answers the next question: what shape of page meets that need.

"Documentation" here means what a person or an agent reads to use, understand or change a project as it is now. Specs, implementation plans, release plans, roadmaps and idea notes are outside, because they record what was intended at the time and are supposed to age. A decision record is inside, because the decision is still in force.

## Contents

- [Choose the type](#choose-the-type)
- [The eight types](#the-eight-types)
- [Where familiar pages fit](#where-familiar-pages-fit)
- [Structure of a repository's documentation](#structure-of-a-repositorys-documentation)
- [Structure of one skill's documentation](#structure-of-one-skills-documentation)
- [Structure of a page](#structure-of-a-page)
- [Best practices for writing](#best-practices-for-writing)
- [Best practices for examples](#best-practices-for-examples)
- [Best practices for agent documents](#best-practices-for-agent-documents)
- [Keeping documentation true](#keeping-documentation-true)
- [Common failures](#common-failures)
- [Checklist before a page ships](#checklist-before-a-page-ships)
- [Sources](#sources)

## Choose the type

Start from what the reader is doing, not from what you know.

| The reader says | Type |
|---|---|
| "I am new. Take me through it once." | Tutorial |
| "I know what I want. How do I do it?" | How-to |
| "What exactly does this flag, field or file do?" | Reference |
| "Why does it work this way?" | Explanation |
| "What changed, and does it affect me?" | Changelog |
| "Why did you choose this over the alternative?" | Decision record |
| An agent starting any task in the repository | Agent instructions |
| An agent that has been told to run one skill | Skill reference |

When two of the first four rows seem to fit, ask the two questions of the [Diátaxis compass](https://diataxis.fr/compass/). Does the content guide action, or give knowledge? Is the reader studying, or working? The questions work on a whole page or on one sentence.

| | The reader is studying | The reader is working |
|---|---|---|
| **The content guides action** | Tutorial | How-to |
| **The content gives knowledge** | Explanation | Reference |

The same choice as a series of questions:

```mermaid
%% agents first, then the past, then the two compass questions: each answer removes types
flowchart TD
    A{"Who reads it?"}
    A -->|"an agent"| B{"When does it<br/>read the page?"}
    B -->|"at the start<br/>of any task"| AI["Agent instructions"]
    B -->|"when told to<br/>run one skill"| SR["Skill reference"]
    A -->|"a person"| P{"Does it record something<br/>that happened?"}
    P -->|"yes, what changed"| CL["Changelog"]
    P -->|"yes, a choice<br/>between options"| DR["Decision record"]
    P -->|"no"| G{"Does it guide action<br/>or give knowledge?"}
    G -->|"action"| S1{"Is the reader studying<br/>or working?"}
    G -->|"knowledge"| S2{"Is the reader studying<br/>or working?"}
    S1 -->|"studying"| TU["Tutorial"]
    S1 -->|"working"| HO["How-to"]
    S2 -->|"studying"| EX["Explanation"]
    S2 -->|"working"| RE["Reference"]
```

If both types still fit, the content is two pages. Write both and link them.

A decision record and an explanation can both answer "why". Write the record when a choice was made between options, at the time it was made. Write an explanation when the reader needs to understand how something works today, and link it to the records behind it.

## The eight types

The first four come from [Diátaxis](https://diataxis.fr/). The last four cover kinds of file that Diátaxis does not name.

### Tutorial

A lesson that takes a newcomer through one complete, successful experience.

- **Contains, in order:** what the reader will have built at the end, what they need first, numbered steps that each produce something visible, and what to try next.
- **Rules:** [Show a result at every step, say what the reader should notice, and offer no choices](https://diataxis.fr/tutorials/). It must work every time, because a newcomer cannot tell their own mistake from yours.
- **Leave out:** options, alternatives and long explanation. Give one line of reason and a link.
- **Title:** the thing being built, such as "Document your first repository".
- **Best example here:** [Document your first repository](../docs/tutorials/document-a-repository.md). Every step shows the output the reader should see.

### How-to

Directions for a reader who already knows the basics and wants one result.

- **Contains, in order:** the goal in one sentence, what must be true first, the steps, how to tell it worked, and what to do when it does not.
- **Rules:** [Address a real goal, not a feature of the tool](https://diataxis.fr/how-to-guides/). Branches are welcome: "If the branch is behind, update it first."
- **Leave out:** teaching, history, and the full list of options. Link to the reference page.
- **Title:** it says exactly what the page shows, such as "How to ship a branch". A bare topic such as "Shipping" does not.
- **Best example here:** [the `plab-docs-write` guide](../docs/skills/plab-docs-write/README.md). It goes from the first command to what to do when a run stops.

### Reference

A description to look things up in, not to read through.

- **Contains:** every command, flag, field, file, exit code and limit, in one repeated pattern. Include defaults, allowed values and errors.
- **Rules:** [Describe, and only describe, and follow the structure of the thing described](https://diataxis.fr/reference/). Generate it from the code where you can.
- **Leave out:** steps, opinions and reasons. A short example that illustrates an entry belongs here. A walkthrough does not.
- **Title:** the thing described, such as "`plab-ship` reference".
- **Best example here:** [`plab-ship` reference](../docs/skills/plab-ship/reference.md). Every script has the same two parts: its options, then what it reports.

### Explanation

A discussion that makes the reader understand.

- **Contains:** the question it answers, the context, how the parts relate, the alternatives and why they lost, and the limits.
- **Rules:** [Keep it bounded by one "why" question](https://diataxis.fr/explanation/), and give a view. This is the one type where opinion belongs.
- **Leave out:** steps and option tables.
- **Title:** it still reads well with "About" in front of it, such as "The cold reader" or "Architecture overview".
- **Best example here:** [The cold reader](../docs/skills/plab-docs-write/cold-reader.md). It answers one question, why a newcomer tests a page, and it says what that does not prove.

### Changelog

A dated list, newest first, of what changed for the people who use the project.

- **Contains:** an `Unreleased` section, then one section per version with its ISO date, grouped as [Added, Changed, Deprecated, Removed, Fixed and Security](https://keepachangelog.com/en/1.1.0/).
- **Rules:** Write each entry for the reader who is affected. Say what they can do now, or what they must do differently. Leave empty groups out.
- **Leave out:** commit lists, refactors nobody can notice, and changes to internal pages.
- **Title:** `CHANGELOG.md`, at the root.
- **Best example here:** [the changelog](../CHANGELOG.md). The bold first sentence of an entry says what changed for the reader.

### Decision record

One architectural decision, kept after the discussion is over.

- **Contains:** a title naming the problem and the solution, the context, the options considered, and the outcome with its reason. The [MADR template](https://adr.github.io/madr/) marks its other sections as optional: decision drivers, consequences, confirmation, and the pros and cons of each option.
- **Rules:** Write one when the choice is hard to reverse, or when it looks wrong to an outsider. Do not rewrite an accepted record. Supersede it with a new one that links back.
- **Leave out:** trivial choices and implementation detail.
- **Title:** numbered and in kebab case, such as `0003-release-on-merge.md`.
- **Best example here:** [ADR 0003, release on merge](../docs/internal/decisions/0003-release-on-merge.md). It keeps the options that lost, with the reason.

### Agent instructions

The file an agent loads at the start of every session: `AGENTS.md`, `CLAUDE.md`, or a rules file.

- **Contains:** [what the project is, the exact build and test commands, the conventions that are not obvious, and the boundaries](https://agents.md/).
- **Rules:** Every line costs something in every session, so every line must change what an agent does. Give the reason beside any rule a future agent might be tempted to undo.
- **Leave out:** what the agent can read from the code, such as folder listings and dependency lists, and procedures that only some tasks need. Put a procedure in a skill.
- **Size:** Claude Code's documentation says to [aim for under 200 lines](https://code.claude.com/docs/en/memory). Set a fixed limit and let CI enforce it, as `.github/docs-budgets.json` does here.
- **Best example here:** [`AGENTS.md`](../AGENTS.md). Each rule that a later agent might undo has its reason or its date beside it.

### Skill reference

`SKILL.md` and the files under its `references/` folder, read by an agent while it runs that skill.

- **Contains:** in `SKILL.md`, the input, the numbered workflow, the constraints, and a table saying which reference file to load at which step. In a reference file, one subject.
- **Rules:** [Match the detail to the risk](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices). Give the exact command where a mistake is costly, and a direction where judgment is wanted.
- **Leave out:** what any capable model already knows, menus of equal options, and chains of references that lead to more references.
- **Size:** `SKILL.md` stays [under 500 lines](https://agentskills.io/specification). A reference file over 100 lines [starts with a table of contents](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices).
- **Best example here:** [`plab-resolve-open-items`](../skills/plab-resolve-open-items/SKILL.md). Its last table gives each of six reference files a purpose and the step that loads it.

## Where familiar pages fit

These are not extra types. Each one is a page of a type above.

A README, and the `README.md` of a skill, are **entrance pages**: how-to pages with two allowances. The title is the name of the thing, and the page may say briefly what the thing is and when to use something else. Everything longer moves to a linked page.

| Page | Type | Note |
|---|---|---|
| README | How-to | What the project is, how to install it, the first useful run, and links. It is an entrance, so it sends the reader on rather than covering everything |
| Quick start | How-to | The shortest path to a first result. It is usually a section, not a page |
| Worked examples | How-to | One real situation per section, with real output and what to do next. Output with no situation around it belongs beside the entry it illustrates, on the reference page |
| Troubleshooting | How-to | One section per symptom, worded as the reader sees it. It stays inside the how-to page until it outgrows it, and then becomes its own how-to page. A bare list of messages and meanings, with no fixes, is reference |
| FAQ | None | Each answer belongs in the page its question is about. A growing FAQ shows where those pages fail |
| Architecture overview | Explanation | The parts, how they relate and why |
| Configuration or API page | Reference | Generate it where possible |
| Runbook or release procedure | How-to | Steps, checks and rollback |
| Contributing guide | How-to | How to set up, test and propose a change |
| Glossary | Reference | Only for words the project uses in its own way |
| Roadmap | None | It is a plan, so it is outside this guide |
| Release notes | Changelog | Built from the changelog, never written twice |
| Migration guide | How-to | What to do, in what order, for a breaking change |

## Structure of a repository's documentation

Put each page where its reader already looks, and give every subject one home.

| Place | Holds |
|---|---|
| Root | `README.md`, `CHANGELOG.md`, `LICENSE`, and the agent instructions |
| `docs/` | Pages for people who use the project |
| `docs/internal/` | Pages for people who change the project: architecture, decision records, schemas |
| Beside the code | A short README in a folder whose purpose is not obvious from its name |

- **Make every page reachable.** A page that no other page links to does not exist for its reader. Link it from the README, a docs index, or the page the reader was on when they needed it.
- **Give each fact one home.** Two copies of a fact will disagree. State it once and link to it. A few words of repetition are fine when they save the reader a trip.
- **Grow the structure from the pages.** [Diátaxis advises against creating empty sections for the four types](https://diataxis.fr/how-to-use-diataxis/) and against tearing everything down to start again. Improve one page, publish it, and repeat.

## Structure of one skill's documentation

Each skill here is a small product, so it gets a small set of pages, each with one job. In this repository they live in `docs/skills/<name>/`. `scripts/skill-docs-check.py` fails a pull request when a skill lacks one.

| Page | Type | It answers |
|---|---|---|
| `README.md` | How-to | What is this for, when should I not use it, what do I type first, what will I see, and what do I do when it fails? |
| `reference.md` | Reference | What are all the inputs, flags, outputs, files, exit codes, settings and limits? |
| `examples.md` | How-to | What does a real run look like in my situation? |
| Any other page | Explanation | Why does it work this way? Write one only when there is a real "why" question to answer |

- The three pages link to each other, and the repository's README links to the skill's `README.md`.
- `examples.md` holds at least three real runs. At least one shows the skill refusing, finding nothing, or failing, because that is when a reader needs help most.
- The agent side stays in `skills/<name>/`: `SKILL.md`, `references/`, and the committed samples in `examples/` that the checkers run against. The pages for people do not repeat the workflow. They describe what the reader sees.

## Structure of a page

1. **The title** names the goal, the thing or the question, according to the type.
2. **The first two sentences** say what the page is for and who it is for. They let a reader who wants a different page leave at once.
3. **What must be true first** comes before the first step that depends on it.
4. **Headings** let a skimmer find the answer. Use sentence case. Word them as the reader would search for them.
5. **The most common case** comes first, and exceptions follow it.
6. **Links out** sit where the question arises, not in a list at the end.

Split a page when it does two jobs, when its parts have different readers, or when a reader must scroll past most of it every time. Do not split it only because it is long. Join pages that a reader always needs together.

## Best practices for writing

- **Lead with the answer.** Reasons and caveats follow it.
- **Address the reader as "you", in the active voice, in the present tense.** [Google's developer style guide](https://developers.google.com/style/highlights) gives the same three rules.
- **Put the condition before the instruction.** "If the check fails, open the report" saves the reader from acting too soon.
- **Start each step with a verb, and give it one action.** [Say where before what](https://developers.google.com/style/procedures): "In the report, copy the fix."
- **Use one word for one thing.** Do not vary a name for elegance. A reader searches for the word they were given.
- **Define a term where it first appears,** or do not use it.
- **Write link text that says where the link goes.** Never "click here".
- **State the limits.** Say what the tool does not do and does not prove.
- **Give the reason beside the rule.** A rule with no reason is the first thing someone removes.
- **Use a diagram only for a relation that prose makes hard to follow.** The guidance is in [`diagrams.md`](diagrams.md).

## Best practices for examples

- **Run every command you show,** or mark it as not run. An example that has not been run is a claim.
- **Show the real output,** trimmed if it is long, and say that you trimmed it.
- **Say what to notice.** Output with no comment leaves the reader to guess which line matters.
- **Use realistic values,** never real private ones. Use `example.com` for an address.
- **Mark what you did not run,** and say why. A command that pushes, publishes or deletes is the usual reason.
- **Show one failure.** A reader who has only seen success does not know what a problem looks like.
- **Keep the sample in the repository** where a checker can use it, so that a change which breaks the example also breaks a test.

## Best practices for agent documents

- **Put the trigger in the description.** A skill's `description` says [what it does and when to use it](https://agentskills.io/specification), in the third person, with the words the user would say. It can hold 1,024 characters.
- **Say when not to fire.** A skill that answers the wrong request is worse than one that stays quiet.
- **Put the key instructions first.** After a long conversation is compacted, Claude Code keeps [only the first 5,000 tokens of each skill it had loaded](https://code.claude.com/docs/en/skills).
- **Link every reference file directly from `SKILL.md`,** and say at which step to read it. An agent may read only part of a file that it reaches through another file.
- **Say whether a script is to be run or read.**
- **Enforce what must always happen.** A document is advice. A hook, a checker or a CI step is a rule.
- **Test the document.** Give it to a fresh agent with no other context and ask it the questions that matter. A wrong answer is a gap in the document.

## Keeping documentation true

[Incorrect documentation is often worse than missing documentation](https://www.writethedocs.org/guide/writing/docs-principles/), because the reader acts on it.

- **Change the page in the same branch as the code.** Afterwards, nobody remembers which pages mentioned it.
- **Search for what the change made false:** the old name, the old flag and the old count.
- **Avoid facts that expire.** A count, a version number and "currently" each need someone to update them. Link to the place that holds the value, or let a check compare them.
- **Let a script check what a script can check.** In this repository, `lib/docs-check.py` finds missing paths, unknown flags and stale counts on every pull request.
- **Delete a page nobody needs.** Every page kept is a page to keep true.

## Common failures

| What you see | What it does to the reader | What to do |
|---|---|---|
| A quick start that stops to list every flag | They lose the thread of the steps | Move the flags to the reference page and link to it |
| A reference page that argues for the design | They cannot tell what is true from what is preferred | Move the reasons to an explanation or a decision record |
| A tutorial with options | A newcomer cannot choose, so they stop | Pick one path |
| "See the code for details" | They asked the page because they did not want to | Write the detail, or link to the exact file |
| A heading such as "Overview" or "Miscellaneous" | They cannot find anything by skimming | Name the content |
| Steps with no expected result | They do not know whether to go on | Say what they should see |
| The same table in two files | They find the one that is out of date | Keep one and link to it |
| Praise such as "powerful" or "simple" | They trust the page less | Say what it does |
| An example with invented output | It fails on first use, and they stop trusting the rest | Run it and paste the result |

## Checklist before a page ships

1. Can you name its type in one word, and does every section belong to that type?
2. Do the first two sentences say what it is for and who it is for?
3. Has every command been run, or marked as not run with the reason?
4. Does every path, flag and name on the page exist?
5. Does it say what success looks like, and what to do on failure?
6. Does another page link to it?
7. Does it repeat a fact that has a home elsewhere?
8. Could someone who has read nothing else follow it? For a page that people rely on, ask a [cold reader](../skills/plab-ship/references/documentation-standard.md#the-cold-reader).

## Sources

These pages were read on 2026-12-15. The rules above restate them in this repository's words. Where a rule has no link, it is this repository's own.

| Source | Used for |
|---|---|
| [Diátaxis](https://diataxis.fr/) | The first four types, the compass, and working in small steps |
| [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/) | Changelogs |
| [MADR](https://adr.github.io/madr/) | Decision records |
| [AGENTS.md](https://agents.md/) and [Claude Code memory](https://code.claude.com/docs/en/memory) | Agent instructions |
| [Agent Skills specification](https://agentskills.io/specification), [skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) and [Claude Code skills](https://code.claude.com/docs/en/skills) | Skill reference files |
| [Google developer documentation style guide](https://developers.google.com/style/highlights) | Writing and procedures |
| [Write the Docs principles](https://www.writethedocs.org/guide/writing/docs-principles/) | Keeping documentation true and reachable |
| [Make a README](https://www.makeareadme.com/) and [the Good Docs Project templates](https://www.thegooddocsproject.dev/template) | Where familiar pages fit |

The Diátaxis pages read give no rule for an entrance page. Treating a README as a how-to with two allowances, and giving each skill three pages, are this repository's choices. The second is a recorded decision, "How a skill's documentation is divided" (D9), in [the docs plan spec](../docs/internal/release-plans/_unassigned/DS-01_docs-plan/spec.md).
