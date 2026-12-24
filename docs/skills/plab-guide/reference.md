# plab-guide reference

Arguments, output, rules, scripts and limits of the skill. To use it, see [the guide](README.md). For real output, see the [examples](examples.md).

## Synopsis

```text
/plab-guide <topic-or-repo-url> [--type repo-url|tool|concept] [--out <dir>] [--force] [--variant <name>] [--no-pdf] [--diagram] [--clean]
```

The skill runs when you type its name, and Claude Code can also choose it when you ask to "create a guide", "build a cheat sheet", or "explain X with a quick reference". Its argument hint shows only the first four arguments. The rest are named in the skill's body.

## Arguments

| Argument | Values | Default | Effect |
|---|---|---|---|
| `<topic-or-repo-url>` | A repository address, a tool name or an idea | None | What the guide is about |
| `--type` | `repo-url`, `tool`, `concept` | Detected | Skips detection. Without it, the skill asks you to confirm when the type is unclear, such as "Claude Code hooks" |
| `--out <dir>` | A folder | `_output/plab-guide/<slug>-<YYYY-MM-DD>/` under the current folder | Where to write the bundle. Saying "output to <path>" in the request works too |
| `--force` | Flag | Off | Allow writing into a folder that exists. Without it, the skill appends `-<n>` to the name and never overwrites |
| `--variant <name>` | `standard` or `adhd` | Both a standard and an ADHD guide | Choose one variant of the guide |
| `--no-pdf` | Flag | Off | Do not draw the PDF |
| `--diagram` | Flag | Off | Allow Mermaid diagrams. You can also say "with a diagram" or "include a diagram" |
| `--clean` | Flag | Off | Delete the `_work` folder when done |

The values that `--variant` takes are not named in the skill, so only the default is documented here.

### The three kinds of topic

| Type | Examples | How the skill researches it |
|---|---|---|
| `repo-url` | `https://github.com/owner/repo`, `git@github.com:owner/repo` | Fetches the README and the main documentation |
| `tool` | `jq`, `pandas`, `kubectl` | Searches for the tool's official documentation |
| `concept` | `OKRs`, `eventual consistency`, `bullet journaling` | Searches for canonical sources such as books, papers and well-known sites |

When the network is unavailable, the skill builds every file from what the model knows, marks the claims as unverified, and shows a confidence banner. You can also limit the sources in your request, and the skill then uses only those.

## Output

The default folder is `_output/plab-guide/<slug>-<YYYY-MM-DD>/`. The `_output` folder is meant to be gitignored.

| File | Contents |
|---|---|
| `<slug>_guide-standard.md` | The guide, in 12 sections, 1,500 to 6,000 words |
| `<slug>_guide-adhd.md` | The same text with skimming aids added |
| `<slug>_quick-reference.html` | A card of one or two printed pages |
| `<slug>_quick-reference.pdf` | The card as a PDF, one or two pages |
| `MANIFEST.yaml` | What was made: the topic, the type, the sources by class, the confidence, and each file |
| `_work/` | The intake, the research with its sources, and the outline. Removed with `--clean` |
| `<slug>_diagram-<N>.svg` | One for each diagram, only when `--diagram` was used. The card refers to it by `<img>` |

### The standard guide

Twelve sections, always in this order.

| # | Section | Holds |
|---|---|---|
| 1 | At a Glance | A table of 8 to 12 rows, each a field and a value |
| 2 | Table of Contents | Links to the sections |
| 3 | Executive Summary | 250 to 500 words, written last |
| 4 | Official Resources | A table of 5 to 15 links |
| 5 | 80/20 - High-Leverage Practices | 5 to 7 numbered practices |
| 6 | Getting Started | A mental model, a first step, and what to expect in the first session |
| 7 | Key Terms | 8 to 20 terms |
| 8 | In-Depth Breakdown | Four layers, each deeper than the one before: surface, structural, mechanical and expert |
| 9 | Frequently Asked Questions | At least 3 groups and 8 questions |
| 10 | Similar Tools & Alternatives | A comparison table |
| 11 | Additional & Third-Party Resources | At least five links, under four headings: Official, Community, Deep-Dive and Related |
| 12 | Sources & Evidence | The citations, which claim rests on which source, and the gaps |

The file begins with frontmatter, and a banner after the title when the confidence is not high. Each major section ends with `Section confidence: <level>.` A claim in the body cites a source as `[S<n>]`, and every source cited is listed in section 12.

### The ADHD guide

It is made from the finished standard guide, by changing its layout and not its words, so that the two cannot differ in content. It adds:

| Element | Rule |
|---|---|
| Numbered headings | A dot after the number: `## 5. 80/20 - ...`, `### 5.1. ...` |
| `[TL;DR]` | First line of every section |
| `[BOTTOM LINE]` | Last line of every section |
| `[QUICK NAV]` | A clickable list of links, in each section with four or more sub-sections |
| Tagged callouts | `[KEY]`, `[INSIGHT]`, `[WARNING]`, `[GOTCHA]` and `[STOP]`, each with an emoji |
| Section confidence | A green, orange or red circle for high, medium or low |
| Horizontal rules | Only before `##` headings |
| Paragraphs | At most three sentences |

### The quick-reference card

A card is built from the skill's locked template, `assets/templates/quick-reference-template_v1-technical-white.html`. It is copied first and then edited in place, with only the template's own classes.

- A grid of six columns. A card spans three columns by default, so that two sit side by side.
- A card of class `ref` has a rule on its left, for tables to look things up in. A card of classes `span-6 summary` is a closing banner across the page.
- The body text is 6.75 pt, in Segoe UI or a fallback, with Consolas for code.
- It uses one accent colour, so that it prints well in black and white.
- It holds no long installation guide, no "what is X" entries and no marketing text.

The look is set by a block of CSS variables at the top of the template, so one edit changes every card.

| Variable | Default | Controls |
|---|---|---|
| `--accent` | `#1f4b87` | The main colour |
| `--font-body` | `"Segoe UI", "Helvetica Neue", Arial, sans-serif` | The body font |
| `--size-body` | 6.75 pt, scaled by `--fit-scale` | The body size |
| `--bg-row-even` | `#e8edf2` | The shading of every other table row. Use `transparent` to drop it |
| `--fit-scale` | 1 | A scale for all text. `render-pdf.sh` lowers it to fit two pages |

The complete list has more than twelve size variables and more than twelve colour variables, plus spacing and accent rules. It is in `references/quick-ref-theme.md`. A change to the template affects guides made afterwards. Guides already made keep their styles.

### Confidence

| Value | Meaning |
|---|---|
| `high` | At least three sources, at least one of them class A, and at most two unverified claims in the body |
| `medium` | One or two sources, at least one of them class A, and at most five unverified claims in the body |
| `low-confidence draft` | No verified source, or only sources of class C |

The overall value is in the frontmatter and the manifest. A banner after the title names the limit when it is not `high`.

## What the skill does, in order

| Phase | Does |
|---|---|
| 1. Intake and classify | Detects the type, makes the slug, chooses the folder, and runs `check-toolchain.sh` to warn early about a missing browser |
| 2. Research and cite | Fetches or searches, and writes `_work/research.md` with each source graded A, B or C |
| 3. Outline | Plans the 12 sections and the card in `_work/outline.yaml` |
| 4. Standard guide | Fills a copy of the standard template |
| 5. ADHD guide | Transforms the standard guide. It does not write it again |
| 6. Card | Copies the locked template and replaces the sample cards. The card should be dense enough to fill one or two pages at an ink ratio of 0.30 or more per page |
| 6.5. Diagrams | Only with `--diagram`. Runs `lib/render-mermaid.py` |
| 7. PDF | Runs `render-pdf.sh`. This phase uses no model |
| 8. Manifest | Writes `MANIFEST.yaml` and runs `validate-manifest.py` and `validate-no-mermaid-fences.py` |

## Quality gates

There are 19. A failure of a critical gate stops the output. Gates G-5, G-6, G-9 and G-10 only warn, and G-19 only advises.

| Gate | Checks |
|---|---|
| G-1 | The standard guide has every section, in order |
| G-2 | The ADHD guide has the standard structure and the added aids |
| G-3 | At least 3 groups and 8 questions in both guides |
| G-4 | Every `[S<n>]` cited is listed in the sources |
| G-5 | The length of the executive summary (warning) |
| G-6 | The length of each layer (warning) |
| G-7 | The card has no banned content |
| G-8 | The PDF has one or two pages, and each has an ink ratio of at least 0.20. The target is 0.30 |
| G-9 | The count of sources (warning) |
| G-10 | A folder with the same name exists (warning) |
| G-11 | No em-dash (U+2014) and no en-dash (U+2013) in any file. This is checked by search, and a hit means rewriting the sentence |
| G-12 | The ADHD numbering uses a dot, not a slash |
| G-13 | Horizontal rules only before `##` in the ADHD guide |
| G-14 | `[QUICK NAV]` entries are clickable links |
| G-15 | No table of two rows |
| G-16 | Every table has column headers |
| G-17 | The card keeps the locked template |
| G-18 | The card has no Mermaid source left |
| G-19 | The card has enough text. Advisory |

## Files it reads

| File | Read at |
|---|---|
| `references/voice-and-style.md` | Before any writing. Do and do not, the dash rule, paragraph length, how to cite |
| `references/research-and-citation.md` | Before any writing. The source classes A, B and C, the citation marks, the manifest |
| `references/progressive-disclosure.md` | Before any writing. The four layers |
| `references/faq-generation.md` | Before any writing. How to derive groups, which question shapes are banned |
| `references/guide-structure-standard.md` | Phase 4 |
| `references/guide-structure-adhd.md` | Phase 5 |
| `references/quick-ref-html-patterns.md` | Phase 6 |
| `references/quick-ref-theme.md` | Phase 6, for a change of look |
| `../../references/diagrams.md` | Phase 6.5. When a diagram helps, which type, and how to check it |
| `references/pdf-toolchain.md` | Phase 7. Browsers, install hints and troubleshooting |
| `assets/templates/guide-template_standard.md` | Phase 4. The skeleton of the standard guide, locked |
| `assets/templates/guide-template_adhd.md` | Phase 5. The skeleton of the ADHD guide, locked |
| `assets/templates/quick-reference-template_v1-technical-white.html` | Phase 6. The card template, locked |

A change to a locked template changes what every guide looks like, and needs a new version of the skill.

## Scripts

The skill runs these for you. Each can also be run alone. They use no model, and `scripts/` is in the skill's folder. The one that is not in it, `lib/render-mermaid.py`, is in the plugin's folder. Each needs Python 3, and `validate-manifest.py` needs the `pyyaml` package.

| Script | Does |
|---|---|
| `check-toolchain.sh` | Finds Chrome or Chromium, and reports `pdfinfo` and `mmdc` |
| `render-pdf.sh` | Draws the PDF, fits it to two pages, and checks the density |
| `measure-pdf-density.py` | Measures the ink ratio of each page of a PDF |
| `measure-html-body-chars.py` | Counts the visible characters of a card |
| `validate-template-fingerprint.py` | Checks that a card keeps the locked template |
| `validate-no-mermaid-fences.py` | Checks that no Mermaid source is left in a card |
| `validate-manifest.py` | Checks `MANIFEST.yaml` |
| `regression-test.sh` | Draws the saved baseline cards again and checks them |
| `../../lib/render-mermaid.py` | Draws each Mermaid block as an SVG file and refers to it from the card |

`test-guide-scripts.py` tests the two shell scripts and the manifest validator, with a fake browser and a fake `pdfinfo`. It is not listed above because it is a test.

### check-toolchain.sh

```text
check-toolchain.sh
```

It looks for Google Chrome, then Chromium, at the usual places for macOS, Linux and Windows. Installed Microsoft Edge is not looked for, on purpose, because a new headless Edge profile can be signed in to the user's Microsoft account and copy their browsing data into it. The path of the browser is printed. Whether `pdfinfo` and `mmdc`, the command line tool of Mermaid, are present is printed too.

| Exit | Meaning |
|---|---|
| 0 | A browser was found |
| 2 | None was found. An install hint is printed, with a list of the three files that are still made |

### render-pdf.sh

```text
render-pdf.sh <input.html> [output.pdf]
```

The output defaults to the input's name with `.pdf`. It removes any earlier PDF at that path, draws the card, and counts the pages with `pdfinfo`. If there are more than two, it draws again on a throwaway copy with `--fit-scale` at 0.95, 0.90 and 0.85, so that your card is never changed. Then it measures the ink on each page. Without `pdfinfo` it draws once at scale 1.00 and does not count. Without `pdftoppm`, which comes with the Poppler tools as `pdfinfo` does, it skips the density check.

| Exit | Meaning |
|---|---|
| 0 | One or two pages, and every page is dense enough. The last line is `ok` |
| 1 | Wrong arguments, or the input is missing |
| 2 | No Chrome or Chromium |
| 3 | The card is longer than two pages even at the smallest scale |
| 4 | A page is below the ink floor of 0.20 |
| 5 | The browser wrote no PDF. The file is the proof, so this exit is used even when the browser itself reported success |

If the browser exits with an error and still wrote a PDF, the script prints a note and goes on.

### measure-pdf-density.py

```text
measure-pdf-density.py <pdf> [--threshold <ratio>] [--dpi <n>] [--ink-cutoff <0-255>] [--quiet]
```

| Option | Default | Effect |
|---|---|---|
| `--threshold` | 0.20 | The least ink ratio that a page may have |
| `--dpi` | 50 | The resolution that each page is drawn at |
| `--ink-cutoff` | 240 | A pixel darker than this counts as ink |
| `--quiet` | Off | Print only on failure |

It needs `pdftoppm`. It counts pixels and not words, because a page with a diagram has many pixels and few words.

| Exit | Meaning |
|---|---|
| 0 | Every page meets the floor |
| 1 | The PDF does not exist |
| 2 | Wrong arguments, `pdftoppm` was not found, or the PDF could not be read |
| 4 | A page is below the floor |

### measure-html-body-chars.py

```text
measure-html-body-chars.py <html> [--threshold <n>]
```

It counts the visible characters in the body, leaving out scripts, styles and tags. The default threshold is 11,000. `render-pdf.sh` uses 6,000 and only prints a note on failure.

| Exit | Meaning |
|---|---|
| 0 | At or above the threshold |
| 2 | Wrong arguments, or the file was not found or could not be read |
| 5 | Below the threshold, with a list of fixes |

### validate-template-fingerprint.py

```text
validate-template-fingerprint.py <html>
```

It looks for five markers: a `:root` block with `--accent`, `--font-body`, the `masthead` class, a `grid` container, and the `card` class.

| Exit | Meaning |
|---|---|
| 0 | All five are present |
| 1 | Wrong arguments |
| 2 | The file was not found |
| 3 | A marker is missing. Each one is named, with the fix |

### validate-no-mermaid-fences.py

```text
validate-no-mermaid-fences.py <html>
```

It finds three kinds of block: a fenced ` ```mermaid ` block, `<pre><code class="language-mermaid">`, and `<div class="mermaid">`.

| Exit | Meaning |
|---|---|
| 0 | None is left |
| 1 | Wrong arguments |
| 2 | The file was not found |
| 3 | At least one is left |

### validate-manifest.py

```text
validate-manifest.py <MANIFEST.yaml>
```

The schema line of a manifest must be this:

```text
schema: plab-guide/v1
```

It checks the required keys, the schema line (shown below), the input type, the source counts, the confidence value, the artifact types, that each listed file exists, and that the PDF has one or two pages. It accepts `low-confidence` as well as `low-confidence draft`, so that older manifests still pass.

| Exit | Meaning |
|---|---|
| 0 | Valid |
| 1 | A problem was found. Each is printed. A problem marked `(warning)`, such as a missing recommended artifact or a PDF of three pages, also gives exit 1 |
| 2 | The file was not found or could not be read, or `pyyaml` is not installed |

### regression-test.sh

```text
regression-test.sh
```

It draws the saved baseline cards to PDFs in a temporary file, so the saved PDFs stay as they were, and checks that each has one or two pages. The baselines are not shipped. Point `PLAB_GUIDE_EXAMPLES_DIR` at your own. It expects these bundles: `superpowers`, `memsearch`, `glow-2026-04-30`, `okrs-2026-05-01`, `bullet-journaling-2026-05-01`, `systems-thinking-2026-05-01` and `jq-2026-05-01`.

| Exit | Meaning |
|---|---|
| 0 | At least one bundle passed and none failed |
| 1 | A bundle failed |
| 2 | No browser, or the folder is missing, or nothing was verified. A bundle that could not be counted for lack of `pdfinfo` is reported as `SKIP`, never as `PASS` |

### render-mermaid.py

```text
python <plugin folder>/lib/render-mermaid.py <html> [--quiet]
```

It finds the same three kinds of block, draws each with `mmdc`, writes `<html-stem>_diagram-<N>.svg` beside the card, and replaces the block with an image reference. The card stays small because the drawing is outside it. If `mmdc` is missing, it warns and exits 0, and gate G-18 then fails on the blocks that remain.

| Exit | Meaning |
|---|---|
| 0 | Done, or `mmdc` is missing |
| 1 | Wrong arguments or the file was not found |
| 2 | `mmdc` failed on at least one block |

## Failure modes

| What happens | Result |
|---|---|
| No browser | No PDF, and an install hint. The other three files are made |
| The browser writes no PDF | `render-pdf.sh` exits 5. The other three files are made |
| Content over two pages | The scale falls to 0.85 first. Only after that does it fail, with exit 3 |
| A card that fits on one page | Accepted. G-19 may warn, and the build passes if G-8 does |
| A page under 0.20 ink | Exit 4. Add cards, expand short cards or rebalance them |
| Fewer than three sources | `medium` for one or two when at least one is class A, `low-confidence draft` for none |
| A dash is found | G-11 fails. Rewrite the sentence |
| `mmdc` is missing | The blocks remain, and G-18 fails with an install hint |
| A Mermaid block does not draw | The error is printed, the other blocks go on, and G-18 fails on that one |
| The folder exists | `-<n>` is added. Nothing is overwritten without `--force` |
| No network | Everything is built from the model's knowledge, marked unverified |

## Limits

- The guide is as good as its sources. With fewer than three, it is marked medium or a draft, and a limited request such as "use only these files" caps the confidence at that.
- The skill does not check that a claim is true. It cites where each claim came from, and it marks the ones it inferred.
- It does not write persuasive or creative text.
- The PDF can only be drawn with Chrome or Chromium. No other browser is tried.
- The card is dense by design, at 6.75 pt. Print one to see whether you can read it.
- The skill's specification and plan are not shipped with the plugin.
- The saved baselines are not in the plugin, so `regression-test.sh` cannot run until you supply some.
