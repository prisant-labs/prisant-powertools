# plab-project-pulse examples

Runs with their real output. A real pulse reads every repository under your folders and your session logs, so no example here runs on a real folder. Each one is a script of the skill, run on the committed sample in [`skills/plab-project-pulse/examples/sample-pulse/`](../../../skills/plab-project-pulse/examples/sample-pulse/), on a damaged copy of it, or on a toy folder that the example creates. The sample describes an invented owner with nine repositories. The commands that call a model, the scouts and the readiness judge, are not run. To use the skill, start with [the guide](README.md). For every option, see the [reference](reference.md).

Each block was run in a throwaway copy of this repository, started in the skill's own folder. The slash command that starts the skill is not shown being run, because it reads a real home folder.

## What a pulse looks like

<!-- outcome: ok -->

The sample pulse has no `readout.md`, so this command prints the two ranked lists that a readout is built from. They come from `pulse.json` in the committed sample, `skills/plab-project-pulse/examples/sample-pulse/pulse.json`.

<!-- expect: Waiting on you -->
```bash
cd skills/plab-project-pulse
python -c "
import json
p = json.load(open('examples/sample-pulse/pulse.json'))
print('Waiting on you, oldest first')
for w in p['waiting_on_you']:
    print('%2d days  %s: %s' % (w['age_days'], w['repo'], w['item']))
print()
print('Next steps, ranked')
for n in p['whats_next']:
    print('%d. %s: %s (%s acts)' % (n['rank'], n['repo'], n['item'], n['who']))
"
```

```text
Waiting on you, oldest first
28 days  side/zeta-notes: decide whether to delete the notes vault
21 days  work/epsilon-archive: confirm the archive retention policy
10 days  work/beta-lib: pick a retry backoff ceiling
 7 days  work/beta-lib: approve the new logging format
 4 days  work/gamma-service: confirm the new staging URL
 0 days  work/alpha-app: approve the export schema change

Next steps, ranked
1. work/alpha-app: wire the retry queue into the export job (owner acts)
2. work/beta-lib: add integration tests for the retry queue (agent acts)
3. work/gamma-service: move the deploy notes into the session log (owner acts)
4. work/delta-tool: cut a patch release (agent-after-yes acts)
5. work/alpha-app: add a second export format (owner acts)
```
<!-- ran: exit 0, matched -->

Read the first list from the top, because the oldest waiting item is the one that has waited longest for you. In the second list, the word in brackets says who acts. Each repository name tells you where to go, and each item has a source file in `pulse.json` that you can open.

## How to check a pulse folder

<!-- outcome: ok -->

The sample folder holds a finished pulse: its facts, scouts, curation, `pulse.json`, `readiness.json`, `coverage.md` and `dashboard.html`. The checker is the last step of every run.

<!-- expect: CLEAN: canary proved -->
```bash
python scripts/pulse-check.py examples/sample-pulse
```

```text
self-test: PASS (the sample is clean and each of 11 rules failed its own mutation)
CLEAN: canary proved, examples/sample-pulse satisfies every rule.
```
<!-- ran: exit 0, matched -->

Notice the first line. Before it read your folder, the checker broke the sample once for each of its eleven rules, and each rule failed. Exit 2 means that proof or the folder could not be read, and it is never a clean result.

## How to read a pulse that fails its check

<!-- outcome: failed -->

A copy of the sample was damaged twice. The `## Agents` heading was deleted from `coverage.md`, and the first repository's `activity` was changed from `active` to `busy`:

<!-- expect: R2: -->
```bash
cp -r examples/sample-pulse damaged
sed -i 's/^## Agents$/Agents/' damaged/coverage.md
python -c "p = 'damaged/pulse.json'; t = open(p).read(); open(p, 'w').write(t.replace('\"activity\": \"active\"', '\"activity\": \"busy\"', 1))"
python scripts/pulse-check.py damaged || echo "exit code: $?"
```

```text
self-test: PASS (the sample is clean and each of 11 rules failed its own mutation)
R2: repository 0 ('work/alpha-app') has activity 'busy', not one of ['active', 'dormant']
R9: coverage.md's level-2 headings are ['Window and zone', 'Roots and depth', 'Repositories found and aliases skipped', 'Repositories without an upstream', 'gh failures', 'Snapshots read and stale', 'Logs read and nonstandard names', 'Escalations and items still missing']; expected exactly ['Window and zone', 'Roots and depth', 'Repositories found and aliases skipped', 'Repositories without an upstream', 'gh failures', 'Snapshots read and stale', 'Logs read and nonstandard names', 'Agents', 'Escalations and items still missing'], in order
FINDINGS: 2 rule failure(s) in damaged
exit code: 1
```
<!-- ran: exit 0, matched -->

Each failure names its rule. R2 says a repository has an `activity` that is neither `active` nor `dormant`. R9 says the nine headings of `coverage.md` are not all there, and it lists what it found next to what it expected. In a real run, the skill fixes each named failure and checks again. The state file, the store that carries dormant repositories forward, is not changed until a pulse passes this check.

## How to build a pulse from the facts

<!-- outcome: ok -->

`build-pulse.py` joins the facts, the scouts' returns and the curated list into `pulse.json` and `coverage.md`. It validates before it updates the state file, so this run uses a copy of the sample state.

<!-- expect: CLEAN: pulse.json validated -->
```bash
mkdir run
cp examples/sample-pulse/state.json run/state.json
python scripts/build-pulse.py --facts examples/sample-pulse/pulse-facts.json --scouts examples/sample-pulse/scouts.json --curation examples/sample-pulse/curation.json --state run/state.json --out run
ls run
```

```text
CLEAN: pulse.json validated; wrote pulse.json, coverage.md and run/state.json
coverage.md
pulse.json
state.json
```
<!-- ran: exit 0, matched -->

Notice that three files come out. `pulse.json` holds every repository, ranked lists of next steps and waiting items, and agent records. `coverage.md` states what the run could not see. `state.json` was rewritten, because the pulse validated.

## How to gather the facts for a folder

<!-- outcome: ok -->

`derive-pulse-facts.py` finds the repositories, sweeps git read-only, and writes `pulse-facts.json`. This run uses a toy folder with one repository and one commit. The example creates it first:

<!-- expect: 1 repo(s) -->
```bash
mkdir -p toy/notes-app
git init -q toy/notes-app
echo "first note" > toy/notes-app/notes.txt
git -C toy/notes-app add notes.txt
git -C toy/notes-app commit -q -m "first note"
python scripts/derive-pulse-facts.py --root toy --tz America/Los_Angeles --author-pattern "Reader" --no-gh --mode quick --out toy-facts.json
python -c "
import json
f = json.load(open('toy-facts.json'))
r = f['repos'][0]
print('window:', f['window']['start'], 'to', f['window']['end'])
print(r['repo'], r['activity'], r['status_source'], 'to_scout:', r['to_scout'])
print('gaps:', [g['detail'] for g in f['gaps']])
"
```

```text
1 repo(s), 1 gap(s) -> toy-facts.json
window: 2026-12-10 to 2026-12-16
notes-app active scout to_scout: True
gaps: ['no --state given; nothing carries forward']
```
<!-- ran: exit 0, matched -->

If you run this yourself, put your own git name in place of `Reader`, because only your own commits count. Notice that the repository counts as active, because it has a commit in the window, and that nothing carried forward, because no state file was given. The repository has no status snapshot, so a week run would send a scout to read it. It would also be listed as a candidate for `/plab-current-status`. The run date is today's date, so the window changes each time.

## How to read a refusal for a missing root

<!-- outcome: refused -->

A root that does not exist is a stop, never an empty result:

<!-- expect: BROKEN: no configured root is a readable directory -->
```bash
python scripts/derive-pulse-facts.py --root no-such-folder --tz America/Los_Angeles --author-pattern "Reader" --no-gh --out missing-facts.json || echo "exit code: $?"
```

```text
BROKEN: no configured root is a readable directory
exit code: 2
```
<!-- ran: exit 0, matched -->

Nothing was written to `--out`. Fix the `roots` in the settings file, then run again.

## How to read a refusal for a folder that git would track

<!-- outcome: refused -->

The pulse is private, so the skill checks where it would write before it writes anything. In this copy of the repository, the folder `pulse-output` is not ignored by git:

<!-- expect: does not ignore it -->
```bash
python scripts/check-placement.py pulse-output || echo "exit code: $?"
```

```text
FINDINGS: pulse-output is inside a git repository (<repository>) that does not ignore it. Pass --out to write somewhere else, or set `allow_tracked_output: true` in the settings file to write here on purpose.
exit code: 1
```
<!-- ran: exit 0, matched -->

Choose a folder outside every repository, or one that the repository ignores, and pass it with `--out`. The message also offers a setting named `allow_tracked_output`. The pulse's settings file has no such key, because the script is an identical copy of the one in the usage audit, so `--out` is the way out.
