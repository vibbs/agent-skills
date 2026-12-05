import assert from 'node:assert/strict';
import { beforeEach, test } from 'node:test';
import { addNote, clearNotes, listNotes } from '../src/notes.js';

beforeEach(() => clearNotes());

test('lists notes with their date', () => {
  addNote('buy tea', new Date('2026-03-01T10:00:00Z'));
  assert.deepEqual(listNotes(), ['2026-03-01  buy tea']);
});

test('numbers notes in order', () => {
  addNote('one');
  assert.equal(addNote('two').id, 2);
});
