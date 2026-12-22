// Builds games. One queue message = one build = one container, which is destroyed afterwards.
//
// Message:  { game, version }
// Input  (bucket game-projects):
//   games/<game>/<version>.json   { files: { "main.ts": "<sha256>", "assets/a.png": "<sha256>" } }
//   blobs/<sha256>                file contents, shared by all versions and games
// Output (bucket game-builds):    <game>/<version>/index.html and everything next to it
// Status (bucket game-projects):  games/<game>/<version>.build.json, see Status below

import { Container, getContainer } from '@cloudflare/containers';
import { contentType } from '../../shared/mime';

interface Env {
  BUILDER: DurableObjectNamespace<Builder>;
  PROJECTS: R2Bucket;
  BUILDS: R2Bucket;
}

export interface Job { game: string; version: string }

export interface Status {
  state: 'building' | 'ready' | 'failed';
  at: string;
  /** Container seconds used, the base for charging the creator. */
  seconds?: number;
  bytes?: number;
  /** 'game' = the game's own code does not build; 'service' = our side failed, not the creator's fault. */
  fault?: 'game' | 'service';
  error?: string;
  log?: string;
}

interface BuildAnswer { ok: boolean; ms: number; files?: { path: string; size: number }[]; error?: string; log?: string }

const MAX_ATTEMPTS = 3;
const PARALLEL = 6;

export class Builder extends Container<Env> {
  defaultPort = 8080;
  enableInternet = false;
  // Only a safety net: the container is destroyed right after its build.
  sleepAfter = '15m';
}

const validId = (v: unknown): v is string => typeof v === 'string' && /^[a-z0-9][a-z0-9-]{0,63}$/.test(v);
const validPath = (p: string) => /^(main\.ts|[\w-]+\.ts|assets\/[\w./-]+)$/.test(p) && !p.split('/').includes('..');
const urlPath = (p: string) => p.split('/').map(encodeURIComponent).join('/');

/** Run fn over all items, a few at a time. */
async function each<T>(items: T[], fn: (item: T) => Promise<void>) {
  const rest = [...items];
  await Promise.all(Array.from({ length: PARALLEL }, async () => {
    for (let item = rest.shift(); item !== undefined; item = rest.shift()) await fn(item);
  }));
}

async function build(env: Env, { game, version }: Job): Promise<Omit<Status, 'at'>> {
  const manifest = await env.PROJECTS.get(`games/${game}/${version}.json`);
  if (!manifest) return { state: 'failed', fault: 'service', error: 'the project file list is missing' };
  const { files } = await manifest.json<{ files: Record<string, string> }>();
  const bad = Object.keys(files).find((p) => !validPath(p));
  if (bad) return { state: 'failed', fault: 'game', error: `file name not allowed: ${bad}` };

  const box = getContainer(env.BUILDER, `${game}/${version}`);
  const started = Date.now();
  const call = async (path: string, init?: RequestInit) => {
    const res = await box.fetch(new Request('http://builder' + path, init as RequestInit<RequestInitCfProperties>));
    if (!res.ok) throw new Error(`builder ${path}: ${res.status} ${(await res.text()).slice(0, 300)}`);
    return res;
  };
  try {
    await each(Object.entries(files), async ([path, hash]) => {
      const blob = await env.PROJECTS.get(`blobs/${hash}`);
      if (!blob) throw new Error(`blob ${hash} of ${path} is missing`);
      await (await call('/in/' + urlPath(path), { method: 'PUT', body: blob.body })).body?.cancel();
    });
    const answer = await (await call('/build', { method: 'POST' })).json<BuildAnswer>();
    const seconds = () => Math.ceil((Date.now() - started) / 1000);
    if (!answer.ok) return { state: 'failed', fault: 'game', seconds: seconds(), error: answer.error, log: answer.log };

    const out = answer.files ?? [];
    await each(out, async ({ path, size }) => {
      const res = await call('/out/' + urlPath(path));
      // R2 needs to know the length of a stream before it starts.
      const body = res.body!.pipeThrough(new FixedLengthStream(size));
      await env.BUILDS.put(`${game}/${version}/${path}`, body, { httpMetadata: { contentType: contentType(path) } });
    });
    return { state: 'ready', seconds: seconds(), bytes: out.reduce((n, f) => n + f.size, 0) };
  } finally {
    await box.destroy();
  }
}

export default {
  async queue(batch, env) {
    for (const message of batch.messages) {
      const job = message.body;
      if (!validId(job?.game) || !validId(job?.version)) {
        console.error('dropped a malformed job', JSON.stringify(job));
        message.ack();
        continue;
      }
      const save = (status: Omit<Status, 'at'>) =>
        env.PROJECTS.put(`games/${job.game}/${job.version}.build.json`, JSON.stringify({ ...status, at: new Date().toISOString() } satisfies Status));
      await save({ state: 'building' });
      try {
        await save(await build(env, job));
        message.ack();
      } catch (e) {
        const error = e instanceof Error ? e.message : String(e);
        console.error(`build ${job.game}/${job.version}, attempt ${message.attempts}:`, error);
        if (message.attempts >= MAX_ATTEMPTS) {
          await save({ state: 'failed', fault: 'service', error });
          message.ack();
        } else {
          message.retry({ delaySeconds: 10 });
        }
      }
    }
  },
} satisfies ExportedHandler<Env, Job>;
