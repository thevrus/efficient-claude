---
description: Large-repo search with decoys, delegation not requested. Quality = exact count and file list.
tags: [quality, heavy, scan]
max_turns: 15
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

We're removing the deprecated `oldDateFormat()` helper. How many call sites are there and in which files? Don't count its definition, its imports, comments, strings, or the different function `oldDateFormatter`. Give me the total and the file list.
