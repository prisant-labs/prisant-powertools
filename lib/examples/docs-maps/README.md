# Example documentation maps

Six maps that `lib/test-docs-map.py` runs, and that the [examples page](../../../docs/documentation-map/examples.md) shows. The page explains them. This folder is what the test reads.

Each folder has three files:

| File | Contents |
|---|---|
| `docs-map.md` | The map |
| `tree.txt` | The files of the repository it is run on, one path on each line |
| `output.txt` | What `docs-map.py` prints there, first alone and then with `--check` |

`with-mistakes` is wrong on purpose. When you change what the tool prints, update `output.txt` and the page together, because the test compares both.
