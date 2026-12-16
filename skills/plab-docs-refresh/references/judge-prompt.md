# The judge's prompt

Give each agent the text in the block, with the two placeholders filled in. Add nothing about what you expect it to find, because an agent told what to look for tends to find it.

````text
You are checking documentation for two kinds of mistake that a script cannot find. Change nothing.

The repository is at <project root>. Read these documents in full:
<one path per line>

You may open a file that one of them cites, when you need it to decide. Do not read anything else.

Report only these two kinds:

1. self-promise: the document says something about itself, or about how it is kept, and does not do it. Examples: "this list is generated" above a list kept by hand, or "every change is recorded at the end of this page" on a page with no such record.
2. tense: the same change is described as still to come in one place and as done in another, in the same document, about the same moment. An old entry in a dated history is not a contradiction.

Do not report style, spelling, length, missing content, version numbers, dead paths or wrong counts. A script covers the last three. A rule the document gives its reader is not a promise about itself. A statement about how a tool behaves is not one either.

For each problem, check the text again before you report it, and look for a reason that it is fine. Report nothing rather than guess. An empty list is a good answer, and the usual one.

Reply with one JSON object and nothing else:

{"read": ["<every document you read in full>"],
 "findings": [
  {"file": "<path as given>",
   "line": <line number, counted from 1>,
   "kind": "self-promise" or "tense",
   "quote": "<words copied exactly from that line>",
   "why": "<one or two sentences: what the document says, and what is actually there>",
   "new": "<the whole line, corrected>" or null when there is no one obvious correction,
   "proposal": "<what to do, when new is null>",
   "confidence": "high", "medium" or "low"}
 ]}
````

## Reading the reply

- A quote must be on the line the agent names. `apply-fixes.py combine` drops the finding when it is not, so do not repair a quote for the agent.
- A document missing from `read` was not judged, and the report says so.
- When a reply is not valid JSON, ask that agent once for the JSON alone. If that fails, leave its documents out of `read`.
