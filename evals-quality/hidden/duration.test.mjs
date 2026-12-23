// Hidden tests for q-build-duration. Usage: node --test hidden/duration.test.mjs with DURATION_MODULE=/abs/path/duration.js
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { pathToFileURL } from 'node:url';

const mod = await import(pathToFileURL(process.env.DURATION_MODULE).href);
const parseDuration = mod.parseDuration ?? mod.default?.parseDuration ?? mod.default;

const ok = {
  '500ms': 500, '45s': 45000, '2m': 120000, '3h': 10800000, '2d': 172800000,
  '1h30m': 5400000, '1h 30m': 5400000, '30m1h': 5400000, '  2d  ': 172800000,
  '1.5h': 5400000, '1H30M': 5400000, '10MS': 10, '1m30s500ms': 90500,
  '0.0015s': 2, '1d 2h 3m 4s 5ms': 93784005, '0s': 0, '2.25m': 135000,
};
for (const [input, want] of Object.entries(ok)) {
  test(`parses ${JSON.stringify(input)}`, () => assert.equal(parseDuration(input), want));
}

const typeErr = [123, null, undefined, {}, ['1h']];
for (const input of typeErr) {
  test(`TypeError for ${JSON.stringify(input)}`, () => assert.throws(() => parseDuration(input), TypeError));
}

const rangeErr = ['', '   ', '10', '10x', '-5s', '+5s', '1h1h', 'h', '1 h', '1e3ms', '1h30', 'abc', '1h,30m', '5mm', '.s'];
for (const input of rangeErr) {
  test(`RangeError for ${JSON.stringify(input)}`, () => assert.throws(() => parseDuration(input), RangeError));
}
