// Serves the built sample on this computer only: node games/reliefcheck/open.mjs  →  http://127.0.0.1:37992/play/reliefcheck/
// Build it first: node tools/build.mjs games/reliefcheck/main.ts
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { extname, join, normalize, resolve } from 'node:path';
const ROOT = resolve(import.meta.dirname, '..', '..', 'dist') + '/';
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.wasm': 'application/wasm', '.css': 'text/css' };
createServer(async (req, res) => {
  const path = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  if (!path.startsWith('/play/reliefcheck/')) { res.statusCode = 404; res.end('not found'); return; }
  let file = normalize(join(ROOT, path.slice(6)));
  if (!file.startsWith(ROOT)) { res.statusCode = 403; res.end(); return; }
  if (path.endsWith('/')) file = join(file, 'index.html');
  try { const body = await readFile(file); res.setHeader('content-type', TYPES[extname(file)] ?? 'application/octet-stream'); res.setHeader('cache-control', 'no-store'); res.end(body); } catch { res.statusCode = 404; res.end('not found'); }
}).listen(37992, '127.0.0.1', () => console.log('http://127.0.0.1:37992/play/reliefcheck/'));
