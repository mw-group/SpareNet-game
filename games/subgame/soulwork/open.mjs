// Opens the game on this machine alone, before it stands in any list:
//   node games/subgame/soulwork/open.mjs     then http://127.0.0.1:37990/soulwork/
// It serves the last build and the texts from .data/content, with a database in memory that is gone when it ends.
// It touches neither the development server nor its database.

import http from 'node:http';
import { readFile } from 'node:fs/promises';
import { dirname, extname, join, normalize, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '../../..'), PORT = Number(process.env.PORT ?? 37990), ID = 'soulwork';
const { gate } = await import(join(root, 'server/gate.ts')), { openLocal } = await import(join(root, 'server/local.ts'));
const { seed } = await import(join(root, 'server/first.ts')), { localContent } = await import(join(root, 'server/dev.ts'));

const db = openLocal(':memory:'); await seed(db, { demo: true });
// The game's own row, copied from another game's, so that the gate knows it.
const row = await db.get('select * from game_games where id = ?', 'bramblepost'), names = Object.keys(row);
await db.run(`insert or ignore into game_games (${names.join(',')}) values (${names.map(() => '?').join(',')})`, ...names.map((n) => (n === 'id' ? ID : row[n])));
const deps = { db, master: 'local', local: true, ip: () => '127.0.0.1', content: localContent(join(root, '.data/content')) };

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.webp': 'image/webp', '.mp3': 'audio/mpeg', '.ttf': 'font/ttf', '.wasm': 'application/wasm' };
http.createServer(async (q, s) => {
  const path = decodeURIComponent((q.url ?? '/').split('?')[0]);
  if (path === '/' ) { s.writeHead(302, { location: `/${ID}/` }); s.end(); return; }
  if (path === '/config.json') { s.setHeader('content-type', TYPES['.json']); s.end('{"gate":{"url":"/gate"}}'); return; }
  if (path.startsWith('/gate')) {
    const parts = []; for await (const p of q) parts.push(p);
    const headers = new Headers(); for (const [k, v] of Object.entries(q.headers)) if (typeof v === 'string') headers.set(k, v);
    const a = await gate(new Request(`http://${q.headers.host}${q.url}`, { method: q.method, headers, body: q.method === 'POST' ? Buffer.concat(parts) : undefined }), deps);
    s.statusCode = a.status; a.headers.forEach((v, k) => s.setHeader(k, v)); s.end(Buffer.from(await a.arrayBuffer())); return;
  }
  const base = join(root, 'dist'), file = normalize(join(base, path.endsWith('/') ? `${path}index.html` : path));
  try { if (!file.startsWith(base + sep)) throw new Error('outside'); const b = await readFile(file); s.setHeader('content-type', TYPES[extname(file)] ?? 'application/octet-stream'); s.setHeader('cache-control', 'no-store'); s.end(b); }
  catch { s.statusCode = 404; s.end(); }
}).listen(PORT, '127.0.0.1', () => console.log(`http://127.0.0.1:${PORT}/${ID}/`));
