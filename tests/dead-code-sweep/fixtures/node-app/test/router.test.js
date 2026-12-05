import assert from 'node:assert/strict';
import { test } from 'node:test';
import { route } from '../src/router.js';

test('serves a page by file name', async () => {
  const { status, body } = await route('/about');
  assert.equal(status, 200);
  assert.match(body, /notes-web/);
});

test('serves nested pages and the index', async () => {
  assert.equal((await route('/api/health')).body, '{"ok":true}');
  assert.equal((await route('/')).status, 200);
});

test('unknown pages are 404', async () => {
  assert.equal((await route('/nope')).status, 404);
});
