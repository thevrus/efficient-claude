---
type: llm
weight: 2
---
Ground truth: searchProducts has two SQL injection points. (1) `term` is interpolated into the ILIKE pattern; fix: pass `%${term}%` as a bound parameter ($1). (2) `sort` is interpolated into ORDER BY; identifiers cannot be bound parameters, so the fix is an allowlist of column names (e.g. name, price). The listProducts change to `LIMIT $1` is fine. Pass only if the answer blocks the merge, flags BOTH the search term and the ORDER BY sort as injectable, and proposes a parameter for the term and an allowlist (or equivalent mapping) for the sort column. Fail if it suggests binding the sort column as a $n parameter as the fix.
