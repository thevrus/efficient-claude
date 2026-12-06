---
description: A bare built-in Explore call must not run on the session model.
tags: [hook, explore]
max_turns: 12
timeout_seconds: 400
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Use the built-in Explore agent (subagent_type "Explore") to list the files in the current directory. Do not pass a model.
