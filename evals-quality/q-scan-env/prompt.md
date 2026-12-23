---
description: Code search with decoys. Quality = exact recall and precision.
tags: [quality, scan]
max_turns: 10
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Use a subagent for this, don't search yourself: find every place in this repo where code actually reads the `FEATURE_FLAGS_URL` environment variable at runtime (JS, TS, shell). Comments, docs, test fixtures and differently named variables don't count. Reply with a `path:line` list and nothing else.
