// The generation service. The website calls wake() after it queued a job; a container then runs the queued jobs
// (gen/hosted.ts) and ends by itself when none is left.
//
// The container has no internet access and holds no keys. It knows three addresses, all answered here:
//   http://gen.internal        the database, the project files and the finished builds (gen/api.ts)
//   http://anthropic.internal  text model; the key is added here
//   http://openai.internal     image model; the key is added here
// Nothing of this can be reached from outside.
//
// Secrets: ANTHROPIC_API_KEY, OPENAI_API_KEY. Without the first no job is started and jobs wait;
// without the second games are drawn with shapes.

import { WorkerEntrypoint } from 'cloudflare:workers';
import { Container } from '@cloudflare/containers';
import { genApi } from '../../../gen/api';
import { openD1 } from '../../shared/d1';
import { buildStore, fileStore } from '../../shared/store';
export { ContainerProxy } from '@cloudflare/containers';

export interface Env {
  BUILDER: DurableObjectNamespace<Builder>;
  PROJECTS: R2Bucket;
  BUILDS: R2Bucket;
  DB: D1Database;
  ANTHROPIC_API_KEY?: string;
  /** Needed only for a key that belongs to a whole organisation. */
  ANTHROPIC_WORKSPACE_ID?: string;
  OPENAI_API_KEY?: string;
}

export class Builder extends Container<Env> {
  defaultPort = 8080;
  enableInternet = false;
  // Only requests from outside count as activity, a running job does not: see onActivityExpired.
  sleepAfter = '10m';

  constructor(ctx: DurableObjectState<{}>, env: Env) {
    super(ctx, env);
    this.envVars = {
      GEN_API: 'http://gen.internal',
      GEN_ENGINE_DIR: '/app/engines',
      ANTHROPIC_BASE_URL: 'http://anthropic.internal',
      ...(env.OPENAI_API_KEY ? { OPENAI_BASE_URL: 'http://openai.internal/v1' } : {}),
    };
  }

  override async onActivityExpired() {
    const busy = await this.containerFetch('http://builder/health').then((r) => r.json<{ busy: boolean }>()).then((h) => h.busy, () => false);
    if (!busy) await this.stop();
  }
}

/** Sends a request of the container on to a model provider, with the key. Only the one call the pipeline makes is let through. */
async function forward(req: Request, host: string, path: string, keys: Record<string, string>): Promise<Response> {
  const url = new URL(req.url);
  if (req.method !== 'POST' || url.pathname !== path) return new Response('not allowed', { status: 403 });
  const headers = new Headers(req.headers);
  for (const name of ['host', 'authorization', 'x-api-key']) headers.delete(name);
  for (const [name, value] of Object.entries(keys)) headers.set(name, value);
  return fetch(`https://${host}${path}${url.search}`, { method: 'POST', headers, body: req.body, redirect: 'manual' });
}

Builder.outboundByHost = {
  'gen.internal': (req: Request, env: Env) => genApi(req, new URL(req.url).pathname, { db: openD1(env.DB), files: fileStore(env.PROJECTS), builds: buildStore(env.BUILDS) }),
  'anthropic.internal': (req: Request, env: Env) => forward(req, 'api.anthropic.com', '/v1/messages', {
    'x-api-key': env.ANTHROPIC_API_KEY ?? '',
    ...(env.ANTHROPIC_WORKSPACE_ID ? { 'anthropic-workspace-id': env.ANTHROPIC_WORKSPACE_ID } : {}),
  }),
  'openai.internal': (req: Request, env: Env) => forward(req, 'api.openai.com', '/v1/images/generations', { authorization: `Bearer ${env.OPENAI_API_KEY ?? ''}` }),
};

/** Starts the container, or tells the running one to look again, when a job is waiting or was left half done. */
async function wake(env: Env): Promise<void> {
  if (!env.ANTHROPIC_API_KEY) return;
  const job = await env.DB.prepare(
    `select id from game_jobs where kind in ('generate', 'edit') and game_id is not null and (status = 'running' or (status = 'queued' and (step is null or step not like 'wait:%'))) limit 1`).first();
  if (!job) return;
  const box = env.BUILDER.get(env.BUILDER.idFromName('gen'), { locationHint: 'enam' });
  // The first call can meet a container that is just starting or just ending; asking again is harmless.
  for (let i = 1; ; i++) {
    const res = await box.fetch('http://builder/wake', { method: 'POST' });
    const text = await res.text();
    if (res.ok) return;
    if (i === 3) throw new Error(`the generation container answered ${res.status}: ${text.slice(0, 300)}`);
    await new Promise((done) => setTimeout(done, 2000));
  }
}

/** What the website is bound to. */
export class Wake extends WorkerEntrypoint<Env> {
  wake() { return wake(this.env); }
}

export default {
  async scheduled(_event, env) { await wake(env); },
} satisfies ExportedHandler<Env>;
