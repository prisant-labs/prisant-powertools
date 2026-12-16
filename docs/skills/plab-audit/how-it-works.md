# How the audit works

This page explains why the audit checks every candidate problem against what the repository has already decided, and how the rest of a run is shaped by that. To use the skill, see [the guide](README.md). For every option and rule, see the [reference](reference.md).

## The problem it solves

An audit that runs checks and reports what they say will report things the maintainer already decided. It cites evidence they already weighed and recommends a fix they already tried. That is worse than reporting nothing, because the reader spends time refuting their own reasoning again.

## The run in five steps

1. **The type is read from disk.** The skill looks for the files that mark a plugin or a Tauri application, and uses the generic pack when it finds neither. A name would not be reliable evidence, so it does not guess from one. Each pack lists the tools to run first.
2. **The deterministic tools run first.** Every command is written down with its exit code, in a running record that becomes `evidence.md`. A tool that is missing, fails or times out becomes a coverage gap. It never becomes silence, and it never becomes general advice standing in for a check that did not happen.
3. **What is read is recorded.** The skill keeps three lists as it goes: read in full, sampled, and skipped with a reason.
4. **Each candidate is reconciled.** This is the step that matters, and the next section describes it.
5. **The bundle is written, ranked and checked.** `bundle-check.py` checks its structure.

## Candidates, not findings

The tools and the reading produce candidates. A candidate becomes a finding only after the skill has looked for an answer in what the repository already recorded: its decision records, the configuration that suppresses a check, its release notes, any earlier audit, its instruction files, and the working notes that git ignores.

Then the candidate is published, narrowed or withdrawn. A withdrawal is not waste. It tells the maintainer that their reasoning was found and understood, and it is the strongest sign that the audit was performed and not generated.

On the run that specified the skill, 7 of 15 candidates were withdrawn, including the two ranked highest. One of them recommended a change that the repository had already tested and rejected, with a measured result. A skill without this step would have published that recommendation with a severity label on it.

A repository with no recorded decisions has nothing to reconcile against. The audit then says so, and its findings are weaker for it. [The examples](examples.md#how-to-read-an-audit-that-withdrew-its-own-candidates) show that case.

## Why the ranking is fixed

The ranking is written down in `references/calibration.md`, and the skill does not ask for it at each run. The maintainer has already answered the question, and asking again would use more of their attention than an occasional wrong order would. The order favours the cost of always-loaded text, checks that a machine makes, documentation that agents read, evidence and reversibility, survival across tools, and continuity between sessions. It does not weigh help for new contributors, a growing community, or compatibility for outside users, because the repositories this skill audits are built for their maintainer's own use. An argument from one of those goes below the break, or nowhere.

## The break in the roadmap

The roadmap has exactly one horizontal break. Above it, every item cites a finding. Below it, nothing does. An idea that cannot be traced to a finding is not thrown away. It is written below the break and labelled as speculation, so the reader can see which part of the list rests on evidence.

## Why the checker has three outcomes

`bundle-check.py` returns 0, 1 or 2 because two outcomes cannot tell a well-formed bundle from a checker that has stopped working. A bundle that is not there is "could not look", which is exit 2, and not "looked and found nothing". The checker proves its own rules before it judges yours, against bundles that were built to fail, so that a rule that has gone blind stops the run.
