// Tries the WebSocket line of playing together (engine/cocos/netline.ts) against the real relay code,
// run on this computer by wrangler (deploy/play, local stand-ins, nothing on Cloudflare, no login):
//
//   node tools/netline-test.ts
//
// Two players in one room, one on the socket and one on plain HTTP posts; a broken socket comes back
// and misses nothing; a wrong seat is told "lost"; a place without sockets falls back to the plain way.

import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { createServer } from 'node:http';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { socketCarrier, type Carrier, type Item, type Snapshot, type Wire } from '../engine/cocos/netline.ts';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const state = mkdtempSync(join(tmpdir(), 'netline-'));
const port = 37984, base = `http://127.0.0.1:${port}/net`;
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));
const until = async <T>(what: string, look: () => T | undefined | false, ms = 8000): Promise<T> => {
  for (const end = Date.now() + ms; Date.now() < end; await sleep(20)) { const v = look(); if (v) return v; }
  throw new Error('waited in vain for ' + what);
};

const child = spawn(join(root, 'deploy', 'node_modules', '.bin', 'wrangler'), ['dev', '--ip', '127.0.0.1', '--port', String(port), '--inspector-port', String(port + 1000), '--persist-to', state],
  { cwd: join(root, 'deploy', 'play'), env: { ...process.env, WRANGLER_SEND_METRICS: 'false', CI: '1' }, detached: true });
let log = '';
child.stdout.on('data', (d) => { log += d; });
child.stderr.on('data', (d) => { log += d; });
const stop = () => { try { process.kill(-child.pid!, 'SIGTERM'); } catch { /* gone */ } rmSync(state, { recursive: true, force: true }); };

const post = async (path: string, value: unknown) => {
  const r = await fetch(base + path, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(value) });
  return { status: r.status, body: await r.json().catch(() => ({})) as Record<string, unknown> };
};
/** A carrier that only makes and joins rooms: this program has no EventSource. Its `listen` and `post` record that they were asked. */
const plainStub = () => {
  const asked = { listen: 0, post: 0, after: -1 };
  const c: Carrier = {
    create: async (game, name, max) => (await post('/create', { game, name, max })).body as unknown as Snapshot,
    join: async (game, code, name, token) => (await post('/join', { game, code, name, token })).body as unknown as Snapshot,
    listen: (_c, _t, after) => { asked.listen++; asked.after = after; },
    post: async () => { asked.post++; return 1; },
    close() {},
  };
  return { c, asked };
};

let failed = 0;
const test = async (name: string, run: () => Promise<void>) => {
  try { await run(); console.log('ok    ' + name); } catch (e) { failed++; console.log('FAIL  ' + name + '\n      ' + (e instanceof Error ? e.stack : e)); }
};

try {
  await until('the relay', () => /Ready on/.test(log), 60_000).catch(() => { throw new Error('wrangler did not start:\n' + log); });

  await test('a socket player and a plain player in one room: moves both ways, answers carry the clock', async () => {
    const host = plainStub(), a = await host.c.create('demo', 'Aki', 2);
    const guest = plainStub(), line = socketCarrier(base, guest.c);
    const b = await line.join('demo', a.code, 'Ben', null);
    const got: Wire[] = [], lines: string[] = [];
    line.listen(b.code, b.token, b.n, { event: (e) => got.push(e), line: (s) => lines.push(s) });
    // Before the socket is open a post is refused, and the room sends it again later.
    await assert.rejects(line.post(b.code, b.token, [{ k: 'ready', on: true, c: 1 }]), /offline/);
    let now = 0;
    for (let i = 0; i < 100 && !now; i++) { try { now = await line.post(b.code, b.token, [{ k: 'ready', on: true, c: 1 }]); } catch { await sleep(50); } }
    assert.ok(Math.abs(now - Date.now()) < 5000);
    await until('my own ready', () => got.find((e) => e.k === 'peers' && (e.peers as { id: string; ready: boolean }[]).some((p) => p.id === b.me && p.ready)));
    // The plain player posts a message; it comes down the socket.
    const sent = await post(`/send?code=${a.code}&token=${a.token}`, { m: [{ k: 'msg', c: 1, t: 'hi', d: 42 }] });
    assert.equal(sent.status, 200);
    await until('the message', () => got.find((e) => e.k === 'msg' && e.d === 42));
    // A state goes up without a number and gets its answer too.
    await line.post(b.code, b.token, [{ k: 'share', d: { x: 1 }, at: 5 } as Item]);
    assert.equal(guest.asked.listen + guest.asked.post, 0);
    assert.deepEqual(lines, []);
    line.close();
  });

  await test('a wrong seat is lost for good; a place without sockets goes the plain way', async () => {
    const host = plainStub(), a = await host.c.create('demo', 'Aki', 2);
    const lines: string[] = [];
    const wrong = socketCarrier(base, plainStub().c);
    wrong.listen(a.code, 'no-such-token', 0, { event() {}, line: (s) => lines.push(s) });
    await until('lost', () => lines.includes('lost'));
    wrong.close();

    // A server that answers every request but never upgrades one, as the development relay does.
    const dull = createServer((_q, r) => { r.statusCode = 404; r.end(); }).listen(port + 1, '127.0.0.1');
    try {
      const p = plainStub(), line = socketCarrier(`http://127.0.0.1:${port + 1}/net`, p.c);
      line.listen('ABCDE', 't', 7, { event() {}, line() {} });
      await until('the plain way', () => p.asked.listen === 1);
      assert.equal(p.asked.after, 7);
      assert.equal(await line.post('ABCDE', 't', []), 1);
      assert.equal(p.asked.post, 1);
      line.close();
    } finally { dull.close(); }
  });

  await test('a socket that breaks comes back by itself and misses nothing', async () => {
    const host = plainStub(), a = await host.c.create('demo', 'Aki', 2);
    // A socket class whose connections the test can cut from outside.
    const made: WebSocket[] = [];
    class Cuttable extends WebSocket { constructor(url: string | URL) { super(url); made.push(this); } }
    const line = socketCarrier(base, plainStub().c, Cuttable as unknown as typeof WebSocket);
    const b = await line.join('demo', a.code, 'Ben', null);
    const got: Wire[] = [], lines: string[] = [];
    line.listen(b.code, b.token, b.n, { event: (e) => got.push(e), line: (s) => lines.push(s) });
    await until('open', () => made[0]?.readyState === 1);
    await post(`/send?code=${a.code}&token=${a.token}`, { m: [{ k: 'msg', c: 1, t: 'hi', d: 1 }] });
    await until('first message', () => got.find((e) => e.k === 'msg' && e.d === 1));
    made[0].close();
    await until('down', () => lines.includes('down'));
    // Sent while the line is down: it must arrive after the socket is back, once.
    await post(`/send?code=${a.code}&token=${a.token}`, { m: [{ k: 'msg', c: 2, t: 'hi', d: 2 }] });
    await until('back', () => lines.includes('back'));
    await until('second message', () => got.find((e) => e.k === 'msg' && e.d === 2));
    await sleep(200);
    assert.equal(got.filter((e) => e.k === 'msg').length, 2);
    assert.equal(made.length, 2);
    await line.post(b.code, b.token, [{ k: 'ready', on: true, c: 1 }]);
    line.close();
  });
} finally { stop(); }

console.log(failed ? `${failed} failed` : 'all passed');
process.exit(failed ? 1 : 0);
