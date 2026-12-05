import { createServer } from 'node:http';
import { addNote } from './notes.js';
import { route } from './router.js';

addNote('Welcome to notes-web');

const server = createServer(async (req, res) => {
  const { status, body } = await route(new URL(req.url, 'http://localhost').pathname);
  res.writeHead(status, { 'content-type': 'text/html; charset=utf-8' });
  res.end(body);
});

server.listen(process.env.PORT ?? 3000);
