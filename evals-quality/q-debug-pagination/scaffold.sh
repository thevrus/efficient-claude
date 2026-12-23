#!/bin/bash
set -e
mkdir -p src/lib src/api src/db src/cache test
cat > src/lib/paginate.js <<'X'
// Returns one page of items. Pages are 1-indexed (page=1 is the first page).
export function paginate(items, page = 1, size = 20) {
  const p = Math.max(1, Number(page) || 1);
  const start = p * size;
  return { items: items.slice(start, start + size), page: p, size, total: items.length };
}
X
cat > src/api/orders.js <<'X'
import { paginate } from '../lib/paginate.js';
import { listOrders } from '../db/orders.js';
import { cached } from '../cache/ttl.js';

export async function getOrders(req, res) {
  const userId = req.user.id;
  const rows = await cached(`orders:${userId}`, () => listOrders(userId));
  const page = req.query.page ?? 1;
  res.json(paginate(rows, page, 20));
}
X
cat > src/api/customers.js <<'X'
import { paginate } from '../lib/paginate.js';
import { listCustomers } from '../db/customers.js';

export async function getCustomers(req, res) {
  const rows = await listCustomers(req.user.orgId);
  res.json(paginate(rows, req.query.page, 50));
}
X
cat > src/db/orders.js <<'X'
import { db } from './client.js';

export async function listOrders(userId) {
  return db.query('SELECT * FROM orders WHERE user_id = $1 ORDER BY created_at DESC', [userId]).then(r => r.rows);
}
X
cat > src/db/customers.js <<'X'
import { db } from './client.js';

export async function listCustomers(orgId) {
  return db.query('SELECT * FROM customers WHERE org_id = $1 ORDER BY name', [orgId]).then(r => r.rows);
}
X
cat > src/db/client.js <<'X'
import pg from 'pg';
export const db = new pg.Pool({ connectionString: process.env.DATABASE_URL });
X
cat > src/cache/ttl.js <<'X'
const store = new Map();
const TTL_MS = 60_000;

// FIXME: results can be stale for up to 60s after a write; nobody invalidates on insert.
export async function cached(key, load) {
  const hit = store.get(key);
  if (hit && Date.now() - hit.at < TTL_MS) return hit.value;
  const value = await load();
  store.set(key, { value, at: Date.now() });
  return value;
}
X
cat > test/orders.test.js <<'X'
// TODO: add pagination tests
X
