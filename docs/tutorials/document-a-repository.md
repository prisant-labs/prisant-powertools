# Document your first repository

<!-- start in: docs/tutorials/examples/tally -->

In this tutorial, we will document a small project with three skills. `/plab-docs-plan` finds what is missing, `/plab-docs-write` writes one page, and `/plab-docs-refresh` corrects that page after the project changes. At the end, the project will have a README that takes a new user from nothing to a first result, and every statement in it will be true.

The project is called Tally. It counts the words in a folder of text files. It is one short Python program, and its README does not say how to run it.

You need four things:

- Claude Code, with the [prisant-powertools plugin installed](../../README.md#-quick-start) in a version that lists `/plab-docs-plan` when you type `/plab`.
- Git. Check with `git --version`.
- Python 3.10 or later. Check with `python --version`.
- About 20 minutes. Claude works for 8 to 10 of them. In December 2026, four trial runs cost between 2 and 6 US dollars at API prices. On a subscription, it counts towards your usage limits.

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

The skills read a project's history, and they commit what they write. Make the folder a repository. Git lists the files, and your commit will have a different number. On Windows, Git may also warn about line endings, which does no harm:

<!-- expect: Start with Tally -->
```bash
git init --quiet -b main
git add .
git commit -m "Start with Tally"
```

```text
[main (root-commit) de73757] Start with Tally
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

After a minute or two, the reply says that the plan has 18 gaps and where the plan is. The reply can be long. Look for a question in words like these:

```text
The repository has no documentation map. Do you want me to save the map the plan proposes as `.claude/plab-ship.local.md`?
```

The words will differ a little each time, because Claude writes them. The map is a short file that says which files are documentation, and for whom. Answer:

```text
yes
```

Notice that the skill asked first. Without the map, each of the three skills has to guess which files are documentation.

Open the plan. It is the only file in `_output/plab-docs-plan/`, and its name starts with the date. Find the row for `README.md`:

```text
| gap-07 | human/use | how-to | `README.md` | human | no page gives a quick start; no page gives a command or an example to copy | 2 |
```

This is the gap you met in step 1. The plan lists 17 other gaps. A project this small does not need them all filled, and choosing is your job and not the skill's. We will fill this one. If its number is not `gap-07` in your plan, use your number from here on.

Claude then says that the map is saved. It may also ask whether to commit the map or to ignore it. You do not need to answer, because you will commit it yourself. Claude Code is using your terminal, so open a second one in the `tally` folder and run this there:

```bash
git add .claude
git commit -m "Add a documentation map"
```
<!-- not run: the map is made by Claude, so it exists only when you follow the tutorial -->

## 4. Write the page

Go back to Claude Code, and start a new conversation. The skill needs nothing from the last one, because the plan is in a file:

```text
/clear
```

Then ask for the page. Change the file name to the name of the plan you opened in step 3, because its date will differ:

```text
/plab-docs-write --plan _output/plab-docs-plan/2026-12-16_tally_docs-plan.md --gap gap-07
```

The skill stops at once and writes nothing:

```text
Should I create the branch `docs/gap-07-readme-quick-start` from `main`?
```

Your branch may have a slightly different name, such as `docs/readme-quick-start`. Either is fine.

Notice why it asks. It commits each page that it writes, and it never does that on your main branch. A new branch keeps the work apart until you have read it. Answer:

```text
yes
```

This step takes three to six minutes. Claude reads `tally.py`, writes the page, and runs every command on it in a copy of the project. Then it starts a helper, which has never seen Tally and tries to follow the page. You do not have to do anything. When it has finished, the reply says what a reader can now do, in words like these:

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

Notice the last line. A script of the skill wrote it after running the command, and Claude did not type that output. Lines between `<!--` and `-->` do not show when the page is displayed. Leave them as they are.

## 5. Make the page wrong

Projects change, and pages are left behind. Let us do that on purpose. We will rename `ignore.txt`, the list of words that Tally skips, to `skip.txt`. In your second terminal, run:

<!-- expect: no output -->
```bash
git mv ignore.txt skip.txt
```
<!-- ran: exit 0, matched -->

The program has to know the new name too. Open `tally.py` in an editor, find `ignored("ignore.txt")`, and change it to `ignored("skip.txt")`. Save the file. This commits the rename and your edit together:

```bash
git commit -a -m "Rename the list of skipped words"
```
<!-- not run: it commits an edit that you make by hand -->

The output should look like this, with your branch's name and a different number:

```text
[docs/gap-07-readme-quick-start 6b4efae] Rename the list of skipped words
 2 files changed, 1 insertion(+), 1 deletion(-)
 rename ignore.txt => skip.txt (100%)
```

Notice the branch name at the start. You are still on the branch from step 4, which is where the next skill will work too.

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

The skill corrects by itself only the lines that its script is sure about. If other lines still hold the old name, such as a quoted error message, the reply ends by asking about them. It may ask about several at once, each with a letter or a number. To accept them all, answer `yes to all`.

Check that the old name is gone:

```bash
git grep "ignore.txt" -- README.md
```
<!-- not run: the README that holds the old name is made by Claude, so it exists only when you follow the tutorial -->

There should be no output. If a line is printed, ask Claude to correct that line and commit it.

Notice what the skill did not need. You never told it about the rename. It saw that the README named a file that does not exist, and Git's history told it the new name.

## If a step goes differently

Claude writes new sentences each time, so small differences are normal. These are the ones that need you:

| What you see | What to do |
|---|---|
| Claude Code does not know `/plab-docs-plan` | Update the plugin, and restart Claude Code |
| `evidence-no-longer-holds` in step 4 | The README already has a quick start. Go on to step 5 |
| `plan-of-another-repository` in step 4 | The `tally` folder was renamed after step 3. Give it its old name back |
| Anything else | Delete the `tally` folder and start again from step 1. Nothing outside that folder was changed |

## What you built

Tally has a quick start that was tried before it was saved, and the page was corrected when the project changed. Both changes are on the branch that you agreed to in step 4, ready for you to merge. To do that, run `git switch main` and then `git merge` with the branch's name.

You can now do the same in a project of your own. The guides say how: [`/plab-docs-plan`](../skills/plab-docs-plan/README.md), [`/plab-docs-write`](../skills/plab-docs-write/README.md) and [`/plab-docs-refresh`](../skills/plab-docs-refresh/README.md). To learn what makes a page good, read [the documentation guide](../../references/documentation-guide.md).
