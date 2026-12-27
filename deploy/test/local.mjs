// Tests the website Worker and the play Worker on this computer, against local stand-ins for
// R2, D1 and the queue. Touches nothing on Cloudflare and needs no login.
//
//   npm test              (build the site first: cd ../web && npm run build)
//   npm test -- rooms     only the tests whose name contains "rooms"

import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { spawn, spawnSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { contentSql } from '../shared/content.mjs';
import { COLUMNS, missingColumns } from '../shared/migrate.mjs';
import { relay, showRelay } from '../../server/relay.ts';
import { MOVED_FIRST, OLD_INDEXES, OLD_TABLES, renames } from '../../server/tables.ts';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const wrangler = join(root, 'node_modules', '.bin', 'wrangler');
const state = mkdtempSync(join(tmpdir(), 'game-deploy-'));
const env = { ...process.env, WRANGLER_SEND_METRICS: 'false', CI: '1' };
const servers = [];

function run(worker, ...args) {
  const r = spawnSync(wrangler, [...args, '--local', '--persist-to', state], { cwd: join(root, worker), env, encoding: 'utf8' });
  if (r.status !== 0) throw new Error(`wrangler ${args.join(' ')}\n${r.stdout}${r.stderr}`);
  return r.stdout;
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
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function until(what, check) {
  for (let i = 0; i < 100; i++) { const v = check(); if (v) return v; await sleep(50); }
  throw new Error(`did not happen: ${what}`);
}

/** A player as engine/cocos/net.ts is one: posts up, an event stream or a WebSocket down. */
function player(base) {
  const post = (path, value) => fetch(base + path, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(value) });
  const me = { got: [], count: 0 };
  const enter = async (path, value) => { const r = await post(path, value); if (r.ok) Object.assign(me, await r.json()); return r.status; };
  const q = () => `code=${me.code}&token=${me.token}`;
  return Object.assign(me, {
    create: (max = 2) => enter('/create', { game: 'demo', name: 'Aki', max }),
    join: (code, more = {}) => enter('/join', { game: 'demo', code, name: 'Ben', token: null, ...more }),
    async listen(after = me.n) {
      const stop = new AbortController();
      const r = await fetch(`${base}/stream?${q()}&after=${after}`, { signal: stop.signal });
      me.hangUp = () => stop.abort();
      if (r.ok) (async () => {
        let text = '';
        try { for await (const part of r.body.pipeThrough(new TextDecoderStream())) {
          text += part;
          for (let i = text.indexOf('\n\n'); i >= 0; i = text.indexOf('\n\n')) { const d = /^data: (.*)$/m.exec(text.slice(0, i)); text = text.slice(i + 2); if (d) me.got.push(JSON.parse(d[1])); }
        } } catch { /* hung up */ }
      })();
      return r.status;
    },
    send: async (...m) => (await post(`/send?${q()}`, { m: m.map((x) => (x.k === 'share' ? x : { ...x, c: ++me.count })) })).status,
    has: (k, more = () => true) => until(k, () => me.got.find((e) => e.k === k && more(e))),
    socket: () => new WebSocket(`${base.replace('http', 'ws')}/socket?${q()}&after=${me.n}`),
  });
}

/** The same protocol test for the development relay and for the online one. */
async function rooms(base) {
  const a = player(base), b = player(base);
  assert.equal(await a.create(), 200);
  assert.match(a.code, /^[A-Z0-9]{5}$/);
  assert.equal(await a.listen(), 200);
  assert.equal(await player(base).join('ZZZZZ'), 404);
  assert.equal(await player(base).join(a.code, { game: 'other' }), 404);
  assert.equal(await b.join(a.code.toLowerCase()), 200);
  assert.equal(await b.listen(), 200);
  assert.equal(await player(base).join(a.code), 409);
  await a.has('peers', (e) => e.peers.length === 2 && e.peers.every((p) => p.here));
  assert.equal(await a.send({ k: 'start', d: { map: 3 } }), 200);
  const [s1, s2] = await Promise.all([a.has('start'), b.has('start')]);
  assert.deepEqual(s1.round, s2.round);
  assert.deepEqual(s1.round.data, { map: 3 });
  for (let i = 0; i < 20; i++) assert.equal(await b.send({ k: 'msg', t: 'move', d: i }), 200);
  await a.has('msg', (e) => e.d === 19);
  assert.deepEqual(a.got.filter((e) => e.k === 'msg').map((e) => e.d), [...Array(20).keys()]);
  b.count--;
  await b.send({ k: 'msg', t: 'move', d: 'repeated' }); // same number as the last one: must be ignored
  await b.send({ k: 'share', d: { x: 1 }, at: 5 });
  assert.equal((await a.has('share')).from, b.me);
  assert.ok(!a.got.some((e) => e.d === 'repeated'));
  // The host's page goes away; the other player sees it, and the host gets the seat and the moves back.
  a.hangUp();
  await b.has('peers', (e) => e.peers.some((p) => p.id === a.me && !p.here));
  const again = player(base);
  assert.equal(await again.join(a.code, { token: a.token }), 200);
  assert.equal(again.me, a.me);
  assert.equal(again.replay.length, 20);
  assert.equal(await again.listen(), 200);
  await b.send({ k: 'leave' });
  assert.equal((await again.has('gone')).why, 'left');
  assert.equal(await b.send({ k: 'ready', on: true }), 410);
  // A host who stays away hands the room on after eight seconds.
  const c = player(base);
  again.count = a.count;
  await again.send({ k: 'finish' });
  assert.equal(await c.join(a.code), 200);
  await c.listen();
  again.hangUp();
  await sleep(8500);
  assert.equal((await c.has('host')).host, c.me);
  await c.send({ k: 'leave' });
}
/** One show from start to end, the same for the development relay and for the online one. */
async function show(base) {
  const key = 'test-key-' + Math.random().toString(36).slice(2).padEnd(12, 'x');
  const push = async (text, k = key) => { const r = await fetch(`${base}/push?key=${k}`, { method: 'POST', body: text }); return { status: r.status, ...(await r.json()) }; };
  const state = async (id) => (await fetch(`${base}/state?id=${id}`)).json();
  const watch = async (id) => {
    const stop = new AbortController(), got = [];
    const r = await fetch(`${base}/watch?id=${id}`, { signal: stop.signal });
    const me = { got, status: r.status, type: r.headers.get('content-type'), origin: r.headers.get('access-control-allow-origin'), ended: false, hangUp: () => stop.abort() };
    if (r.status === 200) (async () => {
      let text = '';
      try { for await (const part of r.body.pipeThrough(new TextDecoderStream())) {
        text += part;
        for (let i = text.indexOf('\n\n'); i >= 0; i = text.indexOf('\n\n')) { const d = /^data: (.*)$/m.exec(text.slice(0, i)); text = text.slice(i + 2); if (d) got.push(d[1]); }
      } me.ended = true; } catch { /* hung up */ }
    })();
    return me;
  };
  assert.equal((await push('{}', 'short')).status, 403);
  assert.equal((await watch('0'.repeat(20))).status, 204);
  assert.equal((await watch('nonsense')).status, 404);
  const first = await push('{"c":0}');
  assert.match(first.id, /^[0-9a-f]{20}$/);
  assert.deepEqual([first.watching, first.key], [0, false]);
  const a = await watch(first.id);
  assert.deepEqual([a.status, a.type, a.origin], [200, 'text/event-stream', '*']);
  // Who just arrived waits for the whole picture; after it come the changes.
  assert.deepEqual([(await push('{"c":1}')).key], [true]);
  assert.equal((await push('{"c":2}\n{"whole":2}')).key, false);
  await push('{"c":3}');
  await until('changes', () => a.got.length === 2);
  assert.deepEqual(a.got, ['{"whole":2}', '{"c":3}']);
  const b = await watch(first.id);
  assert.deepEqual(await state(first.id), { live: true, watching: 2 });
  // A large picture arrives whole.
  const large = JSON.stringify({ whole: 'x'.repeat(600_000) });
  await push('{"c":4}\n' + large);
  await until('the large picture', () => b.got.length === 1);
  assert.equal(b.got[0], large);
  b.hangUp();
  let left = 2;
  for (let i = 0; i < 40 && left !== 1; i++) { left = (await push('{"c":5}')).watching; await sleep(50); }
  assert.equal(left, 1);
  await fetch(`${base}/stop?key=${key}`, { method: 'POST' });
  await until('the end', () => a.ended && a.got.at(-1) === '{"end":1}');
  assert.deepEqual(await state(first.id), { live: false, watching: 0 });
  // The same key opens the same show again; a player who goes silent ends it.
  assert.equal((await push('{"c":6}')).id, first.id);
  const c = await watch(first.id);
  await sleep(15_500);
  await until('the silent end', () => c.ended);
}

let passed = 0, contentVersion = '';
const only = process.argv[2] ?? '';
async function test(name, body) { if (!name.includes(only)) return; await body(); passed++; console.log('ok  ' + name); }

try {
  mkdirSync(join(state, 'demo', 'src'), { recursive: true });
  writeFileSync(join(state, 'demo', 'index.html'), '<!doctype html><title>game</title>');
  writeFileSync(join(state, 'demo', 'src', 'a.wasm'), 'x');
  writeFileSync(join(state, 'demo', 'src', 'a.bin'), Buffer.alloc(100_000, 'model'));
  writeFileSync(join(state, 'demo', 'cover.png'), 'picture');
  for (const version of ['v1', 'v2']) {
    const r = spawnSync(process.execPath, [join(root, 'upload.mjs'), 'demo', '--version', version, '--dir', join(state, 'demo'), '--', '--local', '--persist-to', state], { env, encoding: 'utf8' });
    assert.equal(r.status, 0, r.stdout + r.stderr);
  }
  const twice = ['demo', '--dir', join(state, 'demo'), '--', '--local', '--persist-to', state];
  const send = () => spawnSync(process.execPath, [join(root, 'upload.mjs'), ...twice], { env, encoding: 'utf8' }).stdout;
  await test('upload: a build that is online already is not sent again', async () => {
    assert.match(send(), /is published/);
    assert.match(send(), /is online already/);
    const back = spawnSync(process.execPath, [join(root, 'upload.mjs'), 'demo', '--version', 'v2', ...twice.slice(1)], { env, encoding: 'utf8' });
    assert.equal(back.status, 0, back.stdout + back.stderr);
  });
  await test('database: tables get their new names, columns that came later are added, the data stays', async () => {
    const schema = readFileSync(join(root, '..', 'server', 'schema.sql'), 'utf8');
    // A database from before the names began with game_, two of today's columns and one table.
    const now = schema.replace(/^ *markup_percent integer,$/m, '').replace(/^ *tags +text not null default '',$/m, '').replace(/create table if not exists game_topups[^;]*;/, '').replace(/create index if not exists game_topups_user[^;]*;/, '');
    const old = [...MOVED_FIRST.map(([was, is]) => [is, `!${was}`]), ...OLD_TABLES.map((t) => [`game_${t}`, t]), ...OLD_INDEXES.map((t) => [`game_${t}`, t])]
      .reduce((text, [is, was]) => text.replace(new RegExp(`(?<![!\\w])${is}\\b`, 'g'), was), now).replaceAll('!', '');
    const file = join(state, 'old.sql'), more = join(state, 'more.sql');
    writeFileSync(file, `${old}\ninsert into users(id, email, name, created_at) values ('u1', 'a@test.local', 'Aki', '2026-01-01');`);
    run('site', 'd1', 'execute', 'game-db', '--file', file, '--yes');
    const columns = () => { const t = run('site', 'd1', 'execute', 'game-db', '--json', '--command', COLUMNS); return JSON.parse(t.slice(t.indexOf('[')))[0].results; };
    const steps = () => renames([...new Set(columns().map((c) => c.t))]);
    writeFileSync(more, steps().map((line) => line + ';').join('\n'));
    run('site', 'd1', 'execute', 'game-db', '--file', more, '--yes');
    assert.deepEqual(steps(), []);
    const added = missingColumns(schema, columns());
    assert.deepEqual(added, ['alter table game_users add column markup_percent INTEGER;', "alter table game_games add column tags TEXT not null default '';"]);
    writeFileSync(more, added.join('\n'));
    run('site', 'd1', 'execute', 'game-db', '--file', more, '--yes');
    run('site', 'd1', 'execute', 'game-db', '--file', '../../server/schema.sql', '--yes');
    assert.deepEqual(missingColumns(schema, columns()), []);
    assert.deepEqual([...new Set(columns().map((c) => c.t))].filter((t) => !t.startsWith('game_') && t !== 'd1_migrations'), []);
    assert.match(run('site', 'd1', 'execute', 'game-db', '--json', '--command', 'select email from game_users'), /a@test\.local/);
  });
  await test('content: goes into the database with its version, long texts whole, and the game counts scores through the gate', async () => {
    run('site', 'd1', 'execute', 'game-db', '--file', '../../server/schema.sql', '--yes');
    run('site', 'd1', 'execute', 'game-db', '--yes', '--command', "insert into game_games(id, owner_id, title, blurb, category, orientation, cover_a, cover_b, created_at, updated_at) values ('demo', 'u1', 'Demo', '', 'arcade', 'portrait', '#000', '#fff', '2026-01-01', '2026-01-01')");
    const long = "それは 'quoted'; 😀 text\n".repeat(9000);
    const level = (n) => ({ n, text: n === 2 ? long : 'short' });
    const list = (text) => ({ kind: 'list', count: 3, batch: 1, line: true, group: false, ahead: 1, index: null, limits: { score: 100 }, parts: [[level(0)], [level(1)], [{ ...level(2), text }]] });
    const file = join(state, 'demo.json');
    const sendWith = (text) => { writeFileSync(file, JSON.stringify({ game: 'demo', sets: { levels: list(text) } })); return spawnSync(process.execPath, [join(root, 'upload.mjs'), 'demo', '--content', file, ...twice.slice(1)], { env, encoding: 'utf8' }); };
    const version = (r) => { assert.equal(r.status, 0, r.stdout + r.stderr); return /demo (b\w+) is published/.exec(r.stdout)[1]; };
    const first = version(sendWith('old')), second = version(sendWith(long));
    assert.notEqual(first, second);
    assert.match(sendWith(long).stdout, /is online already/);
    contentVersion = second;
    const t = run('site', 'd1', 'execute', 'game-db', '--json', '--command', `select part, data from game_content where version = '${second}' order by part`);
    const rows = JSON.parse(t.slice(t.indexOf('[')))[0].results;
    assert.deepEqual(rows.map((r) => r.part), [-1, 0, 1, 2]);
    assert.equal(JSON.parse(rows[3].data)[0].text, long);
    assert.ok(contentSql({ game: 'demo', sets: { levels: list(long) } }, 'v').split(';\n').every((s) => Buffer.byteLength(s) < 100_000));
    assert.match(run('site', 'd1', 'execute', 'game-db', '--json', '--command', "select gate from game_games where id = 'demo'"), /medium/);
    // The other tests expect version v2 to be the published one.
    const back = spawnSync(process.execPath, [join(root, 'upload.mjs'), 'demo', '--version', 'v2', ...twice.slice(1)], { env, encoding: 'utf8' });
    assert.equal(back.status, 0, back.stdout + back.stderr);
  });
  // One after another: they share one state folder, and two that start at once can lock each other out.
  const play = await start('play', 18801, { CONFIG: '{"ads":{"provider":"adsense","frequency":"120s"}}', GATE_MASTER: 'only for this test' });
  const noMaster = await start('play', 18806);
  const site = await start('site', 18802, { GATE_USER: 'me', GATE_PASS: 'pä:ss' });
  const noPassword = await start('site', 18803);
  const open = await start('site', 18804, { GATE: 'off' });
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
  await test('play: large files are sent compressed and arrive whole', async () => {
    const r = await get(`${play}/demo/v1/src/a.bin`, { 'accept-encoding': 'gzip' });
    assert.equal(r.headers.get('content-encoding'), 'gzip');
    assert.ok(Number(r.headers.get('content-length')) < 5000);
    assert.deepEqual(Buffer.from(await r.arrayBuffer()), Buffer.alloc(100_000, 'model'));
    const picture = await get(`${play}/demo/v1/cover.png`, { 'accept-encoding': 'gzip' });
    assert.equal(picture.headers.get('content-encoding'), null);
    assert.equal(await picture.text(), 'picture');
  });
  await test('gate: a play on D1 gets its token and its content, one level after the other', async () => {
    const ask = async (base, path, value, origin = base) => { const r = await fetch(`${base}/gate${path}`, { method: 'POST', headers: { origin, 'content-type': 'application/json' }, body: JSON.stringify(value) }); return { status: r.status, cache: r.headers.get('cache-control'), body: await r.json() }; };
    const hello = { game: 'demo', version: contentVersion, device: 'a'.repeat(20) };
    const begun = await ask(play, '/start', hello);
    assert.equal(begun.status, 200, JSON.stringify(begun.body));
    assert.equal(begun.cache, 'no-store');
    assert.equal(begun.body.level, 'medium');
    assert.equal(begun.body.content.levels.count, 3);
    assert.equal(begun.body.content.levels.limits, undefined);
    const { token } = begun.body, part = (n) => ask(play, '/content', { token, set: 'levels', part: n });
    assert.equal((await part(0)).body.items[0].n, 0);
    assert.equal((await part(1)).status, 403);
    assert.equal((await ask(play, '/result', { token, set: 'levels', i: 0, won: true, score: 500 })).body.ok, false);
    assert.equal((await ask(play, '/result', { token, set: 'levels', i: 0, won: true, score: 50 })).body.reached, 1);
    assert.equal((await part(1)).status, 200);
    assert.equal((await ask(play, '/start', hello, 'https://evil.example')).status, 403);
    const keys = await (await get(`${play}/gate/keys`)).json();
    assert.equal(keys.keys.length, 1);
    assert.equal((await ask(noMaster, '/start', hello)).status, 503);
    // The daily task, with and without the secret.
    for (const base of [play, noMaster]) assert.equal((await get(`${base}/cdn-cgi/handler/scheduled`)).status, 200);
  });
  await test('gate: engine files lie where no address leads, and are given against a pass', async () => {
    const hash = 'ab12cd34ef56', dir = join(state, 'engine');
    mkdirSync(dir, { recursive: true });
    for (const [name, text] of [['js', 'plain'], ['m.js', 'short'], ['m0.js', 'mixed'], ['m1.js', 'mixed'], ['m.json', 'secret'], ['m0.json', 'secret'], ['mixes.json', JSON.stringify({ files: [`${hash}.m0.js`, `${hash}.m1.js`] })]]) writeFileSync(join(dir, `${hash}.${name}`), text);
    const engine = (...more) => spawnSync(process.execPath, [join(root, 'upload-engine.mjs'), dir, ...more, '--', '--local', '--persist-to', state], { env, encoding: 'utf8' });
    assert.equal(engine('ffffffffffff').status, 1);
    const sent = engine(hash);
    assert.equal(sent.status, 0, sent.stdout + sent.stderr);
    const ask = (value, origin = play) => fetch(`${play}/gate/engine`, { method: 'POST', headers: { origin }, body: JSON.stringify(value) });
    const pass = await ask({ game: 'demo', hash });
    assert.equal(pass.status, 200);
    const { t, path } = await pass.json(), at = `${play}/gate${path}`;
    const file = await get(`${at}?t=${encodeURIComponent(t)}`, { origin: play });
    assert.equal(file.status, 200);
    assert.match(file.headers.get('content-type'), /javascript/);
    assert.equal(await file.text(), 'mixed');
    assert.equal((await get(at, { origin: play })).status, 401);
    assert.equal((await ask({ game: 'demo', hash }, 'https://evil.example')).status, 403);
    const other = await (await ask({ game: 'demo', hash: 'ffffffffffff' })).json();
    assert.equal((await get(`${play}/gate${other.path}?t=${encodeURIComponent(other.t)}`, { origin: play })).status, 404);
    for (const to of ['js', 'm.js', 'm.json', 'm0.js', 'mixes.json']) for (const before of ['/.engine/', '/%2eengine/', '/demo/.engine/', '/demo/v1/.engine/', '/demo/v1/..%2f..%2f.engine/', '/.engine/v1/']) assert.equal((await fetch(`${play}${before}${hash}.${to}`)).status, 404, before + to);
  });
  await test('play: advertising settings are found from a game and from the top', async () => {
    for (const path of ['/config.json', '/demo/config.json']) assert.equal((await (await get(play + path)).json()).ads.frequency, '120s');
  });
  await test('rooms: the development relay', async () => {
    const handle = relay();
    const server = createServer((req, res) => { void handle(req, res, req.url.slice('/net'.length)); });
    await new Promise((r) => server.listen(18805, '127.0.0.1', r));
    try { await rooms('http://127.0.0.1:18805/net'); } finally { server.closeAllConnections(); server.close(); }
  });
  await test('live: the development relay', async () => {
    const handle = showRelay();
    const server = createServer((req, res) => { void handle(req, res, req.url.slice('/live'.length)); });
    await new Promise((r) => server.listen(18807, '127.0.0.1', r));
    try { await show('http://127.0.0.1:18807/live'); } finally { server.closeAllConnections(); server.close(); }
  });
  await test('live: the online relay', () => show(`${play}/live`));
  await test('rooms: the online relay', () => rooms(`${play}/net`));
  await test('rooms: a WebSocket player and an HTTP player in one room', async () => {
    const a = player(`${play}/net`), b = player(`${play}/net`);
    await a.create(); await a.listen();
    await b.join(a.code);
    const ws = b.socket(), got = [];
    ws.onmessage = (m) => got.push(JSON.parse(m.data));
    await new Promise((r, no) => { ws.onopen = r; ws.onerror = no; });
    ws.send(JSON.stringify({ i: 7, m: [{ k: 'msg', c: 1, t: 'hi', d: 1 }] }));
    await a.has('msg');
    await until('ack', () => got.find((e) => e.k === 'ack' && e.i === 7 && e.now > 0));
    await a.send({ k: 'msg', t: 'hello', d: 2 });
    await until('msg', () => got.find((e) => e.k === 'msg' && e.d === 2));
    ws.close();
    await a.has('peers', (e) => e.peers.some((p) => p.id === b.me && !p.here));
    b.token = 'wrong';
    const refused = b.socket();
    assert.equal((await new Promise((r) => { refused.onclose = r; })).code, 4410);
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
    // Only this one file is open, for Google.
    assert.notEqual((await get(`${site}/ads.txt`)).status, 401);
    for (const path of ['/ads.txt/', '//ads.txt', '/x/ads.txt']) assert.equal((await get(site + path)).status, 401, path);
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
