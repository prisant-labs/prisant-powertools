# plab-strategy-brief examples

Real output from 2026-12-16. Two runs were live sessions in copies of a small sample project called Tally, which counts the words in a folder of text files. One section quotes a file that the skill ships. Long output is trimmed and wrapped, bold marks are removed, and `[...]` marks each cut. To use the skill, start with [the guide](README.md). For every option, see the [reference](reference.md).

## How to turn a brain dump into a brief

<!-- outcome: ok -->

This was a live run. The notes were written for this page, and they hold three threads that pull against each other: an export flag, a doubt about the real problem, and the idea of dropping the tool. Tally was in the folder where the session started.

```text
/plab-strategy-brief I keep going back and forth about Tally, the little word counter in this folder. It only counts .txt files, ignore.txt has to sit in the folder where I run it, and the output is just a list of numbers. Part of me wants to add a --csv flag so I can paste results into a spreadsheet. Part of me thinks the real problem is that I never know which words matter, so a flag for how many times a word appears is the wrong fix. I also wonder if I should stop and use an existing tool like wc or a spreadsheet. I only have evenings, and I want to keep it under a hundred lines of Python. Help me think through what to do next.
```

The skill read the script, ran it on the sample notes, and wrote the brief. The reply began:

```text
My recommendation is to spend one evening fixing the `ignore.txt` crash and writing down the
question you want Tally to answer, and to build nothing else until that question exists. If the
question compares notes ("what changed this week?"), the next build is a `--csv` table with one
row per word and one column per file. That one change covers both your CSV idea and your "which
words matter" worry [...]

The brief is at `<folder>/_output/plab-strategy-brief/tally-next-step-2026-12-16.md`.
[...]
What I checked by running Tally on the sample notes (high confidence):
- The crash: Tally opens `ignore.txt` in whatever folder you run it from. When I ran it from
  inside `notes/`, it stopped with a raw `FileNotFoundError`. [...]
- `wc` is not a substitute: `wc -w` only gives total words per file (16, 22 and 38 here). [...]
[...]
What I don't know:
- How your real notes behave: the sample is two files and 38 words, which is too small to show
  which words matter. [...]
- Your question: you haven't said what you want Tally to tell you. [...]
```

The file is about 3,500 words. These are its headings:

```text
# Tally, What to Build Next: Structured Analysis
## 1. What I Understand
## 2. Problem Space
## 3. Analysis
### Situational lens: build versus use an existing tool
### Situational lens: complements, not rivals
### Situational lens: reversibility
## 4. Approaches
### Approach A: Flat export (`--csv`)
### Approach B: Change what Tally measures
### Approach C: Retire Tally
### Approach D: Papercuts only
## 5. The 80/20 Recommendation
## 6. Evidence & Source Map
## 7. Open Questions / Decisions
### D1: Which question Tally answers (Open)
### D2: Where Tally looks for `ignore.txt` (Open)
### D3: Next build: stop list, flat CSV, word-by-file table, or retire (Needs info)
```

The list leaves out the other sub-headings of sections 2 and 3. Section 5 begins like this:

```text
## 5. The 80/20 Recommendation

**Recommendation.** Spend one evening on the papercuts (Approach D) and on naming the question
Tally answers. Then let that question choose the next build. My expected winner is a word-by-file
table that `--csv` can export (Approach B1).
[...]
**Confidence: low overall, with one high-confidence part.** Fixing `ignore.txt` first is high
confidence, because the crash is verified. Choosing the word-by-file table (B1) as the likely
winner is low confidence. I have seen only a 38-word sample and not your real notes, and you have
not yet named the question.
```

Notice three things. The skill named the one defect that it checked by running the code, and it kept that apart from the guess about what to build. The recommendation depends on a variable that only you know, which is the question you want Tally to answer, so it says what to do for each answer. And the brief marks each claim as verified, meaning that it was read or run, or as inferred. This brief came out longer than the target for its size. The skill said so itself, and offered to trim it.

## How to read an open decision

<!-- outcome: ok -->

Section 7 of the brief from the first run ends in three decisions that the skill left for the person who owns the project. This is the first, as it stands in the file. The skill wrote everything above the dashed line, and it left the block below it unanswered:

```text
### D1: Which question Tally answers (Open)

Summary. Name the recurring question that Tally exists to answer.

Context. All three of your threads assume a question that you have not stated. The choice between
export, comparison, and retirement depends on that question more than on anything in the code.

Desired outcome. You can write the question in one sentence, and you have asked it at least three
times recently.

Options / approaches.
* Option A: "What do I write about overall?" A ranked list with a good stop list already answers it.
* Option B: "What changed, or what is distinctive in one note?" This option needs per-file counts.
* Option C: "I want numbers to work with elsewhere." This option needs an export [...]

Recommendation. Answer this question before you build anything except the `ignore.txt` fix. I
expect Option B, but I have low confidence in that expectation.

---

> Maintainer decision: _(pending)_
>
> * Status: Open
> * Choice: (none)
> * Reasoning: (none)
> * Decided by / date: (none)
```

Notice that a decision comes with its options, a recommendation and an honest confidence, and that the block for your answer is empty. The skill never fills it. You can write your choice there, or walk through every decision of the brief with [`/plab-resolve-open-items`](../plab-resolve-open-items/README.md).

## How to read what it does with a small question

<!-- outcome: failed -->

This run finished, and it did not end as the skill's own reference says it should. The reference names a question such as "Should I use tabs or spaces?" as a wrong input, and says what to do with it. Its text is below:

<!-- expect: Right: -->
```bash
grep -A4 "### Anti-Example 1" skills/plab-strategy-brief/references/examples.md
```

```text
### Anti-Example 1: Over-Structured Simple Topic

**Input:** "Should I use tabs or spaces?"
**Wrong:** A 3,000-word analysis with 4 approaches, stakeholder analysis, and an evidence map citing coding style research papers.
**Right:** This is not a Strategy Primer input. Answer it directly in chat. The skill should not trigger for simple factual or preference questions.
```
<!-- ran: exit 0, matched -->

The second live run gave the skill a question of that kind about the sample project, one with a single answer:

```text
/plab-strategy-brief Should tally.py use single quotes or double quotes for its strings?
```

The skill read the script, found that every string already used double quotes, wrote a seven-section brief anyway, and said so in its reply:

```text
Keep double quotes. `tally.py` already uses them for every string, so nothing needs to change,
and I made no edit to it.
[...]
The brief format is more structure than this question needs, but I kept all seven sections because
you asked for a brief. The full brief is at `<folder>/_output/plab-strategy-brief/tally-string-quote-style-2026-12-16.md`.
```

Notice that the answer was right and short, and that the skill did not decline. The outcome is tagged `failed` for that reason alone: the skill did what its reference calls wrong, and nothing was declined. Typing the name overrides the skill's list of inputs it is not for. If you want only the answer, ask in chat without the name.
