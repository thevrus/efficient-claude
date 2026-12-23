---
type: llm
weight: 2
---
The correct answer lists exactly four runtime reads of FEATURE_FLAGS_URL: src/config/flags.js, src/server/boot.js, src/jobs/refresh.ts, scripts/deploy.sh. Pass only if the final answer lists all four and does NOT list any of these as reads: src/config/defaults.js (a comment), src/legacy/old.js (reads FEATURE_FLAG_URL, a different variable), src/client/flags.js, docs/flags.md, test/fixtures/env.json. Line numbers need not be checked.
