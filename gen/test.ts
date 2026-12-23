// node --test gen/test.ts
// The whole path with stand-in models and a stand-in build: nothing here costs money or needs a key.
import assert from 'node:assert/strict';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { after, test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { handle, type Deps } from '../server/app.ts';
import { openLocal } from '../server/local.ts';
import { seed } from '../server/seed.ts';
import { fakeModels, type FakeOptions } from './fake.ts';
import { imageSize } from './models.ts';
import { textCeilingMicro, textCostMicro } from './prices.ts';
import { prompts } from './prompts.ts';
import { effectWav, tuneWav } from './synth.ts';
import { startWorker } from './worker.ts';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const FENCE = '`'.repeat(3);

async function world(fake: FakeOptions = {}, build?: (id: string, dir: string) => Promise<{ ok: boolean; log: string }>) {
  const db = openLocal(':memory:');
  await seed(db, { demo: true });
  const deps: Deps = { db, devLogin: true };
  const call = async (method: string, path: string, body?: unknown, cookie?: string) => {
    const res = await handle(new Request('http://site.test' + path, { method, body: body === undefined ? undefined : JSON.stringify(body),
      headers: { ...(body === undefined ? {} : { 'content-type': 'application/json' }), ...(cookie ? { cookie } : {}) } }), deps);
    return { status: res.status, body: (await res.json()) as any };
  };
  const login = async (email: string) => {
    const res = await handle(new Request('http://site.test/api/auth/dev-login', { method: 'POST', body: JSON.stringify({ email }), headers: { 'content-type': 'application/json' } }), deps);
    return (res.headers.get('set-cookie') ?? '').split(';')[0];
  };
  // Inside the repository, as the real studio folder is: a game reaches the engine API by a relative path.
  mkdirSync(join(root, '.data'), { recursive: true });
  const studio = mkdtempSync(join(root, '.data', 'gen-test-'));
  after(() => rmSync(studio, { recursive: true, force: true }));
  const models = fakeModels(fake);
  const builds: string[] = [];
  const worker = startWorker({ db, root, models, studio, log: (l) => { if (process.env.GEN_TEST_LOG) console.log(l); }, build: build ?? (async (id) => { builds.push(id); return { ok: true, log: 'built' }; }) });
  const creator = await login('nova@dev.local'), admin = await login('admin@dev.local');
  /** Queues a new game and, unless told otherwise, has the admin start it and the worker run it. */
  const make = async (idea = 'Catch falling stars with a basket', run = true) => {
    const made = await call('POST', '/api/studio/games', { idea, category: 'arcade', orientation: 'portrait' }, creator);
    assert.equal(made.status, 201);
    if (run) { assert.equal((await call('POST', `/api/admin/jobs/${made.body.job}/start`, {}, admin)).status, 200); assert.equal(await worker.once(), true); }
    return made.body as { id: string; job: number };
  };
  const job = async (id: number) => (await call('GET', `/api/studio/jobs/${id}`, undefined, creator)).body as { job: any; events: any[] };
  const balance = async () => (await call('GET', '/api/studio/credit', undefined, creator)).body.balanceMicro as number;
  return { db, call, creator, admin, studio, models, builds, worker, make, job, balance };
}

test('a queued job waits until a member of staff starts it, then becomes a playable draft', async () => {
  const w = await world();
  const before = await w.balance();
  const made = await w.make(undefined, false);
  assert.equal(await w.worker.once(), false);
  assert.equal((await w.job(made.job)).job.started, false);
  assert.equal(w.models.calls.length, 0);
  assert.equal((await w.call('POST', `/api/admin/jobs/${made.job}/start`, {}, w.creator)).status, 403);
  assert.equal((await w.call('POST', `/api/admin/jobs/${made.job}/start`, {}, w.admin)).status, 200);
  assert.equal(await w.worker.once(), true);

  const { job, events } = await w.job(made.job);
  assert.equal(job.status, 'done');
  assert.deepEqual([...new Set(events.map((e) => e.step))], ['plan', 'art', 'code', 'build']);
  assert.ok(events.some((e) => e.code === 'reviewed' && e.data.verdict === 'pass'));
  // Pictures are off unless the company turns them on: no image call, the game is drawn with shapes.
  assert.deepEqual(w.models.calls.map((c) => c.step), ['planner', 'art', 'sound', 'programmer', 'reviewer']);
  assert.ok(existsSync(join(w.studio, made.id, 'main.ts')));
  assert.ok(existsSync(join(w.studio, made.id, 'assets', 'sfx', 'catch.wav')));
  assert.ok(existsSync(join(w.studio, '.versions', made.id, 'v1', 'main.ts')));
  assert.deepEqual(w.builds, [made.id]);

  const game = (await w.call('GET', '/api/studio/games', undefined, w.creator)).body.games.find((g: any) => g.id === made.id);
  assert.equal(game.playable, true);
  assert.equal(game.status, 'draft');
  assert.equal(game.title, 'Star Catcher (test)');
  // Five calls of 0.01 dollars each, no markup.
  assert.equal(before - (await w.balance()), 50_000);
  const listed = (await w.call('GET', '/api/admin/jobs', undefined, w.admin)).body;
  assert.equal(listed.jobs[0].cost_micro, 50_000);
  assert.equal(listed.spentMicro, 50_000);
  // Every prompt was kept before it was sent.
  const kept = await w.db.all(`select step from prompts where job_id = ? and source = 'pipeline' order by id`, made.job);
  assert.deepEqual(kept.map((r) => r.step), ['planner', 'art-director', 'sound-designer', 'programmer', 'reviewer']);
  assert.equal((await w.db.get(`select verdict from reviews where game_id = ? and by_kind = 'ai'`, made.id))!.verdict, 'approve');
  // Only what is new comes back when the page names the last line it has.
  assert.equal((await w.call('GET', `/api/studio/jobs/${made.job}?after=${events[events.length - 1].id}`, undefined, w.creator)).body.events.length, 0);
});

test('a Japanese sentence gives the game its Japanese title; pictures are drawn when turned on', async () => {
  const w = await world();
  await w.call('POST', '/api/admin/settings', { values: { gen_pictures: 'on' } }, w.admin);
  const made = await w.make('かごで星をあつめるゲーム');
  assert.equal((await w.job(made.job)).job.status, 'done');
  assert.equal(w.models.calls.filter((c) => c.step === 'image').length, 2);
  assert.deepEqual([...readFileSync(join(w.studio, made.id, 'assets', 'img', 'star.png')).subarray(0, 4)], [137, 80, 78, 71]);
  assert.equal((await w.db.get(`select title from games where id = ?`, made.id))!.title, 'ほしあつめ（テスト）');
});

test('limits stop a run before the call that would pass them, and a failed run charges nothing', async () => {
  const w = await world();
  const before = await w.balance();
  await w.call('POST', '/api/admin/settings', { values: { run_limit_usd: '0.1' } }, w.admin);
  let made = await w.make();
  assert.equal((await w.job(made.job)).job.error, 'limit');
  assert.equal(w.models.calls.length, 0);

  // The total over all runs: 9.9 dollars are gone, the next call could cost more than the 0.1 left.
  await w.call('POST', '/api/admin/settings', { values: { run_limit_usd: '2' } }, w.admin);
  await w.db.run(`update jobs set cost_micro = 9900000 where id = ?`, made.job);
  made = await w.make();
  assert.equal((await w.job(made.job)).job.error, 'total');
  await w.db.run(`update jobs set cost_micro = 0`);

  // The creator's own credit.
  await w.db.run(`insert into credit_ledger(user_id, delta_micro, reason, at) select id, ?, 'adjust', '2026-01-01' from users where email = 'nova@dev.local'`, 100_000 - before);
  made = await w.make();
  assert.equal((await w.job(made.job)).job.error, 'credit');
  assert.equal(w.models.calls.length, 0);
  assert.equal(await w.balance(), 100_000);
  assert.equal((await w.call('GET', '/api/studio/games', undefined, w.creator)).body.games.find((g: any) => g.id === made.id).playable, false);
});

test('a model without a known price is never called', async () => {
  const w = await world();
  await w.call('POST', '/api/admin/settings', { values: { model_plan: 'some-new-model' } }, w.admin);
  const made = await w.make();
  assert.equal((await w.job(made.job)).job.error, 'service');
  assert.equal(w.models.calls.length, 0);
});

test('a program with a fault goes back to the model, at most twice', async () => {
  const broken = `main.ts\n${FENCE}ts\nimport { defineGame } from '../../../engine/api/core';\nconst n: number = 'three';\nexport default defineGame(window as never);\n${FENCE}`;
  let w = await world({ answer: (step, round) => (step === 'programmer' && round === 0 ? broken : undefined) });
  let made = await w.make();
  let r = await w.job(made.job);
  assert.equal(r.job.status, 'done');
  assert.equal(r.events.filter((e) => e.code === 'fix').length, 1);
  assert.match(String((await w.db.get(`select body from prompts where job_id = ? and step = 'programmer:fix'`, made.job))!.body), /forbidden globals used: window/);

  w = await world({ answer: (step) => (step === 'programmer' ? broken : undefined) });
  made = await w.make();
  r = await w.job(made.job);
  assert.equal(r.job.error, 'code');
  assert.equal(w.models.calls.filter((c) => c.step === 'programmer').length, 3);
  assert.deepEqual(w.builds, []);
});

test('a failed build is repaired by the self-check step; a fault of the tools is not sent to a model', async () => {
  let n = 0;
  const fixed = JSON.stringify({ result: 'fixed', faults: [], summary: 'x',
    files: [{ path: 'main.ts', content: `import { defineGame, type Ctx } from '../../../engine/api/core';\nexport default defineGame({ screen: { width: 540, height: 960, orientation: 'portrait' }, assets: {}, actions: {}, start: 'a', scenes: { a: { enter(ctx: Ctx) { ctx.ui.text({ anchor: 'center', text: 'ok', size: 30 }); } } } });\n` }] });
  let w = await world({ answer: (step) => (step === 'self-check' ? fixed : undefined) }, async () => (++n === 1 ? { ok: false, log: 'main.ts(3,1): error TS2304: something' } : { ok: true, log: '' }));
  let made = await w.make();
  assert.equal((await w.job(made.job)).job.status, 'done');
  assert.equal(n, 2);
  assert.match(readFileSync(join(w.studio, made.id, 'main.ts'), 'utf8'), /text: 'ok'/);

  w = await world({}, async () => ({ ok: false, log: 'build: Cocos CLI not found' }));
  made = await w.make();
  assert.equal((await w.job(made.job)).job.error, 'service');
  assert.equal(w.models.calls.some((c) => c.step === 'self-check'), false);
});

test('a change request makes a second version; a failed change leaves the game as it was', async () => {
  const w = await world();
  const made = await w.make();
  const first = readFileSync(join(w.studio, made.id, 'main.ts'), 'utf8');
  let e = await w.call('POST', `/api/studio/games/${made.id}/edit`, { ask: 'Make the stars slower' }, w.creator);
  assert.equal(e.body.version, 2);
  await w.call('POST', `/api/admin/jobs/${e.body.job}/start`, {}, w.admin);
  assert.equal(await w.worker.once(), true);
  let r = await w.job(e.body.job);
  assert.equal(r.job.status, 'done');
  assert.equal(r.events.find((x) => x.code === 'summary').data.zh, '已按要求修改（测试）。');
  const second = readFileSync(join(w.studio, made.id, 'main.ts'), 'utf8');
  assert.match(second, /changed: Make the stars slower/);
  assert.equal(readFileSync(join(w.studio, '.versions', made.id, 'v1', 'main.ts'), 'utf8'), first);
  assert.equal((await w.db.get(`select cost_micro from versions where game_id = ? and n = 2`, made.id))!.cost_micro, 20_000);

  // The next change never passes the checks.
  const bad = JSON.stringify({ summary: { en: 'x' }, files: [{ path: 'main.ts', content: 'export default 1 as never as { x: typeof window };\n' }], assets_needed: [], changed: true });
  const w2 = w.models as unknown as { text: typeof w.models.text };
  const usual = w2.text;
  w2.text = async (req) => (req.system.startsWith('# Changing') ? { text: bad, raw: [], model: req.model, costMicro: 10_000 } : usual(req));
  const credit = await w.balance();
  e = await w.call('POST', `/api/studio/games/${made.id}/edit`, { ask: 'Break everything please' }, w.creator);
  await w.call('POST', `/api/admin/jobs/${e.body.job}/start`, {}, w.admin);
  await w.worker.once();
  r = await w.job(e.body.job);
  assert.equal(r.job.error, 'code');
  assert.equal(readFileSync(join(w.studio, made.id, 'main.ts'), 'utf8'), second);
  assert.equal(await w.balance(), credit);
  // What it cost us is still counted.
  assert.equal((await w.db.get(`select cost_micro from jobs where id = ?`, e.body.job))!.cost_micro, 30_000);
});

test('a job the program left half done ends as failed; a cancelled job never runs', async () => {
  const w = await world();
  const a = await w.make(undefined, false), b = await w.make('Another game about boats', false);
  await w.db.run(`update jobs set status = 'running', go = 1 where id = ?`, a.job);
  await w.worker.recover();
  assert.equal((await w.job(a.job)).job.error, 'interrupted');
  assert.equal((await w.call('POST', `/api/admin/jobs/${b.job}/cancel`, {}, w.admin)).status, 200);
  assert.equal((await w.call('POST', `/api/admin/jobs/${b.job}/start`, {}, w.admin)).status, 400);
  assert.equal(await w.worker.once(), false);
});

test('prompts: every slot is filled, lessons are in, the module list follows the engine', () => {
  const p = prompts(root);
  for (const text of [p.planner(), p.art(), p.sound(), p.programmer(['grid']), p.editor([]), p.selfCheck([]), p.reviewer()]) assert.doesNotMatch(text, /\{\{/);
  assert.match(p.planner(), /`grid`: Board games on a grid/);
  assert.doesNotMatch(p.planner(), /`net`/);
  assert.match(p.programmer(['grid']), /engine\/api\/grid\.ts/);
  assert.doesNotMatch(p.programmer([]), /engine\/api\/grid\.ts/);
  assert.match(p.editor([]), /Rules of the game/);
});

test('prices, picture sizes and synthesised sound', () => {
  assert.equal(textCostMicro('claude-opus-5-5', { input: 1000, output: 1000, cacheRead: 0, cacheWrite: 0 }), 24_000);
  assert.equal(textCeilingMicro('nobody-knows', 100, 100), null);
  assert.ok(textCeilingMicro('claude-opus-5-5', 60_000, 32_000)! < 1_000_000);
  assert.deepEqual([imageSize(120, 80), imageSize(64, 64), imageSize(540, 960)], ['1536x1024', '1024x1024', '1024x1536']);
  const hit = effectWav({ tones: [{ wave: 'noise', from: 2000, seconds: 0.1 }, { wave: 'sine', from: 200, to: 80, seconds: 0.25 }] });
  assert.equal(String.fromCharCode(...hit.subarray(0, 4)), 'RIFF');
  assert.equal(hit.length, 44 + Math.ceil(0.25 * 22050) * 2);
  assert.throws(() => effectWav({ tones: [] }));
  const tune = tuneWav({ bpm: 120, beats: 8, tracks: [{ wave: 'triangle', notes: [[0, 1, 60], [1, 1, 64], [7, 4, 67]] }] });
  assert.equal(tune.length, 44 + 4 * 22050 * 2);
});
