# plab-strategy-brief reference

Arguments, output, rules and limits of the skill. To use it, see [the guide](README.md). For real output, see the [examples](examples.md).

## Synopsis

```text
/plab-strategy-brief <your raw notes> [--out <path>]
```

The skill takes no flags except `--out`. Its argument hint is `[paste raw thinking]`. It runs when you type its name, and Claude Code can also choose it when you ask to think something through, as the list below shows.

| Input | Meaning |
|---|---|
| Raw notes | Anything you type or paste after the name, including typos, half sentences and several requests in one message. With two or more threads, the skill begins at once. If the notes are too vague to start from, it asks one question |
| `--out <path>` | Where to write the brief. A path ending in a file name is used as given. A folder gets `<slug>-<YYYY-MM-DD>.md` inside it. You can also say "output to ..." or "write to ..." |
| "as a chat artifact only" or "do not save" | The brief is not written to disk |

Phrases that start it without the name: "help me think through", "brain dump", "summarize and expand", "make sense of this", "strategy primer", "structured analysis", and "80/20 analysis". It also starts when you combine requests for pros and cons, approaches and a recommendation, or when you paste stream-of-consciousness text that needs structure.

## Output

| Output | Where | Tracked by git |
|---|---|---|
| The brief | `_output/plab-strategy-brief/<slug>-<YYYY-MM-DD>.md`, under the folder where the session started | No. The folder is meant to be gitignored |

The slug is three to six words about the topic, in lowercase with hyphens. The `_output/` folder is shared with the plugin's other skills that write documents, such as [`plab-guide`](../plab-guide/README.md). The brief is a standalone markdown document that can be saved, shared and read later. The skill also summarizes it in its reply. It writes only the brief.

### The seven sections

Every brief has all seven sections. Their length scales with the size of your notes, and a section that adds nothing is kept to a sentence or two.

| # | Section | Holds | Words |
|---|---|---|---|
| 1 | What I Understand | Your input restated in order: the threads, the assumptions you did not say, and the gaps | 100 to 300 |
| 2 | Problem Space | Why it matters now, what "solved" looks like, who is affected, adjacent problems, and the job the solution is hired to do when that applies | 200 to 500 |
| 3 | Analysis | The five core lenses, then two to four situational lenses chosen for the problem | 300 to 800 |
| 4 | Approaches | Two to four different paths. Each has a summary, a breakdown, pros, cons, risks, effort and a commentary | 400 to 1,200 |
| 5 | The 80/20 Recommendation | The one thing that gives most of the value for little effort, one to three concrete next steps, what to leave alone, and a confidence level | 150 to 400 |
| 6 | Evidence & Source Map | The sources and data the claims rest on, and the gaps. A brief based only on reasoning says so | As needed |
| 7 | The last section | The open questions and decisions that need your judgment | 100 to 300 |

Section 7 has two names in the skill's own files. `SKILL.md` and the section guide call it "Uncertainties & Open Items", and the output template calls it "Open Questions & Decisions". The template is what the skill fills in. In a real run, the section held the uncertainties with confidence labels and then three numbered decisions, each with an empty maintainer block, as the template lays out.

A decision in section 7 has a short summary, its context, the outcome you want, two or more options with their trade-offs, a recommendation with a confidence level, and a block marked pending where your choice goes. A summary table lists them with `Open` as the status. The format is the plugin's decisions section standard, in `references/decisions-section.md` at the plugin's root.

### Length by size of input

| Input | Signals | Length of the brief |
|---|---|---|
| Simple | One clear question, narrow | 800 to 1,500 words |
| Medium | Two or three threads, some ambiguity | 1,500 to 2,500 words |
| Complex | Four or more threads, broad, many unknowns | 2,500 to 4,000 words |

## The lenses

Section 3 always uses the five core lenses. It adds two to four situational lenses, and one or two from a domain set when a domain applies. A lens is skipped when it would only say something generic. A framework you name in your notes is always used.

| Kind | Lenses |
|---|---|
| Core, always | Strengths, weaknesses, risks and failure modes, open questions, concerns |
| Situational | Jobs to be done, stakeholder mapping, opportunity cost, reversibility, scalability, dependencies and prerequisites, constraint analysis, second-order effects, build versus buy versus adopt, effort to value, time horizon |
| Product | MoSCoW, RICE, customer segment impact, platform versus domain |
| Technical | Complexity budget, coupling, migration path |
| Personal | Friction analysis, automation readiness, sustainability |

## Rules the skill follows

- It does not interrogate. With two or more substantive threads it starts. When the notes are too vague, it asks one question.
- It mirrors first. Section 1 comes before any analysis, so that a wrong reading is caught early.
- Section 5 is opinionated. "It depends" is not a recommendation. When the answer depends on a variable, the skill names it and recommends for each value.
- It writes a different set of approaches, and not one idea at several intensities. It does not add a "hybrid" that is only "a little of both". Two viable paths means two approaches.
- It does not pad. Every sentence earns its place.
- It searches the web when the topic involves current tools, market conditions or facts that can be checked.
- It offers a next document at the end, such as a specification, a decision document or an action plan.
- Where the app lets Claude search your past conversations, it uses that to bring in context when your notes refer to an earlier conversation.
- It uses your own constraints. If you work alone, it does not suggest a team of five.
- Its analysis is specific to your situation. "High risk but high reward" is the kind of sentence it avoids.

The skill is for notes that need structure. It is not for a simple factual question, for polishing a document that is already structured, for a summary alone, or for research with no thinking of yours to begin from. These are advice for choosing it. They do not stop the skill when you type its name.

## Files it reads

| File | Purpose |
|---|---|
| `references/section-guide.md` | How to write each section, with the length of each and what to leave out |
| `references/analysis-lenses.md` | The lens catalog and how to choose from it |
| `references/template.md` | The skeleton of the brief, with the instructions for each section |
| `references/examples.md` | Worked examples at three sizes of input, and three examples of what not to do |
| `references/decisions-section.md`, at the plugin's root | The format of the decisions in section 7 |
| Your project's files | Read when the notes are about them. In the live run on the sample project, the skill read the script and ran it |

## Scripts

None. The skill is instructions only, and it runs no script of its own.

## Agents it starts

None. It runs in the session where you typed its name, on that session's model.

## Limits

- The skill gives an opinion. It does not prove that its recommendation is right, and it says how sure it is.
- A brief cannot be better than its input. It cannot know what you did not write, so it marks what it inferred and what it checked.
- It does not make the decisions it lists.
- The three lengths are targets. A live run on a three-thread brain dump produced about 3,500 words, which is above the target for its size, and the skill said so.
