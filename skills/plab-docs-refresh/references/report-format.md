# The report and the words file

`build-report.py` writes the whole report from the run file. You write only the words file, which holds what a script cannot.

## The words file

```json
{
  "answer": "Two statements were wrong and are corrected. One page promises a record of its changes and keeps none.",
  "changelog": {
    "README.md:3": "the number of skills in the README"
  }
}
```

- **`answer`** is two to five plain sentences for someone who reads nothing else. Say what was wrong, what is fixed, and what needs a decision. When nothing was wrong, say that. Do not name rules, ids or counts, because the report adds the counts itself.
- **`changelog`** has one entry for each corrected or proposed place that a user of the project can read. The key is `<file>:<line>`. The value completes the sentence "Fixed: ...", so write what was wrong as the reader saw it. The builder names any entry that is missing and any that is not needed, such as one for a declined finding. Places under `docs/internal/` and in a changelog need none.

## The sections, in order

| Section | Holds |
|---|---|
| Answer | Your words, then one line of counts |
| Applied | Computed fixes and accepted findings, each with its commit |
| Asked | Statements the repository disproves, numbered, waiting for an answer |
| Judged by a model | What the judge found, numbered, waiting for an answer |
| Declined | What the maintainer chose to leave as it is. It gets no changelog line |
| Unverified | What a script noticed and could not settle. It is not a claim that the page is wrong |
| Gate gaps | Findings an existing check should have caught, with the check's name |
| Size limits | Agent documents over their limit in `.github/docs-budgets.json` |
| Changelog draft | One `Fixed` line for each corrected place |
| Coverage | What was checked, what the judge read, and what it did not |

Each finding carries its id, file, line, claim, evidence and proposed fix. A numbered one adds a confidence. A long claim is cut around the words in question and marked `[...]`, and the run file keeps the whole line.

## Confidence

| Word | Meaning |
|---|---|
| high | The repository or the document itself settles it |
| medium | The reading is the natural one, and another is possible |
| low | Worth a look, and easily wrong |

A finding under Asked is always high, because a script found it and the repository disproves it.
