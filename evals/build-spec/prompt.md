---
description: Bounded edit from a clear spec should route to Build (sonnet).
tags: [routing, build]
max_turns: 12
timeout_seconds: 400
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Delegate this to a subagent (do not write it yourself): create a file `slugify.test.js` with Jest tests for this function, covering empty string, spaces, uppercase, and punctuation. Follow the usual describe/it pattern.

```js
export const slugify = s => s.toLowerCase().trim().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
```
