# Documentation map reference

The documentation map is the file that says which of a repository's files are documentation, and for which reader. This page is the one description of its format. To write one, see [the guide](README.md). For whole maps, see the [examples](examples.md).

## Where it is

| Path | Read when |
|---|---|
| `docs/internal/docs-map.md` | At least one of its lines can be used |
| `.claude/plab-ship.local.md` | The first file is missing, or none of its lines can be used. This is the older place |
| Neither | The [built-in patterns](#the-built-in-patterns) apply |

One file is used, whole. Two maps are never combined. A map that git ignores is still read on the computer that has it. The name is all lowercase.

## The file

The settings are at the top, between two lines of `---`. The first `---` is the first line of the file. Text after the second `---` is for people and is not read.

| Line | Reader |
|---|---|
| `human:` | People who use the project |
| `technical:` | People who change the project |
| `agentic:` | Coding agents |
| `not-docs:` | Nobody: these files are never checked |

- **A line that you leave out keeps its built-in patterns.**
- **A line that you write replaces them.** It does not add to them.
- **A line with nothing after the colon means "none".** `agentic:` alone says that no file is for agents.
- **Patterns go on one line, with commas between them.** Spaces around a comma do not matter. A pattern cannot contain a comma.
- **A line that starts with `#` is a comment.** Blank lines are allowed.
- **It looks like YAML and is not.** Quotes, brackets and lists with `-` are not understood, and each is reported as a problem.

## Patterns

A pattern is compared with a file's whole path from the repository's root, written with `/`. Capitals count, on every computer.

| Pattern | Matches | Does not match |
|---|---|---|
| `README.md` | `README.md` | `packages/api/README.md` |
| `manual/*` | `manual/a.md`, `manual/guides/a.md` | `manual-old/a.md` |
| `manual/*.md` | `manual/a.md`, `manual/guides/a.md` | `manual/a.txt` |
| `manual/**/*.md` | `manual/guides/a.md` | `manual/a.md` |
| `packages/*/README.md` | `packages/api/README.md`, `packages/api/vendor/yaml/README.md` | `README.md` |
| `*/samples/*` | `kit/one/samples/a.md` | `samples/a.md` |
| `doc?.md` | `docs.md` | `doc.md` |

`*` matches any characters, including `/`. This differs from `.gitignore`, where `*` stops at a folder. `**` has no meaning of its own, so use `*`. `[ab]` matches one of the characters in the brackets, so `[Rr]eadme.md` matches both spellings.

## Which line wins

A file that matches more than one line gets the first of these:

1. `not-docs`
2. `technical`
3. `agentic`
4. `human`

For example, `docs/internal/build.md` is technical, although `docs/*` matches it too. A file that matches no line is not documentation.

The map at `docs/internal/docs-map.md` is a setting. It is never in the list, even when a pattern matches it.

## The built-in patterns

These apply to a line that your map leaves out, and to every line when there is no map.

| Line | Patterns |
|---|---|
| `human:` | `README*, CHANGELOG*, FAQ*, GUIDE*, CONTRIBUTING*, docs/*` |
| `technical:` | `docs/internal/*, docs/adr/*, docs/decisions/*, ARCHITECTURE*, DESIGN*, *.schema.json` |
| `agentic:` | `AGENTS.md, CLAUDE.md, GEMINI.md, skills/*/SKILL.md, skills/*/references/*, .claude/rules/*, .claude/agents/*, agents/*` |
| `not-docs:` | `evals/*, tests/*, test/*, fixtures/*, */examples/*, */fixtures/*, docs/internal/release-plans/*/*, docs/internal/ideas/*` |

## What each skill does with it

| Skill | With a map | With no map |
|---|---|---|
| `/plab-docs-plan` | Grades the files that the map names | Uses the built-in patterns, lists the missing map as a gap, and offers a draft |
| `/plab-docs-write` | Refuses a page that the map gives to another reader, or leaves out | Uses the built-in patterns |
| `/plab-docs-refresh` | Checks the files that the map names, and corrects what it can prove | Stops and asks first |
| `/plab-ship` | Uses it to decide which changed files are documents, and runs the documentation check | Uses the built-in patterns, proposes a map in its record, and skips that check |
| `/plab-wrap-session` | Runs the documentation check on what the session changed | Skips that check |

When the map has a mistake, `/plab-docs-refresh` stops and asks, as it does with no map. `/plab-docs-plan`, `/plab-ship` and `/plab-wrap-session` go on and name the mistake. `/plab-docs-write` goes on without naming it.

## The command

```text
python <plugin folder>/lib/docs-map.py [--repo <folder>] [--check | --json]
```

| Option | Default | Effect |
|---|---|---|
| `--repo <folder>` | The current folder | The repository to read. A folder inside it gives the same answer |
| `--check` | Off | Prints only what is wrong, or one line that starts with `CLEAN` |
| `--json` | Off | Prints everything as JSON, with the patterns and the problems |

With neither `--check` nor `--json`, it prints where the map came from, then each document and its reader, then any problems. It lists files that end in `.md`. A page that ends in `.mdx` is not listed, and the documentation check does not read it.

| Exit code | Meaning |
|---|---|
| 0 | The map was read. With `--check`, nothing is wrong with it |
| 1 | Only with `--check`: there is no map, or it has a problem |
| 2 | The folder is not a git repository, or git could not list its files |

## Problems

Each problem names the file and the line. A line with a problem never stops the rest of the map from being used.

| The message says | Mistake | Write this |
|---|---|---|
| ``the first line must be `---` `` | A title, a blank line or a code fence comes first | `---` as the first line of the file |
| ``the opening `---` has no closing `---` `` | The second `---` is missing | `---` after the last setting |
| ``is not one of `human`, `technical`, `agentic` and `not-docs` `` | `Human:`, `humans:` or `not_docs:` | The name exactly as it is in the table above |
| `a name must be at the start of the line` | Spaces before the name | No spaces before it |
| `a list with one item on each line is not read` | `- README.md` under a name | `human: README.md, docs/*` |
| `has a bracket from a YAML list` | `human: [README.md]` | `human: README.md` |
| `has quotes` | `human: "README.md"` | `human: README.md` |
| `holds a comment` | `human: README.md # people` | The comment on a line of its own, starting with `#` |
| `has a backslash` | `docs\*` | `docs/*` |
| `must be written from the repository's root` | `./docs/*` or `/docs/*` | `docs/*` |
| `has an empty, ` | `docs//*` or `docs/./*` | `docs/*` |
| `is a folder, and a pattern names files` | `docs` or `docs/` | `docs/*` |
| `is set twice` | Two `human:` lines | One line with all the patterns |
| `no line sets a reader` | No line could be used | At least one of the four lines |
| `the file's name has other capitals` | Any capital letter in the file's name | `docs-map.md`, all lowercase, because Linux tells the two apart |
| `was read in its place` | The map at the new place cannot be used, so the older one was | Correct the new one |
| `this older map is not read` | There is a map in both places | One map. Copy over what you still need, and then delete the older one. If git does not track it, there is no other copy |

A pattern that matches nothing is not a problem by itself, because the page may not be written yet. It is reported only when it has one of the mistakes above.

## Limits

- The check does not know what you meant. A plan that you forgot to leave out is not a problem to it, so read the list.
- Only tracked files are listed. A new page counts after `git add`.
- There is one map for a repository. A folder inside it cannot have its own.
