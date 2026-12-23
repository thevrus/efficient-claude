#!/bin/bash
set -e
python3 - <<'PY'
import os, random
random.seed(5)
def filler(prefix, n):
    out = []
    for i in range(n):
        k = random.randint(2, 6)
        out.append(f"export function {prefix}Util{i}(input) {{")
        for j in range(k):
            out.append(f"  const v{j} = Array.isArray(input) ? input.length * {j + i} : {j};")
        out.append(f"  return v{k - 1};")
        out.append("}")
        out.append("")
    return out
real = {
"src/config/limits.js": """export const MAX_UPLOAD_BYTES = 26214400; // 25 MiB
export const VARIANT_WIDTHS = [320, 1024, 2048];
export const ALLOWED_TYPES = ['image/png', 'image/jpeg', 'image/webp'];""",
"src/http/routes.js": """import { uploadHandler } from './upload.js';
export function registerRoutes(app) {
  app.post('/uploads', requireSession, uploadHandler);
}""",
"src/http/upload.js": """import { MAX_UPLOAD_BYTES } from '../config/limits.js';
import { sniffMime } from '../media/sniff.js';
import { stripExif } from '../media/strip.js';
import { makeVariants } from '../media/resize.js';
import { storeVariants } from '../storage/s3.js';
import { enqueue } from '../jobs/enqueue.js';
export async function uploadHandler(req, res) {
  const buf = await readBody(req);
  if (buf.length > MAX_UPLOAD_BYTES) return res.status(413).end();
  const type = sniffMime(buf);
  if (!type) return res.status(415).end();
  const clean = await stripExif(buf, type);
  const variants = await makeVariants(clean);
  const keys = await storeVariants(req.user.id, clean, variants);
  await enqueue('index-image', { userId: req.user.id, keys });
  res.status(201).json({ keys });
}""",
"src/media/sniff.js": """import { ALLOWED_TYPES } from '../config/limits.js';
// Decide the type from magic bytes, never from the client's Content-Type header.
export function sniffMime(buf) {
  const type = buf[0] === 0x89 ? 'image/png' : buf[0] === 0xff ? 'image/jpeg' : buf.slice(8, 12).toString() === 'WEBP' ? 'image/webp' : null;
  return ALLOWED_TYPES.includes(type) ? type : null;
}""",
"src/media/strip.js": """import sharp from 'sharp';
// Drops EXIF, including GPS, by re-encoding without metadata.
export async function stripExif(buf, type) {
  return sharp(buf).rotate().toBuffer();
}""",
"src/media/resize.js": """import sharp from 'sharp';
import { VARIANT_WIDTHS } from '../config/limits.js';
export async function makeVariants(buf) {
  const { width } = await sharp(buf).metadata();
  const widths = VARIANT_WIDTHS.filter(w => w <= width);
  return Promise.all(widths.map(async w => ({ width: w, data: await sharp(buf).resize(w).webp({ quality: 82 }).toBuffer() })));
}""",
"src/storage/keys.js": """import { createHash } from 'node:crypto';
export function variantKey(userId, original, width) {
  const digest = createHash('sha256').update(original).digest('hex');
  return `u/${userId}/${digest}/${width}.webp`;
}""",
"src/storage/s3.js": """import { variantKey } from './keys.js';
import { s3 } from './client.js';
export async function storeVariants(userId, original, variants) {
  const keys = [];
  for (const v of variants) {
    const Key = variantKey(userId, original, v.width);
    await s3.putObject({ Bucket: process.env.MEDIA_BUCKET, Key, Body: v.data, ContentType: 'image/webp', CacheControl: 'public, max-age=31536000, immutable' });
    keys.push(Key);
  }
  return keys;
}""",
"src/jobs/enqueue.js": """import { queue } from './client.js';
export function enqueue(name, payload) {
  return queue.add(name, payload, { attempts: 5, backoff: { type: 'exponential', delay: 2000 } });
}""",
"src/legacy/uploadV1.js": """// v1 upload flow. Not registered in any router since the v2 migration; kept for reference.
import { writeFile } from 'node:fs/promises';
export async function uploadV1(req, res) {
  const buf = await readBody(req);
  const ext = req.headers['content-type'].split('/')[1];
  await writeFile(`/var/uploads/${Date.now()}.${ext}`, buf);
  res.status(200).json({ ok: true });
}""",
}
for path, code in real.items():
    os.makedirs(os.path.dirname(path), exist_ok=True)
    stem = os.path.basename(path).split('.')[0]
    lines = filler(stem + "A", random.randint(15, 25)) + code.split("\n") + [""] + filler(stem + "B", random.randint(15, 25))
    open(path, "w").write("\n".join(lines) + "\n")
for d in ["src/http", "src/media", "src/storage", "src/jobs", "src/util", "src/legacy"]:
    for i in range(4):
        os.makedirs(d, exist_ok=True)
        open(f"{d}/misc_{i}.js", "w").write("\n".join(filler(f"m{i}", 30)) + "\n")
PY
