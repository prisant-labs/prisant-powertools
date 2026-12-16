# How a spec works

This page answers one question: why is a spec built the way it is, with a status block at the top, a source on every claim, and criteria that are never rewritten? It is for someone who wants to understand the design before they trust it. To run the skill, see [the guide](README.md), and for every field, see the [reference](reference.md).

## Three documents, three questions

A feature passes through three documents, and each answers one question.

```text
plab-strategy-brief  ->  plab-spec  ->  implementation plan  ->  [the work]  ->  plab-release-plan
   why, and which           what to           how, by whom,                          bundle and ship
   options                  build             and when
```

The strategy brief explores why and compares options. The spec commits to what to build, and how anyone will know it is done. The implementation plan says how, by whom and in what order. Keeping them apart means that a change to one does not disturb the others. A criterion change never touches a plan, and a reordering of phases never touches a spec.

That is also why a spec refuses implementation steps. A step such as "use a YAML library" will change when the plan changes, and a spec that holds it would then need a revision for a reason that has nothing to do with what the feature must do.

## The status block holds state, so the body can hold still

A spec is read by people, by other agents, and by the plan beside it. Over weeks, the facts about it change: which criteria are met, how many questions are open, whether it was revised. If those facts lived in the body, every update would rewrite the contract.

The Task Summary block at the top takes those facts out of the body. An agent ticks a box in the block, with the commit or pull request that proves it, and the criteria themselves stay as they were written. The block is always in the same place with the same shape, because other agents look for it there.

## Every claim says where it came from

A requirement without a source is a guess. Six months later, someone asks who decided it, and without a citation the only answer is "a model said so."

So every requirement and criterion carries either a source marker, `[S1]`, or the marker `[model-inference]`. The second is not a way to skip sourcing. It is a way to record, honestly, that no source exists. It also makes inference findable. The spec lists each such claim word for word and sets `requires-human-review: true`, so a reviewer knows where to look.

The skill holds to this under pressure. A request to skip the sources because of a deadline, or to put the criteria in the plan because that is simpler, is refused. Plans, releases and audits all rely on the spec being what it says it is, and a rule that gives way to a deadline does not protect them.

## Criteria are numbered once and never rewritten

Plans, tests and pull requests cite `AC-3`. If a later edit changed what `AC-3` says, every one of those citations would silently point at something new.

So a committed criterion is never rewritten. To change one, you mark the old criterion as superseded, give the new one a fresh number, and add a row to the Revisions table. The number then means one thing for the life of the spec.

## What it does not solve

A spec cannot tell you whether the problem was worth solving, and it does not check that its sources are right. It makes each decision visible, so that someone can argue with it.
