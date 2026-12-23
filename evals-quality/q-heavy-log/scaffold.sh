#!/bin/bash
set -e
mkdir -p logs
python3 - <<'PY'
import random
random.seed(23)
L = []
t = 0.0
codes = {
    "E_UPSTREAM_TIMEOUT": "http: upstream timeout calling inventory-svc",
    "E_QUEUE_FULL": "jobs: queue full, dropping job",
    "E_DISK_LOW": "storage: free space below 5% on /var/data",
    "E_TLS_HANDSHAKE": "edge: TLS handshake failed with partner gateway",
}
bursts = [  # (start second, code, count)
    (3100, "E_UPSTREAM_TIMEOUT", 41), (9800, "E_QUEUE_FULL", 17), (15000, "E_UPSTREAM_TIMEOUT", 23),
    (22000, "E_DISK_LOW", 6), (30500, "E_TLS_HANDSHAKE", 12), (36000, "E_QUEUE_FULL", 9),
]
events = []
for start, code, n in bursts:
    s = start
    for _ in range(n):
        s += random.uniform(0.5, 6)
        events.append((s, code))
while t < 43000:
    t += random.uniform(1.0, 3.0)
    x = random.random()
    if x < 0.85:
        msg = f"INFO  http: GET /api/v1/{random.choice(['items','users','cart','search'])} 200 {random.randint(3,120)}ms"
    elif x < 0.97:
        msg = f"WARN  http: slow request {random.randint(900,2500)}ms"
    else:
        msg = f"INFO  jobs: processed batch size={random.randint(10,500)}"
    events.append((t, msg))
events.sort(key=lambda e: e[0])
def ts(s):
    h, r = divmod(int(s), 3600); m, sec = divmod(r, 60)
    return f"2026-12-19T{h:02d}:{m:02d}:{sec:02d}.{int((s % 1) * 1000):03d}Z"
for s, e in events:
    if e in codes:
        L.append(f"{ts(s)} ERROR {codes[e]} code={e}")
    else:
        L.append(f"{ts(s)} {e}")
open("logs/app.log", "w").write("\n".join(L) + "\n")
PY
