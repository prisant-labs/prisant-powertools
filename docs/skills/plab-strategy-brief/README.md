# plab-strategy-brief

**Version:** 1.1.1
**Source:** [`skills/plab-strategy-brief/`](../../../skills/plab-strategy-brief/)

Turn a pile of unsorted thoughts into a written analysis that you can act on. You paste your notes as they are, and the skill gives back one document that restates what you meant, widens the problem, weighs the options, and says which one to start with. Every rule, section and lens is in the [reference](reference.md), and real runs are in the [examples](examples.md).

Typing the skill's name starts it, and so do phrases such as "help me think through", "brain dump", "make sense of this" and "80/20 analysis".

## Quick start

1. Install the plugin by typing these two lines in Claude Code:

   ```text
   /plugin marketplace add prisant-labs/agent-plugins
   /plugin install prisant-powertools@prisant-labs
   ```

2. Write down what is on your mind, in any order, with typos. You need at least two separate threads, such as a choice you are weighing and a worry about it. A single clear question is better asked in chat.

3. Type the name of the skill and paste your notes after it:

   ```text
   /plab-strategy-brief I keep going back and forth about Tally, the little word counter in this folder. [...] Help me think through what to do next.
   ```

4. Wait for the reply. It summarizes the brief and names the file.

5. Open the file, which is in `_output/plab-strategy-brief/` under the folder where you started. Read section 1 first. It says, in your own terms, what the skill understood. If that is wrong, the rest is wrong, so say what is wrong and ask for the brief again.

6. Read section 5, the 80/20 recommendation. It stands alone, so you can read it without the rest.

7. Answer the open questions at the end. They are yours to decide, and the skill leaves each one marked as pending.

## When to use it

- You have scattered notes, and you want them organized and argued through.
- You want pros, cons, several different approaches and one recommendation in the same document.
- You are tired or busy, and you want the structure done for you.

## When to use something else

| You want | Use |
|---|---|
| A quick answer to a plain question | Ask in chat. The skill is for problems with more than one thread |
| A polished document improved | Ask for edits directly. The skill analyses, and it does not edit |
| A search of sources with no thinking of your own to start from | Ask for research directly |
| A second model to challenge the brief | [`/plab-ai-review`](../plab-ai-review/README.md) |
| The brief's decisions answered one at a time | [`/plab-resolve-open-items`](../plab-resolve-open-items/README.md) |
| A specification of what to build once you have decided | [`/plab-spec`](../plab-spec/README.md) |

Typing the skill's name runs it even on a small question. On a one-line question about quote style, it wrote all seven sections, as the [examples](examples.md#how-to-read-what-it-does-with-a-small-question) show.

## How to choose where the file goes

By default the file is `_output/plab-strategy-brief/<slug>-<date>.md`, where the slug is three to six words about the topic. Say where you want it in the same message, or give `--out`:

| You say | Result |
|---|---|
| `--out /path/to/brief.md` | The brief is written to that file |
| `--out /path/to/folder` | The brief is written to that folder, named `<slug>-<date>.md` |
| "as a chat artifact only" or "do not save" | Nothing is written to disk |

## How to tell it worked

- A file exists with seven numbered sections, from "What I Understand" to the open questions.
- Section 1 describes your situation in terms you recognize.
- Section 5 names one thing to do first, and one thing to leave alone for now.
- Section 6 says which claims were checked and which are the skill's reasoning. If it consulted no source, it says so.

## Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| A long brief for a short question | The skill scales its length to your notes, but a typed name always runs it | Ask in chat next time, or paste more of what you are weighing |
| One question before any brief | Your notes were too vague to start from | Answer in a sentence. The skill asks only one |
| No file, and the brief is in the reply | You said "do not save", or the skill was told to answer in chat | Ask it to write the brief to a file |
| The file is not where you looked | It is written under the folder where Claude Code started | Search for `_output/plab-strategy-brief/` there, or use `--out` |
| Section 1 says something you did not mean | It rebuilt your meaning from a thin or ambiguous note | Correct it in a reply, and ask for the brief again |
| The last section is called "Open Questions & Decisions" and holds numbered decisions, not a list of uncertainties | The skill's template uses that section name, and its description says "Uncertainties & Open Items" | Either is the same last section. Answer the decisions yourself, or with `/plab-resolve-open-items` |
| A claim has no source | The skill reports what it could not check | Look at the evidence gaps in section 6 |
