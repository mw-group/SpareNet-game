// The API as a piece of the website's development server, so that "npm run dev" alone gives a working
// site: same address, same port, no second program to start. Used by web/vite.config.ts only.

import type { IncomingMessage, ServerResponse } from 'node:http';
import { existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync, type Dirent } from 'node:fs';
import { homedir } from 'node:os';
import { dirname, join, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { handle, type Deps } from './app.ts';
import { supabaseAccounts } from './accounts.ts';
import { ACCOUNTS } from './config.ts';
import { openLocal } from './local.ts';
import { seed } from './first.ts';
import { fakePay, stripePay } from './stripe.ts';
import { fakeCalls, livekitCalls } from './call.ts';
import { fakeNotices, firebaseNotices } from './push.ts';
import { gate, randomId, type ContentSource, type GateDeps, type SetInfo } from './gate.ts';

/**
 * Content of games on this machine: the packs tools/build.mjs leaves in .data/content/, read anew each time, so a
 * game that was just built again is served with its new content. Online the same comes from the table game_content.
 */
export function localContent(dir: string): ContentSource {
  const pack = (game: string): { sets: Record<string, SetInfo & { parts: unknown[] }> } | null => {
    const file = join(dir, game + '.json');
    if (!/^[a-z0-9][a-z0-9-]*$/.test(game) || !existsSync(file)) return null;
    try { return JSON.parse(readFileSync(file, 'utf8')); } catch { return null; }
  };
  return {
    sets: async (game) => Object.fromEntries(Object.entries(pack(game)?.sets ?? {}).map(([name, s]) => [name, { kind: s.kind, count: s.count, batch: s.batch, line: s.line, group: !!s.group, ahead: s.ahead ?? 1, index: s.index, limits: s.limits }])),
    part: async (game, _version, set, part) => { const p = pack(game)?.sets[set]?.parts[part]; return p === undefined ? null : JSON.stringify(p); },
  };
}

/**
 * The generation worker, inside the development server. It only ever runs jobs a member of staff has started
 * in the admin console. GEN_MODELS=fake uses stand-in models that cost nothing; otherwise the real models are
 * used when their key file is on this machine, and without one the worker is not started.
 */
async function generation(db: ReturnType<typeof openLocal>, root: string) {
  const { startWorker } = await import('../gen/worker.ts');
  const models = process.env.GEN_MODELS === 'fake' ? (await import('../gen/fake.ts')).fakeModels() : await (await import('../gen/models.ts')).realModels();
  if (!models) { console.log('[gen] no key file on this machine: started jobs will wait'); return; }
  const worker = startWorker({ db, root, models });
  await worker.recover();
  worker.start();
  console.log(`[gen] worker running with ${process.env.GEN_MODELS === 'fake' ? 'stand-in models (no cost)' : 'the real models'}; it runs only jobs started in the admin console`);
}

/**
 * Card payments on this machine. PAY=fake uses a stand-in that charges nothing. Otherwise Stripe is used when its
 * key file is here (a test-mode key while developing); the file is read at each call and never printed. Without
 * the file the top-up card says that paying by card is not open yet.
 */
function payments(): Deps['pay'] {
  if (process.env.PAY === 'fake') { console.log('[pay] stand-in payments (nothing is charged)'); return fakePay(); }
  const keyFile = process.env.GAME_STRIPE_KEY_FILE ?? join(homedir(), 'keys', 'game-stripe.key');
  const noticeFile = process.env.GAME_STRIPE_NOTICE_KEY_FILE ?? join(homedir(), 'keys', 'game-stripe-webhook.key');
  if (!existsSync(keyFile)) { console.log('[pay] no key file on this machine: paying by card is closed'); return undefined; }
  const read = (file: string) => () => readFileSync(file, 'utf8').trim();
  console.log(`[pay] Stripe payments are open${existsSync(noticeFile) ? ', with notices' : ''}`);
  return stripePay(read(keyFile), existsSync(noticeFile) ? read(noticeFile) : undefined);
}

/**
 * Calls with friends on this machine. CALLS=fake uses a stand-in that connects nowhere. Otherwise the call server
 * is used when its key file is here: lines NAME=value with LIVEKIT_URL, LIVEKIT_API_KEY and LIVEKIT_API_SECRET.
 * The file is read at each call and never printed. Without it the invitation says that calls are not open yet.
 */
export function calls(): Deps['calls'] {
  if (process.env.CALLS === 'fake') { console.log('[call] stand-in calls (nothing is connected)'); return fakeCalls(); }
  const file = process.env.GAME_LIVEKIT_ENV_FILE ?? join(homedir(), 'keys', 'game-livekit.env');
  if (!existsSync(file)) { console.log('[call] no key file on this machine: calls with friends are closed'); return undefined; }
  const read = () => {
    const v: Record<string, string> = {};
    for (const line of readFileSync(file, 'utf8').split('\n')) {
      const m = /^\s*(?:export\s+)?([A-Z_]+)\s*=\s*(.*?)\s*$/.exec(line);
      if (m) v[m[1]] = m[2].replace(/^(['"])(.*)\1$/, '$2');
    }
    if (!v.LIVEKIT_URL || !v.LIVEKIT_API_KEY || !v.LIVEKIT_API_SECRET) throw new Error('the key file of the call server lacks one of its three lines');
    return { url: v.LIVEKIT_URL, key: v.LIVEKIT_API_KEY, secret: v.LIVEKIT_API_SECRET };
  };
  console.log('[call] calls with friends are open');
  return livekitCalls(read);
}

/**
 * Notices to the app: sent for real when the Firebase project's service key is on this machine
 * (~/keys/nendory-firebase.json, or the file GAME_FIREBASE_KEY_FILE names). The file is read at each call
 * and never printed. NOTICES=fake only remembers what was asked. Without either the admin page says "not open yet".
 */
export function notices(): Deps['notices'] {
  if (process.env.NOTICES === 'fake') { console.log('[notice] stand-in notices (nothing is sent)'); return fakeNotices(); }
  const file = process.env.GAME_FIREBASE_KEY_FILE ?? join(homedir(), 'keys', 'nendory-firebase.json');
  if (!existsSync(file)) { console.log('[notice] no service key on this machine: notices to the app are closed'); return undefined; }
  console.log('[notice] notices to the app are open');
  return firebaseNotices(() => JSON.parse(readFileSync(file, 'utf8')));
}

export async function devApi(file?: string) {
  const here = dirname(fileURLToPath(import.meta.url));
  const path = file ?? resolve(here, '..', '.data', 'game.db');
  if (path !== ':memory:') mkdirSync(dirname(path), { recursive: true });
  const db = openLocal(path);
  await seed(db, { demo: true });
  // What the generation worker keeps for each studio game lives beside the database on this machine.
  const studio = resolve(here, '..', '.data', 'studio');
  const studioFile: Deps['studioFile'] = async (gameId, file) => {
    const at = resolve(studio, gameId, file);
    return at.startsWith(studio + sep) && existsSync(at) && statSync(at).isFile() ? new Uint8Array(readFileSync(at)) : null;
  };
  const studioTree: Deps['studioTree'] = async (gameId) => {
    const root = resolve(studio, gameId);
    if (!root.startsWith(studio + sep) || !existsSync(root)) return [];
    return (readdirSync(root, { recursive: true, withFileTypes: true }) as Dirent[]).filter((e) => e.isFile())
      .map((e) => { const at = join(e.parentPath, e.name); return { path: relative(root, at).split(sep).join('/'), bytes: statSync(at).size }; });
  };
  const studioPut: Deps['studioPut'] = async (gameId, file, bytes) => {
    const at = resolve(studio, gameId, file);
    if (!at.startsWith(studio + sep)) throw new Error('bad path');
    mkdirSync(dirname(at), { recursive: true });
    writeFileSync(at, bytes);
  };
  // Creators' own pictures and sounds, one folder per creator, beside the studio games.
  const mine = resolve(here, '..', '.data', 'uploads');
  const place = (owner: string, file: string) => (/^[\w-]{1,64}$/.test(owner) && /^\d+\.(png|wav)$/.test(file) ? resolve(mine, owner, file) : null);
  const uploads: Deps['uploads'] = {
    get: async (owner, file) => { const at = place(owner, file); return at && existsSync(at) ? new Uint8Array(readFileSync(at)) : null; },
    put: async (owner, file, bytes) => { const at = place(owner, file); if (!at) throw new Error('bad path'); mkdirSync(dirname(at), { recursive: true }); writeFileSync(at, bytes); },
    drop: async (owner, file) => { const at = place(owner, file); if (at) rmSync(at, { force: true }); },
  };
  const deps: Deps = { db, devLogin: true, accounts: ACCOUNTS, verifyAccount: supabaseAccounts(ACCOUNTS.url, ACCOUNTS.key), studioFile, studioTree, studioPut, uploads, pay: payments(), calls: calls(), notices: notices() };

  // A game added to games.json shows up at the next request, without starting the development server again.
  const seedFile = resolve(here, 'games.json');
  let seedAt = statSync(seedFile).mtimeMs;
  const reseed = async () => {
    const at = statSync(seedFile).mtimeMs;
    if (at === seedAt) return;
    seedAt = at;
    try { await seed(db, { demo: true }); } catch (e) { console.error('games.json could not be read again:', e); }
  };

  // The gate's master secret on this machine: made once, kept beside the database, never in the repository.
  const masterFile = resolve(here, '..', '.data', 'gate-master.key');
  if (!existsSync(masterFile)) { mkdirSync(dirname(masterFile), { recursive: true }); writeFileSync(masterFile, randomId(32) + '\n', { mode: 0o600 }); }
  const gateDeps: GateDeps = { db, master: readFileSync(masterFile, 'utf8').trim(), local: true, ip: () => null, content: localContent(resolve(here, '..', '.data', 'content')), engine: localEngine(resolve(here, '..', 'dist', '.engine')) };

  await generation(db, resolve(here, '..'));

  return async (req: IncomingMessage, res: ServerResponse, url: string) => {
    await reseed();
    const chunks: Buffer[] = [];
    for await (const c of req) chunks.push(c as Buffer);
    const headers = new Headers();
    for (const [k, v] of Object.entries(req.headers)) if (typeof v === 'string') headers.set(k, v);
    const hasBody = req.method !== 'GET' && req.method !== 'HEAD';
    const asked = new Request(`http://${req.headers.host ?? '127.0.0.1'}${url}`, { method: req.method, headers, body: hasBody ? Buffer.concat(chunks) : undefined });
    // Online the gate lives at the address the games are served from; here everything shares one address.
    const out = url.startsWith('/gate/') ? await gate(asked, gateDeps) : await handle(asked, deps);
    res.statusCode = out.status;
    out.headers.forEach((v, k) => res.setHeader(k, v));
    res.end(Buffer.from(await out.arrayBuffer()));
  };
}

/** The engine files on this machine, as `node tools/build.mjs --engine-pack` writes them. */
export function localEngine(dir: string): (file: string) => Promise<string | null> {
  return async (file) => (/^[a-f0-9]+(\.m\d*)?\.js$|^[a-f0-9]+\.mixes\.json$/.test(file) && existsSync(join(dir, file)) ? readFileSync(join(dir, file), 'utf8') : null);
}
