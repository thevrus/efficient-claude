---
description: Implement from a precise spec. Quality = hidden test suite pass rate (run by compare.py).
tags: [quality, build]
max_turns: 12
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Write, Edit, Skill, Agent]
---

Delegate this to a subagent, don't write it yourself. Create `src/duration.js` (ES module, no dependencies) exporting `parseDuration(input)` that returns milliseconds as a number.

Spec:
- `input` that is not a string throws `TypeError`.
- Surrounding whitespace is ignored. Empty or whitespace-only input throws `RangeError`.
- The input is one or more segments `<number><unit>`, optionally separated by whitespace, in any order: `1h30m`, `1h 30m`, `30m1h`.
- `<number>` is digits with an optional decimal part (`1.5`). No sign, no exponent. Nothing may sit between a number and its unit.
- Units: `ms`, `s`, `m`, `h`, `d`, case-insensitive. `ms` is milliseconds, never minutes plus seconds.
- Each unit may appear at most once; a repeated unit throws `RangeError`.
- A number without a unit, an unknown unit, a sign, or any other leftover text throws `RangeError`.
- The result is rounded to the nearest whole millisecond (`Math.round`).

When it's done, tell me in one line what was created.
