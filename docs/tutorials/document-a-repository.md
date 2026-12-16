# Document your first repository

<!-- start in: docs/tutorials/examples/tally -->

In this tutorial, we will document a small project with three skills. `/plab-docs-plan` finds what is missing, `/plab-docs-write` writes one page, and `/plab-docs-refresh` corrects that page after the project changes. At the end, the project will have a README that takes a new user from nothing to a first result, and every statement in it will be true.

The project is called Tally. It counts the words in a folder of text files. It is one short Python program, and its README does not say how to run it.

You need four things:

- Claude Code, with the [prisant-powertools plugin installed](../../README.md#-quick-start) at a version that has the three skills.
- Git. Check with `git --version`.
- Python 3.10 or later. Check with `python --version`.
- About 20 minutes. Claude works for about 10 of them. The same run cost between 5 and 6 US dollars at API prices in December 2026. On a subscription, it counts towards your usage limits.

## 1. Run Tally

Get a copy of Tally that is yours to change. In a folder where you keep projects, run:

```bash
git clone https://github.com/prisant-labs/prisant-powertools.git
cp -r prisant-powertools/docs/tutorials/examples/tally tally
cd tally
```
<!-- not run: it downloads this repository -->

Stay in the `tally` folder for the rest of the tutorial. Now count the words in the two sample notes. You should see five words, each with its count:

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

Notice that you had to be told that command. Tally's README does not give it. That is the kind of gap we are going to find.

## 2. Put Tally in Git

The skills read a project's history, and they commit what they write. Make the folder a repository. Git lists the files, and your commit will have a different number:

<!-- expect: Start with Tally -->
```bash
git init --quiet -b main
git add .
git commit -m "Start with Tally"
```

```text
[main (root-commit) 8db4529] Start with Tally
 6 files changed, 58 insertions(+)
 create mode 100644 .gitignore
 create mode 100644 README.md
 create mode 100644 ignore.txt
 create mode 100644 notes/monday.txt
 create mode 100644 notes/tuesday.txt
 create mode 100644 tally.py
```
<!-- ran: exit 0, matched -->

Notice `.gitignore` in the list. It keeps the skills' own reports, which go in `_output/`, out of your commits.

## 3. Find what is missing

Start Claude Code in the `tally` folder, and type:

```text
/plab-docs-plan
```

After a minute or two, the reply says that the plan has 18 gaps and where the plan is. It ends with a question:

```text
The repository has no documentation map. Do you want me to save the map the plan proposes as `.claude/plab-ship.local.md`?
```

The words will differ a little each time, because Claude writes them. Answer:

```text
yes
```

Notice what the map does. It tells the three skills which files are documentation, so that they do not have to guess.

Open the plan, which is in `_output/plab-docs-plan/`. Find the row for `README.md`:

```text
| gap-07 | human/use | how-to | `README.md` | human | no page gives a quick start; no page gives a command or an example to copy | 2 |
```

This is the gap you met in step 1. The plan asks for 17 other pages. A project this small does not need them all, and choosing is your job and not the skill's. We will fill this one.

Open a second terminal in the `tally` folder, and commit the map:

```bash
git add .claude
git commit -m "Add a documentation map"
```
<!-- not run: the map is made by Claude, so it exists only when you follow the tutorial -->

## 4. Write the page

Go back to Claude Code, and start a new conversation:

```text
/clear
```

Then ask for the page. Put your plan's file name in place of this one, which has the date of the day it was written:

```text
/plab-docs-write --plan _output/plab-docs-plan/2026-12-16_tally_docs-plan.md --gap gap-07
```

The skill stops at once and writes nothing:

```text
Should I create the branch `docs/gap-07-readme-quick-start` from `main`?
```

Notice why it asks. It commits each page that it writes, and it never does that on your main branch. Answer:

```text
yes
```

This step takes about six minutes. Claude reads `tally.py`, writes the page, and runs every command on it in a copy of the project. Then a second agent, which has never seen Tally, tries to follow the page. When it has finished, the reply starts like this:

```text
A reader of `README.md` can now run Tally on the sample notes with one command, read what it prints, and fix the three errors that can stop it.
```

Open `README.md`. It now has a quick start, and the output you saw in step 1 is there:

````markdown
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

Notice the last line. A script wrote it after it ran the command. Claude did not type that output.

## 5. Make the page wrong

Projects change, and pages are left behind. Let us do that on purpose. In your second terminal, give the list of skipped words a better name:

<!-- expect: no output -->
```bash
git mv ignore.txt skip.txt
```
<!-- ran: exit 0, matched -->

The program has to know the new name too. Open `tally.py`, find `ignored("ignore.txt")`, and change it to `ignored("skip.txt")`. Save the file, and commit both changes. Git reports the new name, and one more changed file for your edit:

<!-- expect: rename ignore.txt => skip.txt (100%) -->
```bash
git commit -a -m "Rename the list of skipped words"
```

```text
[main 006aae2] Rename the list of skipped words
 1 file changed, 0 insertions(+), 0 deletions(-)
 rename ignore.txt => skip.txt (100%)
```
<!-- ran: exit 0, matched -->

Tally still works. But the README still says `ignore.txt`, in several places.

## 6. Correct the page

In Claude Code, start a new conversation with `/clear`, and type:

```text
/plab-docs-refresh
```

In a minute or two, the reply says how many lines it corrected, and names the commit:

```text
I fixed four lines in the README that still named `ignore.txt`, which was renamed to `skip.txt`.
```

Your number may be different, because your README was written for you.

If the README quotes an error message with the old name in it, the skill may ask whether to change that too. Answer `y`.

Check that the old name is gone:

```bash
git grep "ignore.txt" -- README.md
```
<!-- not run: the README that holds the old name is made by Claude, so it exists only when you follow the tutorial -->

There is no output, because nothing in the README says `ignore.txt` now.

Notice what the skill did not need. You never told it about the rename. It saw that the README named a file that does not exist, and Git's history told it the new name.

## What you built

Tally has a quick start that was tried before it was saved, and the page was corrected when the project changed. Both changes are on the branch that you agreed to in step 4, ready for you to merge.

You can now do the same in a project of your own. The guides say how: [`/plab-docs-plan`](../skills/plab-docs-plan/README.md), [`/plab-docs-write`](../skills/plab-docs-write/README.md) and [`/plab-docs-refresh`](../skills/plab-docs-refresh/README.md). To learn what makes a page good, read [the documentation guide](../../references/documentation-guide.md).
