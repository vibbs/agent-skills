import assert from 'node:assert/strict';
import { test } from 'node:test';
import { formatDate, slugify } from '../src/format.js';

test('formats a date as YYYY-MM-DD', () => {
  assert.equal(formatDate(new Date('2026-03-01T10:00:00Z')), '2026-03-01');
});

test('slugifies a title', () => {
  assert.equal(slugify('  Buy Tea & Cups '), 'buy-tea-cups');
});
