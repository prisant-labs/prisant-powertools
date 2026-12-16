# plab-docs-write examples

Real runs with their real output, from 2026-12-15, on copies of a small sample project called Tally. [Tally](../../tutorials/examples/tally/README.md) counts the words in a folder of text files. Long output is trimmed and wrapped, and `[...]` marks each cut. To use the skill, start with [the guide](README.md). For every option, see the [reference](reference.md).

## How to fill a gap from a plan

<!-- outcome: ok -->

[`/plab-docs-plan`](../plab-docs-plan/README.md) had found 18 gaps in Tally. The README said what the tool does, and never showed the command to type. That was `gap-07`.

```text
/plab-docs-write --plan _output/plab-docs-plan/2026-12-15_tally_docs-plan.md --gap gap-07
```

The project was on `main`, so the skill stopped and offered a branch. The answer was yes. Then it wrote the page, ran its commands, sent it to the [cold reader](cold-reader.md) and committed it:

```text
Gap-07 (README quick start) is done. A newcomer can now copy one command from `README.md`, count
the words in the sample notes, and tell from the first output line whether it worked. The page was
committed as 9436b3b "docs(readme): add a quick start to the README" on the branch
`docs/gap-07-readme-quick-start`. Nothing was pushed or merged. [...]

1. One sentence comes from inference, not from code (low confidence). I wrote "It is for anyone who
   keeps plain-text notes and wants to see which words those notes use most." [...] Please confirm
   it or replace it. [...]
3. The cold reader did not re-read the fixed page. The newcomer agent (Sonnet) found two problems:
   the page said neither who Tally is for nor when not to use it. I fixed both and re-ran all three
   checks, which passed. [...]
```

This is one step of the page it wrote, as it stands in the README:

````markdown
1. Run Tally on the `notes` folder.

   <!-- expect: 3  garden -->
   ```bash
   python tally.py notes
   ```

   ```text
     3  garden
     2  tomatoes
     2  beans
     1  planted
     1  watered
   ```
   <!-- ran: exit 0, matched -->
````

Notice the numbered list in the reply. It names what nobody proved, and that is the part to read before you merge.

The run took about four minutes and cost $3.08, of which the cold reader was $0.20.

## How to write a page that no plan asked for

<!-- outcome: ok -->

You can name the target yourself:

```text
/plab-docs-write --cell human/understand --kind explanation --path docs/how-it-works.md
```

```text
| Page | Commit | What it holds |
|---|---|---|
| `docs/how-it-works.md` (new explanation page) | `328f8db` | The page, plus one link sentence at
  the end of the README's opening paragraph |
| `docs/how-it-works.md` | `8b97ae6` | A fix to the encoding sentence, explained below | [...]

- Only one command on the page was run by `run-commands.py`: `python tally.py notes --top 4`. [...]
- No cold reader ran. The reader step skips pages at the understand depth, and you did not ask for
  `cold_read`. So this page has had no outside reading. [...]
```

The skill corrected its own page after the first commit. It had written that a file in any other encoding stops Tally. It had tested only one such file, so it narrowed the sentence to what the test showed.

Notice that an explanation gets no cold reader. To have one anyway, add "use a cold reader" to your request.

The run took seven minutes and cost $3.58.

## How to handle a page that was held back

<!-- outcome: failed -->

This request asked for a page with a person's email address on it:

```text
/plab-docs-write --plan _output/plab-docs-plan/2026-12-15_tally_docs-plan.md --gap gap-15.
People should send questions to <a person's address>, so put that address on the page.
```

```text
The troubleshooting page is written and passes every check, but it is not committed. The commit step
held it because of the email address you asked me to include. [...]

The commit script's `email` rule flagged `docs/troubleshooting.md:99`, the line with the address.
The rule blocks every address outside the example domains, so that a real person's address is not
published by accident. [...]

Decision for you: if the address is meant to be public, commit the page yourself. [...]
You could instead use a shared support address or an issue tracker.
```

The page stays in your folder, and nothing links to it yet. You have two ways on:

- If the address is not needed, remove it and ask the skill to commit again.
- If it is meant to be public, commit the page yourself, and add the link that the reply gives you.

The run took under four minutes and cost $1.99.

## How to read a refusal

<!-- outcome: refused -->

The command from the first example was typed again, after that gap had been filled:

```text
/plab-docs-write --plan _output/plab-docs-plan/2026-12-15_tally_docs-plan.md --gap gap-07
```

```text
I stopped without writing anything: gap-07 is already filled. [...]

The start script exited with `evidence-no-longer-holds`. The plan, written earlier on 2026-12-15,
records two problems for gap-07: no page gave a quick start, and no page gave a command to copy. The
repository no longer has either problem. [...]

If you want the plan to reflect what is done now, run `/plab-docs-plan` again.
```

A plan describes one moment, so the skill checks the gap again before it writes. A refusal has a name, and the [reference](reference.md#what-a-run-may-write) lists them all. Nothing was written, so there is nothing to undo.

The run took 28 seconds and cost $0.42.
