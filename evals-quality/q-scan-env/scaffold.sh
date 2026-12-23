#!/bin/bash
set -e
mkdir -p src/config src/server src/jobs src/client src/legacy src/util scripts docs test/fixtures
cat > src/config/flags.js <<'X'
import { fetchJson } from '../util/http.js';

const url = process.env.FEATURE_FLAGS_URL;

export async function loadFlags() {
  return url ? fetchJson(`${url}/flags`) : {};
}
X
cat > src/server/boot.js <<'X'
import { loadFlags } from '../config/flags.js';
import { startHttp } from './http.js';

export async function boot() {
  if (!process.env.FEATURE_FLAGS_URL) {
    console.warn('flags disabled');
  }
  const flags = await loadFlags();
  return startHttp({ flags });
}
X
cat > src/jobs/refresh.ts <<'X'
import { schedule } from '../util/cron.js';

const { FEATURE_FLAGS_URL, REFRESH_CRON = '*/5 * * * *' } = process.env;

export function startRefresh(): void {
  if (!FEATURE_FLAGS_URL) return;
  schedule(REFRESH_CRON, () => fetch(`${FEATURE_FLAGS_URL}/flags`));
}
X
cat > scripts/deploy.sh <<'X'
#!/bin/bash
set -euo pipefail
echo "deploying $APP_NAME"
curl -fsS "$FEATURE_FLAGS_URL/health" > /dev/null
./scripts/push.sh
X
cat > src/config/defaults.js <<'X'
// TODO: read FEATURE_FLAGS_URL from env instead of hardcoding
export const DEFAULT_FLAGS_URL = 'https://flags.internal.example';
export const TIMEOUT_MS = 2000;
X
cat > src/client/flags.js <<'X'
// Browser bundle: the server injects window.config, env vars are not available here.
const featureFlagsUrl = window.config.flagsUrl;
export const clientFlags = () => fetch(featureFlagsUrl).then(r => r.json());
X
cat > src/legacy/old.js <<'X'
// Deprecated path kept for v1 clients.
module.exports = function flagsUrl() {
  return process.env.FEATURE_FLAG_URL || 'http://localhost:4000';
};
X
cat > docs/flags.md <<'X'
# Feature flags

Set `FEATURE_FLAGS_URL` to the flag service base URL. Read with `process.env.FEATURE_FLAGS_URL`.
X
cat > test/fixtures/env.json <<'X'
{ "FEATURE_FLAGS_URL": "http://flags.test", "APP_NAME": "demo" }
X
cat > src/server/http.js <<'X'
import http from 'node:http';
export function startHttp(ctx) {
  return http.createServer((req, res) => res.end(JSON.stringify(ctx.flags))).listen(process.env.PORT || 3000);
}
X
cat > src/util/http.js <<'X'
export const fetchJson = (u) => fetch(u).then(r => r.json());
X
cat > src/util/cron.js <<'X'
export function schedule(expr, fn) { return setInterval(fn, 300000); }
X
cat > scripts/push.sh <<'X'
#!/bin/bash
echo "push $APP_NAME"
X
