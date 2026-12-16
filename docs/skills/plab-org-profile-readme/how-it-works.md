# How plab-org-profile-readme works

This page explains why a run of `plab-org-profile-readme` is built the way it is, for a reader who wants to trust the pull request it opens. To use the skill, start with the [guide](README.md). For every flag, file and rule, see the [reference](reference.md).

The short answer is that a script gathers the facts, the model writes the sentences, and a second script decides whether the page is done. The model is never the judge of its own page.

## One call gathers the facts

A run starts with one script, `derive-profile-facts.py`. It reads the organization once and writes the result to one file. It reads each covered repository with its releases and tags. It reads the public forks and the archived repositories. It reads the current page and standard, and any open pull request from an earlier run. Every later step reads that file and nothing else about GitHub, so the whole run works from one consistent picture of the organization.

A covered repository is one the page must account for. It is public, it is not a fork, it is not archived, and it is not `.github` itself. Forks and archived repositories are named in their own lists, because they are public, and a standard may choose to show a fork.

### Why a private name is a digest

The page and its pull requests are public. The credentials of a run can often see private repositories, and anything the model reads can end up in prose. So the facts carry each private repository only as a SHA-256 digest of its lowercased name. The name never enters the model's context. The checker can still hash each word of the page, the pull request body and the standard, and reject a word whose digest matches. That is how a private name is kept out without the checker ever knowing the name.

## The page is written to the standard

A standard is a JSON file that records the page's format: its sections in order, seven options, its categories, and the repositories it leaves out or adds. It lives beside the page, in `profile/standard.json`, so that the format survives from one run to the next and from one person to the next.

The run takes one of four paths, and the first row that matches wins:

- With `--setup`, it sets up the standard, then writes the page.
- With a standard and no page, it fills a scaffold. Every heading, entry, label, badge and release link comes from the facts. Every sentence a person should write is a marker, and the model replaces each marker with prose drawn from that repository's own README and release notes.
- With a standard and a page, it changes only what the facts contradict and what your instruction asks. The page keeps its voice and its hand-written lines.
- With a page and no standard, it checks only the facts, opens nothing, and suggests `--setup`.

A repository can be new to the page. The run does not add it silently. A public scratch repository would land on the organization's front page in the next pull request, so the run asks you once, for all new repositories together, whether to add or ignore each. An ignored repository goes into the standard's `exclude` list with a reason of at least three words. The checker then fails a page that lists it anyway, because an exclusion that the page ignores means nothing.

### Adopting an existing page

`--setup` can read the page you already have and record what it does as the standard. This is fast, and it has one risk. Adoption turns whatever the page does now into a rule, including an accident. So the skill shows you every exclusion and inclusion it recorded, each marked "confirm" in its reason, and changes what you correct before it goes on.

## A checker decides when the page is done

A page that looks right is not a page that is right. `profile-check.py` runs fourteen rules. Seven check facts: every covered repository is listed or excluded, no link points at a missing, archived or private repository, release links name real tags, the newest release is the one shown, badges name the right organization, and no word is a private name. Six check the standard: sections, shared text, badges, recent changes, labels and featured order. One checks the pull request body. The [reference](reference.md#the-fourteen-rules) lists each rule.

A release can change nothing a user would notice. The standard may then name it in `skip_releases`, with a reason, and the checker compares the page against the newest release that is not skipped. This rule exists because a strict newest-release check would have rejected a correct page.

### The checker proves itself first

Every run of the checker first proves its own rules. It takes the committed sample page, breaks it once for each rule, and requires each rule to fail. A rule that has gone blind therefore stops the run with exit 2 instead of passing everything. This is why exit 2 is never read as clean. CI runs the same self-test and the script's own tests on every pull request.

## One pull request, updated in place

The branch is named `plab-org-profile-readme/<date>`, and the prefix is how a later run recognises a pull request as its own. If one is already open, the run updates that branch and rewrites its body. It does not stop, and it does not open a second one. Two scheduled routines kept two organization pages current before this skill, and they stalled whenever their last pull request was still waiting, so the pages drifted for weeks. When the checked page is identical to the current one, no branch is made.

The skill never merges, and it never commits to the default branch. It writes to one repository, `.github`, and reads every other. You review the diff, and you merge.

## What it does not do

- It does not prove the prose is true or well written. The rules prove the page's facts and its structure. The model writes the prose from each repository's own README and releases, and you review it.
- It does not name a private repository, on the page, in the pull request body or in the standard, whatever the instruction.
- It does not cover a user account's profile page.
