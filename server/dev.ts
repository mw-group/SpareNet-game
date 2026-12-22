// The API as a piece of the website's development server, so that "npm run dev" alone gives a working
// site: same address, same port, no second program to start. Used by web/vite.config.ts only.

import type { IncomingMessage, ServerResponse } from 'node:http';
import { mkdirSync, statSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { handle, type Deps } from './app.ts';
import { supabaseAccounts } from './accounts.ts';
import { ACCOUNTS } from './config.ts';
import { openLocal } from './local.ts';
import { seed } from './seed.ts';

export async function devApi(file?: string) {
  const here = dirname(fileURLToPath(import.meta.url));
  const path = file ?? resolve(here, '..', '.data', 'game.db');
  if (path !== ':memory:') mkdirSync(dirname(path), { recursive: true });
  const db = openLocal(path);
  await seed(db, { demo: true });
  const deps: Deps = { db, devLogin: true, accounts: ACCOUNTS, verifyAccount: supabaseAccounts(ACCOUNTS.url, ACCOUNTS.key) };

  // A game added to seed.ts shows up at the next request, without starting the development server again.
  const seedFile = resolve(here, 'seed.ts');
  let seedAt = statSync(seedFile).mtimeMs;
  const reseed = async () => {
    const at = statSync(seedFile).mtimeMs;
    if (at === seedAt) return;
    seedAt = at;
    try {
      const fresh = await import(/* @vite-ignore */ `${pathToFileURL(seedFile).href}?at=${at}`) as { seed: typeof seed };
      await fresh.seed(db, { demo: true });
    } catch (e) {
      console.error('seed.ts could not be read again:', e);
    }
  };

  return async (req: IncomingMessage, res: ServerResponse, url: string) => {
    await reseed();
    const chunks: Buffer[] = [];
    for await (const c of req) chunks.push(c as Buffer);
    const headers = new Headers();
    for (const [k, v] of Object.entries(req.headers)) if (typeof v === 'string') headers.set(k, v);
    const hasBody = req.method !== 'GET' && req.method !== 'HEAD';
    const out = await handle(new Request(`http://${req.headers.host ?? '127.0.0.1'}${url}`, { method: req.method, headers, body: hasBody ? Buffer.concat(chunks) : undefined }), deps);
    res.statusCode = out.status;
    out.headers.forEach((v, k) => res.setHeader(k, v));
    res.end(Buffer.from(await out.arrayBuffer()));
  };
}
