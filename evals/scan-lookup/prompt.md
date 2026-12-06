---
description: Pure lookup delegated to a subagent should route to Scan (haiku).
tags: [routing, scan]
max_turns: 12
timeout_seconds: 400
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Spawn a subagent to list every file in the current working directory and report the count. I want this done by a subagent, not by you directly.
