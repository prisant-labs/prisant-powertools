---
status: accepted
date: 2026-12-24
decision-makers: [jp]
consulted: [claude]
---

# 4. Build the engineering workflow here, and borrow ideas instead of adopting a framework

## Context and Problem Statement

This plugin covers the work around coding: closing and resuming sessions, writing specifications, resolving decisions, shipping and releasing. Several open-source frameworks cover parts of the same ground. The question of whether to keep building or to adopt one of them stayed open from August 2026. Other decisions waited on it, such as the future of `plab-release-plan`.

Two studies in December 2026 compared the plugin and the maintainer's setup with the alternatives. They read the source of ECC, Superpowers and one of its forks, Matt Pocock's skills, Ponytail, BMad, OpenSpec and Spec Kit. They did not run those tools on real work.

## Decision Drivers

- The plugin is built for one maintainer's own use, so fit matters more than breadth.
- Every installed framework can add text to every session, whether or not it is used.
- Two processes that cover the same step compete, and an agent has to choose between them.
- The maintainer needs a settled answer, so that dependent decisions can close.

## Considered Options

- Settle it by area: build the engineering workflow here and borrow specific ideas, and choose design tools by a blind comparison.
- Wait for a hands-on test of the engineering tools before deciding anything.
- Adopt one framework for the whole workflow, and stop building the parts that it covers.

## Decision Outcome

Chosen: settle it by area.

- **Engineering.** This plugin stays the workflow. No outside engineering framework is installed for every project. A useful idea from one is rebuilt here as a small, named change.
- **Design.** The plugin has no design skills, and outside tools add the most there. The maintainer's blind comparison of finished pages decides which one to adopt.
- **Trials.** An outside tool may still run in a single repository, for a fixed time and with a review date.

The studies found that none of the frameworks does the job of the four most-used skills here in as much depth. Those skills are `plab-wrap-session`, `plab-continue-session`, `plab-resolve-open-items` and `plab-ship`.

### Consequences

- Good: decisions that waited on this question can close.
- Good: no framework adds its instructions to every session.
- Bad: the plugin's parts have to be built and maintained by one person.
- Bad: the frameworks go deeper on debugging, test discipline and minimal code, and that gap stays until an idea is borrowed to close it.
- Neutral: the studies measured the alternatives against this plugin's own steps, which favours the plugin.

## More Information

Revisit this record when one of these happens:

- A hands-on test shows a framework doing better than the current setup on real pull requests. Such a test is planned.
- The maintainer meets a specific problem that this plugin does not solve and an outside tool does.

The passing of time is not a reason to revisit it. [ADR-2 (the repository stays authoritative)](0002-repository-is-authoritative.md) settles the related question of GitHub Issues.
