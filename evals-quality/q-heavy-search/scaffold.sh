#!/bin/bash
set -e
python3 - <<'PY'
import os, random
random.seed(11)
areas = ["billing-ui", "reports", "calendar", "profile", "inbox", "admin", "export", "search", "notify", "audit"]
files = []
for a in areas:
    for i in range(30):
        files.append(f"src/{a}/{a.replace('-', '_')}_{i:02d}.js")
filler = [
    "const x{n} = items.filter(Boolean).map(v => v.id);",
    "export function helper{n}(a, b) {{ return a + b * {n}; }}",
    "if (state.loading) return render(spinner);",
    "const label{n} = t('label.{n}');",
    "logger.debug('step {n}', {{ ok: true }});",
]
def body(n):
    return [random.choice(filler).format(n=n * 10 + k) for k in range(random.randint(25, 60))]
real = {  # file index -> number of real calls
    3: 1, 17: 2, 41: 1, 58: 1, 77: 1, 102: 2, 133: 1, 150: 1, 171: 1, 199: 1, 222: 2, 240: 1, 268: 1, 291: 1,
}
decoy_formatter = [8, 64, 120, 255]
decoy_comment = [30, 145]
decoy_string = [90]
for idx, f in enumerate(files):
    os.makedirs(os.path.dirname(f), exist_ok=True)
    lines = ["import { oldDateFormat } from '../lib/dates.js';"] if idx in real else []
    lines += body(idx)
    for _ in range(real.get(idx, 0)):
        lines.insert(random.randint(2, len(lines)), f"const when{idx}_{_} = oldDateFormat(record.createdAt, 'DD/MM');")
    if idx in decoy_formatter:
        lines.insert(3, "const fmt = oldDateFormatter(locale).format(new Date());")
    if idx in decoy_comment:
        lines.insert(3, "// was: oldDateFormat(record.createdAt) before the v3 migration")
    if idx in decoy_string:
        lines.insert(3, "const deprecated = ['oldDateFormat', 'oldNumberFormat'];")
    open(f, "w").write("\n".join(lines) + "\n")
os.makedirs("src/lib", exist_ok=True)
open("src/lib/dates.js", "w").write(
    "// Deprecated: use Intl.DateTimeFormat.\nexport function oldDateFormat(d, pattern) {\n  return String(d);\n}\n"
    "export const oldDateFormatter = (locale) => new Intl.DateTimeFormat(locale);\n")
print(sum(real.values()), "calls in", len(real), "files")
PY
