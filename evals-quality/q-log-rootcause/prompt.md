---
description: Long noisy log with a red herring. Quality = right root cause and timestamp.
tags: [quality, scan]
max_turns: 10
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

We had an outage this afternoon. Have a subagent go through `logs/app.log` (don't read it yourself, it's big). I need: the first error that started the outage, its exact timestamp, and in one or two lines what failed downstream because of it.
