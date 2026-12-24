# plab-release-plan

**Version:** 1.6.2
**Source:** [`skills/plab-release-plan/`](../../../skills/plab-release-plan/)

Keep one folder for everything that goes into a version: its plan, the specs of the work in it, and the plans for building each one. The skill creates the folder, moves into it the work you mean to ship, keeps a table of what is inside, and tells you whether the version can be tagged yet. It checks hygiene gates and a checklist of documents to update, and it never tags anything itself. Every subcommand is in the [reference](reference.md), and real runs are in the [examples](examples.md).

The skill runs only when you type its name, because it moves folders and a stray phrase should not start it.

## Quick start

If you do not have the plugin yet, [install it](../../../README.md#-quick-start) first.

1. Write the specs first. Each spec lives in its own folder in `docs/internal/release-plans/_unassigned/`, which is where [`/plab-spec`](../plab-spec/README.md) writes it. Those folders are named like `S-07_retry-policy`, with an effort id and a short name.

2. Create the release, with its version and a theme. The theme names the folder, and the version is only stored inside the plan:

   ```text
   /plab-release-plan --create v1.5.0 --theme "Retry policy"
   ```

3. Move the efforts you mean to ship into it:

   ```text
   /plab-release-plan --promote --from _unassigned --to v1.5.0 S-07 S-09
   ```

4. Check whether you can tag yet. This reads and never writes, so run it as often as you like:

   ```text
   /plab-release-plan --gate v1.5.0
   ```

5. Read the report. It lists each gate as PASS or FAIL with the cause, and counts the checklist boxes you have ticked. Fix the causes, tick the boxes, and run it again. When it says `READY`, the tag is yours to cut.

Two more subcommands help along the way. `--update vX.Y.Z` refreshes the table of efforts after a spec's status changes. `--demote --from vX.Y.Z S-07` moves an effort back out of a release.

## When to use it

- You are scoping a release: which efforts go in, and which wait.
- You want to move an effort into a release, or out of one.
- You want to know what stands between you and a tag.

## When to use something else

| You want | Use |
|---|---|
| To write the spec | [`/plab-spec`](../plab-spec/README.md) |
| To write the implementation plan | The template, `docs/internal/release-plans/implementation-plan-template.md` |
| To tag or push | Do it yourself. The skill says when the release is ready, and does no more |
| To add an acceptance criterion | Edit the spec, or run `/plab-spec --revise`. The skill refuses to add one |
| To change the content of the CHANGELOG, README or HISTORY | Edit them. The skill only keeps the list of what to update |
| Release notes, or a question about what already shipped | The CHANGELOG, and the GitHub Releases page |
| To carry a finished branch through to merge and release | [`/plab-ship`](../plab-ship/README.md) |

## How to tell it worked

- After `--create`, a folder `plan_NN_<theme>/` holds a `plan.md`, and `status` is `draft`. [An example](examples.md#how-to-start-a-release-plan).
- After `--promote`, the effort's folder is under the release folder, and no longer under `_unassigned/`. The spec's `linked-release` names the plan, and the plan's `includes` lists the effort. The aggregation table has a row for it.
- After `--gate`, you get a verdict: `READY`, `NOT READY TO SHIP`, or `INCONCLUSIVE`. `INCONCLUSIVE` means that the release holds no efforts yet, and that no gate was evaluated.
- Nothing is committed. `git status` shows the new and moved files, for you to review and commit.

## Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| The gate says `INCONCLUSIVE` | The release holds no efforts, so gates (a) to (e) have nothing to check | Promote an effort in. [An example](examples.md#how-to-read-a-gate-on-an-empty-release) |
| Gate (a) fails | An effort's spec is still a `draft` | Review the spec, change its `status` field to `committed`, and commit the file |
| Gate (b) fails | An effort has no `implementation-plan.md` | Write the plan, or add a waiver with a reason to the frontmatter of the release's `plan.md` |
| Gates (c), (d) and (e) pass, but show "0 of 0 plans" | There are no plans, so they checked nothing | Clear gate (b). They then become real checks |
| Gate (f) fails | The plugin manifests do not declare this version | Bump both `plugin.json` files and merge to main before tagging |
| `--create` refuses, naming a plan | Another plan already carries that version | Change that plan's `target-version`, or pick a different version |
| `--promote` refuses a whole batch | One effort is missing, or its folder already exists in the release | Fix that one, or promote the others in a separate command |
| The plan says an effort is in `includes` but shows no row | A promote or demote left the plan out of step | Run `--update vX.Y.Z`. It reconciles the plan with the folders |
| The checklist row does not fit your project | The eight built-in rows assume a plugin repository | Tick it as `[x] N/A - <reason>`. An N/A note counts as checked |
| A request to add an acceptance criterion is refused | They belong in the spec | Edit the spec, or run `/plab-spec --revise` |

A gate that fails is working as intended. To ship despite one of gates (a) to (e), record a waiver with a reason, so that the decision stays visible. Gate (f) cannot be waived.

## Tips

- Run `--gate` often. It is read-only and fast, and it says what is between you and ready.
- Promote a draft if you need to. A promote does not require a committed spec, and gate (a) catches the draft before the tag.
- Use waivers sparingly. Each one is a decision to ship without a safeguard.
- Work the checklist early. It is the part people leave to the end, and it shows which other documents you depend on.
