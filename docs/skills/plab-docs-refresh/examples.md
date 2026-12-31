# plab-docs-refresh examples

Real runs with their real output, from 2026-12-15. One used this repository, and the others a small sample repository with planted mistakes. Long output is trimmed, and `[...]` marks each cut. To use the skill, start with [the guide](README.md). For every option, see the [reference](reference.md).

## How to refresh a small repository

<!-- outcome: ok -->

The sample repository has three skills, a documentation map and a branch named `docs/refresh`. Its pages hold several statements that are no longer true.

```text
/plab-docs-refresh
```

The reply starts with what is already done:

```text
I fixed two out-of-date statements and committed them as `19ca5cd` on `docs/refresh`.
Six more findings need your decision before I change anything.

- AGENTS.md: the skill count now says "Three" instead of "Two".
- docs/notes.md: `plab-a` is now listed at 1.1.0 instead of 1.0.0.
```

Then it asks, by number:

```text
The repository disproves these five (high confidence).

1. README.md:3: "The file `skills/plab-x/missing.md` holds the rules." That path does not
   exist. Should I fix the path or delete the reference?
2. README.md:5: "Run `plab-ghost` first." There is no `plab-ghost` skill. [...]

A Sonnet model judged this one (medium confidence).

6. docs/log.md:3: "Every change to this page is recorded at the end of it." The page ends
   with one sentence and has no change record. [...]
```

Notice why the first two were not asked. The script could count the skills and read the version, so it knew the right words. It cannot know which file `missing.md` was meant to be, so it asks.

The run took 74 seconds and cost $1.13, of which the model that read the pages cost $0.18.

## How to answer the questions

<!-- outcome: ok -->

The same session, with a direction for each question and a no for the fifth:

```text
1 delete, 2 delete, 3 say the details are kept privately, 4 delete the claim about
--no-such-flag, 5 n, 6 reword to say the git history holds the changes. Apply your wording
without showing me first.
```

```text
I applied all five corrections you asked for, and they are committed as `21e2b68` on
`docs/refresh`. A fresh run of the checker confirms that every corrected statement is gone.
I did not push.
[...]
- `skills/plab-a/SKILL.md`, line 13: It still points at the missing `references/gone.md`.
  You chose to leave it, so the report lists it under Declined, with no changelog line.
```

Without the last sentence of the answer, you see each new line before it is applied. A no is recorded in this run's report only, so the next run finds the same statement again.

## How to refresh after adding a skill

<!-- outcome: ok -->

This repository had just gained its sixteenth skill, this one. Its report began:

```text
## Answer

Adding a sixteenth skill left its number wrong in ten places across `AGENTS.md`, the README
and the skill catalogue, and all ten are corrected. Three more statements need your decision.
[...]

Checked 148 documents: 14 applied, 0 to ask about, 3 judged by a model, 22 unverified.
```

One of the three was a promise that no script could have tested:

```text
### 2. A promise the document does not keep in `docs/internal/release-plans/README.md`, line 95

- **Claim:** ``[...] `INDEX.md` in this folder is generated and reproduces this legend beside
  every effort, so the two cannot drift apart by hand.``
- **Evidence:** The page says its series legend and the generated index legend cannot drift
  apart. The README table lists 10 series, while INDEX.md lists 16 [...]
- **Confidence:** medium
```

All three proved true when checked, and were corrected by hand. Check a judged finding before you accept it, because a model made it.

Read the Coverage section as well. The model read 29 of the 75 pages in its scope on this run, and the report names each of the other 46.

## How to read a run that stopped for a missing map

<!-- outcome: refused -->

The same sample repository, without its documentation map. This run used an earlier version, which kept the map in `.claude/`. The skill now offers `docs/internal/docs-map.md`:

```text
I stopped after step 1 because this repository has no documentation map of its own, and the
skill requires your go-ahead before it continues without one.
[...]
Choose one of these:
1. Write a map first. I would draft `.claude/plab-ship.local.md`, show it to you, and then
   rerun step 1 against it.
2. Continue with the defaults. [...]
3. Stop here.
```

Nothing was judged, applied or committed. Choose 1 for a repository you will check again. Choose 2 for a single look, and expect some findings to be wrong.

## How to read a run on the default branch

<!-- outcome: refused -->

The sample repository, with `main` checked out:

```text
The documentation check found six statements that need your decision, and it fixed nothing
yet. None of the six came with a computed correction, and this run is on `main`, where the
skill refuses to apply anything.
[...]
May I create a branch? I suggest `docs/refresh-2026-12-15`. I cannot apply your answers on
`main`.
```

The report is written as usual. Say yes to the branch, and give your answers in the same reply.
