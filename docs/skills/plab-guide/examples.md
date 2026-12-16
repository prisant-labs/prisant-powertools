# plab-guide examples

Real runs with their real output, from 2026-12-16. One was a live session in a copy of a small sample project called Tally, which counts the words in a folder of text files. The others ran the skill's own scripts on the quick-reference template that the skill ships, or on files made in a throwaway copy of this repository. Long output is trimmed and wrapped, bold marks are removed, and `[...]` marks each cut. To use the skill, start with [the guide](README.md). For every option, see the [reference](reference.md).

## How to build a guide for a small tool

<!-- outcome: ok -->

This was a live run. The sample project is two text files, a 36-line script and a short README. The request named the tool, said what kind of input it was, and limited the sources to the project's own files, so that the skill would not search the web for another tool called Tally.

```text
/plab-guide Tally, the word-counting tool in this folder --type tool. Use only README.md and tally.py in this folder as sources, and do not search the web.
```

The skill read its instructions, read the two files, and ran the script on a folder of its own to check how it behaves. It wrote the bundle, ran its checks, and ended with a reply that began:

```text
I built the Tally guide bundle, and every check the skill requires passed. All four files are in
`_output/plab-guide/tally-2026-12-16/`, which git already ignores, so the repository is unchanged.

tally_guide-standard.md      The 12-section guide, about 3,900 words including tables
tally_guide-adhd.md          The same text, with numbered headings, summary callouts and
                             clickable mini-contents added by a script
tally_quick-reference.html   An 11-card cheat sheet built on the skill's locked template
tally_quick-reference.pdf    One page, ink ratio 0.276
MANIFEST.yaml, _work/        The manifest, which validates, plus the research notes and outline
[...]
Sources: I used only `README.md` and `tally.py`, and I did not search the web. [...]
```

These are the headings of the standard guide, from `grep` on the file:

```text
## At a Glance
## Table of Contents
## Executive Summary
## Official Resources
## 80/20 - High-Leverage Practices
## Getting Started
## Key Terms
## In-Depth Breakdown
## Frequently Asked Questions
## Similar Tools & Alternatives
## Additional & Third-Party Resources
## Sources & Evidence
```

Notice what the skill did with the limit on sources. The guide begins with a banner that says it is a medium-confidence draft, because it rests on two sources, and the manifest records the same:

```text
research:
  source_count: 2
  sources_by_class:
    A: 2
    B: 0
    C: 0
  confidence: medium
```

The skill also reported, without being asked, what it could not stand behind. Its comparison with other tools is marked unverified, because it came from general knowledge and not from the two files. Its PDF cleared the density floor of 0.20 and missed the target of 0.30, because the project has one page of material.

The PDF was drawn by installed Google Chrome. No other browser is started by the skill's scripts.

## How to render a card to a PDF

<!-- outcome: ok -->

The quick-reference card is an HTML file, and the PDF is made from it by a script, with no model involved. This run uses the template that ships with the skill, copied under a new name, because the script writes its PDF beside the file it reads.

<!-- expect: render @ fit-scale 1.00 -->
```bash
cp skills/plab-guide/assets/templates/quick-reference-template_v1-technical-white.html card.html && bash skills/plab-guide/scripts/render-pdf.sh card.html 2>&1 | tail -n 5
```

```text
render @ fit-scale 1.00 -> 2 page(s)
pages:   2 (fit-scale 1.00)
page 1: ink_ratio=0.237 (55,360/233,750 pixels)  PASS
page 2: ink_ratio=0.215 (50,205/233,750 pixels)  PASS
ok
```
<!-- ran: exit 0, matched -->

Read the last line first. `ok` means that the card is on one or two pages and that every page is dense enough to print. Above it, `pages` says how many pages and at what scale. The scale stays at 1.00 unless the card was too long. Each `page` line gives the share of the page that is ink, with `PASS` when it is at least 0.20.

## How to read a card that is too thin to print

<!-- outcome: failed -->

A page with almost nothing on it fails the density check. This card is the word `hello` and nothing else:

<!-- expect: exit code: 4 -->
```bash
printf 'hello\n' > thin.html; code=0; bash skills/plab-guide/scripts/render-pdf.sh thin.html > out.txt 2>&1 || code=$?; tail -n 9 out.txt; echo "exit code: $code"
```

```text
error: 1 page(s) below density floor (20%)

fix candidates (in order of value):
  1. add cards from the catalog (glossary, decision matrix, comparison table, edge-case grid)
  2. expand short cards (more rows, more concept blurbs, more anti-patterns)
  3. add a diagram if the topic has structural relationships worth showing
  4. promote a span-3 card to span-6 if its content earns full width
  5. surface caveats / gotchas / edge cases not yet captured
page 1: ink_ratio=0.000 (62/233,750 pixels)  FAIL
exit code: 4
```
<!-- ran: exit 0, matched -->

Exit 4 means that a page is below the ink floor of 0.20. The message names the page and its ratio, here 0.000, and lists the fixes in order of value. Each fix is a change to the card, so rendering the same card again gives the same result.

## How to read a file that is not built from the template

<!-- outcome: failed -->

The card must keep the template's structure, so that every guide looks like the others. The fingerprint check looks for five markers. Here it is run on a file that is not a card at all:

<!-- expect: exit code: 3 -->
```bash
python skills/plab-guide/scripts/validate-template-fingerprint.py README.md || echo "exit code: $?"
```

```text
error: README.md does not carry the locked template fingerprint

missing markers:
  - :root variable block with --accent
      the locked template defines all theme variables in a single :root block
  - --font-body declaration
      font stack must be controlled via the locked CSS variable, not hardcoded
  - masthead class on header
      header must use the locked masthead pattern, not a bespoke <header>
  - grid container
      card grid must use the locked .grid class
  - card class on grid items
      grid items must use the locked .card class (with span-N modifier)

fix:
  1. cp assets/templates/quick-reference-template_v1-technical-white.html <output>.html
  2. edit in place: replace sample cards with topic content
  3. preserve the :root, .masthead, .grid, .card class system
  4. re-run this script to verify
exit code: 3
```
<!-- ran: exit 0, matched -->

Each missing marker comes with the reason for it. The fix is the three lines at the end of the message: copy the template, edit it in place, and keep its classes.

## How to read a diagram that was not drawn

<!-- outcome: failed -->

A card may hold a Mermaid diagram only when the request asks for one. The diagram is drawn as a separate image, and the card must not still hold its source text. The template ships two sample diagram blocks, so the check fails on it:

<!-- expect: exit code: 3 -->
```bash
python skills/plab-guide/scripts/validate-no-mermaid-fences.py skills/plab-guide/assets/templates/quick-reference-template_v1-technical-white.html || echo "exit code: $?"
```

````text
error: skills\plab-guide\assets\templates\quick-reference-template_v1-technical-white.html has 2 unrendered Mermaid block(s) (G-18 fail)

surviving block shapes:
  - 2x markdown fenced ```mermaid block

fix:
  1. confirm mmdc is installed: npm install -g @mermaid-js/mermaid-cli
  2. re-run Phase 6.5: python lib/render-mermaid.py <html-path>
  3. if a block fails to render, paste it into mermaid.live to debug syntax
  4. re-run this gate to verify
exit code: 3
````
<!-- ran: exit 0, matched -->

On a card of your own, this means that the drawing tool, `mmdc`, was missing or failed on a block. Install it, or remove the diagram card, and run the check again. A card with no diagram never meets this.

## How to read a manifest that is not valid

<!-- outcome: failed -->

The manifest lists what was made. A file with only a schema line is missing the rest:

<!-- expect: exit code: 1 -->
```bash
printf 'schema: plab-guide/v1\n' > MANIFEST.yaml; python skills/plab-guide/scripts/validate-manifest.py MANIFEST.yaml 2>&1 || echo "exit code: $?"
```

```text
validation failed for MANIFEST.yaml:
  - missing required top-level keys: ['artifacts', 'generated', 'generator_version', 'input', 'input_type', 'research', 'slug', 'topic']
  - input_type must be one of ['concept', 'repo-url', 'tool']; got None
  - research.source_count: must be a non-negative integer; got None
  - research.confidence: must be one of ['high', 'low-confidence', 'low-confidence draft', 'medium']; got None
  - artifacts: must have at least one entry
  - artifacts: missing recommended types ['explanatory-adhd', 'explanatory-standard', 'quick-reference-html', 'quick-reference-pdf'] (warning)
exit code: 1
```
<!-- ran: exit 0, matched -->

Each line names one thing to fix. The exit code is 1 for every line, including the ones that end in `(warning)`.

## How to read the length warning on a finished card

<!-- outcome: failed -->

The script that counts the visible text of a card is advisory. When the skill renders a PDF, it asks for 6,000 characters and only prints a note if the card has fewer. Run alone, the script asks for 11,000, so it fails on the template, which is a catalog of patterns and not a finished guide:

<!-- expect: exit code: 5 -->
```bash
code=0; python skills/plab-guide/scripts/measure-html-body-chars.py skills/plab-guide/assets/templates/quick-reference-template_v1-technical-white.html > out.txt 2>&1 || code=$?; tail -n 1 out.txt; echo "exit code: $code"
```

```text
body chars: 7,928  (threshold: 11,000)
exit code: 5
```
<!-- ran: exit 0, matched -->


The live Tally card, with 4,253 characters of text, gave exit 5 as well. Its PDF was still made, because the density check is the one that decides, and the card was dense enough on its one page.
