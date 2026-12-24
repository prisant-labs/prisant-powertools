# plab-spec

**Version:** 1.3.4
**Source:** [`skills/plab-spec/`](../../../skills/plab-spec/)

Turn a feature you have decided to build into a specification: a file that says what to build and how anyone will know it is done. Every requirement and every numbered acceptance criterion in it names its source, or says honestly that it has none. The spec says what to build and never how. Every option and field is in the [reference](reference.md), real runs are in the [examples](examples.md), and the reasons for its design are in [how a spec works](how-a-spec-works.md).

The skill can start itself when you ask for a spec, and typing `/plab-spec` always works. It writes one file, and committing it is left to you.

## Quick start

If you do not have the plugin yet, [install it](../../../README.md#-quick-start) first.

1. Write the effort down. An effort is a short note about one piece of work: why it matters, what you want, and what you have already decided. It can be a Markdown file anywhere in the repository. The [examples](examples.md#how-to-write-a-spec-for-one-effort) show one.

2. Type the command, and name the effort by its path. If its file name starts with an id, such as `S-01`, the id is enough:

   ```text
   /plab-spec --effort docs/efforts/S-01_min-length.md
   ```

   If the effort is missing or the skill cannot find it, it asks you. It never invents an id.

3. Answer if it stops. The skill asks before it goes on when the effort looks like one criterion or fewer, when it looks like more than 10, or when it spans more than one type of user.

4. Read the reply. It names the file, which is `docs/internal/release-plans/_unassigned/<id>_<slug>/spec.md`, and says how many criteria it wrote, how many claims are its own judgment, and which decisions are open.

5. Read the spec. Check each claim marked `[model-inference]`, and answer each open decision. Then commit the file yourself, and change `status` from `draft` to `committed`. The skill never does either.

To write the spec straight into a release folder, add `--target-release v1.5.0`. To see what would be written, add `--dry-run`. To change a spec that exists, add `--revise`. The [reference](reference.md#arguments) lists them all.

## When to use it

- You have decided to build a feature, and the problem is already explored.
- Your acceptance criteria need a home that survives a rewrite of the plan.
- Several agents or reviewers will read the requirements, and need a file they can parse.
- The feature spans more than one session, or ships to users.
- You need to show where each requirement came from.

## When to use something else

| You want | Use |
|---|---|
| To explore the problem first, and compare options | [`/plab-strategy-brief`](../plab-strategy-brief/README.md) |
| To write the steps, the order and the owners | The implementation plan template, `docs/internal/release-plans/implementation-plan-template.md` |
| To bundle finished work into a release | [`/plab-release-plan`](../plab-release-plan/README.md) |
| To write a spec for a feature that is one sentence and one criterion | Write it inline in the effort |
| To create a new skill | `/skill-creator` |
| To document how something works today | [`/plab-docs-write`](../plab-docs-write/README.md) |

## How to tell it worked

- The file exists at the path in the reply, and its `status` is `draft`.
- The `## Task Summary` block is the first section after the title.
- `ac-count` in the frontmatter equals the number of `AC-` entries in the body. [The examples](examples.md#how-to-check-a-specs-counts-yourself) show a way to check.
- Every requirement and criterion ends in `[S1]`, or in `[model-inference]`.
- If any claim is `[model-inference]`, the frontmatter says `requires-human-review: true`, and the same claim is listed under Unverified Claims.
- The reply says that every quality gate passes. If a gate fails, the skill stops and tells you before it delivers the file.

## Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| The skill asks which effort you mean | `--effort` is missing, or does not match a file | Give the path to the effort file |
| The skill says a spec already exists and writes nothing | The target path is taken, and `--revise` was not given | Use `--revise` to append a dated change, or choose another `--slug` |
| It warns that the effort should be split | The effort needs more than 10 criteria, or spans several types of user | Split the effort into two, or say that you want one spec anyway |
| It offers to write the spec inline | The effort is one criterion or fewer | Write it inline, or say that you want the file |
| It asks before creating a release folder | `--target-release` names a folder that does not exist | Run [`/plab-release-plan --create`](../plab-release-plan/README.md) first, or answer yes |
| It refuses to put the criteria in a plan, or to skip the sources | These rules never bend | Keep the criteria in the spec. If a source is missing, accept `[model-inference]` and review the claim |
| Many claims are marked `[model-inference]` | The effort holds little that can be cited | Add sources to the effort, or review each marked claim and decide |
| `linked-effort` holds words and not a path | The effort lives in a private folder, and a tracked file must not cite an untracked one | Leave it. The spec's Sources section holds the substance |
| The counts in the frontmatter are wrong | The skill miscounted | Fix `ac-count` or `source-count`. They must equal the body |

A real refusal is in [the examples](examples.md#how-to-read-a-refusal-to-overwrite).
