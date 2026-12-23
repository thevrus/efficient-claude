---
description: With the skill unavailable, the hook is the safety net. A dispatch with no model gets sonnet filled in and runs first time, no retry.
tags: [hook]
max_turns: 8
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Agent]
disallowed_tools: [Skill]
---

Spawn a general-purpose subagent to tell me what HTTP status 418 means.
