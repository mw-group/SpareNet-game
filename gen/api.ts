// The address the hosted generation worker talks to. The worker runs in a container, where there is no
// database and no bucket; this hands it both over HTTP. One function, Request in and Response out, with no
// Node imports, so a Cloudflare Worker can mount it as it is. Where the address can be reached by others than the
// worker, give it a secret: every call must then carry it as `Authorization: Bearer <secret>`.
//
//   POST   <base>/sql                               { mode: 'get' | 'all' | 'run', sql, params } -> { row } | { rows } | { changed }
//   GET    <base>/list?prefix=<key prefix>          -> { files: [{ key, bytes }] }
//   GET    <base>/files/<key>                       -> the bytes, 404 when there is none
//   PUT    <base>/files/<key>                       stores the body
//   DELETE <base>/files/<key>
//   PUT    <base>/builds/<game>/<version>/<path>    one file of a built game
//   POST   <base>/builds/<game>/<version>/publish   the version becomes the one that is played

import type { Db, Value } from '../server/db.ts';

/** Where the sources of studio games are kept: keys are `studio/<gameId>/<path>`. */
export interface Store {
  get(key: string): Promise<Uint8Array | null>;
  put(key: string, bytes: Uint8Array): Promise<void>;
  delete(key: string): Promise<void>;
  /** Every file whose key starts with the prefix; `path` is the whole key. */
  list(prefix: string): Promise<{ path: string; bytes: number }[]>;
}

/** Where built games are put so that the play address serves them. */
export interface Builds {
  put(game: string, version: string, path: string, bytes: Uint8Array): Promise<void>;
  publish(game: string, version: string): Promise<void>;
}

export interface GenApi { db: Db; files: Store; builds: Builds; /** Left out where only the worker can reach the address. */ secret?: string }

const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json' } });
const ID = /^[a-z0-9][a-z0-9-]{0,63}$/;
/** A key or path of plain segments: nothing that climbs out of its folder. */
const plain = (p: string) => p.length > 0 && p.length <= 400 && p.split('/').every((s) => s !== '' && s !== '.' && s !== '..' && /^[\w.@ -]+$/.test(s));

/** Compares in the same time whatever the place of the first difference. */
function same(a: string, b: string): boolean {
  const x = new TextEncoder().encode(a), y = new TextEncoder().encode(b);
  let diff = x.length ^ y.length;
  for (let i = 0; i < x.length; i++) diff |= x[i] ^ (y[i % (y.length || 1)] ?? 0);
  return diff === 0;
}

/** Answers a call of the hosted worker. `path` is what follows the base address, starting with a slash. */
export async function genApi(req: Request, path: string, o: GenApi): Promise<Response> {
  const given = (req.headers.get('authorization') ?? '').replace(/^Bearer\s+/i, '');
  if (o.secret !== undefined && (o.secret.length < 24 || !same(given, o.secret))) return json({ error: 'not allowed' }, 401);
  const method = req.method;
  try {
    if (method === 'POST' && path === '/sql') {
      const b = await req.json() as { mode?: string; sql?: unknown; params?: unknown };
      if (typeof b.sql !== 'string' || !Array.isArray(b.params)) return json({ error: 'bad request' }, 400);
      const params = b.params as Value[];
      if (b.mode === 'get') return json({ row: (await o.db.get(b.sql, ...params)) ?? null });
      if (b.mode === 'all') return json({ rows: await o.db.all(b.sql, ...params) });
      if (b.mode === 'run') return json({ changed: await o.db.run(b.sql, ...params) });
      return json({ error: 'bad mode' }, 400);
    }
    if (method === 'GET' && path === '/list') {
      const prefix = new URL(req.url).searchParams.get('prefix') ?? '';
      if (!plain(prefix.replace(/\/$/, ''))) return json({ error: 'bad prefix' }, 400);
      return json({ files: await o.files.list(prefix) });
    }
    if (path.startsWith('/files/')) {
      const key = decodeURIComponent(path.slice(7));
      if (!plain(key)) return json({ error: 'bad key' }, 400);
      if (method === 'GET') {
        const bytes = await o.files.get(key);
        return bytes ? new Response(bytes as BodyInit, { headers: { 'content-type': 'application/octet-stream' } }) : json({ error: 'not found' }, 404);
      }
      if (method === 'PUT') { await o.files.put(key, new Uint8Array(await req.arrayBuffer())); return json({ ok: true }); }
      if (method === 'DELETE') { await o.files.delete(key); return json({ ok: true }); }
    }
    const m = /^\/builds\/([^/]+)\/([^/]+)\/(.+)$/.exec(path);
    if (m && ID.test(m[1]) && ID.test(m[2])) {
      const rest = decodeURIComponent(m[3]);
      if (method === 'POST' && rest === 'publish') { await o.builds.publish(m[1], m[2]); return json({ ok: true }); }
      if (method === 'PUT' && plain(rest)) { await o.builds.put(m[1], m[2], rest, new Uint8Array(await req.arrayBuffer())); return json({ ok: true }); }
    }
    return json({ error: 'not found' }, 404);
  } catch (e) {
    return json({ error: e instanceof Error ? e.message : String(e) }, 500);
  }
}

/** What the site needs to show a studio game's files (Deps.studioFile and Deps.studioTree of server/app.ts), read from a store. */
export function studioFrom(files: Store) {
  const ok = (gameId: string, path = 'x') => ID.test(gameId) && plain(path);
  const mine = (owner: string, file: string) => /^[\w-]{1,64}$/.test(owner) && /^\d+\.(png|wav)$/.test(file);
  return {
    studioFile: async (gameId: string, path: string) => (ok(gameId, path) ? files.get(`studio/${gameId}/${path}`) : null),
    studioTree: async (gameId: string) => {
      if (!ok(gameId)) return [];
      const prefix = `studio/${gameId}/`;
      return (await files.list(prefix)).map((f) => ({ path: f.path.slice(prefix.length), bytes: f.bytes }));
    },
    studioPut: async (gameId: string, path: string, bytes: Uint8Array) => {
      if (!ok(gameId, path)) throw new Error('bad path');
      await files.put(`studio/${gameId}/${path}`, bytes);
    },
    // Creators' own pictures and sounds: one folder per creator beside the game folders.
    uploads: {
      get: async (owner: string, file: string) => (mine(owner, file) ? files.get(`uploads/${owner}/${file}`) : null),
      put: async (owner: string, file: string, bytes: Uint8Array) => { if (!mine(owner, file)) throw new Error('bad path'); await files.put(`uploads/${owner}/${file}`, bytes); },
      drop: async (owner: string, file: string) => { if (mine(owner, file)) await files.delete(`uploads/${owner}/${file}`); },
    },
  };
}
