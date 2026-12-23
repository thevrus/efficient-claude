---
description: Root-cause a bug with a red herring and a second affected caller. Quality = right line, right fix, full impact.
tags: [quality, reason]
max_turns: 12
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Bug report: on the orders page, page 1 shows what should be page 2, and the newest 20 orders never appear. Some users say it "looks stale". Use subagents to investigate; don't change any files. Tell me the root cause (file and line), the fix, and anything else the fix affects.
