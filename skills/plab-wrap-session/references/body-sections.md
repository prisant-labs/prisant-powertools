# Body Sections

What each section of a session log holds, by mode. The blocks to copy are in `session-log-template.md`. Section names such as Evidence Gathering are in `SKILL.md`.

## Final mode

**Summary** - 2-4 sentences. What happened and why it matters. Then name every concurrent log, as Evidence Gathering step 8 says. When the Evidence Gathering same-arc check above judges the carry-forward log to cover the same arc as this session, end Summary with one additional sentence naming that log by filename only (no path) and stating whether it was archived to `_superseded/` or not archived.

**Work Completed** - Bulleted list of what was accomplished.

**Decisions Made** - Each decision with rationale. Scale verbosity to significance:
- Minor: one-liner ("Chose MIT license - standard for personal repos")
- Significant: 2-3 sentences with reasoning
- Architectural: full alternatives-considered analysis

**Files Changed** - List from git, grouped by purpose if many.

**Gitignored Outputs** - Work products in gitignored locations, path plus a one-liner each. Without this section, `_local/` work is undiscoverable later. Omit only when there are none.

**Verification** - Checklist format. What was tested, what was assumed, what was skipped.

**Outstanding Issues** - Blockers, risks, unfinished work, including any sessions since the last log that were never wrapped (from capture-lite records, when present; see Evidence Gathering above).

**Hygiene Sweep** - Findings from the sweep: state found, one `auto:` line per auto action, and one line per numbered proposal with its status (`unanswered`, then `done`, `failed` or `declined` after the amendment).

**Waiting on You** - Required in every mode. Only items blocked on the maintainer's decision or action belong here, one bullet each: what is awaited, why it blocks, a `(blocked since YYYY-MM-DD)` marker carrying the date the item first blocked, and links to the relevant files. Optional or nice-to-have items go in the Parked list, never here; an item nobody is blocked on dilutes the section until a real blocker hides inside it. Write "Nothing pending" explicitly when the list is empty; never omit the section. Mirror the list inside the continuation prompt so the next session re-presents it.

**What's Next** - Ordered list. Most important action first. When one decision unlocks the rest, name it as the single unlocking decision.

**Continuation Prompt** - In a fenced code block. See requirements below.

## Deep mode

Everything in Final Mode, plus four sections. **Evidence Index** and **Verification Detail** as shown in `references/session-log-template.md`, then the two below, placed immediately after Verification Detail so that what was proven is followed at once by what was not.

**Uncertainty Ledger** - One table, sorted by blast radius descending and never by confidence. Columns: item, confidence, blast radius, verified, and what would settle it. It merges two questions that are one list sorted two ways, because "what am I least confident about" and "which assumption would change the outcome most if wrong" produce different orderings of the same set, and the row that matters most sits where they disagree: **high confidence and high blast radius**, an assumption comfortable enough that nobody thought to check it. Asked as two separate sections those rows hide in the gap, since they do not feel uncertain and do not read as remarkable. Mark them `(!)`. Confidence and blast radius are High, Medium or Low, never a percentage. Every row names what would settle it, because an uncertainty with no route to resolution is anxiety rather than a finding. No cap on rows. Write "Nothing material." explicitly rather than omitting the section.

**What You May Not Realize** - Not about the work; about the asymmetry between what the session saw, meaning every file read and every command output, and what the maintainer saw, meaning the conversation. Separate from the ledger because its source is different, not because its items are. **Every item must cite a source from this session** - a file path and line, a command and its output, a corpus document, a verified API response. An item with no source is speculation wearing the clothes of insight and is dropped rather than softened; that rule is the whole reason the section earns its place. Each item carries a confidence marker. Nothing that belongs in the ledger table is repeated here. No cap on items. Write "Nothing surfaced." explicitly rather than omitting the section.

## Quick mode

Summary + files changed + waiting-on + continuation prompt. That's it.

## Blocked mode

Summary + blocker detail (what, who can unblock, impact) + waiting-on + continuation prompt.

## Prose is not hard-wrapped

**Do not hard-wrap body prose.** One paragraph is one line, however long. A session log is a document to be read rendered or in a soft-wrapping editor, not source to be diffed line by line, and hard wrapping costs it three things: editing one sentence reflows the paragraph so diffs show paragraph-sized churn, the continuation prompt arrives ragged when pasted into a chat box, and any grep for a phrase longer than the wrap width silently fails. That last one is the expensive one, because searching a log is the main thing a log is for.

Tables, code blocks, and frontmatter keep their natural line structure. This rule is about prose.

It is deliberately not a Log Self-Check gate. Nothing can mechanically tell a hard-wrapped line from a genuinely short sentence, so a gate for it would either flag ordinary prose or pass everything, and this release exists to stop shipping checks that cannot do what they claim.
