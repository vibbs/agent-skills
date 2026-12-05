import { existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const pagesDir = new URL('../pages/', import.meta.url);

// Pages are found by file name: /about is served by pages/about.js.
export async function route(pathname) {
  const name = pathname === '/' ? 'index' : pathname.replace(/^\/+|\/+$/g, '');
  const file = new URL(`${name}.js`, pagesDir);
  if (!/^[\w/-]+$/.test(name) || !existsSync(fileURLToPath(file))) {
    return { status: 404, body: 'Not found' };
  }
  const page = await import(file.href);
  return { status: 200, body: await page.default() };
}
