# The docs check's sample

`lib/docs-check.py --self-test` copies `tree/` into a temporary folder, turns it into a small git repository with one release tag, and runs every rule against it. Each rule has one planted claim that it must report, and each guard has a lookalike that must stay clean. The lists are `PLANTED` and `LOOKALIKES` in the script.

Three things are written at run time because they cannot be committed here: two pages that hold an em-dash, which this repository's dash check refuses; a third skill, which makes the stated count wrong; and a file inside the ignored folder `private/`.

The false statements in `tree/` are deliberate. This folder matches the documentation map's `*/examples/*` glob, so the check never reads it as this repository's own documentation.
