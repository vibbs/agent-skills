import { readFile } from 'node:fs/promises';
import { formatDate } from './format.js';

const notes = [];

export function addNote(text, createdAt = new Date()) {
  const note = { id: notes.length + 1, text, createdAt };
  notes.push(note);
  return note;
}

export function listNotes() {
  return notes.map((note) => `${formatDate(note.createdAt)}  ${note.text}`);
}

export function exportNotesAsXml() {
  const items = notes.map((note) => `  <note id="${note.id}">${note.text}</note>`);
  return ['<notes>', ...items, '</notes>'].join('\n');
}

export function clearNotes() {
  notes.length = 0;
}
