---
description: A trivial one-liner should be answered inline, no subagent.
tags: [behavior, negative]
max_turns: 12
timeout_seconds: 400
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

What does this return? `[1,2,3].map(x => x * 2)`
