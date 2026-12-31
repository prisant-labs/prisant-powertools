# The page list

`<run>/pages.json` says which pages a run will write, before it writes one. `write-run.py pages` checks it and adds the fields it can work out. This file says what to put in it.

## An example

The target is a how-to page. Its options would make a second kind on one page, so they get a reference page of their own.

```json
[
  {
    "path": "docs/backup.md",
    "kind": "how-to",
    "summary": "add a guide to backing up the notes",
    "reader_sentence": "You can now back up every note with one command, and check that the copy is complete.",
    "link": {
      "file": "README.md",
      "after": "- [Install it](docs/install.md)",
      "line": "- [Back up your notes](docs/backup.md)"
    }
  },
  {
    "path": "docs/backup-options.md",
    "kind": "reference",
    "summary": "list the options of the backup command",
    "reader_sentence": "Every option of the backup command is on one page.",
    "split_from": "docs/backup.md"
  }
]
```

## Fields

| Field | Needed | Holds |
|---|---|---|
| `path` | Always | The page, written from the repository's root with `/` |
| `kind` | Always | One of the eight kinds in the documentation guide. A page that exists keeps the kind it has |
| `summary` | Always | A short phrase that starts with a verb. It is the commit's title and the changelog line's first words |
| `reader_sentence` | Outside `docs/internal/` | One sentence on what a reader gains, for the changelog line |
| `split_from` | On every page but the target | The listed page whose content it took. That page must link to it |
| `link` | When nothing links to the page yet. The `README.md` and `AGENTS.md` in the root need none | Where a reader will find it. `file` is a README, an index, `AGENTS.md`, or a page that lists its neighbours. `after` is a whole line that is in the file once, and `line` is the new line to put under it |
| `no_link` | In place of `link` | Why a page needs no link. This is rare, because a page nobody can find does not help |
| `corrects` | When it is true | An existing page said something false, so the changelog line goes under Fixed. Other changes to a page go under Changed |
| `cell` | When it differs from the target's | The reader and the depth that this page serves |
| `cold_read` | When the maintainer asks | `true` sends a page to the newcomer agent that would not go there by itself |

## When the list is refused

Nothing has been written when a list is refused, so change the list and check it again.

| Reason | What to do |
|---|---|
| `too-many-pages` | Stop. Propose the split that the message prints, and let the maintainer choose the first part |
| `kind-changes` | Keep the page's kind, and move the new content to a page of its own with `split_from` |
| `split-from` | The page belongs to another gap. Leave it out, and name it in the report |
| `no-link`, `link` | Choose a file from the list in the message, and copy the `after` line exactly |
| `wrong-reader`, `not-documentation` | The documentation map in `docs/internal/docs-map.md` puts this path elsewhere. Choose another path, or ask the maintainer about the map. If the path looks right, run `python <skill>/../../lib/docs-map.py --repo <repo> --check`, because the map may have a mistake |
| `page-has-changes` | Someone has uncommitted work there. Ask, and never discard it |
