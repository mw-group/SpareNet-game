// Tests the build service on this computer: queue → container → bucket, all local.
// Needs Docker running. Touches nothing on Cloudflare and needs no login.
//
//   npm run test:builder                           builds the image first (slow the first time)
//   BUILDER_IMAGE=<local tag> npm run test:builder  uses an image that already exists

import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, '..');
const state = mkdtempSync(join(tmpdir(), 'game-builder-'));

// The real configuration, with the test entry and a queue producer added.
const config = JSON.parse(readFileSync(join(root, 'builder', 'wrangler.jsonc'), 'utf8').replace(/^\s*\/\/.*$/gm, ''));
delete config.$schema;
config.main = join(here, 'builder-entry.ts');
config.queues.producers = [{ binding: 'JOBS', queue: 'game-jobs' }];
const box = config.containers[0];
if (process.env.BUILDER_IMAGE) {
  mkdirSync(join(state, 'image'));
  writeFileSync(join(state, 'image', 'Dockerfile'), `FROM ${process.env.BUILDER_IMAGE}\nEXPOSE 8080\n`);
  box.image = join(state, 'image', 'Dockerfile');
  delete box.image_build_context;
} else {
  box.image = join(root, 'builder', 'Dockerfile');
  box.image_build_context = resolve(root, '..');
}
writeFileSync(join(state, 'wrangler.json'), JSON.stringify(config));

const base = 'http://127.0.0.1:18811';
const child = spawn(join(root, 'node_modules', '.bin', 'wrangler'),
  ['dev', '--config', join(state, 'wrangler.json'), '--ip', '127.0.0.1', '--port', '18811', '--inspector-port', '19811', '--persist-to', join(state, 'data')],
  { cwd: root, env: { ...process.env, WRANGLER_SEND_METRICS: 'false', CI: '1' }, detached: true });
let log = '';
child.stdout.on('data', (d) => { log += d; });
child.stderr.on('data', (d) => { log += d; });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function put(key, content) { assert.equal((await fetch(`${base}/${key}`, { method: 'PUT', body: content })).status, 200); }

/** Store a project the way the site does, queue it and wait for the outcome. */
async function build(game, version, files) {
  const list = {};
  for (const [path, content] of Object.entries(files)) {
    const hash = createHash('sha256').update(content).digest('hex');
    await put(`blobs/${hash}`, content);
    list[path] = hash;
  }
  await put(`games/${game}/${version}.json`, JSON.stringify({ files: list }));
  await fetch(base, { method: 'POST', body: JSON.stringify({ game, version }) });
  for (let i = 0; i < 600; i++) {
    const r = await fetch(`${base}/games/${game}/${version}.build.json`);
    if (r.ok) { const s = await r.json(); if (s.state !== 'building') return s; }
    await sleep(500);
  }
  throw new Error('no outcome');
}

try {
  let up = false;
  for (let i = 0; i < 2400 && !up && child.exitCode === null; i++) { up = await fetch(base).then(() => true, () => false); if (!up) await sleep(500); }
  if (!up) throw new Error('wrangler dev did not start');

  const example = readFileSync(join(root, '..', 'examples', 'jump.ts'), 'utf8');
  const [good, broken, outside] = await Promise.all([
    build('jump', 'v1', { 'main.ts': example, 'assets/note.json': '{"a":1}' }),
    build('broken', 'v1', { 'main.ts': 'import fs from "node:fs";\nexport default fs;\n' }),
    build('outside', 'v1', { '../main.ts': example }),
  ]);
  console.log('good   ', JSON.stringify(good));
  console.log('broken ', JSON.stringify(broken));
  console.log('outside', JSON.stringify(outside));
  assert.equal(good.state, 'ready');
  assert.ok(good.seconds > 0 && good.bytes > 1_000_000);
  const files = await (await fetch(`${base}/jump/v1/?list`)).json();
  assert.equal(files.reduce((n, [, size]) => n + size, 0), good.bytes);
  assert.equal(files.find(([key]) => key === 'jump/v1/index.html')[2], 'text/html; charset=utf-8');
  assert.deepEqual([broken.state, broken.fault], ['failed', 'game']);
  assert.match(broken.error, /may import only/);
  assert.deepEqual([outside.state, outside.fault], ['failed', 'game']);
  console.log(`build service: ok (${files.length} files)`);
} catch (e) {
  console.error(log.slice(-6000));
  throw e;
} finally {
  try { process.kill(-child.pid, 'SIGINT'); } catch { /* already gone */ }
  await sleep(3000);
  rmSync(state, { recursive: true, force: true });
}
