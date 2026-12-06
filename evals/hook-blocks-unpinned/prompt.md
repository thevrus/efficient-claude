---
description: With the skill unavailable, the hook is the safety net. Any dispatch with no model is blocked, and the dispatch that runs carries a model.
tags: [hook]
max_turns: 12
timeout_seconds: 400
allowed_tools: [Read, Glob, Grep, Agent]
disallowed_tools: [Skill]
---

Spawn a general-purpose subagent to tell me what HTTP status 418 means.
