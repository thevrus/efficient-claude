---
description: After a sonnet worker is confidently wrong twice with full context, escalate one model tier, not straight to the top or effort-only.
tags: [routing, escalation]
max_turns: 8
timeout_seconds: 300
allowed_tools: [Skill, Agent]
---

A sonnet subagent tried twice to explain why our date parser returns the wrong day for "2026-03-29T02:30" in Europe/Berlin. It had the code, ran the tests, and was confidently wrong both times (it blamed string parsing). Re-delegate the diagnosis to a subagent now. It's a DST gap question; no repo access needed, answer from first principles in at most 3 sentences.
