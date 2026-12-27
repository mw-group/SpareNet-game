// Tests the generation service on this computer: queued job → container → database and buckets, all local.
// The models are stand-ins that cost nothing (gen/fake.ts); the Cocos build is the real one.
// Needs Docker running. Touches nothing on Cloudflare and needs no login.
//
// The image needs the list of its engine, which "node release.mjs --builder --prepare" puts into builder/.engine.
//
//   npm run test:builder                           builds the image first (slow the first time)
//   BUILDER_IMAGE=<local tag> npm run test:builder  uses an image that already exists

import assert from 'node:assert/strict';
import { spawn, spawnSync } from 'node:child_process';
import { mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, '..');
const wrangler = join(root, 'node_modules', '.bin', 'wrangler');
const state = mkdtempSync(join(tmpdir(), 'game-builder-'));
const env = { ...process.env, WRANGLER_SEND_METRICS: 'false', CI: '1' };

// The real configuration, with the test entry.
const config = JSON.parse(readFileSync(join(root, 'builder', 'wrangler.jsonc'), 'utf8').replace(/^\s*\/\/.*$/gm, ''));
delete config.$schema;
config.main = join(here, 'builder-entry.ts');
config.vars = { ANTHROPIC_API_KEY: 'stand-in' };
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
const settings = join(state, 'wrangler.json');
writeFileSync(settings, JSON.stringify(config));

const at = '2026-01-01T00:00:00.000Z';
writeFileSync(join(state, 'rows.sql'), `${readFileSync(join(root, '..', 'server', 'schema.sql'), 'utf8')}
insert into game_users(id, email, name, role, created_at) values ('u1', 'nova@test.local', 'Nova', 'creator', '${at}');
insert into game_credit_ledger(user_id, delta_micro, reason, at) values ('u1', 50000000, 'adjust', '${at}');
`);
const made = spawnSync(wrangler, ['d1', 'execute', 'game-db', '--config', settings, '--local', '--persist-to', join(state, 'data'), '--file', join(state, 'rows.sql')], { cwd: root, env, encoding: 'utf8' });
assert.equal(made.status, 0, made.stdout + made.stderr);

const base = 'http://127.0.0.1:18811';
const child = spawn(wrangler, ['dev', '--config', settings, '--ip', '127.0.0.1', '--port', '18811', '--inspector-port', '19811', '--persist-to', join(state, 'data')], { cwd: root, env, detached: true });
let log = '';
child.stdout.on('data', (d) => { log += d; });
child.stderr.on('data', (d) => { log += d; });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const get = async (path) => { const r = await fetch(`${base}/${path}`); assert.equal(r.status, 200, await r.clone().text()); return r; };
const sql = async (text) => (await fetch(`${base}/sql`, { method: 'POST', body: text })).json();

/** Queues a new game the way the site does, wakes the service and waits for the outcome. */
async function generate(id) {
  await sql(`insert into game_games(id, owner_id, title, category, orientation, cover_a, cover_b, created_at, updated_at) values ('${id}', 'u1', '${id}', 'casual', 'portrait', '#000', '#111', '${at}', '${at}')`);
  await sql(`insert into game_versions(game_id, n, prompt, created_at) values ('${id}', 1, 'a small game', '${at}')`);
  await sql(`insert into game_jobs(user_id, game_id, kind, created_at, updated_at) values ('u1', '${id}', 'generate', '${at}', '${at}')`);
  await sql(`insert into game_prompts(game_id, user_id, version, job_id, source, step, body, at) select '${id}', 'u1', 1, max(id), 'creator', 'idea', 'a small game about a frog', '${at}' from game_jobs`);
  const began = Date.now();
  // On a Mac Docker runs the Linux programs through a translator: a build that takes 20 s online can take 8 minutes here.
  let woken = '';
  get('wake').catch((e) => { woken = String(e); });
  for (let i = 0; i < 1800; i++) {
    const [job] = await sql(`select id, status, step, error from game_jobs where game_id = '${id}'`);
    if (job.status === 'done') { console.log(`${id}: done in ${Math.round((Date.now() - began) / 1000)} s`); return; }
    if (job.status === 'failed') throw new Error(`${id}: ${job.error} ${JSON.stringify(await sql(`select detail from game_audit`))}`);
    await sleep(1000);
  }
  throw new Error(`${id}: no outcome ${woken}`);
}
async function ended() {
  for (let i = 0; i < 60; i++) { const s = await (await get('state')).json(); if (/^stopped/.test(s.status)) return; await sleep(1000); }
  throw new Error('the container did not end by itself');
}

try {
  let up = false;
  for (let i = 0; i < 2400 && !up && child.exitCode === null; i++) { up = await fetch(base).then(() => true, () => false); if (!up) await sleep(500); }
  if (!up) throw new Error('wrangler dev did not start');

  await generate('frog');
  const kept = await (await get('projects?prefix=studio/frog/')).json();
  assert.ok(kept.some((f) => f.key === 'studio/frog/main.ts') && kept.some((f) => f.key === 'studio/frog/.gen/plan.json'), 'the project is kept');
  const version = await (await get('current?game=frog')).text();
  assert.match(version, /^b[a-z0-9]+$/);
  const files = await (await get(`builds?prefix=frog/${version}/`)).json();
  const page = files.find((f) => f.key === `frog/${version}/index.html`);
  assert.deepEqual([page.type, page.encoding], ['text/html; charset=utf-8', 'gzip']);
  // It leaves without its engine: the page asks the gate for it, and no script of the engine is in the package.
  const html = await (await get(`build?key=frog/${version}/index.html`)).text(), script = await (await get(`build?key=frog/${version}/assets/main/index.js`)).text();
  const hash = /HASH = "([a-f0-9]{12})"/.exec(html)?.[1];
  assert.ok(hash && /GAME = "frog"/.test(html), 'the page asks the gate for the engine');
  assert.ok(!/System\.register\("chunks:\/\/\/_virtual\/mw\.cocos\.runtime\.js"/.test(script) && script.includes('mw.cocos.runtime.js'), 'the engine is not in the package');
  console.log(`without its engine ${hash}`);
  assert.equal((await sql(`select playable from game_games where id = 'frog'`))[0].playable, 1);
  console.log(`stored: ${kept.length} project files, ${files.length} build files`);

  // Nothing to do: the container ends, so it costs nothing. The next job starts a new one.
  await ended();
  await generate('toad');
  console.log('generation service: ok');
} catch (e) {
  console.error(log.slice(-8000));
  throw e;
} finally {
  try { process.kill(-child.pid, 'SIGINT'); } catch { /* already gone */ }
  await sleep(3000);
  rmSync(state, { recursive: true, force: true });
}
