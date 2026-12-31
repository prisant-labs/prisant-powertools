# Write, correct or move a documentation map

For an agent whose skill offers a documentation map, or that a person asked for one. The map is `docs/internal/docs-map.md`, all lowercase, at the root of the repository being documented. The format is in [`docs/documentation-map/reference.md`](../docs/documentation-map/reference.md), and whole maps are in [`docs/documentation-map/examples.md`](../docs/documentation-map/examples.md). `<plugin>` is this plugin's root, the folder above this one.

A map decides which pages `/plab-docs-refresh` may correct. A plan or an old page that is left in can be rewritten, so the `not-docs:` line matters more than the rest.

## 1. See what is there

```bash
python <plugin>/lib/docs-map.py --repo <repo> --check
```

| It prints | Do |
|---|---|
| `NO MAP` | Go to step 2 |
| `PROBLEM` lines | Go to step 3. Never replace the file with a new draft |
| `CLEAN`, naming `.claude/plab-ship.local.md` | The map works where it is. If the maintainer wants it moved, go to step 5 |
| `CLEAN`, naming `docs/internal/docs-map.md` | Nothing to do |
| `BROKEN` | Report the cause and stop |

A file at `docs/internal/docs-map.md` that is an ordinary page, with no settings at the top, also prints `PROBLEM`. Ask whether to add the settings above its text or to move the page. Never write over it.

## 2. Draft one

1. List the tracked files that end in `.md`: `git -C <repo> ls-files "*.md"`.
2. Start from the example in `examples.md` that is closest to the repository, or from the text that `/plab-docs-plan` proposed.
3. Remove each pattern that names something the repository does not have, unless it is a page that people will expect to add, such as `CHANGELOG.md`.
4. On `not-docs:`, name every folder of plans, specs, idea notes, archives, dated posts, samples, test data and vendored code. Writing this line replaces the built-in one, so repeat any built-in pattern that still applies.
5. Below the second `---`, add the heading `# Documentation map` and one sentence for each thing that was left out and why.

Write each line as `name: pattern, pattern`, on one line. Do not write YAML lists, brackets, quotes or a comment after a pattern.

Then go to step 4.

## 3. Correct one

1. Run the command without `--check`, and keep the list.
2. Show the maintainer each `PROBLEM`, the line it names and the corrected line. Change those lines, in the place where the file is now, only on a yes. A request to fix the map is a yes.
3. Run the command in step 1 again. A corrected line can show a problem that was hidden before. The same yes covers it, so repeat until it prints `CLEAN`.
4. Run the command without `--check` again. Show the maintainer each document that joined the list, left it or went to another reader.
5. If the maintainer wants the map moved, go to step 5. If not, go to the last point of step 4.

## 4. Ask, write, and prove it

1. Show the maintainer the whole text, and name each file whose reader you were unsure of. Write it only on a yes.
2. Run the command in step 1 again. It must print `CLEAN`. If it prints `PROBLEM`, correct the map and run it again.
3. Run the command without `--check` and read the list. Look for a plan, an archived page or a sample that is in it, and for a page that is missing. Correct the map, and show the maintainer the final list.
4. Say that the map is to be committed, because it is a fact about the repository. Do not offer to add it to `.gitignore`. Commit it only if the maintainer or your skill says to.

## 5. Move an older map

Start from a map that prints `CLEAN`. If it does not, do step 3 first.

1. Run the command without `--check`, and keep the list.
2. Create `docs/internal/` if it is not there. If `git ls-files .claude/plab-ship.local.md` prints the path, use `git mv`. If it prints nothing, git was not tracking the file, so copy it to the new place and leave the old one for now.
3. In the new file, remove `.claude/plab-ship.local.md` from the lines, if it is there. Make the heading `# Documentation map`. If the text does not say why something is left out, offer a sentence for it.
4. Run the command without `--check` again. It must name the new file, and the list must be the same as in point 1. One difference is right: a map that listed itself is no longer in the list. While the old file is still there, a `PROBLEM` line says that it is not read, and that is expected.
5. If you copied the file, delete the old one only on a yes, because git has no copy of it.
6. Run the command with `--check`. It must print `CLEAN`. Then follow the last point of step 4.
