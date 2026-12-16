# plab-usage-audit examples

Runs with their real output. A real audit reads your transcripts, your settings and your credential files, so no example here runs on your own data. Each one is a script of the skill, run on the committed sample bundle in [`skills/plab-usage-audit/examples/sample-bundle/`](../../../skills/plab-usage-audit/examples/sample-bundle/), on the committed transcript fixtures in `skills/plab-usage-audit/scripts/fixtures/collect/`, or on a damaged copy of one of them. The fixtures are made-up sessions of a few lines each, so the dollar figures are small. The sample bundle describes an invented owner with two projects. The steps that call a model, the three brief workers and the verifier, are not run. To use the skill, start with [the guide](README.md). For every option, see the [reference](reference.md).

Each block was run in a throwaway copy of this repository, with an empty home folder, started in the skill's own folder. The slash command that starts the skill is not shown being run, because it reads a real home folder.

## What the answer and recommendations look like

<!-- outcome: ok -->

The first block is the five-minute version from `README.md` of the committed sample bundle, `skills/plab-usage-audit/examples/sample-bundle/`. The second is the first two recommendations from its `05-recommendations.md`. The sample is invented data for two made-up projects.

````markdown
## Five-minute version

| ID (handle) | Who acts | What it costs to skip | Mechanism |
|---|---|---|---|
| 2026-10-25 R1 (routing-pin) | owner decides | the Sonnet alias quietly drifts to an older priced model | setting |
| 2026-10-25 R2 (brief-citations) | agent | a brief worker's approval claim with no record ships unchallenged | skill |
| 2026-10-25 R3 (digest-reuse) | agent after a yes | the practice lane launches a reader even when the pulse already ran | skill |
| 2026-10-25 R4 (backup-check) | owner acts | the transcript backup silently stops and nobody notices for weeks | script |
````

````markdown
## 2026-10-25 R1 (routing-pin): decide whether to unpin the sonnet alias

The `sonnet` alias has drifted one release behind the family's current model for six weeks running, per `04-config.md`. The owner declined to pin it last cycle, a decision recorded at `docs/internal/decisions/sonnet-alias.md`, and asked to watch one more drift cycle before deciding again. This is that next data point.

**Who acts:** owner decides
**Mechanism:** setting

## 2026-10-25 R2 (brief-citations): refuse an uncited approval claim before it reaches the bundle

A brief worker's draft for this week again attributed an undocumented sign-off to the owner, the same failure class 2026-10-18 Y3's write-up first caught. The fix is mechanical: the main-loop assembly step already strips any sentence claiming an approval, a choice, or a decision that carries no backticked path or quotation, so this is a tightening of an existing check rather than a new one.

**Who acts:** agent
**Mechanism:** skill
````

Read the table first. Each row is one recommendation with its id, who acts, and what it costs to skip. Then open `05-recommendations.md` for the reasoning behind a row. `Who acts` tells you whether the row needs your decision or only an agent.

## How to check a bundle

<!-- outcome: ok -->

The sample bundle is a finished audit: the five numbered files, `README.md` and a `data/` folder. The checker is the step before the skill reports a run as done.

<!-- expect: CLEAN: canary proved -->
```bash
cd skills/plab-usage-audit
python scripts/bundle-check.py examples/sample-bundle
```

```text
self-test: PASS (the committed sample is clean and each of 11 rules, R1 to R9, failed its own mutation)
CLEAN: canary proved, examples/sample-bundle satisfies every rule.
```
<!-- ran: exit 0, matched -->

Notice the first line. Before it read your bundle, the checker broke the sample once for each of its rules, and each rule failed. That is the proof that a clean result can be believed. Exit 2 means that proof or the bundle could not be read, and it is never a clean result.

## How to measure a week of transcripts

<!-- outcome: failed -->

`collect.py` reads transcript files and prices every response by the model that ran. This run reads the committed fixtures and counts January 2026 in New York time. The `|| echo` shows the exit code:

<!-- expect: findings: -->
```bash
python scripts/collect.py --start 2026-01-01 --end 2026-01-31 --cutoff 2026-02-01T00:00:00Z --tz America/New_York --base scripts/fixtures/collect --out measured || echo "exit code: $?"
ls measured
```

```text
sessions=7 children=1
findings: ['unpriced_models', 'model_drift']
exit code: 1
agent_calls.json
children.json
global.json
projects.json
sessions.json
workflow_calls.json
```
<!-- ran: exit 0, matched -->

Exit 1 is a set of findings, not a crash. The collector wrote every file, and then named two things that need your attention. `unpriced_models` is a model that the price file does not list. The collector never guesses a price, so that model adds $0 to every dollar figure until you add its price. `model_drift` is a model family whose newest model never ran, while an older one did. That usually means a setting pins an old model. A real run carries both findings into the bundle.

To see them, read `global.json`:

<!-- expect: claude-unknown-test-model -->
```bash
python -c "
import json
g = json.load(open('measured/global.json'))
print('unpriced:', list(g['unpriced_models']))
for family, d in g['model_drift'].items():
    print('drift:', family, 'newest', d['newest'], 'ran', d['responses_newest_dedup'], 'times; older ran', d['older_with_responses_dedup'])
"
```

```text
unpriced: ['claude-unknown-test-model']
drift: sonnet newest claude-sonnet-5-5 ran 0 times; older ran {'claude-sonnet-5': 4}
drift: haiku newest claude-haiku-5-5 ran 0 times; older ran {'claude-haiku-4-5': 1}
```
<!-- ran: exit 0, matched -->

The `_dedup` in a field name means the count is after the rule that keeps one usage record for each response. Claude Code repeats the usage on every block of a streamed response, so the raw count is too high.

## How to fix a bundle that leaks a private path

<!-- outcome: failed -->

A copy of the sample bundle was damaged. One sentence was added to `02-shipped.md` that names a drive-letter path and a folder that your settings list as private. The check fails with rule R8. `scrub.py` redacts both, and the check runs again:

<!-- expect: R8 -->
```bash
cp -r examples/sample-bundle leaky
printf 'Notes are kept in %s:/work/notes and in _local/plans.\n' D >> leaky/02-shipped.md
python scripts/bundle-check.py leaky --private-pattern "_local/" || echo "exit code: $?"
python scripts/scrub.py leaky --private-pattern "_local/" | grep -v ": 0 redaction"
tail -1 leaky/02-shipped.md
python scripts/bundle-check.py leaky --private-pattern "_local/" | tail -1
```

```text
self-test: PASS (the committed sample is clean and each of 11 rules, R1 to R9, failed its own mutation)
R8: 02-shipped.md: contains the configured private pattern '_local/'
R8: 02-shipped.md: contains a drive-letter path
FINDINGS: 2 rule failure(s) in leaky
exit code: 1
leaky\02-shipped.md: 2 redaction(s)
TOTAL: 2 redaction(s) across leaky
Notes are kept in <drive>/work/notes and in <private>plans.
CLEAN: canary proved, leaky satisfies every rule.
```
<!-- ran: exit 0, matched -->

Notice that `scrub.py` keeps the tail of the path and replaces the private part, so the sentence still reads. Always run the checker after the scrubber, because the checker is what proves the redaction worked.

## How to read a bundle with no verification

<!-- outcome: failed -->

The `## Verification` section of `data/README.md` is how the bundle shows that a verifier checked every number. A bundle without it is not done. Here the heading was renamed:

<!-- expect: R6 -->
```bash
cp -r examples/sample-bundle unverified
sed -i 's/^## Verification$/## Checks/' unverified/data/README.md
(python scripts/bundle-check.py unverified || true) | grep "^R" | cut -c1-90
```

```text
R4: data/README.md: level-2 headings are ['Windows', 'Exclusion method', 'Reconciliation',
R6: data/README.md: no '## Verification' section
```
<!-- ran: exit 0, matched -->

R4 says the headings of the method notes are not the required eight, in order. R6 says there is no verification section. Both name the file, so the fix is to restore the section with the verifier's findings, or with `No corrections.` and the verifier's model.

## How to read a refusal for a missing bundle

<!-- outcome: refused -->

<!-- expect: cannot check a bundle that is not there -->
```bash
python scripts/bundle-check.py no-such-bundle || echo "exit code: $?"
```

```text
BROKEN: no-such-bundle is not a directory; cannot check a bundle that is not there
self-test: PASS (the committed sample is clean and each of 11 rules, R1 to R9, failed its own mutation)
exit code: 2
```
<!-- ran: exit 0, matched -->

Exit 2 means the checker could not look. Treat the bundle as unverified.

