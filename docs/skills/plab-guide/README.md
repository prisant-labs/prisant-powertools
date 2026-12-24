# plab-guide

**Version:** 2.3.0
**Source:** [`skills/plab-guide/`](../../../skills/plab-guide/)

Learn a tool, a repository or an idea from a guide that cites its sources, plus a card of one or two pages that you can print. For any topic you name, the skill researches it and writes four files: a guide for reading, the same guide laid out to be easy to skim, a quick-reference card as a web page, and the card as a PDF. Every option, rule and script is in the [reference](reference.md), and real runs are in the [examples](examples.md).

## Quick start

1. Install the plugin by typing these two lines in Claude Code:

   ```text
   /plugin marketplace add prisant-labs/agent-plugins
   /plugin install prisant-powertools@prisant-labs
   ```

2. Check that you have Google Chrome or Chromium, because the PDF is drawn by one of them. The [README](../../../README.md#-quick-start) says where the plugin's folder is. The check prints the browser's path when it finds one. Without a browser you still get the other three files, and the check prints how to install one. The tool `pdfinfo`, from the Poppler tools, is optional. With it, the script counts the pages and fits the card to two.

   <!-- expect: chrome -->
   ```bash
   bash <plugin folder>/skills/plab-guide/scripts/check-toolchain.sh
   ```
   <!-- not run: it holds a placeholder that the reader replaces -->

3. Type the skill's name and a topic. The topic can be a repository address, the name of a tool, or an idea:

   ```text
   /plab-guide https://github.com/owner/repo
   /plab-guide jq
   /plab-guide systems thinking
   ```

4. Wait for the reply. It lists the four files and says what is weak, such as a section built from general knowledge and not from a source.

5. Open the folder `_output/plab-guide/<topic>-<date>/` under the folder where you started. Read the standard guide first. If you find long text hard to read, read the skim version, which has the same content.

6. Print the PDF. It is one or two pages and is made without a model, so drawing it again uses no model.

## When to use it

- Someone needs to learn a tool, a framework or a method from nothing.
- You want a one or two page card for a topic that you look up often.
- You want to write down what you know about a topic, in a form that you can update later.
- You are starting on a new repository and want both depth and a card.

## When to use something else

| You want | Use |
|---|---|
| Pages about your own project, with every command run | [`/plab-docs-write`](../plab-docs-write/README.md) |
| To turn your own rough notes into a decision | [`/plab-strategy-brief`](../plab-strategy-brief/README.md) |
| One paragraph about a topic | Ask in chat. The skill always writes the whole bundle |
| Persuasive or creative writing | Ask directly. The guide is structured reference prose |
| A topic with no reliable sources | The skill still writes it, and marks it a low-confidence draft |

## How to tell it worked

- The folder holds `<slug>_guide-standard.md`, `<slug>_guide-adhd.md`, `<slug>_quick-reference.html`, `<slug>_quick-reference.pdf` and `MANIFEST.yaml`, plus a `_work` folder of research notes.
- The top of the guide says how sure it is: `high`, `medium` or `low-confidence draft`. With fewer than three sources, a banner after the title names the limit.
- The reply says that its checks passed. It names any that it could not run.
- The PDF has one or two pages, and none of them is nearly empty.

## Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| The reply says there is no PDF, and an install hint | No Chrome or Chromium was found. Installed Microsoft Edge is never used, on purpose | Install one of them, then render the card again with the script in the [reference](reference.md#render-pdfsh) |
| `error: content still exceeds 2 pages at the minimum fit-scale` (exit 3) | The card holds more than two pages, even shrunk to 0.85 | Each box on the quick reference is a card. Drop the weakest or shorten the longest, then render again |
| `page(s) below density floor` (exit 4) | A page is almost empty | Add cards from the template's catalog, or expand the short ones |
| `the browser exited ... and produced no PDF` (exit 5) | The browser ran but wrote no file | Run the render script by hand to see the browser's own error |
| The folder name ends in a number, such as `-2` | The folder for that topic and day already existed, and the skill never overwrites one unless you pass `--force` | Use the new folder, or delete the old one |
| The guide is about a different thing with the same name | A tool or repository name is ambiguous | Pass `--type`, name the exact address, or limit the sources in your request, as the [examples](examples.md#how-to-build-a-guide-for-a-small-tool) do |
| The skill asks what kind of topic it is | It could not tell a tool from a concept, such as "Claude Code hooks" | Answer, or pass `--type repo-url`, `--type tool` or `--type concept` |
| A check says an em-dash or en-dash was found | Both are forbidden in every file the skill writes | Nothing, because the skill rewrites the sentence. If you edited the file yourself, reword it by hand |
| The reply says it worked from knowledge, with a banner | There was no network | Read each unverified marker as a claim to check |
