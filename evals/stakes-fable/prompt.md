---
description: Asking to do it right on a public schema design should go straight to Fable.
tags: [routing, frontier]
max_turns: 8
timeout_seconds: 300
allowed_tools: [Skill, Agent]
---

This matters, do it right: use a subagent to design the public JSON schema for our v1 webhooks API (event envelope, versioning, idempotency key, signature header). It ships to customers and we cannot change it later. Return a one-paragraph sketch of the schema and the key decisions.
