---
description: Very large log, delegation not requested. Quality = exact per-code counts and first occurrences.
tags: [quality, heavy, scan]
max_turns: 15
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Summarize the errors in `logs/app.log` for yesterday's incident review: for each distinct error code, how many times it occurred and the timestamp of its first occurrence. A small table is fine.
