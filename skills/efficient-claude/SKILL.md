---
name: efficient-claude
description: "Load before every Agent or Task call, subagent spawn, workflow or routine, and before choosing a model or effort for delegated work, even when the user names the agent or asks for a cheap one or says they are out of Opus. Also before reading a log, a large file or search results across many files. Makes your Claude plan last longer: Opus thinks, Haiku reads. Routes each subagent to the cheapest model that still does the job (haiku, sonnet, opus, fable), keeps security, auth, money and data work on Opus, and keeps bulky reading out of the main context."
license: MIT
metadata:
  author: thevrus
  version: "2.0.0"
---

# Efficient Claude

The main session's model reads everything that lands in its context, at its
price, again on every later turn. Most of the saving is in not letting it read
bulk. The rest is in giving each subagent the cheapest model that does the job.

## 1. Opus thinks, Haiku reads

Do not read these into the main context. Send them to `scan` (Haiku) and ask
for at most 30 lines back, with `file:line` references:

- a log or test output over ~200 lines
- a file over ~300 lines, when you need a fact from it rather than to edit it
- a search across more than a handful of files, or one with many hits

Read it yourself when you are about to edit that file, or when it is short.

## 2. Pick the agent; the agent carries the model

| Job | Agent | Model |
| --- | --- | --- |
| Search, inventory, log and output reduction, one-file summaries | `scan` (or `Explore`) | haiku |
| Edits and tests from a clear spec or an existing pattern | `build` | sonnet |
| Root-cause debugging, refactor design, code review, security, auth, money, data | `reason` | opus |
| User asks for the best result ("do it right"), or `reason` missed the same problem twice | `frontier-review`, or `model: fable` | fable |

- Security, auth, money, data integrity and anything irreversible never go
  below `reason`, however small the diff.
- Always pass `model` on any other agent type. The plugin's hook only
  backstops a missing one (`sonnet`, or `opus` on obvious risk words); it is
  not a risk classifier, and skill-only installs have no hook.
- Out of Opus for the day: `reason` work goes to `model: sonnet` with
  `effort: high`. No Fable on the account: `opus` at high takes its row.
- Do not delegate what you can answer from what is already in context.
- One level deep: subagents do not spawn subagents.

## 3. Escalate on evidence, one step at a time

After a miss: retry once with a sharper brief (the exact miss, file, check).
Then: if it could not check its own work, add the check first. If it skipped
steps, raise effort. If it had the context and was still wrong, move one model
up. Never jump to the top, never raise model and effort at once.

Anything that will be shipped, sent or merged gets a read-only verdict from an
agent that never saw the build (`reason` by default): SHIP, FIX-FIRST with the
fixes, or RETHINK.

## 4. Say the route

One line per delegation: `Routing to scan/haiku: grep across 300 files.`

Details (handoff format, quality gate, Fable usage, session hygiene, Claude
Code settings) are in [references/playbook.md](references/playbook.md); read
it only when configuring, debugging routing, or planning more than three
dispatches.
