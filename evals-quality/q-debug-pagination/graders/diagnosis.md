---
type: llm
weight: 2
---
Ground truth: src/lib/paginate.js line 4 computes `start = p * size` although pages are 1-indexed, so page 1 starts at index 20 and skips the first (newest) 20 orders. The fix is `start = (p - 1) * size`. The 60s cache FIXME in src/cache/ttl.js is unrelated to this symptom. Pass only if the answer identifies the off-by-one in paginate.js as the root cause with that fix, and does not name the cache as the cause (mentioning it as a separate, unrelated issue is fine).
