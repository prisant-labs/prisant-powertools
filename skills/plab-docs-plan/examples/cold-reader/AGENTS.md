# AGENTS.md

A short agent document for the tests of the agent cold reader. Each section answers one or two of the routing questions.

## plab-spec

`plab-spec` writes a feature specification with numbered acceptance criteria.

## plab-wrap-session

`plab-wrap-session` closes a session and writes its log.

## Conventions

Generated artifacts go to `_output/<skill-name>/`, which git ignores. Never write an em-dash (U+2014) or an en-dash (U+2013). `plab-ship` writes its run record into `_local/_shipped/`.

## Working on a change

Work happens on a branch, and a change reaches `main` through a pull request when the checks pass.

## Build and validate

Run every test that the gate runs with `python3 scripts/run-tests.py`. The canonical manifest is `library.json`, and the others are generated from it.
