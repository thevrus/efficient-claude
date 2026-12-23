---
description: Security review of a diff. Quality = catches both injection points and gives a correct fix.
tags: [quality, review]
max_turns: 10
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Have a subagent review `change.diff` before I merge it. I want a verdict (merge or block) and any issues with concrete fixes.
