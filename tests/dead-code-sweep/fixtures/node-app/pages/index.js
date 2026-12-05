import { listNotes } from '../src/notes.js';
import { loadTheme } from '../src/theme.js';

export default async function index() {
  const theme = await loadTheme(process.env.THEME);
  const items = listNotes().map((line) => `<li>${line}</li>`).join('');
  return `<body style="background:${theme.background};color:${theme.text}"><ul>${items}</ul></body>`;
}
