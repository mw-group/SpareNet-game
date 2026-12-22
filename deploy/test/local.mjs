// Tests the website Worker and the play Worker on this computer, against local stand-ins for
// R2, D1 and the queue. Touches nothing on Cloudflare and needs no login.
//
//   npm test              (build the site first: cd ../web && npm run build)

import assert from 'node:assert/strict';
import { spawn, spawnSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const wrangler = join(root, 'node_modules', '.bin', 'wrangler');
const state = mkdtempSync(join(tmpdir(), 'game-deploy-'));
const env = { ...process.env, WRANGLER_SEND_METRICS: 'false', CI: '1' };
const servers = [];

function run(worker, ...args) {
  const r = spawnSync(wrangler, [...args, '--local', '--persist-to', state], { cwd: join(root, worker), env, encoding: 'utf8' });
  if (r.status !== 0) throw new Error(`wrangler ${args.join(' ')}\n${r.stdout}${r.stderr}`);
}

async function start(worker, port, vars = {}) {
  const args = ['dev', '--ip', '127.0.0.1', '--port', String(port), '--inspector-port', String(port + 1000), '--persist-to', state];
  for (const [k, v] of Object.entries(vars)) args.push('--var', `${k}:${v}`);
  const child = spawn(wrangler, args, { cwd: join(root, worker), env, detached: true });
  servers.push(child);
  let log = '';
  child.stdout.on('data', (d) => { log += d; });
  child.stderr.on('data', (d) => { log += d; });
  const base = `http://127.0.0.1:${port}`;
  for (let i = 0; i < 120; i++) {
    try { await fetch(base, { redirect: 'manual' }); return base; } catch { await new Promise((r) => setTimeout(r, 250)); }
  }
  throw new Error(`${worker} did not start:\n${log}`);
}

const get = (url, headers = {}, method = 'GET') => fetch(url, { method, headers, redirect: 'manual' });
let passed = 0;
async function test(name, body) { await body(); passed++; console.log('ok  ' + name); }

try {
  mkdirSync(join(state, 'demo', 'src'), { recursive: true });
  writeFileSync(join(state, 'demo', 'index.html'), '<!doctype html><title>game</title>');
  writeFileSync(join(state, 'demo', 'src', 'a.wasm'), 'x');
  for (const version of ['v1', 'v2']) {
    const r = spawnSync(process.execPath, [join(root, 'upload.mjs'), 'demo', '--version', version, '--dir', join(state, 'demo'), '--', '--local', '--persist-to', state], { env, encoding: 'utf8' });
    assert.equal(r.status, 0, r.stdout + r.stderr);
  }
  run('site', 'd1', 'execute', 'game-db', '--file', '../../server/schema.sql', '--yes');
  const [play, site, noPassword, open] = await Promise.all([
    start('play', 18801),
    start('site', 18802, { GATE_USER: 'me', GATE_PASS: 'pä:ss' }),
    start('site', 18803),
    start('site', 18804, { GATE: 'off' }),
  ]);
  const auth = { authorization: 'Basic ' + Buffer.from('me:pä:ss').toString('base64') };

  await test('play: game address leads to the published version', async () => {
    const r = await get(`${play}/demo/`);
    assert.equal(r.status, 302);
    assert.equal(r.headers.get('location'), '/demo/v2/');
    assert.equal((await get(`${play}/demo/cover.png`)).headers.get('location'), '/demo/v2/cover.png');
  });
  await test('play: serves the page, only our site may frame it', async () => {
    const r = await get(`${play}/demo/v1/`, { origin: 'https://nendory.com' });
    assert.equal(r.status, 200);
    assert.match(r.headers.get('content-type'), /text\/html/);
    assert.equal(r.headers.get('content-security-policy'), 'frame-ancestors https://nendory.com');
    assert.equal(r.headers.get('access-control-allow-origin'), 'https://nendory.com');
    assert.match(await r.text(), /<title>game/);
    assert.equal((await get(`${play}/demo/v1/`, { 'if-none-match': r.headers.get('etag') })).status, 304);
    assert.equal((await get(`${play}/demo/v1/`, {}, 'HEAD')).status, 200);
    assert.equal((await get(`${play}/demo/v1/src/a.wasm`)).headers.get('content-type'), 'application/wasm');
    assert.equal((await get(`${play}/demo/v1/`, { origin: 'https://evil.example' })).headers.get('access-control-allow-origin'), null);
  });
  await test('play: missing games, odd addresses and writes are refused', async () => {
    assert.equal((await get(`${play}/nothing/`)).status, 404);
    assert.equal((await get(`${play}/demo/v1/none.js`)).status, 404);
    assert.equal((await get(`${play}/demo/v1`)).headers.get('location'), '/demo/v1/');
    assert.equal((await get(`${play}/`)).status, 404);
    assert.equal((await get(`${play}/demo/v1/%E0%A4%A`)).status, 400);
    assert.equal((await get(`${play}/demo/v1/`, {}, 'PUT')).status, 405);
  });
  await test('site: asks for the password on pages, files and the API', async () => {
    for (const path of ['/', '/studio', '/api/me', '/index.html']) {
      assert.equal((await get(site + path)).status, 401, path);
      assert.equal((await get(site + path, { authorization: 'Basic ' + btoa('me:wrong') })).status, 401, path);
    }
    assert.equal((await get(site, { authorization: 'Basic %%%' })).status, 401);
  });
  await test('site: with the password, pages and the API on D1 work', async () => {
    const home = await get(site, auth);
    assert.equal(home.status, 200);
    assert.match(await home.text(), /<!doctype html>/i);
    assert.equal((await get(`${site}/studio/games`, auth)).status, 200);
    const me = await get(`${site}/api/me`, auth);
    assert.equal(me.status, 200);
    assert.equal((await me.json()).user, null);
  });
  await test('site: closed when no password is set, open only when GATE is off', async () => {
    assert.equal((await get(noPassword)).status, 503);
    assert.equal((await get(open)).status, 200);
  });
  console.log(`${passed} tests passed`);
} finally {
  for (const child of servers) { try { process.kill(-child.pid); } catch { /* already gone */ } }
  await new Promise((r) => setTimeout(r, 500));
  rmSync(state, { recursive: true, force: true });
}
