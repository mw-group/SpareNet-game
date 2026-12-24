// The generation worker as it runs online, in a container: the same worker as on a developer's machine
// (gen/worker.ts), with the database and the game folders reached over HTTP (gen/api.ts) and each built
// game handed to the play address.
//
//   node gen/hosted.ts
//
// Environment: GEN_API (base address of gen/api.ts), GEN_SECRET (only where that address asks for one),
// ANTHROPIC_BASE_URL and OPENAI_BASE_URL (relays that add the real keys; without the second, games are drawn
// with shapes), GEN_MODELS=fake (stand-in models, no cost), GEN_WARM (a built project to start every build
// from, default <root>/warm when it exists), GEN_IDLE_SECONDS (how long it waits for a job before it ends,
// default 90), PORT (default 8080).
//
// It answers GET /health and POST /wake, takes waiting jobs one after the other and ends by itself when
// none came for a while, so that a container costs nothing while nobody generates.

import { spawn } from 'node:child_process';
import { cpSync, existsSync, readFileSync, rmSync } from 'node:fs';
import { createServer } from 'node:http';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { filesOf, folders, remoteBuilds, remoteDb, remoteStore } from './remote.ts';
import { startWorker } from './worker.ts';

const need = (name: string) => { const v = process.env[name]; if (!v) { console.error(`[gen] ${name} is not set`); process.exit(2); } return v; };
const base = need('GEN_API'), secret = process.env.GEN_SECRET || undefined;
const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const studio = join(root, '.data', 'studio');
const idleMs = Number(process.env.GEN_IDLE_SECONDS ?? 90) * 1000;
const log = (line: string) => console.log('[gen] ' + line);

const db = remoteDb(base, secret), store = remoteStore(base, secret), builds = remoteBuilds(base, secret);
const models = process.env.GEN_MODELS === 'fake' ? (await import('./fake.ts')).fakeModels() : await (await import('./models.ts')).realModels();
if (!models) { console.error('[gen] ANTHROPIC_BASE_URL is not set and there is no key file'); process.exit(2); }
const warm = process.env.GEN_WARM ?? join(root, 'warm');

/** Builds the game on this disk, then hands every file of the result to the play address under a new version name. */
function build(id: string, dir: string) {
  return new Promise<{ ok: boolean; log: string }>((done) => {
    const out = join(root, 'dist', id), work = join(root, '.work', id);
    // Every build starts from the project that was built with the image, which saves compiling the engine again.
    // File times are kept: Cocos uses them to decide what must be compiled.
    if (existsSync(warm)) { rmSync(work, { recursive: true, force: true }); cpSync(warm, work, { recursive: true, preserveTimestamps: true }); }
    rmSync(out, { recursive: true, force: true });
    const child = spawn(process.execPath, [join(root, 'tools', 'build.mjs'), join(dir, 'main.ts'), '--out', out, '--work', work], { cwd: root });
    let text = '';
    child.stdout.on('data', (d) => { text += d; });
    child.stderr.on('data', (d) => { text += d; });
    child.on('error', (e) => done({ ok: false, log: `the build tool did not start: ${e.message}` }));
    child.on('close', async (code) => {
      if (code !== 0) return done({ ok: false, log: text });
      try {
        // A name of its own each time: what is played is switched only when every file is there.
        const version = 'b' + Date.now().toString(36);
        const rest = filesOf(out);
        await Promise.all(Array.from({ length: 6 }, async () => {
          for (let path = rest.shift(); path !== undefined; path = rest.shift()) await builds.put(id, version, path, new Uint8Array(readFileSync(join(out, path))));
        }));
        await builds.publish(id, version);
        done({ ok: true, log: text });
      } catch (e) {
        done({ ok: false, log: `${text}\nthe built game could not be stored: ${(e as Error).message}` });
      }
    });
  });
}

const kept = folders(store, studio);
// Before the container is taken away it is told (SIGTERM). The job that runs then stops at its next model call
// and ends as interrupted, uncharged; its finished parts are stored, so the creator goes on from them.
let ending = false;
process.on('SIGTERM', () => { ending = true; log('told to end: the running job stops at its next step'); });
const worker = startWorker({ db, root, models, studio, build, open: kept.open, keep: kept.keep, halted: () => ending, log });

let busy = false, woken = Date.now();
createServer((req, res) => {
  if (req.method === 'POST' && req.url === '/wake') woken = Date.now();
  const known = (req.method === 'GET' && req.url === '/health') || (req.method === 'POST' && req.url === '/wake');
  res.writeHead(known ? 200 : 404, { 'content-type': 'application/json' }).end(JSON.stringify(known ? { ok: true, busy } : { error: 'not found' }));
}).listen(Number(process.env.PORT ?? 8080), () => log(`hosted worker listening, ${process.env.GEN_MODELS === 'fake' ? 'stand-in models' : 'the real models'}`));

// Only one hosted worker runs at a time, so a job that still says "running" was cut off with the container before this one.
await worker.recover();
for (;;) {
  busy = true;
  const ran = await worker.once().catch((e) => { log(`worker fault: ${(e as Error).message}`); return false; });
  busy = false;
  if (ran && !ending) { woken = Date.now(); continue; }
  if (ending || Date.now() - woken > idleMs) break;
  await new Promise((done) => setTimeout(done, 2000));
}
log(ending ? 'ending as told' : 'no job for a while: ending');
process.exit(0);
