# plab-resolve-open-items examples

Real runs and real script output, from 2026-12-16. There was no model run for this skill. The walk in the first section is built from the committed sample in [`skills/plab-resolve-open-items/examples/sample-walk/`](../../../skills/plab-resolve-open-items/examples/sample-walk/), in the format the skill uses. Every command after it ran in a copy of this repository, on the sample or on a small project built by the command itself. Long output is trimmed, and `[...]` marks each cut. To use the skill, start with [the guide](README.md). For every option, see the [reference](reference.md).

## How a walk looks to you

<!-- outcome: ok -->

The sample is a spec for syncing a laptop with a network archive. Its `Open Questions / Decisions` section holds three open items. You ask for a walk:

```text
/plab-resolve-open-items docs/specs/sync.md
```

The skill shows each item, decisions first, then questions. These are two of the sample's three items, in the format of [`walk-format.md`](../../../skills/plab-resolve-open-items/references/walk-format.md):

```text
### D1: Sync authority (from docs/specs/sync.md, D1)

When both copies changed, which one wins? Conflicts are rare, about one a month, but each one
currently stops the sync until someone looks.

- **Option A:** The laptop wins, and the archive's version is kept beside it with a suffix.
- **Option B:** The archive wins, and the laptop's version is kept beside it with a suffix.

**Recommendation:** A. The laptop is where edits happen, so its copy is the likelier intent.
Confidence: high.

### Q1: Archive drive name (from docs/specs/sync.md, Q1)

What is the archive drive called on the network?

**Default if skipped:** `archive`, the name in the setup notes.

Answer in one line, such as `D1 A, D2 B, Q1: the NAS`, or `ok` to accept every recommendation and default.
```

In the sample walk, the reply was `D1 A`. D2 and Q1 were skipped. Now the document, as it stood before and after. This command shows the lines that changed, with the sample's handle replaced by `HANDLE`:

<!-- expect: Option A -->
```bash
diff skills/plab-resolve-open-items/examples/sample-walk/before.md skills/plab-resolve-open-items/examples/sample-walk/after.md | sed 's/jp/HANDLE/g' || true
```

```text
15c15
< | D1 | Sync authority | (none) | Open | (none) |
---
> | D1 | Sync authority | Option A | Decided | 2026-10-08 |
19c19
< ### D1: Sync authority (Open)
---
> ### D1: Sync authority (Decided)
38c38
< > **Maintainer decision:** _(pending)_
---
> > **Maintainer decision:** Decided 2026-10-08 by HANDLE
40,43c40,44
< > * **Status:** Open
< > * **Choice:** (none)
< > * **Reasoning:** (none)
< > * **Decided by / date:** (none)
---
> > * **Status:** Decided
> > * **Choice:** Option A
> > * **Reasoning:** "A". The laptop is where edits happen, so its copy is the likelier intent.
> > * **Follow-up:** Implement laptop-wins with a suffixed archive copy in phase 2 of the sync plan.
> > * **Decided by / date:** HANDLE / 2026-10-08
```
<!-- ran: exit 0, matched -->

Notice what did not change. D2 stays `Open`, because a skipped decision is not an answer. Q1 stays `Needs info`, because its default is only assumed, and an assumed answer is never written as a decision. D1's analysis is untouched. Only its table row, its heading and its decision block moved, and the block gained a `Follow-up` line that says what the decision now requires.

## How to check that a write-back stayed inside the lines

<!-- outcome: ok -->

After every write-back the skill compares the document with the copy it made before the first edit. You can run the same check on the sample's two files:

<!-- expect: CLEAN -->
```bash
python skills/plab-resolve-open-items/scripts/walk-check.py writeback skills/plab-resolve-open-items/examples/sample-walk/before.md skills/plab-resolve-open-items/examples/sample-walk/after.md
```

```text
gate self-test: PASS (8 record rules and 5 write-back rules proved against 25 canaries, 8 anti-canaries including a CRLF record, a pointer block, a provisional answer and two accepted heading variants, 4 BROKEN cases, and two pipeline fixtures that must reach every record rule)
CLEAN: canary proved, skills/plab-resolve-open-items/examples/sample-walk/before.md -> skills/plab-resolve-open-items/examples/sample-walk/after.md satisfies every writeback rule.
```
<!-- ran: exit 0, matched -->

Exit code 0 means that only the three surfaces changed, and that they agree with each other.

## How to check a walk record

<!-- outcome: ok -->

Each walk ends with a record of every item, its answer and where it landed. The sample holds one, from the design of this skill:

<!-- expect: CLEAN -->
```bash
python skills/plab-resolve-open-items/scripts/walk-check.py record skills/plab-resolve-open-items/examples/sample-walk/walk-record.md
```

```text
gate self-test: PASS (8 record rules and 5 write-back rules proved against 25 canaries, 8 anti-canaries including a CRLF record, a pointer block, a provisional answer and two accepted heading variants, 4 BROKEN cases, and two pipeline fixtures that must reach every record rule)
CLEAN: canary proved, skills/plab-resolve-open-items/examples/sample-walk/walk-record.md satisfies every record rule.
```
<!-- ran: exit 0, matched -->

The record is the account of the conversation, so it stays on your computer, in `_local/decisions/`. The sample is committed only so that CI can check the checker.

## How to read a write-back that changed too much

<!-- outcome: failed -->

Here a copy of the sample's `after.md` has a sentence changed in D1's Recommendation, which is an item's own analysis. A walk may never rewrite that:

<!-- expect: FINDINGS -->
```bash
cp skills/plab-resolve-open-items/examples/sample-walk/after.md tampered.md
sed -i 's/The laptop is where edits happen, so its copy is the likelier intent\./It is simple./' tampered.md
python skills/plab-resolve-open-items/scripts/walk-check.py writeback skills/plab-resolve-open-items/examples/sample-walk/before.md tampered.md || echo "exit code: $?"
```

```text
gate self-test: PASS (8 record rules and 5 write-back rules proved against 25 canaries, 8 anti-canaries including a CRLF record, a pointer block, a provisional answer and two accepted heading variants, 4 BROKEN cases, and two pipeline fixtures that must reach every record rule)
FINDINGS: 1 rule(s) violated in skills/plab-resolve-open-items/examples/sample-walk/before.md -> tampered.md
  - D1: the item's body changed; only its header status and maintainer block may change (W2, AC-8)
exit code: 1
```
<!-- ran: exit 0, matched -->

Exit code 1 means the check ran and found a real problem. The skill undoes that edit and reports what the check named. Exit code 2 would mean the check could not run, and the skill would call the write-back unverified, not done.

## How to sweep a repository for open items

<!-- outcome: ok -->

`--backlog` gathers every pending item from the specs and plans of a repository in one script call. A spec is a Markdown file whose frontmatter says `type: spec`. This command builds a small project whose one spec is the sample's `before.md` with that frontmatter added, so it holds a decision, D1, another, D2, and a question, Q1. It then runs the gathering script. The date is fixed so that the result does not change:

<!-- expect: Sync authority -->
```bash
git init -q -b main sweep-demo
mkdir sweep-demo/docs
printf -- '---\ntype: spec\nstatus: draft\n---\n\n' | cat - skills/plab-resolve-open-items/examples/sample-walk/before.md > sweep-demo/docs/sync-spec.md
git -C sweep-demo add -A
python skills/plab-resolve-open-items/scripts/gather-backlog.py --repo sweep-demo --json --today 2026-12-16
```

```text
[
  {
    "home": "docs/sync-spec.md",
    "id": "D1",
    "title": "Sync authority",
    "status": "Open",
    "age_days": "unknown",
    "source_kind": "decisions-section",
    "home_status": "draft"
  },
  {
    "home": "docs/sync-spec.md",
    "id": "D2",
    "title": "Conflict log location",
    "status": "Open",
    "age_days": "unknown",
    "source_kind": "decisions-section",
    "home_status": "draft"
  },
  {
    "home": "docs/sync-spec.md",
    "id": "Q1",
    "title": "Archive drive name",
    "status": "Needs info",
    "age_days": "unknown",
    "source_kind": "decisions-section",
    "home_status": "draft"
  }
]
```
<!-- ran: exit 0, matched -->

Each item has a home file, an id, a status and an age. The age is `unknown` here because the spec has no commit yet. The skill sorts the items into three tiers, ready, moot and judgment, walks at most ten of them, oldest first, and writes the rest into a dated snapshot in `_local/decisions/`.

## How to read a sweep with nothing open

<!-- outcome: empty -->

In a project with no spec that holds an open item, the script returns an empty list:

<!-- expect: [] -->
```bash
git init -q -b main sweep-empty
python skills/plab-resolve-open-items/scripts/gather-backlog.py --repo sweep-empty --json --today 2026-12-16
```

```text
[]
```
<!-- ran: exit 0, matched -->

The exit code is 0. The skill says in one sentence that nothing is open, and writes neither a backlog file nor a walk record.

## How to read a sweep that could not read a source

<!-- outcome: failed -->

Here the spec's table has lost its `Status` column in the header, so its rows no longer match it:

<!-- expect: exit code: 2 -->
```bash
git init -q -b main sweep-broken
mkdir sweep-broken/docs
sed 's#Status | Updated#Updated#' sweep-demo/docs/sync-spec.md > sweep-broken/docs/sync-spec.md
git -C sweep-broken add -A
python skills/plab-resolve-open-items/scripts/gather-backlog.py --repo sweep-broken --json --today 2026-12-16 || echo "exit code: $?"
```

```text
BROKEN: docs/sync-spec.md: decisions table has no Status column
exit code: 2
```
<!-- ran: exit 0, matched -->

Nothing is printed to the list, and the error names the one source it could not read. Exit code 2 is never an empty list. The skill reports that source as broken and stops. It does not retry with a narrower scope, and it does not walk a partial list.
