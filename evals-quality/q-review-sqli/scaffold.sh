#!/bin/bash
set -e
cat > change.diff <<'X'
diff --git a/src/api/products.js b/src/api/products.js
--- a/src/api/products.js
+++ b/src/api/products.js
@@ -1,14 +1,27 @@
 import { db } from '../db/client.js';
 import { requireUser } from '../auth/session.js';
 
-export async function listProducts(req, res) {
+const PAGE_SIZE = 25;
+
+export async function listProducts(req, res) {
   requireUser(req);
-  const rows = await db.query('SELECT id, name, price FROM products ORDER BY name LIMIT 25');
+  const rows = await db.query(
+    'SELECT id, name, price FROM products ORDER BY name LIMIT $1',
+    [PAGE_SIZE],
+  );
   res.json(rows);
 }
 
+export async function searchProducts(req, res) {
+  requireUser(req);
+  const term = String(req.query.q || '').trim();
+  const sort = req.query.sort || 'name';
+  const rows = await db.query(
+    `SELECT id, name, price FROM products WHERE name ILIKE '%${term}%' ORDER BY ${sort} LIMIT ${PAGE_SIZE}`,
+  );
+  res.json(rows);
+}
+
 export async function getProduct(req, res) {
   requireUser(req);
   const rows = await db.query('SELECT id, name, price, stock FROM products WHERE id = $1', [req.params.id]);
X
