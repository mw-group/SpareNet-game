// The hosted worker's side of gen/api.ts: a database and a file store reached over HTTP, and the two
// moves that keep a game's folder on this disk and its stored copy the same.

import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync, type Dirent } from 'node:fs';
import { dirname, join, relative, sep } from 'node:path';
import type { Db, Value } from '../server/db.ts';
import type { Builds, Store } from './api.ts';

const TRIES = 4;
const sleep = (ms: number) => new Promise((done) => setTimeout(done, ms));
const keyPath = (key: string) => key.split('/').map(encodeURIComponent).join('/');

/** One call of the address. Faults of the line and of the far side are tried again; a refusal is not. */
function caller(base: string, secret?: string) {
  const root = base.replace(/\/+$/, '');
  return async (method: string, path: string, body?: Uint8Array | string, type?: string): Promise<Response> => {
    for (let n = 1; ; n++) {
      let res: Response | null = null, fault = '';
      try {
        res = await fetch(root + path, { method, headers: { ...(secret ? { authorization: `Bearer ${secret}` } : {}), ...(type ? { 'content-type': type } : {}) }, body: body as BodyInit | undefined });
      } catch (e) { fault = (e as Error).message; }
      if (res && (res.ok || res.status === 404)) return res;
      if (res) fault = `${res.status} ${(await res.text()).slice(0, 300)}`;
      // A statement that the far side refused would be refused again; only what may pass next time is retried.
      if ((res && res.status < 500 && res.status !== 429) || n >= TRIES) throw new Error(`${method} ${path}: ${fault}`);
      await sleep(400 * n * n);
    }
  };
}

export function remoteDb(base: string, secret?: string): Db {
  const call = caller(base, secret);
  const ask = async (mode: string, sql: string, params: Value[]) => (await call('POST', '/sql', JSON.stringify({ mode, sql, params }), 'application/json')).json() as Promise<Record<string, unknown>>;
  return {
    all: async <T,>(sql: string, ...params: Value[]) => (await ask('all', sql, params)).rows as T[],
    get: async <T,>(sql: string, ...params: Value[]) => ((await ask('get', sql, params)).row ?? undefined) as T | undefined,
    run: async (sql: string, ...params: Value[]) => Number((await ask('run', sql, params)).changed),
  };
}

export function remoteStore(base: string, secret?: string): Store {
  const call = caller(base, secret);
  return {
    async get(key) { const res = await call('GET', '/files/' + keyPath(key)); return res.status === 404 ? null : new Uint8Array(await res.arrayBuffer()); },
    async put(key, bytes) { await call('PUT', '/files/' + keyPath(key), bytes, 'application/octet-stream'); },
    async delete(key) { await call('DELETE', '/files/' + keyPath(key)); },
    async list(prefix) { return ((await (await call('GET', '/list?prefix=' + encodeURIComponent(prefix))).json()) as { files: { path: string; bytes: number }[] }).files; },
  };
}

export function remoteBuilds(base: string, secret?: string): Builds {
  const call = caller(base, secret);
  return {
    async put(game, version, path, bytes) { await call('PUT', `/builds/${game}/${version}/${keyPath(path)}`, bytes, 'application/octet-stream'); },
    async publish(game, version) { await call('POST', `/builds/${game}/${version}/publish`); },
  };
}

/** Every file under dir, paths with forward slashes. */
export function filesOf(dir: string): string[] {
  if (!existsSync(dir)) return [];
  return (readdirSync(dir, { recursive: true, withFileTypes: true }) as Dirent[]).filter((e) => e.isFile())
    .map((e) => relative(dir, join(e.parentPath, e.name)).split(sep).join('/'));
}

/** Run fn over all items, a few at a time. */
async function each<T>(items: T[], fn: (item: T) => Promise<void>, parallel = 6) {
  const rest = [...items];
  await Promise.all(Array.from({ length: parallel }, async () => {
    for (let item = rest.shift(); item !== undefined; item = rest.shift()) await fn(item);
  }));
}

const hashOf = (bytes: Uint8Array) => createHash('sha1').update(bytes).digest('hex');

/**
 * Keeps game folders on this disk and their stored copies the same. `open` makes the folder what the store
 * holds; `keep` stores what changed since and removes from the store what was deleted here.
 */
export function folders(files: Store, studio: string) {
  // What the store holds of each game, as far as this process knows: path -> hash of the content.
  const known = new Map<string, Map<string, string>>();
  const prefixOf = (gameId: string) => `studio/${gameId}/`;
  return {
    async open(gameId: string) {
      const dir = join(studio, gameId), prefix = prefixOf(gameId), seen = new Map<string, string>();
      rmSync(dir, { recursive: true, force: true });
      await each(await files.list(prefix), async (f) => {
        const bytes = await files.get(f.path);
        if (!bytes) return;
        const path = f.path.slice(prefix.length), to = join(dir, path);
        mkdirSync(dirname(to), { recursive: true });
        writeFileSync(to, bytes);
        seen.set(path, hashOf(bytes));
      });
      known.set(gameId, seen);
    },
    async keep(gameId: string) {
      const dir = join(studio, gameId), prefix = prefixOf(gameId);
      const seen = known.get(gameId) ?? new Map<string, string>();
      known.set(gameId, seen);
      const here = filesOf(dir);
      await each(here, async (path) => {
        const bytes = new Uint8Array(readFileSync(join(dir, path))), hash = hashOf(bytes);
        if (seen.get(path) === hash) return;
        await files.put(prefix + path, bytes);
        seen.set(path, hash);
      });
      const still = new Set(here);
      await each([...seen.keys()].filter((path) => !still.has(path)), async (path) => { await files.delete(prefix + path); seen.delete(path); });
    },
  };
}
