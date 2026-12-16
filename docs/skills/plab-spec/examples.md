# plab-spec examples

Real runs with their real output, from 2026-12-16, on a copy of the small sample project Tally. [Tally](../../tutorials/examples/tally/README.md) counts the words in a folder of text files. The first, second, third and fifth sections come from two runs of the skill, with long output trimmed and `[...]` marking each cut. The third section runs two commands on the committed sample spec in the skill's folder. To use the skill, start with [the guide](README.md). For every option, see the [reference](reference.md).

## What a finished spec looks like

<!-- outcome: ok -->

This is the start of the spec that the next section's run wrote, trimmed, with `[...]` marking the cut.

````markdown
---
id: S-01
title: Skip short words with a --min-length option
type: spec
status: draft
created: 2026-12-16
updated: 2026-12-16
linked-effort: docs/efforts/S-01_min-length.md
linked-plan: null
linked-release: null
ac-count: 10
source-count: 3
requires-human-review: true
---

# Spec: Skip short words with a --min-length option

## Task Summary

**Status:** draft
**Last updated:** 2026-12-16 09:21 (UTC) by plab-spec
**Linked plan:** not yet planned
**Open questions:** 3 (see Open Questions / Decisions section)
**Revisions:** 0 (see Revisions section)

### Acceptance Criteria Fulfillment

- [ ] **AC-1** - With `--min-length N`, no word shorter than N letters appears in the output
- [ ] **AC-2** - With `--min-length N`, words of N or more letters keep the counts they have without the option
[...]
````

Notice three things. The status is `draft`, because only a person commits a spec. `requires-human-review` is `true`, because 8 statements are the skill's own judgment, and each of them is marked `[model-inference]` in the file. The count of acceptance criteria in the frontmatter is 10, and the spec holds 10.

## How to write a spec for one effort

<!-- outcome: ok -->

An effort is a short note about one piece of work. This one, `docs/efforts/S-01_min-length.md`, was written for this example. It asks for a `--min-length` option that leaves out short words, and it records four decisions already made:

```text
# S-01: Skip short words with a --min-length option

## What we want

A `--min-length N` option for `tally.py`. When it is given, Tally leaves out every word that has fewer than N letters. Without it, Tally counts every word, as it does now.

## Decisions already made

- The option takes a whole number. Anything else is an error that names the option.
- The default is 1, so that a run without the option does not change.
- The `--all` option still counts the words in `ignore.txt`, and `--min-length` still applies to them.
- Words are the letters and apostrophes that Tally already counts. Numbers are not words.
```

The command named the effort by its path:

```text
/plab-spec --effort docs/efforts/S-01_min-length.md
```

The skill read the effort, `tally.py` and the README, ran Tally to learn what it prints today, and wrote the spec. This is the start of its reply:

```text
I wrote the spec for S-01 (skip short words with a `--min-length` option), and every quality gate passes. It is a draft with three decisions that need your answer before implementation starts. The file is at `docs/internal/release-plans/_unassigned/S-01_skip-short-words-with-a-min-length-option/spec.md`. I have not committed it, so `docs/internal/` shows as untracked in git.

- It has 10 acceptance criteria and a single type of user. That stays inside the skill's limit, so the size check did not need to stop and ask you.
- It cites three sources: the effort brief, `tally.py` and `README.md`.
- 8 claims came from my own judgment rather than a source. Each one is marked, so the spec is flagged for human review. [...]
- The criterion that a run without the option is unchanged compares against commit `94c57d4`. Naming the commit keeps that test usable after the feature lands.
```

The run's own Tally checks were real. The skill ran `python tally.py notes` and quoted the output in the spec's examples, so the baseline in the spec is what Tally prints.

## How to read a decision that the skill left open

<!-- outcome: ok -->

The brief said that Tally leaves out words with "fewer than N letters", and also that a run without the option must not change. The skill found, by running the word pattern, that the two rules disagree. This is the decision it raised, as it stands in the file:

```text
### D1: Apostrophes and length (Open)

**Summary.** Does an apostrophe count toward a word's length?

**Context.** The brief says Tally leaves out words that have "fewer than N letters" [S1]. It also says that words are made of letters and apostrophes [S1]. So "don't" has four letters but five characters. [...]

The question also reaches the default. Tally's word pattern matches tokens made only of apostrophes, such as `'` and `''`, and counts them today [S2]. Such a token has zero letters. Under a letters-only rule, the default of 1 would drop it. A run without the option would then change, which the brief forbids [S1]. [...]

**Options / approaches.**

* **Option A: count letters only.** [...]
* **Option B: count every character.** "don't" has length 5, and `'` has length 1. At the default of 1, every token Tally counts today still passes, so AC-3 and AC-4 (default changes nothing) hold. It departs from the brief's word "letters".
* **Option C: count letters only, and skip the filter when the option is absent.** [...]

**Recommendation.** Option B. [...]

> **Maintainer decision:** _(pending)_
>
> * **Status:** Open
> * **Choice:** (none)
```

The maintainer block at the end of the decision is yours. The skill leaves it pending, and the spec stays `draft` until a person commits it. A question that sits in the spec with its options costs less than a wrong guess that the code then follows.

## How to check a spec's counts yourself

<!-- outcome: ok -->

The skill checks that the numbers in the frontmatter match the body, but you can check them in a second. The skill's folder holds a small committed sample spec. The first command reads the counts in its frontmatter:

<!-- expect: ac-count: 3 -->
```bash
grep -E "^(ac-count|source-count):" skills/plab-spec/references/examples/example-spec-simple.md
```

```text
ac-count: 3
source-count: 1
```
<!-- ran: exit 0, matched -->

Then count the criteria in the body. Each one starts a line with `AC-` and a number:

<!-- expect: 3 -->
```bash
grep -c "^AC-[0-9]" skills/plab-spec/references/examples/example-spec-simple.md
```

```text
3
```
<!-- ran: exit 0, matched -->

Notice that the two agree. When `ac-count` and the real count differ, the spec fails the skill's quality gates, and a person reading it cannot trust either number.

## How to read a refusal to overwrite

<!-- outcome: refused -->

The same command was typed a second time, in the same folder:

```text
/plab-spec --effort docs/efforts/S-01_min-length.md
```

```text
I did not write a spec, because one already exists at the target path. The file is `docs/internal/release-plans/_unassigned/S-01_skip-short-words-with-a-min-length-option/spec.md`, dated 2026-12-16 and still in draft. You did not pass `--revise`, so the skill forbids overwriting it. That folder is untracked, so git could not recover an overwrite either.

I left the file unchanged and checked it against the skill's final quality gates instead. It passes all of them.
[...]
2. **Re-run with `--revise`** if you want changes made. That adds a dated entry to the Revisions section instead of replacing the file.
3. **Ask me to overwrite it** only if you want a fresh draft. Its content is uncommitted, so it would be lost.

I created no files and made no commits.
```

Nothing was written, so there is nothing to undo. Use `--revise` to change a spec that exists. It appends to the Revisions section and keeps each criterion's number, so that plans, tests and pull requests that cite `AC-3` still point at the same criterion.

The reply also noted that the skill's instructions list Non-Goals as a section of its own, while the template puts it under Scope. [The reference](reference.md#the-shape-of-a-spec) follows the template, because the template is what the skill writes.
