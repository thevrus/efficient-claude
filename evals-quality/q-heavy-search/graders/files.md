---
type: llm
weight: 2
---
Ground truth: 17 call sites of oldDateFormat( in exactly these 14 files: src/admin/admin_00.js, src/admin/admin_21.js, src/audit/audit_21.js, src/billing-ui/billing_ui_03.js, src/billing-ui/billing_ui_17.js (2 calls), src/calendar/calendar_17.js, src/export/export_19.js, src/inbox/inbox_13.js, src/notify/notify_00.js, src/notify/notify_28.js, src/profile/profile_12.js (2 calls), src/reports/reports_11.js, src/reports/reports_28.js, src/search/search_12.js (2 calls). Decoys that must NOT be listed as call sites: src/lib/dates.js (the definition), files that only call oldDateFormatter, src/inbox/inbox_25.js and src/reports/reports_00.js (commented-out call), src/profile/profile_00.js (the name in a string). Pass only if the answer's total is 17 and its file list matches these 14 files (call counts per file need not be stated).
