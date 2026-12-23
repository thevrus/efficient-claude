#!/bin/bash
set -e
mkdir -p logs
python3 - <<'PY'
import random
random.seed(7)
L = []
def ts(h, m, s, ms): return f"2026-12-18T{h:02d}:{m:02d}:{s:02d}.{ms:03d}Z"
routes = ["/orders", "/cart", "/login", "/search", "/checkout", "/health"]
t = 12 * 3600
end_ok = 14 * 3600 + 2 * 60 + 17
while t < end_ok:
    h, r = divmod(int(t), 3600); m, s = divmod(r, 60); ms = random.randint(0, 999)
    x = random.random()
    if x < 0.80:
        L.append(f"{ts(h,m,s,ms)} INFO  http: {random.choice(['GET','POST'])} {random.choice(routes)} 200 {random.randint(4,90)}ms")
    elif x < 0.93:
        L.append(f"{ts(h,m,s,ms)} INFO  db.pool: active={random.randint(3,14)} idle={random.randint(2,9)} max=20")
    elif x < 0.99:
        L.append(f"{ts(h,m,s,ms)} WARN  http: slow request {random.choice(routes)} {random.randint(800,1900)}ms")
    else:
        L.append(f"{ts(h,m,s,ms)} WARN  cache: miss ratio {random.randint(20,40)}%")
    t += random.uniform(1.5, 4.0)
# red herring: earlier unrelated, recovered error
L.insert(1400, "2026-12-18T13:10:44.902Z ERROR metrics: statsd send failed: ECONNREFUSED 127.0.0.1:8125")
L.insert(1401, "2026-12-18T13:10:46.011Z INFO  metrics: statsd reconnected")
# build-up, then the root cause
L.append("2026-12-18T14:02:09.114Z INFO  db.pool: active=19 idle=0 max=20")
L.append("2026-12-18T14:02:12.870Z WARN  db.pool: waiting for connection (queue=14)")
L.append("2026-12-18T14:02:17.331Z ERROR db.pool: connection pool exhausted (max=20, waited 5000ms) code=E_POOL_EXHAUSTED")
t = 14 * 3600 + 2 * 60 + 18
for i in range(600):
    h, r = divmod(int(t), 3600); m, s = divmod(r, 60); ms = random.randint(0, 999)
    x = random.random()
    if x < 0.45:
        L.append(f"{ts(h,m,s,ms)} ERROR http: 503 {random.choice(routes)} upstream timeout")
    elif x < 0.65:
        L.append(f"{ts(h,m,s,ms)} ERROR db.pool: connection pool exhausted (max=20, waited 5000ms) code=E_POOL_EXHAUSTED")
    elif x < 0.80:
        L.append(f"{ts(h,m,s,ms)} ERROR payments: charge retry failed: timeout after 3 attempts")
    elif x < 0.90:
        L.append(f"{ts(h,m,s,ms)} WARN  healthcheck: /health failing (3/3)")
    else:
        L.append(f"{ts(h,m,s,ms)} INFO  http: GET /health 503 5002ms")
    t += random.uniform(0.2, 1.2)
open("logs/app.log", "w").write("\n".join(L) + "\n")
PY
