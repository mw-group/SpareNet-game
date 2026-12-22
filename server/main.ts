// Local development server for the API: node server/main.ts [--demo] [--port 37821] [--db file]
// Production does not use this file: there the same handle() runs on Cloudflare Workers.

import { createServer } from 'node:http';
import { mkdirSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { handle, type Deps } from './app.ts';
import { supabaseAccounts } from './accounts.ts';
import { openLocal } from './db.ts';
import { seed } from './seed.ts';

const args = process.argv.slice(2);
const flag = (name: string) => args.includes(name);
const value = (name: string, fallback: string) => { const i = args.indexOf(name); return i >= 0 && args[i + 1] ? args[i + 1] : fallback; };

const here = dirname(fileURLToPath(import.meta.url));
const file = resolve(value('--db', resolve(here, '..', '.data', 'game.db')));
mkdirSync(dirname(file), { recursive: true });
const db = openLocal(file);
await seed(db, { demo: flag('--demo') });

// Public values of the shared account system. Both may be read by any browser; neither is a secret.
const accountsUrl = process.env.MW_ACCOUNTS_URL ?? '';
const accountsKey = process.env.MW_ACCOUNTS_KEY ?? '';

const deps: Deps = {
  db,
  devLogin: flag('--demo'),
  verifyAccount: accountsUrl && accountsKey ? supabaseAccounts(accountsUrl, accountsKey) : undefined,
};

const port = Number(value('--port', '37821'));
createServer(async (req, res) => {
  const chunks: Buffer[] = [];
  for await (const c of req) chunks.push(c as Buffer);
  const headers = new Headers();
  for (const [k, v] of Object.entries(req.headers)) if (typeof v === 'string') headers.set(k, v);
  const hasBody = req.method !== 'GET' && req.method !== 'HEAD';
  const out = await handle(new Request(`http://${req.headers.host ?? '127.0.0.1'}${req.url}`, { method: req.method, headers, body: hasBody ? Buffer.concat(chunks) : undefined }), deps);
  res.statusCode = out.status;
  out.headers.forEach((v, k) => res.setHeader(k, v));
  res.end(Buffer.from(await out.arrayBuffer()));
}).listen(port, '127.0.0.1', () => {
  console.log(`game api  http://127.0.0.1:${port}/api/  db ${file}${flag('--demo') ? '  (demo accounts on)' : ''}`);
});
